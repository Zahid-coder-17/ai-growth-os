"""
preprocessing.py
----------------
Text cleaning and chunking utilities applied before embedding.

Chunks are produced using a sliding window so that semantic context
is not abruptly cut at chunk boundaries.
"""

import re
import logging
from typing import List

from app.config import settings
from app.models.schemas import ScrapedData

logger = logging.getLogger(__name__)

_URL_PATTERN = re.compile(r"https?://\S+|www\.\S+")
_SPECIAL_CHARS = re.compile(r"[^a-zA-Z0-9\s]")
_MULTI_SPACE = re.compile(r"\s+")


def _clean_text(text: str) -> str:
    """Lowercase, strip URLs, special chars, and collapse whitespace."""
    text = text.lower()
    text = _URL_PATTERN.sub(" ", text)
    text = _SPECIAL_CHARS.sub(" ", text)
    text = _MULTI_SPACE.sub(" ", text)
    return text.strip()


def _chunk_tokens(tokens: List[str], max_words: int, overlap: int) -> List[str]:
    """
    Produce overlapping token windows from a flat token list.

    Parameters
    ----------
    tokens : List[str]
        All tokens from the joined corpus.
    max_words : int
        Target chunk size in tokens.
    overlap : int
        Number of tokens to overlap between consecutive chunks.

    Returns
    -------
    List[str]
        List of space-joined text chunks.
    """
    chunks: List[str] = []
    start = 0
    step = max(1, max_words - overlap)

    while start < len(tokens):
        end = start + max_words
        chunk = " ".join(tokens[start:end])
        if len(chunk.split()) >= settings.chunk_min_words:
            chunks.append(chunk)
        start += step

    return chunks


def preprocess(scraped: ScrapedData) -> List[str]:
    """
    Clean documents and split into overlapping chunks for embedding.

    Parameters
    ----------
    scraped : ScrapedData
        Raw documents from the scraper.

    Returns
    -------
    List[str]
        Cleaned, chunked text segments ready for embedding.
    """
    clean_docs: List[str] = []
    for doc in scraped.documents:
        clean = _clean_text(doc)
        if len(clean.split()) >= 5:
            clean_docs.append(clean)

    if not clean_docs:
        logger.warning("No clean documents after preprocessing.")
        return []

    # Flatten all text into one token stream, then chunk
    all_tokens = " ".join(clean_docs).split()
    chunks = _chunk_tokens(
        all_tokens,
        max_words=settings.chunk_max_words,
        overlap=settings.chunk_overlap_words,
    )

    # Fallback: if the corpus is too small for full chunks, use each clean doc
    if not chunks:
        chunks = clean_docs

    logger.info(
        "Preprocessing: %d raw docs → %d chunks (min_words=%d).",
        len(scraped.documents),
        len(chunks),
        settings.chunk_min_words,
    )
    return chunks
