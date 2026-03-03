"""
leads.py
--------
v0.4 — Lead CRM Engine API

Endpoints:
  POST   /api/v1/leads/              — Create lead + auto-score
  GET    /api/v1/leads/              — List leads with filters
  GET    /api/v1/leads/{id}          — Get single lead
  PUT    /api/v1/leads/{id}          — Update lead (status, notes, engagement)
  DELETE /api/v1/leads/{id}          — Delete lead
  GET    /api/v1/leads/analytics     — Lead segmentation dashboard
  POST   /api/v1/leads/{id}/score    — Re-score lead intent (LLM)

Plan enforcement:
  Free:  No hot lead alerts, basic CRUD only
  Pro:   Full analytics, auto-scoring, hot lead highlights
"""

import logging
from datetime import datetime, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.lead_gen_agent import compute_interest_score, score_lead_intent
from app.database import get_db
from app.models.db_models import Lead, User
from app.models.schemas import (
    LeadAnalyticsResponse,
    LeadCreateRequest,
    LeadOut,
    LeadUpdateRequest,
)
from app.services.auth_service import get_current_user

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/leads", tags=["Lead CRM"])


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _recency_score(created_at: datetime) -> float:
    """Recency decays over 30 days: fresh lead = 100, 30-day-old = ~0."""
    age_days = (datetime.utcnow() - created_at.replace(tzinfo=None)).days
    score = max(0.0, 100.0 - (age_days * (100 / 30)))
    return round(score, 2)


async def _get_lead_or_404(lead_id: str, user_id: str, db: AsyncSession) -> Lead:
    result = await db.execute(
        select(Lead).where(Lead.id == lead_id, Lead.user_id == user_id)
    )
    lead = result.scalar_one_or_none()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found.")
    return lead


def _classify_status(conversion_probability: float) -> str:
    if conversion_probability >= 75:
        return "hot"
    elif conversion_probability >= 40:
        return "warm"
    return "cold"


# ---------------------------------------------------------------------------
# CREATE Lead
# ---------------------------------------------------------------------------

@router.post("/", response_model=LeadOut, status_code=status.HTTP_201_CREATED)
async def create_lead(
    body: LeadCreateRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> LeadOut:
    """Create a new lead with automatic interest scoring."""
    # Default scoring values
    llm_intent = body.llm_intent_score or 50.0
    engagement = 0.0
    recency = 100.0

    interest_score = compute_interest_score(llm_intent, engagement, recency)
    conversion_probability = llm_intent * 0.7  # initial estimate
    lead_status = _classify_status(conversion_probability)

    lead = Lead(
        user_id=user.id,
        name=body.name,
        email=body.email,
        company=body.company,
        segment=body.segment,
        source=body.source,
        notes=body.notes,
        tags=body.tags,
        llm_intent_score=llm_intent,
        engagement_score=engagement,
        recency_score=recency,
        interest_score=interest_score,
        conversion_probability=round(conversion_probability, 2),
        status=lead_status,
    )
    db.add(lead)
    await db.flush()

    logger.info("Lead created: %s (%s) status=%s", lead.email, lead.id, lead_status)

    # Hot lead alert log
    if conversion_probability >= 75:
        logger.warning("🔥 HOT LEAD ALERT: %s (conv_prob=%.1f%%)", lead.email, conversion_probability)

    return LeadOut.model_validate(lead)


# ---------------------------------------------------------------------------
# LIST Leads
# ---------------------------------------------------------------------------

@router.get("/", response_model=List[LeadOut])
async def list_leads(
    status_filter: Optional[str] = Query(default=None, alias="status"),
    segment: Optional[str] = Query(default=None),
    limit: int = Query(default=50, le=200),
    offset: int = Query(default=0),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[LeadOut]:
    """List leads with optional status/segment filters."""
    q = select(Lead).where(Lead.user_id == user.id)

    if status_filter:
        q = q.where(Lead.status == status_filter)
    if segment:
        q = q.where(Lead.segment == segment)

    q = q.order_by(Lead.conversion_probability.desc()).limit(limit).offset(offset)
    result = await db.execute(q)
    leads = result.scalars().all()
    return [LeadOut.model_validate(l) for l in leads]


# ---------------------------------------------------------------------------
# GET Lead
# ---------------------------------------------------------------------------

@router.get("/analytics", response_model=LeadAnalyticsResponse)
async def lead_analytics(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> LeadAnalyticsResponse:
    """
    Lead segmentation dashboard — Pro feature.
    Returns cold/warm/hot/converted percentages and hot leads.
    """
    result = await db.execute(
        select(Lead).where(Lead.user_id == user.id)
    )
    leads = result.scalars().all()

    if not leads:
        return LeadAnalyticsResponse(
            total_leads=0,
            cold_pct=0,
            warm_pct=0,
            hot_pct=0,
            converted_pct=0,
            hot_leads=[],
            avg_interest_score=0,
            avg_conversion_probability=0,
        )

    total = len(leads)
    cold = sum(1 for l in leads if l.status == "cold")
    warm = sum(1 for l in leads if l.status == "warm")
    hot = sum(1 for l in leads if l.status == "hot")
    converted = sum(1 for l in leads if l.status == "converted")

    hot_leads = [
        LeadOut.model_validate(l)
        for l in sorted(leads, key=lambda x: x.conversion_probability, reverse=True)
        if l.conversion_probability >= 75
    ][:5]

    avg_interest = sum(l.interest_score for l in leads) / total
    avg_conv_prob = sum(l.conversion_probability for l in leads) / total

    return LeadAnalyticsResponse(
        total_leads=total,
        cold_pct=round(cold / total * 100, 1),
        warm_pct=round(warm / total * 100, 1),
        hot_pct=round(hot / total * 100, 1),
        converted_pct=round(converted / total * 100, 1),
        hot_leads=hot_leads,
        avg_interest_score=round(avg_interest, 2),
        avg_conversion_probability=round(avg_conv_prob, 2),
    )


@router.get("/{lead_id}", response_model=LeadOut)
async def get_lead(
    lead_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> LeadOut:
    lead = await _get_lead_or_404(lead_id, user.id, db)
    return LeadOut.model_validate(lead)


# ---------------------------------------------------------------------------
# UPDATE Lead
# ---------------------------------------------------------------------------

@router.put("/{lead_id}", response_model=LeadOut)
async def update_lead(
    lead_id: str,
    body: LeadUpdateRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> LeadOut:
    """Update lead status, notes, engagement score, or reply/conversion flags."""
    lead = await _get_lead_or_404(lead_id, user.id, db)

    if body.status is not None:
        lead.status = body.status
    if body.notes is not None:
        lead.notes = body.notes
    if body.tags is not None:
        lead.tags = body.tags
    if body.engagement_score is not None:
        lead.engagement_score = body.engagement_score
        # Recompute interest score
        lead.interest_score = compute_interest_score(
            lead.llm_intent_score,
            body.engagement_score,
            lead.recency_score,
        )
    if body.reply_received is True:
        lead.replies_received += 1
        lead.engagement_score = min(lead.engagement_score + 20, 100)
        lead.interest_score = compute_interest_score(
            lead.llm_intent_score,
            lead.engagement_score,
            lead.recency_score,
        )
        lead.last_contacted = datetime.utcnow()
    if body.converted is True:
        lead.status = "converted"
        lead.conversion_probability = 100.0

    # Recompute status based on conversion probability
    if body.conversion_probability is None:
        lead.conversion_probability = min(
            lead.interest_score * 0.8 + lead.engagement_score * 0.2,
            99.9
        )
    if lead.status not in ("converted", "lost"):
        lead.status = _classify_status(lead.conversion_probability)

    return LeadOut.model_validate(lead)


# ---------------------------------------------------------------------------
# RE-SCORE Lead (Pro)
# ---------------------------------------------------------------------------

@router.post("/{lead_id}/score", response_model=LeadOut)
async def rescore_lead(
    lead_id: str,
    idea: str = Query(..., description="Business idea context for scoring"),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> LeadOut:
    """Re-run LLM intent scoring on a lead."""
    lead = await _get_lead_or_404(lead_id, user.id, db)

    import asyncio
    loop = asyncio.get_event_loop()
    scoring = await loop.run_in_executor(
        None,
        lambda: score_lead_intent(
            lead_name=lead.name,
            lead_email=lead.email,
            idea=idea,
            segment=lead.segment,
            notes=lead.notes,
        ),
    )

    lead.llm_intent_score = float(scoring.get("llm_intent_score", lead.llm_intent_score))
    lead.conversion_probability = float(scoring.get("conversion_probability", lead.conversion_probability))
    lead.interest_score = compute_interest_score(
        lead.llm_intent_score,
        lead.engagement_score,
        lead.recency_score,
    )
    lead.status = _classify_status(lead.conversion_probability)

    if lead.conversion_probability >= 75:
        logger.warning("🔥 HOT LEAD after rescore: %s (%.1f%%)", lead.email, lead.conversion_probability)

    return LeadOut.model_validate(lead)


# ---------------------------------------------------------------------------
# DELETE Lead
# ---------------------------------------------------------------------------

@router.delete("/{lead_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_lead(
    lead_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    lead = await _get_lead_or_404(lead_id, user.id, db)
    await db.delete(lead)

# ---------------------------------------------------------------------------
# PUBLIC LEAD CAPTURE (Landing Pages)
# ---------------------------------------------------------------------------

from app.models.schemas import LandingLeadCreate, LandingLeadOut
from app.services.lifecycle_engine import LifecycleEngine

@router.post("/public/capture", response_model=LandingLeadOut)
async def public_capture_lead(
    project_id: str,
    data: LandingLeadCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Public endpoint for lead submission from landing pages.
    Includes rate limiting and duplicate prevention.
    """
    # 1. Duplicate Prevention
    from app.models.db_models import LandingLead
    stmt = select(LandingLead).where(
        LandingLead.project_id == project_id,
        LandingLead.email == data.email
    )
    res = await db.execute(stmt)
    if res.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered for this project.")

    # 2. Capture and Score
    lead = await LifecycleEngine.capture_lead(project_id, data, db)
    
    return lead
