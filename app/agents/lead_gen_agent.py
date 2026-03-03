"""
lead_gen_agent.py
-----------------
v0.4: Upgraded from ICP generator → Smart Lead Scoring Engine.

New capabilities:
  - LLM-based intent scoring
  - Smart interest_score formula:
      interest_score = LLM_intent * 0.5 + engagement * 0.3 + recency * 0.2
  - Conversion probability estimation
  - Hot lead classification (>75%)
"""

import logging
from typing import Optional

from app.agents.base_agent import call_llm_json

logger = logging.getLogger(__name__)

SYSTEM = (
    "You are a B2B/B2C lead generation expert and conversion specialist. "
    "Always respond with valid JSON only. No markdown, no extra text."
)

SCORING_SYSTEM = (
    "You are a lead qualification expert. "
    "Always respond with valid JSON only. No markdown, no extra text."
)


def generate_leads(idea: str, target_market: str, geography: str = "") -> dict:
    """
    Run the lead generation analysis.

    Returns a dict with keys:
      icp, lead_channels, customer_segments, lead_magnets, outreach_strategy
    """
    geo_str = f" targeting customers in {geography}" if geography.strip() else ""

    prompt = f"""Analyze this business{geo_str}:

BUSINESS IDEA: {idea}
TARGET MARKET: {target_market}

Return a JSON object with EXACTLY these keys:

{{
  "icp": {{
    "demographics": "age range, location, role / persona description",
    "company_size": "individual / 1-10 / 10-100 / enterprise (choose one or describe)",
    "pain_points": ["pain point 1", "pain point 2", "pain point 3"],
    "goals": ["goal 1", "goal 2"],
    "willingness_to_pay": "e.g. $10-50/month or one-time $200"
  }},
  "lead_channels": [
    {{"channel": "LinkedIn", "reason": "why this channel suits the ICP", "score": 9}},
    {{"channel": "Reddit", "reason": "specific subreddits and approach", "score": 7}},
    {{"channel": "Cold Email", "reason": "why cold email works here", "score": 8}},
    {{"channel": "Twitter/X", "reason": "community and hashtag strategy", "score": 6}},
    {{"channel": "Product Hunt", "reason": "launch and visibility strategy", "score": 7}}
  ],
  "customer_segments": [
    {{"name": "Segment A", "description": "who they are", "estimated_size": "50,000 globally", "accessibility": 8}},
    {{"name": "Segment B", "description": "who they are", "estimated_size": "20,000 globally", "accessibility": 6}},
    {{"name": "Segment C", "description": "who they are", "estimated_size": "10,000 globally", "accessibility": 7}}
  ],
  "lead_magnets": [
    "Lead magnet idea 1 — specific and valuable",
    "Lead magnet idea 2 — specific and valuable",
    "Lead magnet idea 3 — specific and valuable"
  ],
  "outreach_strategy": "2-3 sentence tactical summary of how to acquire first 100 customers"
}}"""

    logger.info("Lead gen agent running for idea: %.60s…", idea)
    result = call_llm_json(prompt, system=SYSTEM)
    logger.info("Lead gen agent complete — keys: %s", list(result.keys()))
    return result


def score_lead_intent(
    lead_name: str,
    lead_email: str,
    idea: str,
    segment: Optional[str] = None,
    notes: Optional[str] = None,
) -> dict:
    """
    Use LLM to classify lead intent and estimate conversion probability.

    Returns dict with:
      llm_intent_score (0-100)
      conversion_probability (0-100)
      classification (cold | warm | hot)
      reasoning
    """
    notes_str = f"\nNOTES: {notes}" if notes else ""
    segment_str = f"\nSEGMENT: {segment}" if segment else ""

    prompt = f"""You are analyzing a sales lead for a SaaS product.

PRODUCT IDEA: {idea}
LEAD NAME: {lead_name}
LEAD EMAIL: {lead_email}{segment_str}{notes_str}

Based on the lead's profile and context, assess their buying intent.

Return a JSON object:
{{
  "llm_intent_score": 0-100,
  "conversion_probability": 0-100,
  "classification": "cold" | "warm" | "hot",
  "reasoning": "2-sentence explanation of your assessment"
}}

Scoring guide:
- cold (0-40): Low relevance or engagement signal
- warm (40-74): Has clear interest but needs nurturing
- hot (75-100): High buying intent, ready to convert"""

    logger.info("Scoring lead intent for: %s", lead_email)
    try:
        result = call_llm_json(prompt, system=SCORING_SYSTEM)
        return result
    except Exception as exc:
        logger.warning("Lead intent scoring failed: %s", exc)
        return {
            "llm_intent_score": 50.0,
            "conversion_probability": 25.0,
            "classification": "warm",
            "reasoning": "Scoring unavailable — default applied.",
        }


def compute_interest_score(
    llm_intent_score: float,
    engagement_score: float,
    recency_score: float,
) -> float:
    """
    Weighted interest score formula:
      interest_score = LLM_intent * 0.5 + engagement * 0.3 + recency * 0.2
    """
    score = (
        llm_intent_score * 0.50
        + engagement_score * 0.30
        + recency_score * 0.20
    )
    return round(min(max(score, 0.0), 100.0), 2)
