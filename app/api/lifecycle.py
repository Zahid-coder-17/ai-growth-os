
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.db_models import User, Project
from app.models.schemas import (
    ICPOut, LandingPageOut, ForecastOut, 
    BottleneckOut, LandingLeadCreate, LandingLeadOut
)
from app.services.auth_service import get_current_user
from app.services.lifecycle_engine import LifecycleEngine

router = APIRouter(prefix="/api/v1/lifecycle", tags=["Lifecycle Engine"])

async def _get_project_or_404(project_id: str, user_id: str, db: AsyncSession) -> Project:
    from sqlalchemy import select
    from app.models.db_models import Workspace
    r = await db.execute(
        select(Project)
        .join(Workspace, Project.workspace_id == Workspace.id)
        .where(Project.id == project_id, Workspace.user_id == user_id)
    )
    p = r.scalar_one_or_none()
    if not p:
        raise HTTPException(404, "Project not found or access denied.")
    return p

@router.post("/{project_id}/icp", response_model=List[ICPOut])
async def generate_icp(
    project_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Capability 2: Professional ICP Generator (Persistent)."""
    await _get_project_or_404(project_id, user.id, db)
    return await LifecycleEngine.generate_icp(project_id, db)

@router.get("/{project_id}/icp", response_model=List[ICPOut])
async def get_icps(
    project_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Retrieve existing ICPs for a project."""
    await _get_project_or_404(project_id, user.id, db)
    from sqlalchemy import select
    from app.models.db_models import ICP
    r = await db.execute(select(ICP).where(ICP.project_id == project_id))
    return r.scalars().all()

@router.post("/{project_id}/landing-page", response_model=LandingPageOut)
async def generate_landing_page(
    project_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Capability 3: AI Landing Page Generator (Structured)."""
    await _get_project_or_404(project_id, user.id, db)
    return await LifecycleEngine.generate_landing_page(project_id, db)

@router.get("/{project_id}/landing-page", response_model=Optional[LandingPageOut])
async def get_landing_page(
    project_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Retrieve latest landing page for a project."""
    await _get_project_or_404(project_id, user.id, db)
    from sqlalchemy import select
    from app.models.db_models import LandingPage
    r = await db.execute(
        select(LandingPage)
        .where(LandingPage.project_id == project_id)
        .order_by(LandingPage.version.desc())
        .limit(1)
    )
    lp = r.scalar_one_or_none()
    return lp

@router.post("/{project_id}/forecast", response_model=ForecastOut)
async def run_forecast(
    project_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Capability 6: Revenue Forecasting Module (Deterministic)."""
    await _get_project_or_404(project_id, user.id, db)
    return await LifecycleEngine.run_forecasting(project_id, db)

@router.get("/{project_id}/forecast", response_model=Optional[ForecastOut])
async def get_forecast(
    project_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Retrieve latest forecast for a project."""
    await _get_project_or_404(project_id, user.id, db)
    from sqlalchemy import select
    from app.models.db_models import ForecastHistory
    r = await db.execute(
        select(ForecastHistory)
        .where(ForecastHistory.project_id == project_id)
        .order_by(ForecastHistory.created_at.desc())
        .limit(1)
    )
    f = r.scalar_one_or_none()
    return f

@router.post("/{project_id}/bottlenecks", response_model=BottleneckOut)
async def detect_bottlenecks(
    project_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Capability 7: Bottleneck Detection Module (Deterministic)."""
    await _get_project_or_404(project_id, user.id, db)
    return await LifecycleEngine.detect_bottlenecks(project_id, db)

@router.post("/{project_id}/outreach", response_model=Dict[str, Any])
async def generate_outreach(
    project_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Capability 5: Outreach Message Generation (Structured/ICP-aligned)."""
    await _get_project_or_404(project_id, user.id, db)
    return await LifecycleEngine.generate_outreach_package(project_id, db)

@router.post("/{project_id}/capture-lead", response_model=LandingLeadOut)
async def capture_lead(
    project_id: str,
    data: LandingLeadCreate,
    db: AsyncSession = Depends(get_db)
):
    """Capability 4: Lead Capture System (Inbound)."""
    # NO AUTH REQUIRED for lead capture (public endpoint)
    return await LifecycleEngine.capture_lead(project_id, data, db)
