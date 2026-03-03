"""
projects.py — Project CRUD + Context API
-----------------------------------------
Endpoints:
  GET    /api/v1/workspaces/{wid}/projects        — list workspace projects
  POST   /api/v1/workspaces/{wid}/projects        — create project in workspace
  GET    /api/v1/projects/{id}                    — get project (with sessions)
  PATCH  /api/v1/projects/{id}                    — update project context
  DELETE /api/v1/projects/{id}                    — delete cascade
  GET    /api/v1/projects/{id}/context            — get full agent context snapshot
"""

from datetime import datetime
from typing import List, Optional, Any
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.db_models import User, Workspace, Project, ChatSession, GrowthGoal
from app.services.auth_service import get_current_user
from app.agents.growth_orchestrator import GrowthOrchestrator

router = APIRouter(tags=["Projects"])


class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    business_idea: str = Field(..., min_length=5, max_length=1000)
    target_audience: Optional[str] = Field(default=None, max_length=500)
    niche: Optional[str] = Field(default=None, max_length=200)
    pricing: Optional[str] = Field(default=None, max_length=200)
    revenue_goal: Optional[float] = Field(default=None, gt=0)
    emoji: str = Field(default="💡", max_length=10)


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(default=None, max_length=200)
    business_idea: Optional[str] = Field(default=None, max_length=1000)
    target_audience: Optional[str] = None
    niche: Optional[str] = None
    pricing: Optional[str] = None
    revenue_goal: Optional[float] = None
    emoji: Optional[str] = None
    automation_level: Optional[str] = None
    stage: Optional[str] = None


class SessionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    title: str
    created_at: datetime


class ProjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    workspace_id: str
    name: str
    business_idea: str
    target_audience: Optional[str] = None
    niche: Optional[str] = None
    pricing: Optional[str] = None
    revenue_goal: Optional[float] = None
    emoji: str
    automation_level: str = "full_auto"
    stage: str = "IDEATION"
    cached_demand_score: Optional[float] = None
    cached_revenue_forecast: Optional[float] = None
    created_at: datetime
    chat_sessions: List[SessionOut] = []
    goal_id: Optional[str] = None

class EventLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str; agent_name: str; event_type: str; payload: Optional[Any] = None; created_at: datetime

class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str; task_type: str; status: str; priority: int; result: Optional[Any] = None; created_at: datetime


async def _get_workspace_or_404(workspace_id: str, user_id: str, db: AsyncSession) -> Workspace:
    r = await db.execute(
        select(Workspace).where(Workspace.id == workspace_id, Workspace.user_id == user_id)
    )
    ws = r.scalar_one_or_none()
    if not ws:
        raise HTTPException(404, "Workspace not found.")
    return ws


async def _get_project_or_404(project_id: str, user_id: str, db: AsyncSession) -> Project:
    r = await db.execute(
        select(Project)
        .join(Workspace, Project.workspace_id == Workspace.id)
        .outerjoin(GrowthGoal, Project.id == GrowthGoal.project_id)
        .options(
            selectinload(Project.chat_sessions),
            selectinload(Project.growth_goal)
        )
        .where(Project.id == project_id, Workspace.user_id == user_id)
    )
    p = r.scalar_one_or_none()
    if not p:
        raise HTTPException(404, "Project not found.")
    
    # Map goal_id for the schema
    p.goal_id = p.growth_goal.id if p.growth_goal else None
    return p


@router.get("/api/v1/workspaces/{workspace_id}/projects", response_model=List[ProjectOut])
async def list_projects(
    workspace_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await _get_workspace_or_404(workspace_id, user.id, db)
    r = await db.execute(
        select(Project)
        .options(selectinload(Project.chat_sessions))
        .where(Project.workspace_id == workspace_id)
        .order_by(desc(Project.created_at))
    )
    return r.scalars().all()


@router.post("/api/v1/workspaces/{workspace_id}/projects", response_model=ProjectOut, status_code=201)
async def create_project(
    workspace_id: str,
    body: ProjectCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    background_tasks: BackgroundTasks = None,
):
    await _get_workspace_or_404(workspace_id, user.id, db)
    project = Project(
        workspace_id=workspace_id,
        name=body.name,
        business_idea=body.business_idea,
        target_audience=body.target_audience,
        niche=body.niche,
        pricing=body.pricing,
        revenue_goal=body.revenue_goal,
        emoji=body.emoji,
        automation_level="full_auto",
    )
    db.add(project)
    await db.flush() # Ensure project ID is generated
    
    # Create default active growth goal to start the autonomous loop
    goal = GrowthGoal(
        project_id=project.id,
        user_id=user.id,
        idea=body.business_idea,
        target_revenue=body.revenue_goal or 5000.0,
        status="active"
    )
    db.add(goal)
    await db.commit()
    
    # Re-fetch with eager loading to avoid MissingGreenlet during serialization
    stmt = select(Project).options(
        selectinload(Project.chat_sessions),
        selectinload(Project.growth_goal)
    ).where(Project.id == project.id)
    r = await db.execute(stmt)
    project = r.scalar_one()
    project.goal_id = project.growth_goal.id if project.growth_goal else None
    
    if background_tasks:
        background_tasks.add_task(GrowthOrchestrator.spawn_tick, project.id)

    return project


@router.get("/api/v1/projects/{project_id}", response_model=ProjectOut)
async def get_project(
    project_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await _get_project_or_404(project_id, user.id, db)


@router.patch("/api/v1/projects/{project_id}", response_model=ProjectOut)
async def update_project(
    project_id: str,
    body: ProjectUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    project = await _get_project_or_404(project_id, user.id, db)
    for field, val in body.model_dump(exclude_none=True).items():
        setattr(project, field, val)
    return project


@router.delete("/api/v1/projects/{project_id}", status_code=204)
async def delete_project(
    project_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    project = await _get_project_or_404(project_id, user.id, db)
    await db.delete(project)


@router.get("/api/v1/projects/{project_id}/events", response_model=List[EventLogOut])
async def list_project_events(
    project_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from app.models.db_models import AgentEventLog
    await _get_project_or_404(project_id, user.id, db)
    r = await db.execute(
        select(AgentEventLog)
        .where(AgentEventLog.project_id == project_id)
        .order_by(desc(AgentEventLog.created_at))
        .limit(50)
    )
    return r.scalars().all()


@router.get("/api/v1/projects/{project_id}/tasks", response_model=List[TaskOut])
async def list_project_tasks(
    project_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from app.models.db_models import GrowthTask
    await _get_project_or_404(project_id, user.id, db)
    r = await db.execute(
        select(GrowthTask)
        .where(GrowthTask.project_id == project_id)
        .order_by(desc(GrowthTask.created_at))
        .limit(20)
    )
    return r.scalars().all()


@router.get("/api/v1/projects/{project_id}/integrations")
async def get_project_integrations(
    project_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from app.models.db_models import SocialAccount, EmailAccount
    project = await _get_project_or_404(project_id, user.id, db)
    
    # Check integrations
    instagram = await db.execute(select(SocialAccount).where(SocialAccount.user_id == user.id, SocialAccount.platform == 'instagram'))
    twitter = await db.execute(select(SocialAccount).where(SocialAccount.user_id == user.id, SocialAccount.platform == 'twitter'))
    email = await db.execute(select(EmailAccount).where(EmailAccount.user_id == user.id, EmailAccount.active_status == True))
    
    return {
        "whatsapp": "awaiting_keys",
        "instagram": "connected" if instagram.scalar_one_or_none() else "awaiting_keys",
        "twitter": "connected" if twitter.scalar_one_or_none() else "awaiting_keys",
        "email": "connected" if email.scalar_one_or_none() else "awaiting_keys",
        "youtube": "awaiting_keys"
    }
