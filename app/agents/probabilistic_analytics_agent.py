"""
probabilistic_analytics_agent.py
-------------------------------
New Growth Intelligence Engine logic: Bayesian Bottleneck Detection & Sensitivity Analysis.

Replaces fixed thresholds with statistical deviation and probabilistic inference.
"""

import logging
import math
from typing import Dict, Any, List, Optional
from pydantic import BaseModel

logger = logging.getLogger(__name__)

class ProbabilisticAnalysisResponse(BaseModel):
    primary_bottleneck: str
    probability: float
    expected_revenue: float
    revenue_range: Dict[str, float]
    highest_leverage_variable: str
    recommended_action: str
    reasoning_trace: str
    confidence_level: str
    bottleneck_probabilities: Dict[str, float]
    training_signal_logged: Optional[bool] = None

def run_probabilistic_analysis(
    project_id: str,
    funnel_metrics: Dict[str, Any],
    market_data: Optional[Dict[str, Any]] = None,
    historical_distribution: Optional[Dict[str, Any]] = None,
    prior_probabilities: Optional[Dict[str, float]] = None,
    training_mode: bool = False
) -> Dict[str, Any]:
    """
    Performs Bayesian bottleneck detection and revenue sensitivity analysis.
    Follows the 5-step process defined by the Growth Intelligence Engine.
    """
    
    # --- PREREQUISITES / DEFAULTS ---
    # Default historical distribution if not provided
    h_dist = historical_distribution or {
        "expected_lead_rate_mean": 0.05, # 5% CTR/Lead rate
        "expected_lead_rate_std": 0.02,
        "expected_conversion_mean": 0.03, # 3% Conv rate
        "expected_conversion_std": 0.015
    }
    
    # Default priors (Uniform if not provided)
    priors = prior_probabilities or {
        "acquisition_failure": 0.25,
        "activation_failure": 0.25,
        "monetization_failure": 0.25,
        "positioning_failure": 0.25
    }

    # Extract funnel metrics
    traffic = funnel_metrics.get("traffic", 0)
    observed_leads = funnel_metrics.get("leads", 0)
    observed_conv = funnel_metrics.get("conversion_rate", 0) # as decimal 0.03
    avg_price = funnel_metrics.get("avg_price", 0)
    reported_revenue = funnel_metrics.get("revenue", 0)

    # --- STEP 1: DETERMINISTIC CALCULATIONS ---
    
    # Expected Revenue = Leads × Conversion_Rate × Avg_Price
    # Note: If observed_conv is given as percentage (e.g. 3), convert to decimal
    conv_decimal = observed_conv if observed_conv <= 1.0 else (observed_conv / 100.0)
    expected_revenue = observed_leads * conv_decimal * avg_price
    
    discrepancy_log = ""
    if abs(expected_revenue - reported_revenue) > 1.0:
        discrepancy_log = f"Discrepancy: Reported ${reported_revenue}, computed ${expected_revenue:.2f}. "

    # Expected Leads = Traffic × Expected_Lead_Rate_Mean
    expected_leads = traffic * h_dist["expected_lead_rate_mean"]
    
    # Z-scores
    # Z_leads = (Observed_Leads - Expected_Leads) / Expected_Lead_Rate_Std
    # Note: Std should be for leads count or rate? User said leads. 
    # If leads std is 0.02, they likely mean Rate Std.
    observed_lead_rate = (observed_leads / traffic) if traffic > 0 else 0
    z_leads = (observed_lead_rate - h_dist["expected_lead_rate_mean"]) / h_dist["expected_lead_rate_std"]
    
    z_conversion = (conv_decimal - h_dist["expected_conversion_mean"]) / h_dist["expected_conversion_std"]

    # --- STEP 2: PROBABILISTIC BOTTLENECK INFERENCE ---
    # Posterior ∝ Likelihood × Prior
    
    posteriors = priors.copy()
    
    # Likelihood heuristics
    # If Z < -1, we double the 'odds' relative to others
    if z_leads < -1.0:
        posteriors["acquisition_failure"] *= 2.5
        posteriors["positioning_failure"] *= 1.5
    
    if z_conversion < -1.0:
        posteriors["activation_failure"] *= 2.5
        posteriors["positioning_failure"] *= 1.5
        
    # If revenue lower than projection despite normal Z
    if reported_revenue < expected_revenue * 0.9 and z_leads > -0.5 and z_conversion > -0.5:
        posteriors["monetization_failure"] *= 2.0
        
    # If Demand high but funnel weak across stages
    demand_score = (market_data or {}).get("demand_score", 50)
    if demand_score > 70 and z_leads < 0 and z_conversion < 0:
        posteriors["positioning_failure"] *= 3.0

    # Normalize posteriors
    total = sum(posteriors.values())
    for k in posteriors:
        posteriors[k] /= total

    # Confidence score calculation
    # High deviation = high confidence in a specific bottleneck
    max_prob = max(posteriors.values())
    deviation_magnitude = abs(min(z_leads, z_conversion))
    confidence_val = min(0.95, (max_prob * 0.6) + (min(deviation_magnitude, 2.0) / 2.0 * 0.4))
    
    confidence_level = "Low"
    if confidence_val > 0.7: confidence_level = "High"
    elif confidence_val > 0.4: confidence_level = "Medium"

    # --- STEP 3: SENSITIVITY ANALYSIS ---
    def sim_rev(t, c, p): return (observed_leads * (t/traffic if traffic > 0 else 1)) * c * p

    impact_traffic = sim_rev(traffic * 1.1, conv_decimal, avg_price) - expected_revenue
    impact_conversion = observed_leads * (conv_decimal * 1.1) * avg_price - expected_revenue
    impact_price = observed_leads * conv_decimal * (avg_price * 1.1) - expected_revenue
    
    leverage_map = {
        "Traffic": impact_traffic,
        "Conversion Rate": impact_conversion,
        "Average Price": impact_price
    }
    highest_leverage = max(leverage_map, key=leverage_map.get)

    # --- STEP 4: GROWTH REASONING OUTPUT ---
    primary_bottleneck = max(posteriors, key=posteriors.get)
    
    recommendations = {
        "acquisition_failure": "Scale top-of-funnel sourcing or improve lead criteria.",
        "activation_failure": "Focus on the 'Aha!' moment in your follow-up sequence.",
        "monetization_failure": "Review pricing tiers or introduce a mid-range upsell.",
        "positioning_failure": "Narrow your ICP or radically pivot the value proposition."
    }

    reasoning_trace = (
        f"Detected {primary_bottleneck.replace('_', ' ')} via Bayesian update. "
        f"Z-Leads: {z_leads:.2f}, Z-Conv: {z_conversion:.2f}. "
        f"Sensitivity analysis shows {highest_leverage} has +${max(leverage_map.values()):.2f} impact potential."
    )

    output = {
        "primary_bottleneck": primary_bottleneck.replace("_", " ").title(),
        "probability": round(posteriors[primary_bottleneck], 3),
        "expected_revenue": round(expected_revenue, 2),
        "revenue_range": {
            "low": round(expected_revenue * 0.5, 2),
            "high": round(expected_revenue * 2.0, 2)
        },
        "highest_leverage_variable": highest_leverage,
        "recommended_action": recommendations[primary_bottleneck],
        "reasoning_trace": reasoning_trace,
        "confidence_level": confidence_level,
        "bottleneck_probabilities": {k: round(v, 3) for k, v in posteriors.items()},
        "z_scores": {
            "z_leads": round(z_leads, 2),
            "z_conversion": round(z_conversion, 2)
        },
        "elasticity": {k: round(v, 2) for k, v in leverage_map.items()},
        "revenue_distribution": {
            "low": round(expected_revenue * 0.7, 2),
            "expected": round(expected_revenue, 2),
            "high": round(expected_revenue * 1.5, 2)
        },
        "growth_probability_30d": round(max_prob * 0.8, 2) # Heuristic for now
    }

    # --- STEP 5: WORKFLOW TRAINING SIGNAL ---
    if training_mode:
        logger.info("[TRAINING_SIGNAL] Project %s: Bottleneck=%s, Stats=%s", 
                    project_id, primary_bottleneck, funnel_metrics)
        output["training_signal_logged"] = True
        output["future_model_update_required"] = True

    return output
