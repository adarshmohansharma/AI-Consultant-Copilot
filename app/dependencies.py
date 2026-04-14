"""
app/dependencies.py
FastAPI dependency injection — shared heavy objects loaded once at startup.
"""
from __future__ import annotations
from functools import lru_cache
from typing import Optional

from sentence_transformers import SentenceTransformer
from app import config


@lru_cache(maxsize=1)
def get_embedding_model() -> SentenceTransformer:
    """Load sentence-transformer model once and cache it."""
    return SentenceTransformer(config.EMBEDDING_MODEL)
