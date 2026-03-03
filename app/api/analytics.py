"""
analytics.py
------------
v0.4 — Predictive Analytics + Revenue Forecasting API

Endpoints:
  POST  /api/v1/analytics/predict    — Run full analytics pipeline (Pro)
  GET   /api/v1/market/trend/{idea_id} — Market trend evolution
  GET   /api/v1/growth/overview      — Unified growth dashboard

Plan enforcement:
  Free:  No forecasting, no analytics
  Pro:   Full analytics, forecasting, bottleneck detection
"""

import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.analytics_agent import run_analytics
from app.database import get_db
from app.models.db_models import Lead, MarketSnapshot, EmailTemplate, IdeaReport, User
from app.models.schemas import (
    AnalyticsRequest,
    AnalyticsResponse,
    EmailTemplateOut,
    GrowthOverviewResponse,
    LeadAnalyticsResponse,
    LeadOut,
    MarketTrendResponse,
    MarketSnapshotOut,
    OptimizationAction,
)
from app.services.auth_service import get_current_user

logger = logging.getLogger(__name__)

analytics_router = APIRouter(prefix="/api/v1/analytics", tags=["Predictive Analytics"])
market_router = APIRouter(prefix="/api/v1/market", tags=["Market Intelligence"])
growth_router = APIRouter(prefix="/api/v1/growth", tags=["Growth Dashboard"])


# ---------------------------------------------------------------------------
# Analytics — POST /predict (Pro only)
# ---------------------------------------------------------------------------

@analytics_router.post("/predict", response_model=AnalyticsResponse)
async def predict_analytics(
    body: AnalyticsRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> AnalyticsResponse:
    """
    Run RandomForest-based conversion prediction + revenue forecast + bottleneck detection.
    """

    import asyncio
    loop = asyncio.get_event_loop()
    try:
        result = await loop.run_in_executor(None, lambda: run_analytics(body))
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc))

    return result


# ---------------------------------------------------------------------------
# Market Trend — GET /market/trend/{idea_id}
# ---------------------------------------------------------------------------

@market_router.get("/trend/{idea_id}", response_model=MarketTrendResponse)
async def market_trend(
    idea_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> MarketTrendResponse:
    """Return historical market snapshots for a given idea (trend evolution)."""
    result = await db.execute(
        select(MarketSnapshot)
        .where(MarketSnapshot.idea_id == idea_id, MarketSnapshot.user_id == user.id)
        .order_by(MarketSnapshot.created_at.asc())
    )
    snapshots = result.scalars().all()

    if not snapshots:
        raise HTTPException(status_code=404, detail="No market snapshots found for this idea.")

    return MarketTrendResponse(
        idea_id=idea_id,
        idea_text=snapshots[0].idea_text,
        snapshots=[MarketSnapshotOut.model_validate(s) for s in snapshots],
    )


# ---------------------------------------------------------------------------
# Growth Overview — GET /growth/overview
# ---------------------------------------------------------------------------

@growth_router.get("/overview", response_model=GrowthOverviewResponse)
async def growth_overview(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> GrowthOverviewResponse:
    """
    Unified growth dashboard — all key metrics in one endpoint.

    Returns:
      - Market potential (from latest market snapshot)
      - Current revenue estimate
      - 30-day revenue forecast (Pro)
      - Primary bottleneck
      - Top 5 hot leads
      - Lead analytics summary
      - Top-performing template
      - Recommended next action
    """
    # Market potential from latest snapshot
    snap_result = await db.execute(
        select(MarketSnapshot)
        .where(MarketSnapshot.user_id == user.id)
        .order_by(MarketSnapshot.created_at.desc())
        .limit(1)
    )
    latest_snapshot = snap_result.scalar_one_or_none()
    market_potential = latest_snapshot.monthly_revenue_potential if latest_snapshot else None

    # Lead analytics
    leads_result = await db.execute(
        select(Lead).where(Lead.user_id == user.id)
    )
    all_leads = leads_result.scalars().all()
    total_leads = len(all_leads)

    if total_leads > 0:
        cold = sum(1 for l in all_leads if l.status == "cold")
        warm = sum(1 for l in all_leads if l.status == "warm")
        hot_count = sum(1 for l in all_leads if l.status == "hot")
        converted = sum(1 for l in all_leads if l.status == "converted")
        hot_leads_db = sorted(all_leads, key=lambda x: x.conversion_probability, reverse=True)
        hot_leads = [LeadOut.model_validate(l) for l in hot_leads_db if l.conversion_probability >= 75][:5]
        avg_interest = sum(l.interest_score for l in all_leads) / total_leads
        avg_conv = sum(l.conversion_probability for l in all_leads) / total_leads
        lead_analytics = LeadAnalyticsResponse(
            total_leads=total_leads,
            cold_pct=round(cold / total_leads * 100, 1),
            warm_pct=round(warm / total_leads * 100, 1),
            hot_pct=round(hot_count / total_leads * 100, 1),
            converted_pct=round(converted / total_leads * 100, 1),
            hot_leads=hot_leads,
            avg_interest_score=round(avg_interest, 2),
            avg_conversion_probability=round(avg_conv, 2),
        )
    else:
        hot_leads = []
        lead_analytics = LeadAnalyticsResponse(
            total_leads=0, cold_pct=0, warm_pct=0, hot_pct=0, converted_pct=0,
            hot_leads=[], avg_interest_score=0, avg_conversion_probability=0,
        )

    # Top-performing email template
    template_result = await db.execute(
        select(EmailTemplate)
        .where(EmailTemplate.user_id == user.id)
        .order_by(EmailTemplate.template_score.desc())
        .limit(1)
    )
    top_template_db = template_result.scalar_one_or_none()
    top_template = EmailTemplateOut.model_validate(top_template_db) if top_template_db else None

    # Revenue forecast
    forecast_30d: Optional[float] = None
    bottleneck: Optional[str] = None

    if total_leads > 0:
        avg_conv_rate = lead_analytics.avg_conversion_probability
        avg_price = 29.0  # default, could be fetched from user settings
        forecast_30d = round((avg_conv_rate / 100.0) * avg_price * total_leads, 2)

        if lead_analytics.hot_pct < 5 and lead_analytics.cold_pct > 70:
            bottleneck = "Messaging — leads not converting. Improve outreach quality."
        elif total_leads < 10:
            bottleneck = "Acquisition — need more leads. Scale sourcing."
        else:
            bottleneck = "Optimization — good base growth. Focus on reply rate."

    # Recommended next action
    if total_leads == 0:
        recommended = "🚀 Start by adding leads in the Lead CRM — import or create your first 10 targets."
    elif hot_leads:
        recommended = f"🔥 You have {len(hot_leads)} hot leads! Contact them NOW — highest conversion potential."
    elif forecast_30d and forecast_30d > 0:
        recommended = f"📈 Your 30-day forecast is ${forecast_30d:,.0f}. Run analytics to find your primary bottleneck."
    else:
        recommended = "📧 Create a 3-step email campaign to nurture your warm leads to conversion."

    return GrowthOverviewResponse(
        market_potential=market_potential,
        current_revenue_estimate=latest_snapshot.revenue_estimate if latest_snapshot else None,
        forecast_30d=forecast_30d,
        bottleneck=bottleneck,
        hot_leads=hot_leads,
        lead_analytics=lead_analytics,
        top_template=top_template,
        recommended_next_action=recommended,
    )
