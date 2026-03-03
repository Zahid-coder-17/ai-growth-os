"""
vector_store.py
---------------
In-memory vector store fallback (Python 3.14 compatible).

ChromaDB uses Pydantic v1 internally which breaks on Python 3.14+.
This module provides the same interface using pure-Python cosine similarity,
which is fully sufficient for local dev and small datasets.

For production, swap this out with a dedicated vector DB service.
"""

import logging
import math
from typing import Any, Dict, List, Optional

from app.config import settings

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# In-memory store: { collection_name -> [{"id", "doc", "embedding"}] }
# ---------------------------------------------------------------------------

_store: Dict[str, List[dict]] = {}


def _cosine_similarity(a: List[float], b: List[float]) -> float:
    """Compute cosine similarity between two vectors."""
    dot = sum(x * y for x, y in zip(a, b))
    mag_a = math.sqrt(sum(x * x for x in a))
    mag_b = math.sqrt(sum(x * x for x in b))
    if mag_a == 0 or mag_b == 0:
        return 0.0
    return dot / (mag_a * mag_b)


# ---------------------------------------------------------------------------
# Public API  (same signature as the chromadb version)
# ---------------------------------------------------------------------------

def store_embeddings(
    job_id: str,
    chunks: List[str],
    embeddings: List[List[float]],
) -> None:
    """
    Store chunks + embeddings in-memory under the given job_id namespace.
    """
    if len(chunks) != len(embeddings):
        raise RuntimeError("Chunks and embeddings length mismatch.")

    collection = _store.setdefault(job_id, [])
    for i, (chunk, emb) in enumerate(zip(chunks, embeddings)):
        collection.append({"id": f"{job_id}_{i}", "doc": chunk, "embedding": emb})

    logger.info("Stored %d chunks in memory collection '%s'.", len(chunks), job_id)


def query_collection(
    job_id: str,
    query_embedding: List[float],
    top_k: int,
) -> List[str]:
    """
    Retrieve the top-k most similar documents using cosine similarity.
    """
    collection = _store.get(job_id, [])
    if not collection:
        logger.warning("No collection found for job_id='%s'. Returning empty.", job_id)
        return []

    scored = [
        (item["doc"], _cosine_similarity(query_embedding, item["embedding"]))
        for item in collection
    ]
    scored.sort(key=lambda x: x[1], reverse=True)
    result = [doc for doc, _ in scored[:top_k]]
    logger.info("Retrieved %d chunks from in-memory collection '%s'.", len(result), job_id)
    return result
