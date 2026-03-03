import logging
from typing import List, Dict
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from app.config import settings
from app.models.schemas import MLMetrics

logger = logging.getLogger(__name__)

def _compute_demand_score(document_count: int, sentiment_score: float = 0.5) -> float:
    """Demand score adjusted by sentiment."""
    base = min(document_count * 3, 90) # max 90 from volume
    adjustment = (sentiment_score - 0.5) * 20 # +/- 10
    return float(max(0, min(100, base + adjustment)))

def _avg_length(documents: List[str]) -> float:
    if not documents: return 0.0
    lengths = [len(doc.split()) for doc in documents]
    return round(float(np.mean(lengths)), 2)

def run_ml_analysis(documents: List[str]) -> MLMetrics:
    """
    Capability 1: Demand Signal Analysis.
    Uses TF-IDF for keyword extraction and document volume for demand scoring.
    """
    if not documents:
        return MLMetrics(demand_score=0.0, top_keywords=[], document_count=0, avg_document_length=0.0)

    avg_len = _avg_length(documents)
    
    # TF-IDF Analysis
    vectorizer = TfidfVectorizer(
        stop_words="english",
        min_df=settings.min_df,
        max_features=settings.max_features,
    )

    try:
        X = vectorizer.fit_transform(documents)
        feature_names = vectorizer.get_feature_names_out()
        scores = X.sum(axis=0).A1
        top_indices = scores.argsort()[::-1][:settings.top_keywords_n]
        top_keywords = [feature_names[i] for i in top_indices]
    except Exception as exc:
        logger.error("TF-IDF failed: %s", exc)
        top_keywords = []

    # Simplified Sentiment Adjustment (Heuristic based on keywords)
    positive_words = {"love", "good", "great", "need", "looking", "help", "best", "recommend"}
    negative_words = {"bad", "poor", "hate", "issue", "problem", "expensive", "waste"}
    
    sentiment_score = 0.5
    all_text = " ".join(top_keywords).lower()
    pos_count = sum(1 for w in positive_words if w in all_text)
    neg_count = sum(1 for w in negative_words if w in all_text)
    
    if (pos_count + neg_count) > 0:
        sentiment_score = pos_count / (pos_count + neg_count)

    demand_score = _compute_demand_score(len(documents), sentiment_score)

    return MLMetrics(
        demand_score=demand_score,
        top_keywords=top_keywords,
        document_count=len(documents),
        avg_document_length=avg_len
    )
