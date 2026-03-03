"""
growth_chat_agent.py
--------------------
Hybrid agentic chat engine for project-contextual conversations.

Architecture:
  User message
    → Build context from Project (idea, audience, pricing, goal, stats)
    → Load recent chat history (last 12 messages)
    → LLM decides: direct answer OR tool call
    → If tool call: execute tool → feed result back → final response
    → Persist all messages to DB
    → Return response + tool_calls log

LLM tool-calling pattern (without native function calling):
  The system prompt describes available tools.
  The LLM returns JSON with either:
    {"action": "respond", "response": "text answer"}
  or:
    {"action": "tool_call", "tool": "tool_name", "params": {}, "reasoning": "why"}

No infinite loops:
  Maximum 3 chained tool calls per user turn (Autonomous Reasoning).
  All tool executions logged in ChatMessage.tool_calls.
"""

import asyncio
import json
import logging
import re
from datetime import datetime
from typing import Any, Optional

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.base_agent import call_llm_json
from app.config import settings
from app.core.tool_registry import execute_tool, get_tools_description
from app.models.db_models import ChatMessage, ChatSession, Project, AgentRun, User, AgentState
from app.services.usage_service import enforce_agent_limit
from app.core.model_manager import MODEL_MANAGER

logger = logging.getLogger(__name__)

MAX_HISTORY = 12          # messages to load from DB as context
MAX_BEFORE_SUMMARY = 20   # total messages before we trigger a summary
MAX_TOOL_CALLS = 3        # AUtonomy: Allow up to 3 chained tool calls per turn


# ---------------------------------------------------------------------------
# System prompt builder
# ---------------------------------------------------------------------------


def _build_system_prompt(project: Project) -> str:
    """Build the full system prompt including project context and tool definitions."""

    demand_str = f"{project.cached_demand_score:.1f}/100" if project.cached_demand_score else "not assessed yet"
    forecast_str = f"${project.cached_revenue_forecast:,.0f}/mo" if project.cached_revenue_forecast else "not forecasted yet"
    goal_str = f"${project.revenue_goal:,.0f}/mo" if project.revenue_goal else "not set"

    return f"""You are an expert AI Growth Advisor embedded inside a business project workspace.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PROJECT CONTEXT (always available — never ask user to repeat)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Project Name    : {project.name}
Business Idea   : {project.business_idea}
Target Audience : {project.target_audience or 'not specified'}
Niche           : {project.niche or 'not specified'}
Pricing Model   : {project.pricing or 'not specified'}
Revenue Goal    : {goal_str}
Market Score    : {demand_str}
Revenue Forecast: {forecast_str}

DAEMON STATUS    : Active (Proactive Growth Auditor running every 5 mins)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


AVAILABLE TOOLS (call these to perform analysis):
{get_tools_description()}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
RESPONSE FORMAT — always return valid JSON, one of:

Option A — Direct answer (no tool needed or analysis complete):
{{"action": "respond", "response": "your detailed answer here"}}

Option B — Tool call (when analysis is needed):
{{"action": "tool_call", "tool": "tool_name", "params": {{}}, "reasoning": "brief why"}}

Rules:
• Use project context — NEVER ask user to repeat their business idea or audience
• Chained Reasoning: You can call tools multiple times. If a tool result provides new data, use it to call the NEXT tool or provide the final response.
• Call only ONE tool per JSON response. After you call a tool, you will receive the result and can call another one.
• If the user changes their business idea, pricing, or target audience, ALWAYS use 'update_project_context' first.
• Be specific, data-driven, and actionable.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"""


# ---------------------------------------------------------------------------
# LLM call helpers
# ---------------------------------------------------------------------------


async def _get_summary_memory(project: Project, db: AsyncSession) -> str:
    """Load the latest summary memory for this project via its goal."""
    if not project.growth_goal:
        return ""
    r = await db.execute(
        select(AgentState).where(
            AgentState.goal_id == project.growth_goal.id, 
            AgentState.agent_name == "Orchestrator"
        )
    )
    state = r.scalar_one_or_none()
    if state and state.state_json:
        return state.state_json.get("summary_memory", "")
    return ""

async def _summarize_if_needed(session_id: str, project: Project, user_id: str, db: AsyncSession):
    """If chat history is too long, summarize it and store in AgentState."""
    if not project.growth_goal:
        return

    count_r = await db.execute(select(func.count(ChatMessage.id)).where(ChatMessage.session_id == session_id))
    count = count_r.scalar() or 0
    
    if count < MAX_BEFORE_SUMMARY:
        return

    # Load history to summarize
    r = await db.execute(select(ChatMessage).where(ChatMessage.session_id == session_id).order_by(ChatMessage.created_at.asc()))
    messages = r.scalars().all()
    history_text = "\n".join([f"{m.role}: {m.content}" for m in messages])

    system = "You are a memory optimizer. Summarize the following project chat history into a concise 1-paragraph summary of progress, decisions, and outcomes."
    loop = asyncio.get_event_loop()
    summary_resp = await loop.run_in_executor(
        None, lambda: MODEL_MANAGER.call_classifier(system, f"History to summarize:\n{history_text}")
    )
    summary = summary_resp.get("response", str(summary_resp))

    # Update AgentState
    r = await db.execute(select(AgentState).where(AgentState.goal_id == project.growth_goal.id, AgentState.agent_name == "Orchestrator"))
    state = r.scalar_one_or_none()
    if not state:
        state = AgentState(goal_id=project.growth_goal.id, user_id=user_id, agent_name="Orchestrator")
        db.add(state)
    
    state.state_json = {"summary_memory": summary}
    await db.flush()
    logger.info("Chat history summarized for project %s", project.id)


# ---------------------------------------------------------------------------
# DB helpers
# ---------------------------------------------------------------------------


async def _get_or_create_session(
    project_id: str, session_id: Optional[str], db: AsyncSession
) -> ChatSession:
    """Return an existing session or create a new one."""
    if session_id:
        r = await db.execute(
            select(ChatSession).where(
                ChatSession.id == session_id,
                ChatSession.project_id == project_id,
            )
        )
        session = r.scalar_one_or_none()
        if session:
            return session

    # Create new session
    session = ChatSession(project_id=project_id, title="New Chat")
    db.add(session)
    await db.flush()
    return session


async def _load_history(session_id: str, db: AsyncSession) -> list[dict]:
    """Load last N non-system messages as LLM-compatible dicts."""
    r = await db.execute(
        select(ChatMessage)
        .where(ChatMessage.session_id == session_id)
        .where(ChatMessage.role != "system")
        .where(ChatMessage.role != "tool")
        .order_by(ChatMessage.created_at.desc())
        .limit(MAX_HISTORY)
    )
    messages = list(reversed(r.scalars().all()))
    return [
        {"role": "assistant" if m.role == "assistant" else "user", "content": m.content}
        for m in messages
    ]


async def _save_message(
    session_id: str,
    role: str,
    content: str,
    tool_calls: Optional[list],
    db: AsyncSession,
) -> ChatMessage:
    msg = ChatMessage(
        session_id=session_id,
        role=role,
        content=content,
        tool_calls=tool_calls,
    )
    db.add(msg)
    return msg


# ---------------------------------------------------------------------------
# Main chat agent
# ---------------------------------------------------------------------------


class GrowthChatAgent:
    """
    Stateless agent — all state lives in DB.
    Instantiated per request.
    """

    def __init__(self, project: Project, db: AsyncSession) -> None:
        self.project = project
        self.db = db

    async def chat(
        self, user_message: str, session_id: Optional[str] = None
    ) -> dict[str, Any]:
        """
        Process user message with Autonomous Chained Reasoning.
        Returns the final assistant response after 1 to MAX_TOOL_CALLS steps.
        """
        loop = asyncio.get_event_loop()

        # 1. Session management
        session = await _get_or_create_session(
            self.project.id, session_id, self.db
        )

        # 2. Save user message
        user_msg = await _save_message(session.id, "user", user_message, None, self.db)
        await self.db.commit()

        # 3. Load basic context
        history = await _load_history(session.id, self.db)
        summary_memory = await _get_summary_memory(self.project, self.db)

        # 4. Build system prompt
        system = _build_system_prompt(self.project)
        if summary_memory:
            system += f"\n\nPAST CONTEXT SUMMARY:\n{summary_memory}\n"

        # 5. Reasoning Loop
        steps_taken = 0
        current_messages = history + [{"role": "user", "content": user_message}]
        tool_calls_log: list[dict] = []
        final_content = "I encountered an issue while processing your request."

        while steps_taken < MAX_TOOL_CALLS:
            logger.info("Chat: Chain Reasoning Step %s", steps_taken + 1)
            
            # Call LLM
            llm_resp = await loop.run_in_executor(
                None, lambda: MODEL_MANAGER.call_primary(system, current_messages)
            )
            
            action = llm_resp.get("action", "respond")
            
            if action == "tool_call":
                tool_name = llm_resp.get("tool", "")
                params = llm_resp.get("params", {})
                reasoning = llm_resp.get("reasoning", "")

                logger.info("Chat: Executing tool %s (Reason: %s)", tool_name, reasoning)

                # 5.a Usage Gating
                r = await self.db.execute(select(User).where(User.id == self.project.workspace.user_id))
                owner = r.scalar_one()
                from app.services.usage_service import enforce_agent_limit
                await enforce_agent_limit(owner, self.db)

                # 5.b Execution
                tool_result = await execute_tool(tool_name, self.project, params, self.db)
                
                # 5.c Logging
                run_log = AgentRun(
                    user_id=owner.id,
                    project_id=self.project.id,
                    agent_type=tool_name,
                    input_summary=f"Chained Loop: {reasoning[:200]}"
                )
                self.db.add(run_log)
                await self.db.commit()

                tool_calls_log.append({"tool": tool_name, "params": params, "result": tool_result})

                # 5.d Cache Updates (Side effects)
                if tool_name == "validate_market" and "demand_score" in tool_result:
                    self.project.cached_demand_score = float(tool_result["demand_score"])
                if tool_name == "forecast_revenue" and "monthly_forecast" in tool_result:
                    self.project.cached_revenue_forecast = float(tool_result["monthly_forecast"])

                # 5.e Prepare next pass
                # We feed the Tool Call + Tool Result back to the assistant role in history
                current_messages.append({"role": "assistant", "content": json.dumps(llm_resp)})
                current_messages.append({
                    "role": "user", 
                    "content": f"SYSTEM: Tool '{tool_name}' returned result: {json.dumps(tool_result)}. Continue your analysis or respond to the user."
                })
                
                steps_taken += 1
                
                # Small delay to prevent tight-looping Ollama if something goes wrong
                await asyncio.sleep(0.1) 
            else:
                # final response
                final_content = llm_resp.get("response", str(llm_resp))
                break
        
        if steps_taken >= MAX_TOOL_CALLS and final_content.startswith("I encountered"):
            final_content = "I've completed a multi-step analysis. Here is what I found:\n" + \
                           "\n".join([f"- Found data using {tc['tool']}" for tc in tool_calls_log])

        # 6. Persist assistant message
        assistant_msg = await _save_message(
            session.id,
            "assistant",
            final_content,
            tool_calls_log if tool_calls_log else None,
            self.db,
        )

        # 7. Meta updates
        if session.title == "New Chat" and user_message:
            session.title = user_message[:60]

        await _summarize_if_needed(session.id, self.project, self.project.workspace.user_id, self.db)

        return {
            "session_id": session.id,
            "message_id": assistant_msg.id,
            "user_message_id": user_msg.id,
            "role": "assistant",
            "content": final_content,
            "tool_calls": tool_calls_log,
            "created_at": datetime.utcnow().isoformat(),
        }
