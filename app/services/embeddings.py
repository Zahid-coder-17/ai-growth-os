"""
embeddings.py
-------------
Generates dense vector embeddings for text chunks using
SentenceTransformer (all-MiniLM-L6-v2).

The model is loaded once at module level to avoid repeated disk I/O
on every request.
"""

import logging
from typing import Any, List, Optional

from sentence_transformers import SentenceTransformer

from app.config import settings

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Singleton model — loaded once when the module is first imported
# ---------------------------------------------------------------------------

_model: Optional[Any] = None


def _get_model() -> SentenceTransformer:
    """Lazily initialise and cache the SentenceTransformer model."""
    global _model
    if _model is None:
        logger.info("Loading embedding model '%s' …", settings.embedding_model)
        _model = SentenceTransformer(settings.embedding_model)
        logger.info("Embedding model loaded.")
    return _model


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def generate_embeddings(text_chunks: List[str]) -> List[List[float]]:
    """
    Encode a list of text chunks into embedding vectors.

    Parameters
    ----------
    text_chunks : List[str]
        Preprocessed text segments to embed.

    Returns
    -------
    List[List[float]]
        A list of embedding vectors (one per chunk).

    Raises
    ------
    RuntimeError
        If encoding fails for any reason.
    """
    if not text_chunks:
        raise RuntimeError("Cannot generate embeddings: no text chunks provided.")

    try:
        model = _get_model()
        vectors = model.encode(text_chunks, show_progress_bar=False)
        logger.info("Generated %d embeddings (dim=%d).", len(vectors), len(vectors[0]))
        return [v.tolist() for v in vectors]
    except Exception as exc:
        raise RuntimeError(f"Embedding generation failed: {exc}") from exc
