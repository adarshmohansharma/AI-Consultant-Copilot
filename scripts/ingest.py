"""
scripts/ingest.py
CLI script: Load PDFs → Chunk → Embed → Save FAISS index.

Usage:
    python scripts/ingest.py
    python scripts/ingest.py --pdf-dir path/to/pdfs
"""
from __future__ import annotations
import sys
import argparse
from pathlib import Path

# Ensure project root is on PYTHONPATH
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.ingestion.loader import load_pdfs
from app.ingestion.chunking import chunk_pages
from app.ingestion.embedding import embed_chunks
from app.ingestion.indexer import build_and_save_index


def main(pdf_dir: str | None = None) -> None:
    print("=" * 60)
    print("  AI Consultant Copilot — Ingestion Pipeline")
    print("=" * 60)

    # 1. Load
    pages = load_pdfs(Path(pdf_dir) if pdf_dir else None)
    if not pages:
        print("[ingest] No pages extracted. Add PDFs to data/raw_pdfs/ and retry.")
        return

    # 2. Chunk
    chunks = chunk_pages(pages)

    # 3. Embed
    embeddings, metadata = embed_chunks(chunks)

    # 4. Index
    build_and_save_index(embeddings, metadata)

    print("\n[ingest] ✅ Ingestion complete!")
    print(f"         Total chunks in index: {len(metadata)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingest PDFs into FAISS vector store.")
    parser.add_argument("--pdf-dir", default=None, help="Override PDF directory path.")
    args = parser.parse_args()
    main(args.pdf_dir)
