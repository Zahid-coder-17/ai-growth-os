"""
feature_extractor.py
--------------------
Extracts structured intelligence from raw competitor page text.

Extracts:
    features          : product capability phrases
    pricing_mentions  : any currency / price patterns found
    positioning_keywords : high-signal marketing terms
"""

import re
import logging
from typing import List, Tuple

from app.models.schemas import CompetitorData

logger = logging.getLogger(__name__)

# Regex: matches common currency + number patterns (USD, INR, EUR, GBP)
_PRICE_RE = re.compile(
    r"(?:₹|Rs\.?|USD|\$|€|£|INR)\s*[\d,]+(?:\.\d{1,2})?"
    r"(?:\s*(?:/\s*(?:mo(?:nth)?|yr|year|user|seat|month)))?",
    re.IGNORECASE,
)

# Regex: detect "free" tier mentions
_FREE_RE = re.compile(r"\bfree(?:\s+(?:plan|tier|forever|trial))?\b", re.IGNORECASE)

# Positioning / marketing signal words
_POSITIONING_WORDS = {
    "ai", "smart", "intelligent", "automated", "personalised", "personalized",
    "real-time", "analytics", "insights", "dashboard", "collaboration",
    "enterprise", "scalable", "seamless", "affordable", "trusted",
    "secure", "privacy", "fastest", "simplest", "easy",
}

# Feature verbs — indicate product capabilities
_FEATURE_VERBS = re.compile(
    r"\b(?:track|manage|monitor|analyse|analyze|generate|automate|create|"
    r"visualize|visualise|schedule|integrate|export|import|report|predict|"
    r"compare|share|collaborate|customize|customise|sync|notify|alert)\b",
    re.IGNORECASE,
)


def _extract_pricing(text: str) -> List[str]:
    prices = _PRICE_RE.findall(text)
    if _FREE_RE.search(text):
        prices.insert(0, "Free tier available")
    return list(dict.fromkeys(prices))[:10]  # deduplicate, cap at 10


def _extract_features(text: str) -> List[str]:
    """
    Heuristic: split text into sentences, keep those containing feature verbs.
    Cap each feature phrase at 80 characters.
    """
    sentences = re.split(r"[.|\n]+", text)
    features: List[str] = []
    for sent in sentences:
        if _FEATURE_VERBS.search(sent):
            cleaned = sent.strip()[:80]
            if len(cleaned) > 15:
                features.append(cleaned)
    return list(dict.fromkeys(features))[:15]


def _extract_positioning(text: str) -> List[str]:
    words = set(re.findall(r"\b\w+\b", text.lower()))
    return sorted(words & _POSITIONING_WORDS)


def extract_competitor_features(url: str, raw_text: str) -> CompetitorData:
    """
    Produce a structured CompetitorData from a raw page text blob.

    Parameters
    ----------
    url : str
        Source competitor URL.
    raw_text : str
        Cleaned raw text from the scraper.

    Returns
    -------
    CompetitorData
        Structured intelligence object.
    """
    features = _extract_features(raw_text)
    pricing = _extract_pricing(raw_text)
    positioning = _extract_positioning(raw_text)

    logger.info(
        "Feature extractor: url=%s features=%d pricing=%d positioning=%d",
        url, len(features), len(pricing), len(positioning),
    )

    return CompetitorData(
        url=url,
        features=features,
        pricing_mentions=pricing,
        positioning_keywords=positioning,
        raw_text=raw_text[:2000],   # cap stored text
    )


def analyse_all_competitors(
    scraped_pairs: List[Tuple[str, str]],
) -> List[CompetitorData]:
    """
    Run feature extraction on a list of (url, raw_text) pairs.

    Parameters
    ----------
    scraped_pairs : List[Tuple[str, str]]
        Output from competitor_scraper.scrape_competitors().

    Returns
    -------
    List[CompetitorData]
        One structured object per competitor.
    """
    return [extract_competitor_features(url, text) for url, text in scraped_pairs]
