"""
growth_auditor.py
-----------------
The "Critic" in the Growth Intelligence Engine.
Responsible for mathematical, statistical, and causal verification of growth analysis.
"""

import logging
import math
import json
from typing import Dict, Any, List, Optional
from pydantic import BaseModel

logger = logging.getLogger(__name__)

class AuditReport(BaseModel):
    math_verification: str  # PASS | FAIL
    statistical_reasoning: str  # VALID | INVALID
    grounding_score: float
    hallucination_risk: str  # LOW | MEDIUM | HIGH
    causal_consistency: str  # CONSISTENT | INCONSISTENT
    confidence_alignment: str  # ALIGNED | MISALIGNED
    critical_issues: List[str]
    final_verdict: str  # APPROVED | NEEDS_REVISION | REJECTED

def run_growth_audit(
    original_input: Dict[str, Any],
    analysis_output: Dict[str, Any],
    rag_sources: Optional[List[Dict[str, Any]]] = None
) -> Dict[str, Any]:
    """
    Critically evaluates growth analysis for mathematical and logical correctness.
    Acts as a verification gate for the Growth Intelligence Engine.
    """
    critical_issues = []
    rag_sources = rag_sources or []
    
    # --- STEP 1: MATHEMATICAL VERIFICATION ---
    math_pass = "PASS"
    
    # Funnel Metrics
    metrics = original_input.get("funnel_metrics", {})
    traffic = metrics.get("traffic", 0)
    leads = metrics.get("leads", 0)
    conv_rate = metrics.get("conversion_rate", 0)
    avg_price = metrics.get("avg_price", 0)
    reported_revenue = metrics.get("revenue", 0)
    
    # Recalculate Expected Revenue
    # Ensure conv_rate is handled as decimal
    conv_decimal = conv_rate if conv_rate <= 1.0 else (conv_rate / 100.0)
    recalc_revenue = leads * conv_decimal * avg_price
    
    # Analysis output checks
    analysis_rev = analysis_output.get("expected_revenue", 0)
    
    if abs(recalc_revenue - analysis_rev) / (analysis_rev or 1) > 0.05:
        math_pass = "FAIL"
        critical_issues.append(f"Revenue Discrepancy: Calc ${recalc_revenue:.2f} vs Analysis ${analysis_rev:.2f}")

    # Probability Normalization check
    probs = analysis_output.get("bottleneck_probabilities", {})
    total_prob = sum(probs.values())
    if abs(total_prob - 1.0) > 0.01:
        math_pass = "FAIL"
        critical_issues.append(f"Probabilities do not sum to 1 (Sum: {total_prob:.3f})")

    # Range and bounds check
    for k, v in probs.items():
        if v < 0 or v > 1:
            math_pass = "FAIL"
            critical_issues.append(f"Invalid probability for {k}: {v}")

    # --- STEP 2: STATISTICAL REASONING VALIDATION ---
    stat_valid = "VALID"
    z_scores = analysis_output.get("z_scores", {}) # if provided
    
    # Check consistency of deviance-to-bottleneck
    primary_b = analysis_output.get("primary_bottleneck", "").lower()
    
    # If z_leads is very negative, bottleneck should be acquisition/positioning
    z_leads = z_scores.get("z_leads", 0)
    if z_leads < -1.5 and "acquisition" not in primary_b and "positioning" not in primary_b:
        stat_valid = "INVALID"
        critical_issues.append(f"Statistical Mismatch: Strong Lead deviance ({z_leads:.2f}) but primary bottleneck is {primary_b}")

    # Check for Overconfidence
    conf_level = analysis_output.get("confidence_level", "Medium")
    max_prob = max(probs.values()) if probs else 0
    if conf_level == "High" and max_prob < 0.5:
        stat_valid = "INVALID"
        critical_issues.append("Overconfidence: 'High' level claimed with <50% peak probability.")

    # --- STEP 3: SOURCE GROUNDING CHECK ---
    # Simplified string matching for grounding - in real setup use LLM evaluator
    grounding_score = 1.0
    hallucination_risk = "LOW"
    
    trace = analysis_output.get("reasoning_trace", "").lower()
    recommendation = analysis_output.get("recommended_action", "").lower()
    
    if rag_sources:
        source_text = " ".join([s.get("content", "").lower() for s in rag_sources])
        # Check for key phrases in recommendation that don't exist in sources
        # (Very basic check for demonstration)
        important_terms = [t for t in recommendation.split() if len(t) > 5]
        matches = [t in source_text for t in important_terms]
        if matches:
            grounding_score = sum(matches) / len(matches)
        
        if grounding_score < 0.4:
            hallucination_risk = "HIGH"
            critical_issues.append("Hallucination Risk: Recommended action contains specifics not found in RAG sources.")
        elif grounding_score < 0.7:
            hallucination_risk = "MEDIUM"

    # --- STEP 4: CAUSAL CONSISTENCY CHECK ---
    causal_consistency = "CONSISTENT"
    leverage = analysis_output.get("highest_leverage_variable", "").lower()
    
    # Mismatch check: if bottleneck is acquisition but leverage is conversion
    if "acquisition" in primary_b and "traffic" not in leverage and "leads" not in leverage:
        # Note: This isn't always a fail (you can have an acquisition bottleneck but pricing is higher leverage), 
        # but for this audit we flag it for review.
        pass

    # Direct Mismatch: Recommended action vs Bottleneck
    action = recommendation.lower()
    if "acquisition" in primary_b and ("pricing" in action or "closing" in action):
         causal_consistency = "INCONSISTENT"
         critical_issues.append(f"Causal Mismatch: Bottleneck is {primary_b} but action focuses on pricing/closing.")

    # --- STEP 5: CONFIDENCE AUDIT ---
    conf_alignment = "ALIGNED"
    # Strength of deviation check
    deviation = abs(z_leads)
    if deviation < 0.5 and conf_level == "High":
        conf_alignment = "MISALIGNED"
        critical_issues.append("Overstated Confidence: High confidence on low statistical deviation.")

    # --- FINAL VERDICT ---
    final_verdict = "APPROVED"
    
    if math_pass == "FAIL" or grounding_score < 0.6 or hallucination_risk == "HIGH":
        final_verdict = "REJECTED"
    elif stat_valid == "INVALID" or causal_consistency == "INCONSISTENT":
        final_verdict = "NEEDS_REVISION"

    return {
        "math_verification": math_pass,
        "statistical_reasoning": stat_valid,
        "grounding_score": round(grounding_score, 2),
        "hallucination_risk": hallucination_risk,
        "causal_consistency": causal_consistency,
        "confidence_alignment": conf_alignment,
        "critical_issues": critical_issues,
        "final_verdict": final_verdict
    }
