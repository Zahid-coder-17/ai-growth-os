"""
routes.py
---------
v0.4 — Core market intelligence route: POST /api/v1/validate-idea

Now auth-protected, usage-limited, and persists results to DB.
v0.4 additions:
  - Saves revenue_estimate, saturation_index, confidence_score, seven_day_plan to IdeaReport
  - Creates a MarketSnapshot for trend tracking
"""

import asyncio
import logging
from functools import partial

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.db_models import IdeaReport, MarketSnapshot, User
from app.models.schemas import IdeaValidationRequest, IdeaValidationResponse
from app.agents.market_agent import validate_idea
from app.services.auth_service import get_current_user
from app.services.usage_service import enforce_usage_limit

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1", tags=["Market Intelligence"])


async def _save_report(
    user: User,
    request: IdeaValidationRequest,
    result: IdeaValidationResponse,
    db: AsyncSession,
) -> str:
    """Persist the validation result and return the new report ID."""
    revenue_estimate = None
    monthly_mrr = None
    sat_index = None
    confidence = None
    tam = None

    if result.revenue_potential:
        revenue_estimate = result.revenue_potential.monthly_revenue_potential
        monthly_mrr = result.revenue_potential.monthly_revenue_potential
        confidence = result.revenue_potential.confidence_score
        tam = result.revenue_potential.tam_estimate

    if result.saturation:
        sat_index = result.saturation.index

    report = IdeaReport(
        user_id=user.id,
        idea=request.idea,
        target_market=request.target_market,
        demand_score=result.metrics.demand_score,
        metrics=result.metrics.model_dump(),
        retrieved_insights=result.retrieved_insights,
        competitor_analysis=[c.model_dump() for c in result.competitor_analysis],
        strategy_report=result.strategy_report,
        # v0.4 fields
        revenue_estimate=revenue_estimate,
        saturation_index=sat_index,
        confidence_score=confidence,
        seven_day_plan=result.seven_day_plan,
    )
    db.add(report)
    await db.flush()

    # Save MarketSnapshot for trend tracking
    snapshot = MarketSnapshot(
        user_id=user.id,
        idea_id=report.id,
        idea_text=request.idea,
        demand_score=result.metrics.demand_score,
        revenue_estimate=revenue_estimate,
        saturation_index=sat_index,
        confidence_score=confidence,
        tam_estimate=tam,
        monthly_revenue_potential=monthly_mrr,
        competitor_count=len(result.competitor_analysis),
        top_keywords=result.metrics.top_keywords[:5],
    )
    db.add(snapshot)

    logger.info(
        "Report saved: id=%s user=%s revenue_est=$%.0f sat=%s",
        report.id, user.id, revenue_estimate or 0, sat_index or "n/a"
    )
    return report.id


@router.post(
    "/validate-idea",
    response_model=IdeaValidationResponse,
    status_code=status.HTTP_200_OK,
    summary="Validate a business idea (auth required)",
)
async def validate_idea_endpoint(
    request: IdeaValidationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> IdeaValidationResponse:
    """
    Run the full Market Intelligence RAG pipeline (v0.4).

    Returns:
      - ML metrics (demand score, keywords)
      - RAG insights
      - Competitor analysis
      - LLM strategy report
      - Revenue potential (TAM + MRR + confidence) [NEW]
      - Competitive saturation index [NEW]
      - 7-day execution plan [NEW]

    Requires a valid Bearer JWT.
    """
    # 1. Usage gate
    await enforce_usage_limit(current_user, db)

    # 2. Run synchronous pipeline in a thread pool (non-blocking)
    loop = asyncio.get_event_loop()
    try:
        result: IdeaValidationResponse = await loop.run_in_executor(
            None, partial(validate_idea, request)
        )
    except RuntimeError as exc:
        logger.error("Pipeline error: %s", exc)
        raise HTTPException(status_code=502, detail=str(exc))
    except Exception as exc:
        logger.exception("Unexpected pipeline error.")
        raise HTTPException(status_code=500, detail="Pipeline failed unexpectedly.")

    # 3. Persist to DB (report + market snapshot)
    report_id = await _save_report(current_user, request, result, db)
    result.report_id = report_id

    return result
