"""
scraper.py
----------
Fetches raw text data from Reddit's search page using requests + BeautifulSoup.

Only public, non-authenticated pages are accessed (old.reddit.com search).
A polite User-Agent header is sent as required by Reddit's robots.txt guidance.
"""

import logging
from typing import List

import requests
from bs4 import BeautifulSoup

from app.config import settings
from app.models.schemas import ScrapedData

logger = logging.getLogger(__name__)


def _build_search_url(query: str) -> str:
    """Construct the Reddit search URL for a given query string."""
    base = f"https://old.reddit.com{settings.reddit_search_path}"
    return f"{base}?q={requests.utils.quote(query)}&type=link&sort=relevance"


def _parse_posts(html: str) -> List[str]:
    """
    Extract post titles and available snippet text from Reddit search HTML.

    Parameters
    ----------
    html: str
        Raw HTML of the Reddit search page.

    Returns
    -------
    List[str]
        A list of text strings (titles + descriptions) found on the page.
    """
    soup = BeautifulSoup(html, "html.parser")
    documents: List[str] = []

    # old.reddit.com post entries
    for entry in soup.select("div.search-result-listing"):
        title_tag = entry.select_one("a.search-title")
        snippet_tag = entry.select_one("div.search-result-body")

        parts: List[str] = []
        if title_tag and title_tag.get_text(strip=True):
            parts.append(title_tag.get_text(strip=True))
        if snippet_tag and snippet_tag.get_text(strip=True):
            parts.append(snippet_tag.get_text(strip=True))

        if parts:
            documents.append(" ".join(parts))

    # Fallback: grab any <p> and <h3> text when the above selector yields nothing
    if not documents:
        logger.warning("Primary selectors found no posts; falling back to generic text extraction.")
        for tag in soup.find_all(["h3", "p"]):
            text = tag.get_text(strip=True)
            if len(text) > 20:  # filter out navigation noise
                documents.append(text)

    return documents[: settings.scraper_max_posts]


def scrape_reddit(query: str) -> ScrapedData:
    """
    Scrape Reddit search results for a given query.
    """
    url = _build_search_url(query)
    headers = {"User-Agent": settings.scraper_user_agent}

    logger.info("Scraping Reddit: %s", url)

    try:
        response = requests.get(url, headers=headers, timeout=settings.scraper_timeout)
        response.raise_for_status()
    except requests.exceptions.RequestException as exc:
        logger.warning(f"Reddit scraping failed: {exc}")
        return ScrapedData(documents=[], source="reddit")

    documents = _parse_posts(response.text)
    logger.info("Scraped %d documents from Reddit.", len(documents))

    return ScrapedData(documents=documents, source="reddit")


def scrape_hacker_news(query: str) -> ScrapedData:
    """
    Scrape Hacker News using the Algolia API.
    """
    url = f"https://hn.algolia.com/api/v1/search?query={requests.utils.quote(query)}&tags=story"
    logger.info("Scraping Hacker News: %s", url)

    try:
        response = requests.get(url, timeout=settings.scraper_timeout)
        response.raise_for_status()
        data = response.json()
        
        documents = []
        for hit in data.get("hits", []):
            title = hit.get("title", "")
            text = hit.get("story_text", "")
            if title:
                documents.append(f"{title} {text}".strip())
        
        logger.info("Scraped %d documents from Hacker News.", len(documents))
        return ScrapedData(documents=documents, source="hacker_news")
    except Exception as exc:
        logger.warning(f"Hacker News scraping failed: {exc}")
        return ScrapedData(documents=[], source="hacker_news")


def aggregate_scrapers(query: str) -> List[ScrapedData]:
    """
    Run multiple scrapers and return an aggregated list of ScrapedData.
    """
    return [
        scrape_reddit(query),
        scrape_hacker_news(query)
    ]

