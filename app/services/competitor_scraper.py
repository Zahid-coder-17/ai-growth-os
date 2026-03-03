"""
competitor_scraper.py
---------------------
Fetches and parses competitor website homepages.

For each provided URL the scraper extracts:
    - Headings (h1–h3)
    - Paragraph text
    - Pricing-related sections
    - General page text (for embedding)

Returns a raw text blob per competitor, which is later passed to
feature_extractor.py for structured intelligence extraction.
"""

import logging
from typing import List, Tuple

import requests
from bs4 import BeautifulSoup

from app.config import settings

logger = logging.getLogger(__name__)

PRICING_KEYWORDS = {"pricing", "price", "plan", "plans", "subscription", "cost", "fee"}


def _fetch_html(url: str) -> str:
    """Fetch a URL and return its HTML, or empty string on failure."""
    headers = {"User-Agent": settings.scraper_user_agent}
    try:
        resp = requests.get(url, headers=headers, timeout=settings.competitor_timeout)
        resp.raise_for_status()
        return resp.text
    except Exception as exc:
        logger.warning("Failed to fetch competitor URL '%s': %s", url, exc)
        return ""


def _extract_headings(soup: BeautifulSoup) -> List[str]:
    """Extract text from h1, h2, h3 tags."""
    return [
        tag.get_text(" ", strip=True)
        for tag in soup.find_all(["h1", "h2", "h3"])
        if tag.get_text(strip=True)
    ]


def _extract_paragraphs(soup: BeautifulSoup) -> List[str]:
    """Extract meaningful paragraph text (>20 chars)."""
    return [
        p.get_text(" ", strip=True)
        for p in soup.find_all("p")
        if len(p.get_text(strip=True)) > 20
    ]


def _extract_pricing_section(soup: BeautifulSoup) -> List[str]:
    """
    Attempt to locate pricing/plan sections by inspecting IDs and classes.
    Returns all text found within those sections.
    """
    pricing_blocks: List[str] = []
    for tag in soup.find_all(True):
        attrs = " ".join(
            [str(tag.get("id", "")), " ".join(tag.get("class", []))]
        ).lower()
        if any(kw in attrs for kw in PRICING_KEYWORDS):
            text = tag.get_text(" ", strip=True)
            if len(text) > 15:
                pricing_blocks.append(text[:600])
    return pricing_blocks[:10]


def scrape_competitor(url: str) -> Tuple[str, str]:
    """
    Scrape a single competitor URL.

    Parameters
    ----------
    url : str
        The competitor website URL.

    Returns
    -------
    Tuple[str, str]
        (url, raw_text) — raw_text is joined headings + paragraphs.
    """
    html = _fetch_html(url)
    if not html:
        return url, ""

    soup = BeautifulSoup(html, "lxml")

    # Remove script / style / nav noise
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()

    headings = _extract_headings(soup)
    paragraphs = _extract_paragraphs(soup)
    pricing = _extract_pricing_section(soup)

    combined = " | ".join(headings) + " " + " ".join(paragraphs) + " " + " ".join(pricing)
    return url, combined.strip()


def scrape_competitors(urls: List[str]) -> List[Tuple[str, str]]:
    """
    Scrape up to competitor_max_urls pages.

    Parameters
    ----------
    urls : List[str]
        List of competitor URLs from the user request.

    Returns
    -------
    List[Tuple[str, str]]
        [(url, raw_text), …] for each successfully scraped page.
    """
    results: List[Tuple[str, str]] = []
    for url in urls[: settings.competitor_max_urls]:
        url_str, text = scrape_competitor(url)
        if text:
            results.append((url_str, text))
            logger.info("Scraped competitor '%s': %d chars.", url_str, len(text))
        else:
            logger.warning("No content extracted from '%s'.", url_str)
    return results
