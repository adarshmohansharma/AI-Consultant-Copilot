"""
app/ingestion/indexer.py
Build, save, and load a FAISS index from chunk embeddings.
"""
from __future__ import annotations
import json
from pathlib import Path
from typing import List, Dict, Any

import faiss
import numpy as np

from app import config


def build_and_save_index(
    embeddings: np.ndarray,
    metadata: List[Dict[str, Any]],
) -> faiss.IndexFlatIP:
    """
    Build an inner-product (cosine) FAISS index from L2-normalised embeddings,
    then persist both the index and metadata to disk.
    """
    dim = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)          # Inner Product ≡ cosine when vectors are normalised
    index.add(embeddings.astype("float32"))

    # Persist
    faiss.write_index(index, str(config.FAISS_INDEX_PATH))
    with open(config.FAISS_METADATA_PATH, "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)

    print(f"[indexer] Saved FAISS index ({index.ntotal} vectors) to {config.FAISS_INDEX_PATH}")
    return index


def load_index() -> tuple[faiss.IndexFlatIP, List[Dict[str, Any]]]:
    """
    Load a previously persisted FAISS index + metadata from disk.

    Raises FileNotFoundError if not yet built.
    """
    idx_path = config.FAISS_INDEX_PATH
    meta_path = config.FAISS_METADATA_PATH

    if not idx_path.exists() or not meta_path.exists():
        raise FileNotFoundError(
            "FAISS index not found. Run 'python scripts/ingest.py' first."
        )

    index = faiss.read_index(str(idx_path))
    with open(meta_path, "r", encoding="utf-8") as f:
        metadata = json.load(f)

    print(f"[indexer] Loaded FAISS index with {index.ntotal} vectors.")
    return index, metadata
