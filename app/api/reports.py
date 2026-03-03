"""
reports.py
----------
Report history endpoint — returns all stored validation reports for the
authenticated user, plus usage stats and plan info.
"""

import logging

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.db_models import IdeaReport, User
from app.models.schemas import ReportSummary, UserDashboardResponse
from app.services.auth_service import get_current_user
from app.services.usage_service import get_monthly_usage

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1", tags=["Reports"])


@router.get("/reports", response_model=UserDashboardResponse)
async def get_reports(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> UserDashboardResponse:
    """
    Return all idea reports for the authenticated user along with usage stats.
    """
    result = await db.execute(
        select(IdeaReport)
        .where(IdeaReport.user_id == current_user.id)
        .order_by(IdeaReport.created_at.desc())
    )
    rows = result.scalars().all()

    summaries = [
        ReportSummary(
            id=r.id,
            idea=r.idea,
            target_market=r.target_market,
            demand_score=r.demand_score,
            revenue_estimate=getattr(r, "revenue_estimate", None),
            saturation_index=getattr(r, "saturation_index", None),
            created_at=r.created_at,
        )
        for r in rows
    ]

    usage = await get_monthly_usage(current_user.id, db)

    return UserDashboardResponse(
        reports=summaries,
        usage_this_month=usage,
    )
