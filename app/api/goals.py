"""
goals.py
--------
Growth Engine API endpoints.

GOAL → PLAN → EXECUTE → OBSERVE → ADAPT — triggered per HTTP request.

Endpoints:
  POST /goals/start              Create goal + run first tick
  GET  /goals                    List all user goals
  GET  /goals/{id}/dashboard     Full dashboard (goal + tasks + events + states)
  POST /goals/{id}/tick          Execute next pending task
  POST /goals/{id}/pause         Pause the agent loop
  POST /goals/{id}/resume        Resume the agent loop
  POST /goals/{id}/tasks/{tid}/approve   Approve awaiting-review task
  POST /goals/{id}/tasks/{tid}/reject    Reject awaiting-review task
"""

import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.growth_orchestrator import GrowthOrchestrator
from fastapi.responses import StreamingResponse
from app.services.report_service import ReportService
from app.database import get_db
from app.models.db_models import AgentEventLog, AgentState, GrowthGoal, GrowthTask, User
from app.services.auth_service import get_current_user

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/goals", tags=["Growth Engine"])


# ---------------------------------------------------------------------------
# Schemas (local — keep goals.py self-contained)
# ---------------------------------------------------------------------------


class StartGoalRequest(BaseModel):
    idea: str = Field(..., min_length=3, max_length=500)
    target_revenue: float = Field(..., gt=0, description="Monthly revenue target in USD")
    project_id: Optional[str] = Field(None, description="ID of the project to associate this goal with")


class GrowthGoalOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    idea: str
    target_revenue: float
    status: str
    demand_score: Optional[float] = None
    revenue_forecast: Optional[float] = None
    cycles_today: int = 0
    created_at: datetime
    project_id: Optional[str] = None


class GrowthTaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    task_type: str
    status: str
    priority: int
    payload: Optional[Any] = None
    result: Optional[Any] = None
    created_at: datetime


class AgentEventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    agent_name: str
    event_type: str
    payload: Optional[Any] = None
    created_at: datetime


from app.models.schemas import FailureReportOut


class GrowthDashboardResponse(BaseModel):
    goal: GrowthGoalOut
    pending_tasks: List[GrowthTaskOut]
    awaiting_review: List[GrowthTaskOut]
    recent_events: List[AgentEventOut]
    agent_states: Dict[str, Any]
    lifecycle_stats: Optional[Dict[str, Any]] = None
    latest_failure: Optional[FailureReportOut] = None
    tick_result: Optional[Dict[str, Any]] = None


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------


@router.post("/start", status_code=status.HTTP_201_CREATED)
async def start_goal(
    body: StartGoalRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Create a GrowthGoal and immediately run the first agent tick
    (queues + executes validate_idea task).
    """
    from app.models.db_models import Workspace, Project

    project_id = body.project_id
    if not project_id:
        # Auto-create context if missing—ensures frontend compatibility
        ws_res = await db.execute(select(Workspace).where(Workspace.user_id == user.id))
        ws = ws_res.scalar_one_or_none()
        if not ws:
            ws = Workspace(user_id=user.id, name="Auto-Growth Workspace", emoji="🚀")
            db.add(ws)
            await db.flush()
        
        p = Project(
            workspace_id=ws.id,
            name=f"Growth: {body.idea[:20]}...",
            business_idea=body.idea,
            revenue_goal=body.target_revenue,
            emoji="📈"
        )
        db.add(p)
        await db.flush()
        project_id = p.id

    orch = GrowthOrchestrator(user_id=user.id, goal_id="", db=db, project_id=project_id)
    goal = await orch.initialize_goal(body.idea, body.target_revenue)

    # Run first tick right away (executes validate_idea)
    tick = await orch.tick()

    return {
        "goal_id": goal.id,
        "status": goal.status,
        "message": "Growth goal started. First agent cycle running.",
        "tick": tick,
    }


@router.get("", response_model=List[GrowthGoalOut])
async def list_goals(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list:
    """List all growth goals for the current user."""
    result = await db.execute(
        select(GrowthGoal)
        .where(GrowthGoal.user_id == user.id)
        .order_by(desc(GrowthGoal.created_at))
    )
    return result.scalars().all()


@router.get("/{goal_id}/dashboard", response_model=GrowthDashboardResponse)
async def goal_dashboard(
    goal_id: str,
    tick: bool = False,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> GrowthDashboardResponse:
    """
    Load the full Growth Engine dashboard.
    Pass ?tick=true to execute one agent cycle before returning.
    """
    result = await db.execute(
        select(GrowthGoal)
        .where(GrowthGoal.id == goal_id)
        .where(GrowthGoal.user_id == user.id)
    )
    goal = result.scalar_one_or_none()
    if not goal:
        raise HTTPException(status_code=404, detail="Growth goal not found.")

    tick_result = None
    if tick and goal.status == "active":
        orch = GrowthOrchestrator(user_id=user.id, goal_id=goal_id, db=db)
        tick_result = await orch.tick()

    # Pending tasks (ordered by priority)
    pending_q = await db.execute(
        select(GrowthTask)
        .where(GrowthTask.goal_id == goal_id)
        .where(GrowthTask.status == "pending")
        .order_by(GrowthTask.priority.asc(), GrowthTask.created_at.asc())
    )

    # Tasks awaiting user review
    review_q = await db.execute(
        select(GrowthTask)
        .where(GrowthTask.goal_id == goal_id)
        .where(GrowthTask.status == "awaiting_review")
        .order_by(GrowthTask.created_at.desc())
    )

    # 25 most recent events
    events_q = await db.execute(
        select(AgentEventLog)
        .where(AgentEventLog.goal_id == goal_id)
        .order_by(desc(AgentEventLog.created_at))
        .limit(25)
    )

    # Agent states
    states_q = await db.execute(
        select(AgentState).where(AgentState.goal_id == goal_id)
    )
    states_dict: Dict[str, Any] = {
        s.agent_name: s.state_json for s in states_q.scalars().all()
    }

    # v0.6 vSaaS Metrics
    from app.services.lifecycle_engine import LifecycleEngine
    from app.models.db_models import FailureReport
    
    lifecycle_stats = {}
    if goal.project_id:
        lifecycle_stats = await LifecycleEngine.get_project_dashboard_stats(goal.project_id, db)
    
    fail_q = await db.execute(
        select(FailureReport).where(FailureReport.project_id == goal.project_id).order_by(desc(FailureReport.created_at)).limit(1)
    )
    latest_fail = fail_q.scalar_one_or_none()

    return GrowthDashboardResponse(
        goal=GrowthGoalOut.model_validate(goal),
        pending_tasks=[GrowthTaskOut.model_validate(t) for t in pending_q.scalars().all()],
        awaiting_review=[GrowthTaskOut.model_validate(t) for t in review_q.scalars().all()],
        recent_events=[AgentEventOut.model_validate(e) for e in events_q.scalars().all()],
        agent_states=states_dict,
        lifecycle_stats=lifecycle_stats,
        latest_failure=FailureReportOut.model_validate(latest_fail) if latest_fail else None,
        tick_result=tick_result,
    )


@router.post("/{goal_id}/tick")
async def tick_goal(
    goal_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Manually execute one agent cycle for this goal."""
    orch = GrowthOrchestrator(user_id=user.id, goal_id=goal_id, db=db)
    return await orch.tick()


@router.post("/{goal_id}/pause")
async def pause_goal(
    goal_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Pause the growth engine for this goal (user override)."""
    goal = await _get_goal_or_404(goal_id, user.id, db)
    goal.status = "paused"
    return {"goal_id": goal_id, "status": "paused", "message": "Growth engine paused."}


@router.post("/{goal_id}/resume")
async def resume_goal(
    goal_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Resume a paused growth engine."""
    goal = await _get_goal_or_404(goal_id, user.id, db)
    goal.status = "active"
    return {"goal_id": goal_id, "status": "active", "message": "Growth engine resumed."}


@router.post("/{goal_id}/complete")
async def complete_goal(
    goal_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Mark goal as completed."""
    goal = await _get_goal_or_404(goal_id, user.id, db)
    goal.status = "completed"
    return {"goal_id": goal_id, "status": "completed"}


@router.post("/{goal_id}/tasks/{task_id}/approve")
async def approve_task(
    goal_id: str,
    task_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Approve a task awaiting review (e.g. outreach copy — marks done)."""
    task = await _get_task_or_404(task_id, goal_id, db)
    task.status = "done"
    task.updated_at = datetime.utcnow()
    return {"task_id": task_id, "status": "approved"}


@router.post("/{goal_id}/tasks/{task_id}/reject")
async def reject_task(
    goal_id: str,
    task_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Reject a task awaiting review (marks failed — orchestrator will regenerate)."""
    task = await _get_task_or_404(task_id, goal_id, db)
    task.status = "failed"
    task.result = {"rejected_by_user": True}
    task.updated_at = datetime.utcnow()
    return {"task_id": task_id, "status": "rejected"}


@router.get("/{goal_id}/export")
async def export_strategy_pdf(
    goal_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> StreamingResponse:
    """Export a high-fidelity 'Investor Ready' PDF growth strategy for this goal's project."""
    goal = await _get_goal_or_404(goal_id, user.id, db)
    if not goal.project_id:
        raise HTTPException(status_code=400, detail="Goal has no associated project for reporting.")
    
    pdf_buffer = await ReportService.generate_growth_strategy_pdf(goal.project_id, db)
    
    filename = f"Growth_Strategy_{goal.project_id[:8]}.pdf"
    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


async def _get_goal_or_404(goal_id: str, user_id: str, db: AsyncSession) -> GrowthGoal:
    r = await db.execute(
        select(GrowthGoal)
        .where(GrowthGoal.id == goal_id)
        .where(GrowthGoal.user_id == user_id)
    )
    goal = r.scalar_one_or_none()
    if not goal:
        raise HTTPException(status_code=404, detail="Growth goal not found.")
    return goal


async def _get_task_or_404(task_id: str, goal_id: str, db: AsyncSession) -> GrowthTask:
    r = await db.execute(
        select(GrowthTask)
        .where(GrowthTask.id == task_id)
        .where(GrowthTask.goal_id == goal_id)
    )
    task = r.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")
    return task
