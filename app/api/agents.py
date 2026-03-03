"""
agents.py
---------
v0.4 AI Agent routes — Lead Generation, Communication, Content Strategy.
Upgraded with template saving, market snapshot tracking, and plan enforcement.

All endpoints:
  • Require JWT authentication
  • Enforce monthly agent run limits (free=5, pro=50)
  • Persist an AgentRun row on success
  • Run the synchronous LLM call in a thread-pool executor
"""

import asyncio
import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.base_agent import new_job_id
from app.agents.communication_agent import draft_outreach
from app.agents.content_agent import plan_content
from app.agents.lead_gen_agent import generate_leads
from app.config import settings
from app.database import get_db
from app.models.db_models import AgentRun, EmailTemplate, User
from app.models.schemas import (
    AgentUsage,
    CommunicationRequest,
    CommunicationResponse,
    ContentRequest,
    ContentResponse,
    LeadGenRequest,
    LeadGenResponse,
)
from app.services.auth_service import get_current_user
from app.services.usage_service import (
    enforce_agent_limit,
    get_monthly_agent_runs,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/agents", tags=["AI Agents"])


# ---------------------------------------------------------------------------
# Usage
# ---------------------------------------------------------------------------


@router.get("/usage", response_model=AgentUsage)
async def agent_usage(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> AgentUsage:
    """Return current month's agent run count."""
    runs = await get_monthly_agent_runs(user.id, db)
    return AgentUsage(agent_runs_this_month=runs)


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------


def _record_run(db: AsyncSession, user_id: str, agent_type: str, summary: str) -> None:
    run = AgentRun(
        user_id=user_id,
        agent_type=agent_type,
        input_summary=summary[:200],
    )
    db.add(run)


async def _get_top_template_style(db: AsyncSession, user_id: str, channel: str) -> str:
    """Fetch top-performing template style hint for the given channel."""
    result = await db.execute(
        select(EmailTemplate)
        .where(EmailTemplate.user_id == user_id, EmailTemplate.channel == channel)
        .order_by(EmailTemplate.template_score.desc())
        .limit(1)
    )
    tmpl = result.scalar_one_or_none()
    if tmpl and tmpl.send_count >= 3:
        return f"{tmpl.tone} tone, starts with: {tmpl.body[:100] if tmpl.body else ''}..."
    return ""


# ---------------------------------------------------------------------------
# Lead Generation
# ---------------------------------------------------------------------------


@router.post("/leads", response_model=LeadGenResponse, status_code=status.HTTP_200_OK)
async def lead_generation(
    body: LeadGenRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> LeadGenResponse:
    """
    Generate an Ideal Customer Profile, lead channels, customer segments,
    lead magnets, and outreach strategy for a business idea.
    """
    await enforce_agent_limit(user, db)

    loop = asyncio.get_event_loop()
    try:
        raw = await loop.run_in_executor(
            None,
            lambda: generate_leads(body.idea, body.target_market, body.geography or ""),
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc))

    _record_run(db, user.id, "leads", body.idea)
    return LeadGenResponse(**{k: v for k, v in raw.items() if k in LeadGenResponse.model_fields}, job_id=new_job_id())


# ---------------------------------------------------------------------------
# Communication / Outreach
# ---------------------------------------------------------------------------


@router.post("/communicate", response_model=CommunicationResponse, status_code=status.HTTP_200_OK)
async def communication_agent(
    body: CommunicationRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CommunicationResponse:
    """
    Draft channel-specific outreach copy — cold email, LinkedIn, Twitter, DM.
    v0.4: Prefers top-performing template style when available.
    Can optionally save result as a new EmailTemplate.
    """
    await enforce_agent_limit(user, db)

    # Get top-performing template style hint
    top_template_style = await _get_top_template_style(db, user.id, body.channel)

    loop = asyncio.get_event_loop()
    try:
        raw = await loop.run_in_executor(
            None,
            lambda: draft_outreach(
                body.idea,
                body.target_audience,
                body.channel,
                body.tone,
                body.pain_point or "",
                top_template_style,
            ),
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc))

    _record_run(db, user.id, "communicate", body.idea)

    template_id = None

    # Save as template if requested
    if body.save_as_template:
        template_name = body.template_name or f"{body.channel.title()} - {body.tone.title()} ({body.idea[:30]})"
        tmpl = EmailTemplate(
            user_id=user.id,
            name=template_name,
            channel=body.channel,
            tone=body.tone,
            subject=raw.get("subject", ""),
            body=raw.get("body", ""),
            cta=raw.get("cta", ""),
        )
        db.add(tmpl)
        await db.flush()
        template_id = tmpl.id
        logger.info("Template saved: %s (%s)", tmpl.name, tmpl.id)

    return CommunicationResponse(
        **{k: v for k, v in raw.items() if k in CommunicationResponse.model_fields},
        job_id=new_job_id(),
        template_id=template_id,
    )


# ---------------------------------------------------------------------------
# Content Strategy
# ---------------------------------------------------------------------------


@router.post("/content", response_model=ContentResponse, status_code=status.HTTP_200_OK)
async def content_strategy(
    body: ContentRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ContentResponse:
    """
    Generate a 30-day content strategy: blog topics, LinkedIn hooks,
    Twitter threads, SEO keywords, and a weekly calendar.
    """
    await enforce_agent_limit(user, db)

    loop = asyncio.get_event_loop()
    try:
        raw = await loop.run_in_executor(
            None,
            lambda: plan_content(body.idea, body.target_market, body.goals),
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc))

    _record_run(db, user.id, "content", body.idea)
    return ContentResponse(**{k: v for k, v in raw.items() if k in ContentResponse.model_fields}, job_id=new_job_id())
