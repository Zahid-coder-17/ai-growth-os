"""
retrieval.py
------------
Performs semantic retrieval from the Chroma vector store.

Encodes the original business idea as a query vector, then delegates
to vector_store.query_collection to find the top-k most relevant chunks.
"""

import logging
from typing import List

from app.config import settings
from app.services.embeddings import generate_embeddings
from app.services.vector_store import query_collection

logger = logging.getLogger(__name__)


def retrieve_relevant_chunks(job_id: str, query: str) -> List[str]:
    """
    Retrieve the top semantically relevant text chunks for a query.

    Parameters
    ----------
    job_id : str
        Chroma collection (created during the store step for this job).
    query : str
        The original business idea used as the retrieval query.

    Returns
    -------
    List[str]
        Top-k relevant text chunks ordered by similarity (descending).

    Raises
    ------
    RuntimeError
        Propagated from embeddings or vector store on failure.
    """
    logger.info("[job=%s] Encoding retrieval query: '%s'", job_id, query[:80])

    query_embeddings = generate_embeddings([query])
    query_vector: List[float] = query_embeddings[0]

    chunks = query_collection(
        job_id=job_id,
        query_embedding=query_vector,
        top_k=settings.retrieval_top_k,
    )

    logger.info("[job=%s] Retrieved %d relevant chunks.", job_id, len(chunks))
    return chunks
