"""
market_agent.py
---------------
Two market intelligence functions:

  validate_idea(request)         → Full RAG pipeline (used by POST /validate-idea)
    Reddit scraping → preprocessing → ML analysis → ChromaDB embedding →
    RAG retrieval → competitor scraping → Ollama LLM → IdeaValidationResponse

  run_market_intelligence(idea)  → Fast LLM-only assessment (used by orchestrator)
    No scraping, no ChromaDB — pure Ollama reasoning → demand_score + insights dict

Both functions are synchronous (run in a thread pool via asyncio.run_in_executor).
"""

import logging
import uuid
from typing import List, Optional

from app.agents.base_agent import call_llm_json
from app.config import settings
from app.models.schemas import (
    CompetitorData,
    IdeaValidationRequest,
    IdeaValidationResponse,
    RevenuePotential,
    SaturationResult,
)
from app.services.competitor_scraper import scrape_competitors
from app.services.embeddings import generate_embeddings
from app.services.feature_extractor import analyse_all_competitors
from app.services.llm_service import generate_strategy
from app.services.ml_analysis import run_ml_analysis
from app.services.preprocessing import preprocess
from app.services.retrieval import retrieve_relevant_chunks
from app.services.scraper import aggregate_scrapers
from app.services.vector_store import store_embeddings

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Revenue + Saturation helpers  (v0.4)
# ---------------------------------------------------------------------------


def _compute_revenue_potential(
    metrics,
    estimated_price: float,
    conversion_rate: float,
) -> RevenuePotential:
    """
    Estimate TAM and monthly revenue potential from ML metrics.

    TAM = document_count * 1,000 * price (rough heuristic)
    MRR = TAM * (conversion_rate / 100)
    """
    tam = metrics.document_count * 1_000 * estimated_price
    mrr = tam * (conversion_rate / 100)

    if metrics.demand_score >= 70:
        confidence = "High"
    elif metrics.demand_score >= 40:
        confidence = "Medium"
    else:
        confidence = "Low"

    return RevenuePotential(
        tam_estimate=round(tam, 2),
        monthly_revenue_potential=round(mrr, 2),
        confidence_score=confidence,
    )


def _compute_saturation(
    metrics,
    competitors: List[CompetitorData],
) -> SaturationResult:
    """
    Compute competitive saturation based on demand signals vs competitor count.

    Blue Ocean  : many demand signals, few competitors
    Saturated   : many demand signals, many competitors
    Moderate    : anything in between
    """
    n_competitors = len(competitors)

    if metrics.demand_score >= 60 and n_competitors >= 4:
        index = "Saturated"
    elif metrics.demand_score >= 40 or n_competitors >= 2:
        index = "Moderate"
    else:
        index = "Blue Ocean"

    return SaturationResult(
        index=index,
        competitor_count=n_competitors,
        demand_signals=metrics.demand_score,
    )


def _generate_seven_day_plan(
    idea: str,
    demand_score: float,
    top_keywords: List[str],
) -> List[str]:
    """
    Use the LLM to produce a concrete 7-day execution plan.
    Returns a list of 7 daily action items, or an empty list on failure.
    """
    prompt = f"""You are a startup execution coach.

IDEA: {idea}
DEMAND SCORE: {demand_score}/100
TOP MARKET KEYWORDS: {", ".join(top_keywords[:8]) or "N/A"}

Generate a 7-day execution plan for validating and launching this idea.
Each day should have ONE concrete action item.

Return JSON:
{{
  "day_1": "specific action for day 1",
  "day_2": "specific action for day 2",
  "day_3": "specific action for day 3",
  "day_4": "specific action for day 4",
  "day_5": "specific action for day 5",
  "day_6": "specific action for day 6",
  "day_7": "specific action for day 7"
}}"""

    try:
        result = call_llm_json(prompt)
        return [result.get(f"day_{i}", "") for i in range(1, 8) if result.get(f"day_{i}")]
    except Exception as exc:
        logger.warning("7-day plan generation failed: %s", exc)
        return []


# ---------------------------------------------------------------------------
# 1.  validate_idea — full RAG pipeline  (used by POST /validate-idea)
# ---------------------------------------------------------------------------


def validate_idea(request: IdeaValidationRequest) -> IdeaValidationResponse:
    """
    Full Market Intelligence RAG pipeline (v0.4).

    Steps:
      1. Scrape Reddit for real market discussions
      2. Preprocess + chunk the scraped text
      3. Run ML analysis (demand score, top keywords)
      4. Embed chunks → store in ChromaDB
      5. Retrieve top-k relevant chunks (RAG)
      6. Scrape competitor websites + extract features
      7. Generate strategy report via Ollama
      8. Compute revenue potential + saturation index
      9. Generate 7-day execution plan

    Raises
    ------
    RuntimeError : on pipeline step failures (propagated to the route handler)
    """
    job_id = str(uuid.uuid4())[:8]
    logger.info("[job=%s] validate_idea started: idea='%.60s...'", job_id, request.idea)

    # ── Step 1: Aggregate Scrapers (Reddit + HN) ───────────────────────────
    scraped_list = aggregate_scrapers(request.idea)
    
    # Flatten all documents from all sources
    all_docs = []
    for s in scraped_list:
        all_docs.extend(s.documents)
    
    # Unified ScrapedData for preprocessing
    scraped = ScrapedData(documents=all_docs, source="aggregated")

    # ── Step 2: Preprocess ─────────────────────────────────────────────────
    chunks = preprocess(scraped)

    # ── Step 3: ML Analysis ────────────────────────────────────────────────
    metrics = run_ml_analysis(chunks if chunks else all_docs)

    # ── Step 4: Embed + Store ──────────────────────────────────────────────
    retrieved_chunks: List[str] = []
    if chunks:
        try:
            embeddings = generate_embeddings(chunks)
            store_embeddings(job_id, chunks, embeddings)
            # ── Step 5: RAG Retrieval ──────────────────────────────────────
            retrieved_chunks = retrieve_relevant_chunks(job_id, request.idea)
        except Exception as exc:
            logger.warning("[job=%s] RAG pipeline failed, continuing without: %s", job_id, exc)

    # ── Step 6: Competitor Scraping ────────────────────────────────────────
    competitors: List[CompetitorData] = []
    competitor_urls = request.competitor_urls or []
    if competitor_urls:
        try:
            raw_pairs = scrape_competitors(competitor_urls)
            competitors = analyse_all_competitors(raw_pairs)
        except Exception as exc:
            logger.warning("[job=%s] Competitor scraping failed: %s", job_id, exc)

    # ── Step 7: LLM Strategy Report ────────────────────────────────────────
    strategy = generate_strategy(
        idea=request.idea,
        metrics=metrics,
        retrieved_chunks=retrieved_chunks,
        competitors=competitors,
        target_market=request.target_market,
    )

    # ── Step 8: Revenue + Saturation ───────────────────────────────────────
    price = request.estimated_price or 29.0
    conv_rate = request.conversion_rate or 3.0
    revenue_potential = _compute_revenue_potential(metrics, price, conv_rate)
    saturation = _compute_saturation(metrics, competitors)

    # ── Step 9: 7-Day Plan ─────────────────────────────────────────────────
    seven_day_plan = _generate_seven_day_plan(
        request.idea, metrics.demand_score, metrics.top_keywords
    )

    logger.info(
        "[job=%s] Pipeline complete: demand=%.1f sat=%s mrr=$%.0f",
        job_id, metrics.demand_score, saturation.index, revenue_potential.monthly_revenue_potential,
    )

    return IdeaValidationResponse(
        job_id=job_id,
        metrics=metrics,
        retrieved_insights=retrieved_chunks,
        competitor_analysis=competitors,
        strategy_report=strategy,
        revenue_potential=revenue_potential,
        saturation=saturation,
        seven_day_plan=seven_day_plan,
    )


# ---------------------------------------------------------------------------
# 2.  run_market_intelligence — fast LLM-only (used by Growth Orchestrator)
# ---------------------------------------------------------------------------

SYSTEM = (
    "You are a market research analyst. "
    "Assess business ideas quickly and accurately. "
    "Return only valid JSON, no markdown."
)


def run_market_intelligence(idea: str, target_market: str = "") -> dict:
    """
    Fast LLM-based market assessment for the orchestrator.
    No web scraping — pure Ollama reasoning. Returns in ~5s.

    Returns:
      demand_score, revenue_potential, market_size_estimate,
      key_risks, key_opportunities, recommended_niche, time_to_revenue
    """
    market_str = f"\nTARGET MARKET: {target_market}" if target_market.strip() else ""

    prompt = f"""Assess the market viability of this business idea:

IDEA: {idea}{market_str}

Return a JSON object:
{{
  "demand_score": <float 0 to 100, e.g. 72.5>,
  "revenue_potential": "<low|medium|high>",
  "market_size_estimate": "estimated total addressable market, e.g. $2B globally",
  "key_risks": ["risk 1", "risk 2", "risk 3"],
  "key_opportunities": ["opportunity 1", "opportunity 2", "opportunity 3"],
  "recommended_niche": "most specific and achievable niche to target first",
  "time_to_revenue": "estimated months to first revenue, e.g. 3-6 months"
}}"""

    logger.info("MarketAgent (fast): scoring idea '%.50s…'", idea)
    result = call_llm_json(prompt, system=SYSTEM)
    logger.info(
        "MarketAgent: demand_score=%.1f potential=%s",
        result.get("demand_score", 0),
        result.get("revenue_potential", "?"),
    )
    return result
