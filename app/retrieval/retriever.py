"""
app/retrieval/retriever.py
Query the FAISS index and return top-K relevant chunks.
"""
from __future__ import annotations
from typing import List, Dict, Any

import numpy as np
from sentence_transformers import SentenceTransformer

from app import config
from app.ingestion.indexer import load_index
from app.dependencies import get_embedding_model


def retrieve(
    query: str,
    top_k: int | None = None,
    model: SentenceTransformer | None = None,
) -> List[Dict[str, Any]]:
    """
    Embed *query* and find the top-K closest chunks from the FAISS index.

    Args:
        query:  Natural language query string
        top_k:  Number of results (defaults to config.TOP_K_RESULTS)
        model:  Optional pre-loaded embedding model

    Returns:
        List of chunk dicts: {"content", "source", "page", "chunk_id", "score"}
    """
    top_k = top_k or config.TOP_K_RESULTS

    # Load FAISS index + metadata
    index, metadata = load_index()

    # Embed the query
    if model is None:
        model = get_embedding_model()

    query_vec: np.ndarray = model.encode(
        [query], normalize_embeddings=True
    ).astype("float32")

    # Search
    scores, indices = index.search(query_vec, top_k)

    results: List[Dict[str, Any]] = []
    for score, idx in zip(scores[0], indices[0]):
        if idx == -1:
            continue
        chunk = dict(metadata[idx])
        chunk["score"] = float(score)
        results.append(chunk)

    return results
