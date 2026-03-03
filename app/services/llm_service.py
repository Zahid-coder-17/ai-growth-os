"""
llm_service.py
--------------
Generates a strategic business report via local Ollama Qwen.

Now receives:
  - ML demand metrics
  - RAG-retrieved market discussions
  - Structured competitor intelligence (features, pricing, positioning)

This gives the LLM the deepest possible context for its analysis.
"""

import logging
from typing import List, Optional

import ollama

from app.config import settings
from app.models.schemas import CompetitorData, MLMetrics

logger = logging.getLogger(__name__)


def _format_competitor_block(competitors: List[CompetitorData]) -> str:
    if not competitors:
        return "No competitor data provided."
    lines: List[str] = []
    for i, c in enumerate(competitors, 1):
        lines.append(f"Competitor {i}: {c.url}")
        lines.append(f"  Features   : {'; '.join(c.features[:5]) or 'N/A'}")
        lines.append(f"  Pricing    : {'; '.join(c.pricing_mentions[:5]) or 'N/A'}")
        lines.append(f"  Positioning: {', '.join(c.positioning_keywords[:8]) or 'N/A'}")
    return "\n".join(lines)


def _format_insights(chunks: List[str]) -> str:
    if not chunks:
        return "No market discussions retrieved."
    return "\n".join(f"{i+1}. {chunk[:350]}..." for i, chunk in enumerate(chunks))


def _build_prompt(
    idea: str,
    metrics: MLMetrics,
    chunks: List[str],
    competitors: List[CompetitorData],
    target_market: Optional[str],
) -> str:
    market_line = f"Target Market: {target_market}" if target_market else ""
    competition_level = (
        "High" if metrics.demand_score >= 70 else
        "Medium" if metrics.demand_score >= 40 else "Low"
    )

    return f"""
You are a senior business strategist with expertise in SaaS, consumer apps, and emerging markets.

Evaluate the business idea below using real market data, competitor intelligence, and user discussions.

=== BUSINESS IDEA ===
{idea}
{market_line}

=== QUANTITATIVE MARKET SIGNALS ===
Demand Score  : {metrics.demand_score}/100
Documents     : {metrics.document_count}
Avg Doc Length: {metrics.avg_document_length} words
Top Keywords  : {', '.join(metrics.top_keywords) or 'N/A'}
Competition   : {competition_level}

=== COMPETITOR INTELLIGENCE ===
{_format_competitor_block(competitors)}

=== RELEVANT MARKET DISCUSSIONS (RAG) ===
{_format_insights(chunks)}

=== STRATEGIC REPORT REQUIRED ===
Produce a structured report with these 6 sections:

1. **SWOT Analysis** — Strengths, Weaknesses, Opportunities, Threats (2–3 bullets each)
2. **Market Gap Identification** — Unmet needs from the discussions + competitor blind spots
3. **Ideal Positioning** — Positioning statement and differentiators vs competitors above
4. **Suggested Pricing Range** — Model (freemium/subscription/one-time) + justified price range, referencing competitor pricing if available
5. **Go / No-Go Recommendation** — Clear GO or NO-GO with 3-sentence rationale backed by demand score
6. **Top 3 Risk Factors** — Each with a concrete mitigation strategy

Be direct, data-driven, and actionable. Reference specific competitor features and pricing where relevant.
""".strip()


def generate_strategy(
    idea: str,
    metrics: MLMetrics,
    retrieved_chunks: List[str],
    competitors: List[CompetitorData],
    target_market: Optional[str] = None,
) -> str:
    """
    Call local Ollama Qwen with full RAG + competitor context.

    Raises
    ------
    RuntimeError : on LLM call failure.
    """
    prompt = _build_prompt(idea, metrics, retrieved_chunks, competitors, target_market)
    messages = [
        {
            "role": "system",
            "content": (
                "You are an elite business strategist. Ground every recommendation "
                "in the quantitative data, competitor intelligence, and market "
                "discussions provided. Be specific and avoid generic advice."
            ),
        },
        {"role": "user", "content": prompt},
    ]

    logger.info("Calling Ollama model '%s' with RAG + competitor context.", settings.ollama_model)
    try:
        response = ollama.chat(
            model=settings.ollama_model,
            messages=messages,
            options={"temperature": settings.ollama_temperature},
        )
        content: str = response["message"]["content"]
        logger.info("LLM response: %d chars.", len(content))
        return content.strip()
    except Exception as exc:
        raise RuntimeError(f"Ollama LLM call failed: {exc}") from exc
