"""
workspaces.py — Workspace CRUD API
------------------------------------
Endpoints:
  GET    /api/v1/workspaces           — list user workspaces
  POST   /api/v1/workspaces           — create workspace
  GET    /api/v1/workspaces/{id}      — get with projects
  PATCH  /api/v1/workspaces/{id}      — update name/description
  DELETE /api/v1/workspaces/{id}      — delete cascade
"""

from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.db_models import User, Workspace, Project
from app.services.auth_service import get_current_user

router = APIRouter(prefix="/api/v1/workspaces", tags=["Workspaces"])


class WorkspaceCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=500)
    emoji: str = Field(default="🚀", max_length=10)


class WorkspaceUpdate(BaseModel):
    name: Optional[str] = Field(default=None, max_length=200)
    description: Optional[str] = None
    emoji: Optional[str] = None


class ProjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str; name: str; business_idea: str; emoji: str
    cached_demand_score: Optional[float] = None
    cached_revenue_forecast: Optional[float] = None
    created_at: datetime


class WorkspaceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str; name: str; description: Optional[str] = None; emoji: str; created_at: datetime
    projects: List[ProjectOut] = []


@router.get("", response_model=List[WorkspaceOut])
async def list_workspaces(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    r = await db.execute(
        select(Workspace)
        .options(selectinload(Workspace.projects))
        .where(Workspace.user_id == user.id)
        .order_by(desc(Workspace.created_at))
    )
    return r.scalars().all()


@router.post("", response_model=WorkspaceOut, status_code=201)
async def create_workspace(
    body: WorkspaceCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # Ensure user is valid and session is active
    ws = Workspace(
        user_id=user.id,
        name=body.name,
        description=body.description,
        emoji=body.emoji
    )
    db.add(ws)
    await db.commit()
    
    # Re-fetch with eager loading of projects (even though it's empty)
    # to avoid any potential DetachedInstanceError during serialization.
    stmt = select(Workspace).options(selectinload(Workspace.projects)).where(Workspace.id == ws.id)
    r = await db.execute(stmt)
    obj = r.scalar_one()
    
    # Explicitly convert to Pydantic model before returning to ensure
    # all fields are read while the session/transaction is stable.
    return WorkspaceOut.model_validate(obj)


@router.get("/{workspace_id}", response_model=WorkspaceOut)
async def get_workspace(
    workspace_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    r = await db.execute(
        select(Workspace)
        .options(selectinload(Workspace.projects))
        .where(Workspace.id == workspace_id, Workspace.user_id == user.id)
    )
    ws = r.scalar_one_or_none()
    if not ws:
        raise HTTPException(404, "Workspace not found.")
    return ws


@router.patch("/{workspace_id}", response_model=WorkspaceOut)
async def update_workspace(
    workspace_id: str,
    body: WorkspaceUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    r = await db.execute(
        select(Workspace)
        .options(selectinload(Workspace.projects))
        .where(Workspace.id == workspace_id, Workspace.user_id == user.id)
    )
    ws = r.scalar_one_or_none()
    if not ws:
        raise HTTPException(404, "Workspace not found.")
    if body.name is not None: ws.name = body.name
    if body.description is not None: ws.description = body.description
    if body.emoji is not None: ws.emoji = body.emoji
    return ws


@router.delete("/{workspace_id}", status_code=204)
async def delete_workspace(
    workspace_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    r = await db.execute(
        select(Workspace).where(Workspace.id == workspace_id, Workspace.user_id == user.id)
    )
    ws = r.scalar_one_or_none()
    if not ws:
        raise HTTPException(404, "Workspace not found.")
    await db.delete(ws)
