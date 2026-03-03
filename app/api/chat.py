"""
chat.py — Project Chat Endpoints
----------------------------------
Endpoints:
  POST /api/v1/projects/{id}/chat               — Send message, get AI response
  GET  /api/v1/projects/{id}/sessions           — List chat sessions
  GET  /api/v1/projects/{id}/sessions/{sid}     — Get session with messages
  DELETE /api/v1/projects/{id}/sessions/{sid}   — Delete session
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from app.agents.growth_orchestrator import GrowthOrchestrator
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload, joinedload

from app.agents.growth_chat_agent import GrowthChatAgent
from app.database import get_db
from app.models.db_models import ChatMessage, ChatSession, Project, User, Workspace
from app.services.auth_service import get_current_user

router = APIRouter(tags=["Chat"])


# ── Schemas ──────────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    session_id: str
    message_id: str
    user_message_id: str
    role: str
    content: str
    tool_calls: List[Dict[str, Any]] = []
    created_at: str


class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str; role: str; content: str
    tool_calls: Optional[Any] = None
    created_at: datetime


class SessionDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str; title: str; created_at: datetime
    messages: List[MessageOut] = []


class SessionSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str; title: str; created_at: datetime


# ── Helpers ───────────────────────────────────────────────────────────────────

async def _get_project_or_404(project_id: str, user_id: str, db: AsyncSession) -> Project:
    r = await db.execute(
        select(Project)
        .options(joinedload(Project.workspace), selectinload(Project.growth_goal))
        .join(Workspace, Project.workspace_id == Workspace.id)
        .where(Project.id == project_id, Workspace.user_id == user_id)
    )
    p = r.scalar_one_or_none()
    if not p:
        raise HTTPException(404, "Project not found.")
    return p


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.post("/api/v1/projects/{project_id}/chat", response_model=ChatResponse)
async def send_message(
    project_id: str,
    body: ChatRequest,
    background_tasks: BackgroundTasks,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ChatResponse:
    """
    Send a message to the Growth Chat Agent for a project.
    The agent automatically uses project context — no need to repeat the idea.

    Pass session_id to continue an existing conversation,
    or omit to start a new session.
    """
    project = await _get_project_or_404(project_id, user.id, db)
    logger.info("Chat API: Retrieved project context")
    agent = GrowthChatAgent(project=project, db=db)
    logger.info("Chat API: Agent initialized, calling chat()")
    try:
        result = await agent.chat(
            user_message=body.message,
            session_id=body.session_id,
        )
        logger.info("Chat API: Agent chat() returned successfully")
    except Exception as e:
        logger.error(f"Chat API: Agent chat crashed: {str(e)}", exc_info=True)
        raise

    # Explicitly commit to free SQLite lock before background task runs
    await db.commit()

    # Trigger Orchestrator Tick in background (Safe spawn)
    background_tasks.add_task(GrowthOrchestrator.spawn_tick, project.id)

    return ChatResponse(**result)


@router.get("/api/v1/projects/{project_id}/chat/sessions", response_model=List[SessionSummary])
async def list_sessions(
    project_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List all chat sessions for a project."""
    await _get_project_or_404(project_id, user.id, db)
    r = await db.execute(
        select(ChatSession)
        .where(ChatSession.project_id == project_id)
        .order_by(desc(ChatSession.created_at))
    )
    return r.scalars().all()


@router.get("/api/v1/projects/{project_id}/chat/sessions/{session_id}", response_model=SessionDetail)
async def get_session(
    project_id: str,
    session_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a chat session with all its messages."""
    await _get_project_or_404(project_id, user.id, db)
    r = await db.execute(
        select(ChatSession)
        .options(selectinload(ChatSession.messages))
        .where(ChatSession.id == session_id, ChatSession.project_id == project_id)
    )
    session = r.scalar_one_or_none()
    if not session:
        raise HTTPException(404, "Session not found.")
    return session


@router.delete("/api/v1/projects/{project_id}/chat/sessions/{session_id}", status_code=204)
async def delete_session(
    project_id: str,
    session_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a chat session and all its messages."""
    await _get_project_or_404(project_id, user.id, db)
    r = await db.execute(
        select(ChatSession)
        .where(ChatSession.id == session_id, ChatSession.project_id == project_id)
    )
    session = r.scalar_one_or_none()
    if not session:
        raise HTTPException(404, "Session not found.")
    await db.delete(session)


@router.get("/api/v1/chat/sessions/{session_id}/messages", response_model=List[MessageOut])
async def get_chat_history(
    session_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve all messages for a specific session (across projects, but still user-scoped)."""
    # Verify session belongs to a project owned by the user
    r = await db.execute(
        select(ChatSession)
        .options(selectinload(ChatSession.messages))
        .join(Project, ChatSession.project_id == Project.id)
        .join(Workspace, Project.workspace_id == Workspace.id)
        .where(ChatSession.id == session_id, Workspace.user_id == user.id)
    )
    session = r.scalar_one_or_none()
    if not session:
        raise HTTPException(404, "Session not found.")
    
    # Sort messages by creation time
    return sorted(session.messages, key=lambda m: m.created_at)

class EditMessageRequest(BaseModel):
    content: str

@router.delete("/api/v1/chat/messages/{message_id}", status_code=204)
async def delete_message(
    message_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a specific message."""
    r = await db.execute(select(ChatMessage).where(ChatMessage.id == message_id))
    msg = r.scalar_one_or_none()
    if not msg:
        raise HTTPException(404, "Message not found.")
    await db.delete(msg)
    await db.commit()

@router.put("/api/v1/chat/messages/{message_id}", response_model=MessageOut)
async def edit_message(
    message_id: str,
    req: EditMessageRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Edit the content of a specific message."""
    logger.info(f"Received edit request for {message_id}: {req.content}")
    r = await db.execute(select(ChatMessage).where(ChatMessage.id == message_id))
    msg = r.scalar_one_or_none()
    if not msg:
        raise HTTPException(404, "Message not found.")
    
    logger.info(f"Old content: {msg.content}")
    msg.content = req.content
    logger.info(f"DB dirty before commit? {msg in db.dirty}")
    await db.commit()
    await db.refresh(msg)
    logger.info(f"Updated content to: {msg.content}")
    return msg

