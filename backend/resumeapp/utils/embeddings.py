"""
embeddings.py
-------------
Generates vector embeddings and computes semantic similarity between a
resume and a job description. This is the core of "vector embeddings" +
part of the ATS scoring pipeline.

Uses sentence-transformers (all-MiniLM-L6-v2) which runs LOCALLY —
no API key required, no cost per call, works offline. This keeps the
core scoring feature usable even before you add any LLM API keys.

The model is loaded once (module-level singleton) and reused across
requests to avoid reloading weights on every API call.
"""
from functools import lru_cache
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


@lru_cache(maxsize=1)
def get_embedding_model() -> SentenceTransformer:
    """Lazily load and cache the embedding model (only happens once per process)."""
    return SentenceTransformer("all-MiniLM-L6-v2")


def embed_text(text: str) -> np.ndarray:
    """Turn a string into a fixed-length vector embedding."""
    model = get_embedding_model()
    return model.encode([text], normalize_embeddings=True)[0]


def semantic_similarity(text_a: str, text_b: str) -> float:
    """
    Returns cosine similarity between two texts' embeddings, scaled to 0-100.
    Used to measure how well a resume's content matches a job description.
    """
    vec_a = embed_text(text_a).reshape(1, -1)
    vec_b = embed_text(text_b).reshape(1, -1)
    # score = cosine_similarity(vec_a, vec_b)[0][0]
    score = float(cosine_similarity(vec_a, vec_b)[0][0])  
    
    # cast numpy.float32 -> plain Python float
    # cosine similarity is roughly -1..1, but for normal text it's usually 0..1
    return round(max(0.0, min(1.0, score)) * 100, 2)
