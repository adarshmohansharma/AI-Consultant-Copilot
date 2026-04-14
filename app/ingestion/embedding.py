"""
app/ingestion/embedding.py
Generate embeddings for text chunks using sentence-transformers.
"""
from __future__ import annotations
from typing import List, Dict, Any

import numpy as np
from sentence_transformers import SentenceTransformer

from app import config


def embed_chunks(
    chunks: List[Dict[str, Any]],
    model: SentenceTransformer | None = None,
) -> tuple[np.ndarray, List[Dict[str, Any]]]:
    """
    Generate embeddings for each chunk.

    Args:
        chunks: List of chunk dicts from chunking.chunk_pages()
        model:  Optional pre-loaded SentenceTransformer (reuse to save memory)

    Returns:
        (embeddings_array [N, D], metadata_list)
        metadata_list contains chunk dicts WITHOUT the 'content' key to save RAM.
    """
    if model is None:
        print(f"[embedding] Loading model '{config.EMBEDDING_MODEL}' ...")
        model = SentenceTransformer(config.EMBEDDING_MODEL)

    texts = [c["content"] for c in chunks]
    print(f"[embedding] Encoding {len(texts)} chunks ...")
    embeddings: np.ndarray = model.encode(
        texts, show_progress_bar=True, batch_size=64, normalize_embeddings=True
    )

    # Keep metadata separate from embeddings
    metadata = [
        {"source": c["source"], "page": c["page"], "chunk_id": c["chunk_id"], "content": c["content"]}
        for c in chunks
    ]
    print(f"[embedding] Done. Embedding shape: {embeddings.shape}")
    return embeddings, metadata
