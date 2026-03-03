"""
analytics_agent.py
------------------
v0.4 — Predictive Analytics Agent (upgraded from static prediction → business early-warning system)

Features:
  - RandomForest-based conversion prediction
  - Feature importance output
  - Revenue forecasting (30-day)
  - Bottleneck detection
  - LLM-powered optimization suggestions
"""

import logging
from typing import Dict, List, Optional

import numpy as np

from app.agents.base_agent import call_llm_json
from app.models.schemas import (
    AnalyticsRequest,
    AnalyticsResponse,
    BottleneckAnalysis,
    FeatureImportance,
    OptimizationAction,
    RevenueForecast,
)
from app.services.job_manager import create_job_id

logger = logging.getLogger(__name__)

OPTIMIZATION_SYSTEM = (
    "You are a data-driven growth optimization specialist. "
    "Always respond with valid JSON only. No markdown, no extra text."
)

# ---------------------------------------------------------------------------
# RandomForest Predictor (using scikit-learn, open-source)
# ---------------------------------------------------------------------------

# Training data: (lead_count_norm, reply_rate, conversion_rate) → conversion_probability
# These are hand-crafted representative samples for bootstrapping
_TRAIN_X = np.array([
    [0.1, 5, 1],   [0.2, 10, 2],  [0.3, 15, 3],  [0.4, 20, 5],
    [0.5, 25, 7],  [0.6, 30, 10], [0.7, 40, 15], [0.8, 50, 20],
    [0.9, 60, 25], [1.0, 70, 30], [0.3, 5, 0.5], [0.5, 15, 1],
    [0.7, 25, 5],  [0.9, 45, 12], [0.2, 8, 1.5], [0.4, 18, 4],
    [0.6, 35, 8],  [0.8, 55, 18], [0.1, 2, 0.2], [0.5, 20, 6],
], dtype=float)

_TRAIN_Y = np.array([
    2, 4, 6, 10, 14, 20, 30, 40, 50, 60, 1, 2, 10, 24, 3, 8, 16, 36, 0.5, 12
], dtype=float)

# Lazy-initialize the model
_rf_model = None


def _get_model():
    global _rf_model
    if _rf_model is None:
        try:
            from sklearn.ensemble import RandomForestRegressor
            model = RandomForestRegressor(
                n_estimators=100,
                max_depth=5,
                random_state=42,
                n_jobs=-1,
            )
            model.fit(_TRAIN_X, _TRAIN_Y)
            _rf_model = model
            logger.info("RandomForestRegressor initialized and trained.")
        except ImportError:
            logger.error("scikit-learn not available.")
            raise RuntimeError("scikit-learn is required for analytics agent.")
    return _rf_model


def _get_confidence(prediction: float, lead_count: int) -> str:
    if lead_count >= 50 and prediction >= 10:
        return "High"
    elif lead_count >= 20 or prediction >= 5:
        return "Medium"
    return "Low"


# ---------------------------------------------------------------------------
# Feature importance
# ---------------------------------------------------------------------------

_FEATURE_NAMES = ["lead_count_norm", "reply_rate", "conversion_rate"]


def _compute_feature_importances(model) -> List[FeatureImportance]:
    importances = model.feature_importances_
    result = []
    for name, imp in zip(_FEATURE_NAMES, importances):
        result.append(FeatureImportance(
            feature=name.replace("_", " ").title(),
            importance=round(float(imp), 4),
        ))
    return sorted(result, key=lambda x: x.importance, reverse=True)


# ---------------------------------------------------------------------------
# Bottleneck Detector
# ---------------------------------------------------------------------------

def _detect_bottleneck(
    lead_count: int,
    reply_rate: float,
    conversion_rate: float,
) -> BottleneckAnalysis:
    """
    Bottleneck detection matrix:
      High leads + Low conversion → Messaging problem
      Low leads + High conversion → Acquisition problem
      Low leads + Low conversion → Awareness problem
      High leads + High conversion → Scaling opportunity
    """
    HIGH_LEADS = 50
    HIGH_REPLY = 20
    HIGH_CONV = 5

    if lead_count >= HIGH_LEADS and conversion_rate < HIGH_CONV:
        if reply_rate < HIGH_REPLY:
            return BottleneckAnalysis(
                primary_bottleneck="Messaging",
                issue="High lead count but low reply rate and conversion — outreach message is not resonating.",
                recommendation="A/B test your email subject lines and improve the value proposition clarity.",
            )
        return BottleneckAnalysis(
            primary_bottleneck="Conversion",
            issue="Getting replies but not converting — closing process or offer needs work.",
            recommendation="Add social proof, case studies, or a trial offer to reduce friction at closing.",
        )
    elif lead_count < HIGH_LEADS and conversion_rate >= HIGH_CONV:
        return BottleneckAnalysis(
            primary_bottleneck="Acquisition",
            issue="High conversion rate but too few leads entering the funnel.",
            recommendation="Scale top-performing outreach channels and increase daily lead sourcing.",
        )
    elif lead_count < HIGH_LEADS and conversion_rate < HIGH_CONV:
        return BottleneckAnalysis(
            primary_bottleneck="Awareness",
            issue="Both lead count and conversion are low — product/market fit needs validation.",
            recommendation="Focus on ICP refinement and run 5 customer discovery calls this week.",
        )
    else:
        return BottleneckAnalysis(
            primary_bottleneck="None (Scale Now)",
            issue="Strong metrics across the board — focus on scaling what's working.",
            recommendation="Increase ad spend, outreach volume, and automate top-performing sequences.",
        )


# ---------------------------------------------------------------------------
# Revenue Forecast
# ---------------------------------------------------------------------------

def _forecast_revenue(
    predicted_conversion_rate: float,
    avg_price: float,
    lead_count: int,
) -> RevenueForecast:
    """
    forecasted_revenue = predicted_conversion_rate% × avg_price × lead_count
    """
    rate_decimal = predicted_conversion_rate / 100.0
    forecasted = rate_decimal * avg_price * lead_count

    confidence = _get_confidence(predicted_conversion_rate, lead_count)

    return RevenueForecast(
        predicted_conversion_rate=round(predicted_conversion_rate, 2),
        forecasted_revenue_30d=round(forecasted, 2),
        lead_count=lead_count,
        avg_price=avg_price,
        confidence=confidence,
    )


# ---------------------------------------------------------------------------
# LLM Optimization Suggestions
# ---------------------------------------------------------------------------

def _generate_optimizations(
    conversion_rate: float,
    reply_rate: float,
    segment_distribution: Optional[Dict[str, float]],
    bottleneck: str,
    forecast_revenue: float,
) -> List[OptimizationAction]:
    """Use LLM to generate 3 prioritized optimization actions."""
    seg_str = ""
    if segment_distribution:
        seg_str = "\nSEGMENT DISTRIBUTION: " + ", ".join(
            f"{k}: {v:.1f}%" for k, v in segment_distribution.items()
        )

    prompt = f"""Analyze these business metrics and provide 3 prioritized optimization actions:

CONVERSION RATE: {conversion_rate:.1f}%
REPLY RATE: {reply_rate:.1f}%
PRIMARY BOTTLENECK: {bottleneck}
30-DAY REVENUE FORECAST: ${forecast_revenue:.0f}{seg_str}

Return a JSON object:
{{
  "actions": [
    {{
      "priority": 1,
      "action": "Specific, actionable optimization action",
      "expected_impact": "Quantified expected improvement (e.g. +15% reply rate)"
    }},
    {{
      "priority": 2,
      "action": "Second priority action",
      "expected_impact": "Quantified expected improvement"
    }},
    {{
      "priority": 3,
      "action": "Third priority action",
      "expected_impact": "Quantified expected improvement"
    }}
  ]
}}

Be SPECIFIC. No generic advice."""

    try:
        result = call_llm_json(prompt, system=OPTIMIZATION_SYSTEM)
        raw_actions = result.get("actions", [])
        return [
            OptimizationAction(
                priority=a.get("priority", i + 1),
                action=a.get("action", "Review messaging strategy"),
                expected_impact=a.get("expected_impact", "Moderate improvement"),
            )
            for i, a in enumerate(raw_actions[:3])
        ]
    except Exception as exc:
        logger.warning("Optimization LLM failed: %s", exc)
        return [
            OptimizationAction(
                priority=1,
                action="Improve email subject lines with personalization tokens",
                expected_impact="+20% open rate",
            ),
            OptimizationAction(
                priority=2,
                action="Add case study or social proof to follow-up sequence",
                expected_impact="+15% conversion rate",
            ),
            OptimizationAction(
                priority=3,
                action="Segment leads by company size and tailor messaging per segment",
                expected_impact="+10% reply rate",
            ),
        ]


# ---------------------------------------------------------------------------
# Main Analytics Runner
# ---------------------------------------------------------------------------

def run_analytics(request: AnalyticsRequest) -> AnalyticsResponse:
    """
    Run the full predictive analytics pipeline:
      1. RandomForest conversion prediction
      2. Feature importance
      3. Revenue forecast
      4. Bottleneck detection
      5. LLM optimization suggestions
    """
    job_id = create_job_id()
    logger.info("[analytics=%s] Running for %d leads, reply=%.1f%%, conv=%.1f%%",
                job_id, request.lead_count, request.reply_rate, request.conversion_rate)

    model = _get_model()

    # Normalize lead count to 0-1
    lead_norm = min(request.lead_count / 1000.0, 1.0)
    X_input = np.array([[lead_norm, request.reply_rate, request.conversion_rate]])

    predicted_conv_rate = float(model.predict(X_input)[0])
    predicted_conv_rate = max(0.0, min(predicted_conv_rate, 100.0))

    confidence = _get_confidence(predicted_conv_rate, request.lead_count)
    feature_importances = _compute_feature_importances(model)

    revenue_forecast = _forecast_revenue(
        predicted_conversion_rate=predicted_conv_rate,
        avg_price=request.avg_price,
        lead_count=request.lead_count,
    )

    bottleneck = _detect_bottleneck(
        lead_count=request.lead_count,
        reply_rate=request.reply_rate,
        conversion_rate=request.conversion_rate,
    )

    optimizations = _generate_optimizations(
        conversion_rate=request.conversion_rate,
        reply_rate=request.reply_rate,
        segment_distribution=request.segment_distribution,
        bottleneck=bottleneck.primary_bottleneck,
        forecast_revenue=revenue_forecast.forecasted_revenue_30d,
    )

    logger.info("[analytics=%s] Done. conv=%.1f%% forecast=$%.0f bottleneck=%s",
                job_id, predicted_conv_rate, revenue_forecast.forecasted_revenue_30d,
                bottleneck.primary_bottleneck)

    return AnalyticsResponse(
        job_id=job_id,
        predicted_conversion_rate=round(predicted_conv_rate, 2),
        confidence=confidence,
        feature_importances=feature_importances,
        revenue_forecast=revenue_forecast,
        bottleneck=bottleneck,
        optimization_actions=optimizations,
        model_used="RandomForest",
    )
