"""
growth_orchestrator.py
----------------------
The "Project Heartbeat." 
Maintains the goal-plan-execute loop for each project.
Triggers tool calls, queues tasks, and prevents infinite loops.
"""

import asyncio
import logging
from datetime import datetime
from typing import Optional

from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.db_models import Project, GrowthGoal, GrowthTask, AgentEventLog, AgentState
from app.core.tool_registry import execute_tool
from app.core.model_manager import MODEL_MANAGER

logger = logging.getLogger(__name__)

# Constants from spec
AUTO_SEND_MODE = False
MAX_AGENT_CYCLES_PER_DAY = 20
MAX_EMAILS_PER_DAY = 50
MAX_POSTS_PER_DAY = 3

class GrowthOrchestrator:
    """
    Manages autonomous loops per project.
    Can be run as a background task or triggered on-demand.
    """

    def __init__(self, user_id: str, goal_id: str, db: AsyncSession, project_id: str = None):
        self.user_id = user_id
        self.goal_id = goal_id
        self.db = db
        self.project_id = project_id

    async def initialize_goal(self, idea: str, target_revenue: float, project_id: str = None) -> GrowthGoal:
        """Creates a new GrowthGoal and commits to DB."""
        pid = project_id or self.project_id
        if not pid:
            raise ValueError("project_id is required to initialize a GrowthGoal")

        goal = GrowthGoal(
            project_id=pid,
            user_id=self.user_id,
            idea=idea,
            target_revenue=target_revenue,
            status="active"
        )
        self.db.add(goal)
        await self.db.commit()
        await self.db.refresh(goal)
        self.goal_id = goal.id
        self.project_id = pid
        return goal

    @classmethod
    async def spawn_tick(cls, project_id: str):
        """
        Background-safe entry point for the orchestrator tick.
        """
        from app.database import AsyncSessionLocal
        async with AsyncSessionLocal() as db:
            # 1. Load active goal for project
            r = await db.execute(
                select(GrowthGoal)
                .where(GrowthGoal.project_id == project_id, GrowthGoal.status == "active")
            )
            goal = r.scalar_one_or_none()
            if not goal:
                return

            orch = cls(user_id=goal.user_id, goal_id=goal.id, db=db, project_id=project_id)
            await orch.tick()
            await db.commit()

    @classmethod
    async def tick_all(cls):
        """
        Autonomous Daemon Entry Point: Find all active goals and tick them.
        """
        from app.database import AsyncSessionLocal
        async with AsyncSessionLocal() as db:
            r = await db.execute(select(GrowthGoal).where(GrowthGoal.status == "active"))
            goals = r.scalars().all()
            logger.info("SYSTEM TICK: Auditing %d active projects...", len(goals))
            for goal in goals:
                # Spawn background tick for each goal to avoid blocking
                asyncio.create_task(cls.spawn_tick(goal.project_id))

    @staticmethod
    async def log_event(
        db: AsyncSession, 
        project_id: str, 
        agent_name: str, 
        event_type: str, 
        payload: dict,
        goal_id: Optional[str] = None
    ) -> AgentEventLog:
        user_id = None
        if project_id:
            r = await db.execute(
                select(Project)
                .options(selectinload(Project.workspace))
                .where(Project.id == project_id)
            )
            project = r.scalar_one_or_none()
            if project and project.workspace:
                user_id = project.workspace.user_id

        event = AgentEventLog(
            project_id=project_id,
            goal_id=goal_id,
            user_id=user_id,
            agent_name=agent_name,
            event_type=event_type,
            payload=payload
        )
        db.add(event)
        await db.flush()
        return event

    @staticmethod
    async def create_task(
        db: AsyncSession,
        project_id: str,
        task_type: str,
        payload: dict,
        priority: int = 3,
        goal_id: Optional[str] = None,
        status: str = "pending"
    ) -> GrowthTask:
        r = await db.execute(
            select(Project)
            .options(selectinload(Project.workspace))
            .where(Project.id == project_id)
        )
        project = r.scalar_one_or_none()
        if not project:
            raise ValueError(f"Project {project_id} not found")

        task = GrowthTask(
            project_id=project_id,
            goal_id=goal_id,
            user_id=project.workspace.user_id,
            task_type=task_type,
            payload=payload,
            priority=priority,
            status=status
        )
        db.add(task)
        await db.flush()
        return task

    async def tick(self):
        """
        One 'tick' of the orchestrator for the current goal.
        """
        # 1. Load goal
        result = await self.db.execute(
            select(GrowthGoal)
            .where(GrowthGoal.id == self.goal_id)
        )
        goal = result.scalar_one_or_none()
        if not goal:
            logger.error("Goal %s not found for tick", self.goal_id)
            return
        
        project_id = goal.project_id
        project = await self.db.get(Project, project_id)
        if not project:
            logger.error("Project %s not found for goal %s", project_id, self.goal_id)
            return

        # 3. Safety: Check cycle count
        today = datetime.utcnow().date()
        if goal.last_cycle_date and goal.last_cycle_date.date() != today:
            goal.cycles_today = 0
            goal.last_cycle_date = datetime.utcnow()
        
        if goal.cycles_today >= MAX_AGENT_CYCLES_PER_DAY:
            await GrowthOrchestrator.log_event(
                self.db, project_id, "Orchestrator", "MAX_CYCLES_REACHED", 
                {"limit": MAX_AGENT_CYCLES_PER_DAY}, goal_id=goal.id
            )
            return

        # 4. Process one pending task (if any)
        tr = await self.db.execute(
            select(GrowthTask)
            .where(GrowthTask.project_id == project_id, GrowthTask.status == "pending")
            .order_by(GrowthTask.priority.desc(), GrowthTask.created_at.asc())
            .limit(1)
        )
        task = tr.scalar_one_or_none()
        
        if task:
            if project.automation_level == "manual" and task.status == "pending":
                # In manual mode, we don't auto-execute tasks unless explicitly triggered
                return

            await GrowthOrchestrator._execute_task(self.db, project, goal, task)
            goal.cycles_today += 1
            await self.db.commit()
            return {"status": "success", "task_executed": task.task_type}

        # 5. Strategic Planning (Always plan, but execution depends on mode)
        await GrowthOrchestrator._plan_next_step(self.db, project, goal)
        await self.db.commit()
        return {"status": "success", "planned": True}
        
        return {"status": "idle"}


    @staticmethod
    async def _execute_task(db: AsyncSession, project: Project, goal: GrowthGoal, task: GrowthTask):
        """Execute a specific queued task using the tool registry."""
        task.status = "running"
        await db.flush()
        
        try:
            logger.info("Executing Task: %s for Project: %s", task.task_type, project.id)
            
            # Call tool registry
            result = await execute_tool(task.task_type, project, task.payload or {}, db)
            
            task.status = "done"
            task.result = result
            
            # Log successful event
            await GrowthOrchestrator.log_event(
                db, project.id, "Orchestrator", f"TASK_COMPLETED", 
                {"task_type": task.task_type, "summary": str(result)[:200]},
                goal_id=goal.id
            )

            # Update project caches if applicable
            if "demand_score" in result: project.cached_demand_score = float(result["demand_score"])
            if "revenue_forecast" in result: project.cached_revenue_forecast = float(result["revenue_forecast"])

        except Exception as e:
            logger.error("Task failed: %s", e)
            task.status = "failed"
            task.result = {"error": str(e)}
            await GrowthOrchestrator.log_event(
                db, project.id, "Orchestrator", "TASK_FAILED", 
                {"task_type": task.task_type, "error": str(e)},
                goal_id=goal.id
            )

    @staticmethod
    async def _check_limits(db: AsyncSession, project_id: str, task_type: str) -> bool:
        """Enforces daily limits for specific sensitive tasks."""
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        
        if task_type == "execute_outreach":
            from app.models.db_models import EmailLog
            r = await db.execute(select(func.count(EmailLog.id)).where(EmailLog.sent_at >= today_start, EmailLog.project_id == project_id))
            if r.scalar() >= MAX_EMAILS_PER_DAY: return False
            
        if task_type == "instagram_post":
            from app.models.db_models import PostQueue
            r = await db.execute(select(func.count(PostQueue.id)).where(PostQueue.scheduled_time >= today_start, PostQueue.project_id == project_id, PostQueue.status == "SENT"))
            if r.scalar() >= MAX_POSTS_PER_DAY: return False
            
        return True

    @staticmethod
    async def _plan_next_step(db: AsyncSession, project: Project, goal: GrowthGoal):
        """Uses deterministic rules + LLM to decide the next growth step."""
        
        # 1. Self-Diagnosis: Check for failures/bottlenecks first
        from app.services.lifecycle_engine import LifecycleEngine
        bottleneck = await LifecycleEngine.detect_bottlenecks(project.id, db)
        
        # 2. Build state summary
        history_r = await db.execute(select(AgentEventLog).where(AgentEventLog.project_id == project.id).order_by(AgentEventLog.created_at.desc()).limit(1))
        last_event = history_r.scalar_one_or_none()
        
        history_str = f"- {last_event.event_type if last_event else 'None'}"
        
        # Proactive logic: if the last event was > 24h ago, we should update metrics
        stale_data = False
        if last_event:
            delta = datetime.utcnow() - last_event.created_at
            if delta.total_seconds() > 86400: # 24 hours
                stale_data = True

        system = f"""You are the Growth Strategy Orchestrator. 
Plan EXACTLY ONE next step for {project.name}.

CURRENT STAGE: {project.stage}
BOTTLENECK: {bottleneck.bottleneck_type} ({bottleneck.severity_level})
ISSUE: {bottleneck.issue}
STALE DATA: {stale_data} (True means we need to refresh metrics)

PRIORITY MATRIX:
- If NO demand_score or demand_score is 0: run 'validate_market' (CRITICAL).
- If STALE DATA is True: run 'forecast_revenue' to see current trajectory.
- If CRITICAL bottleneck: Fix it immediately.
- If LEADS_CAPTURED but no outreach: run 'generate_outreach'.
- If OUTREACH_ACTIVE but low conversion: run 'detect_bottleneck' or 'optimize_landing_page'.
- If VALIDATION done: run 'generate_icp'.
- If ICP_DEFINED and no landing page: run 'generate_landing_page'.
- If FUNNEL_BUILT: run 'instagram_post' to drive traffic.

Available Tools: validate_market, generate_icp, generate_landing_page, auto_score_leads, generate_outreach, execute_outreach, detect_bottleneck, forecast_revenue, optimize_landing_page, instagram_post.

Return JSON ONLY:
{{
  "thought": "brief reasoning",
  "task_type": "tool_name",
  "params": {{}},
  "priority": 1-5
}}
"""
        plan = MODEL_MANAGER.call_classifier(system, "Next tactical move?")
        if "task_type" in plan:
            # Check limits before queuing
            if not await GrowthOrchestrator._check_limits(db, project.id, plan["task_type"]):
                logger.warning("Limit reached for %s, skipping plan", plan["task_type"])
                return

            task_status = "pending" if project.automation_level == "full_auto" else "awaiting_review"

            # Prevent duplicates
            existing_r = await db.execute(
                select(GrowthTask)
                .where(
                    GrowthTask.project_id == project.id,
                    GrowthTask.task_type == plan["task_type"],
                    GrowthTask.status.in_(["pending", "awaiting_review", "running"])
                )
                .limit(1)
            )
            if existing_r.first():
                logger.info("Task %s already exists for project %s, skipping duplicate", plan["task_type"], project.id)
                return

            await GrowthOrchestrator.create_task(
                db, project.id, plan["task_type"], plan.get("params", {}), 
                priority=plan.get("priority", 3), goal_id=goal.id,
                status=task_status
            )
            
            await GrowthOrchestrator.log_event(
                db, project.id, "Orchestrator", "NEXT_STEP_PLANNED", 
                {"task": plan["task_type"], "thought": plan.get("thought")},
                goal_id=goal.id
            )
