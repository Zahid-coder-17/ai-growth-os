"""
usage_service.py
----------------
Tracks monthly usage for idea validation and AI agent runs.
Limits are currently disabled (free for all).
"""

import logging
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.db_models import AgentRun, IdeaReport, User

logger = logging.getLogger(__name__)


async def get_monthly_usage(user_id: str, db: AsyncSession) -> int:
    """Count validations run by this user in the current calendar month."""
    start_of_month = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    result = await db.execute(
        select(func.count(IdeaReport.id))
        .where(IdeaReport.user_id == user_id)
        .where(IdeaReport.created_at >= start_of_month)
    )
    return result.scalar() or 0


async def enforce_usage_limit(user: User, db: AsyncSession) -> None:
    """Monthly limits are currently disabled."""
    return


async def get_monthly_agent_runs(user_id: str, db: AsyncSession) -> int:
    """Count AI agent runs by this user in the current calendar month."""
    start_of_month = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    result = await db.execute(
        select(func.count(AgentRun.id))
        .where(AgentRun.user_id == user_id)
        .where(AgentRun.created_at >= start_of_month)
    )
    return result.scalar() or 0


async def enforce_agent_limit(user: User, db: AsyncSession) -> None:
    """Monthly agent limits are currently disabled."""
    return
