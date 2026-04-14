"""
app/ingestion/chunking.py
Split raw page text into overlapping token-aware chunks.
"""
from __future__ import annotations
from typing import List, Dict, Any

from app import config


def _word_count(text: str) -> int:
    return len(text.split())


def chunk_pages(pages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Split each page into overlapping chunks of ~CHUNK_SIZE words with
    CHUNK_OVERLAP word overlap.

    Args:
        pages: Output of loader.load_pdfs()

    Returns:
        List of chunk dicts: {"content": str, "source": str, "page": int, "chunk_id": int}
    """
    chunk_size = config.CHUNK_SIZE
    overlap = config.CHUNK_OVERLAP
    chunks: List[Dict[str, Any]] = []
    chunk_id = 0

    for page in pages:
        words = page["content"].split()
        start = 0

        while start < len(words):
            end = min(start + chunk_size, len(words))
            chunk_text = " ".join(words[start:end])
            chunks.append({
                "content": chunk_text,
                "source": page["source"],
                "page": page["page"],
                "chunk_id": chunk_id,
            })
            chunk_id += 1
            if end == len(words):
                break
            start += chunk_size - overlap

    print(f"[chunking] Total chunks produced: {len(chunks)}")
    return chunks
