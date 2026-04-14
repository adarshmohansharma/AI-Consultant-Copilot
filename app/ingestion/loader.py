"""
app/ingestion/loader.py
Load and extract text from all PDFs in the raw_pdfs directory.
Each page is returned as a dict with content, source, and page number.
"""
from __future__ import annotations
from pathlib import Path
from typing import List, Dict, Any

from pypdf import PdfReader

from app import config


def load_pdfs(pdf_dir: Path | None = None) -> List[Dict[str, Any]]:
    """
    Scan *pdf_dir* and extract text page-by-page from every PDF.

    Returns:
        List of dicts: {"content": str, "source": str, "page": int}
    """
    pdf_dir = pdf_dir or config.RAW_PDFS_DIR
    pages: List[Dict[str, Any]] = []

    pdf_files = list(Path(pdf_dir).glob("*.pdf"))
    if not pdf_files:
        print(f"[loader] No PDF files found in '{pdf_dir}'.")
        return pages

    for pdf_path in pdf_files:
        print(f"[loader] Reading: {pdf_path.name}")
        try:
            reader = PdfReader(str(pdf_path))
            for page_num, page in enumerate(reader.pages, start=1):
                text = page.extract_text() or ""
                text = text.strip()
                if text:
                    pages.append({
                        "content": text,
                        "source": pdf_path.name,
                        "page": page_num,
                    })
        except Exception as exc:
            print(f"[loader] ERROR reading {pdf_path.name}: {exc}")

    print(f"[loader] Total pages extracted: {len(pages)}")
    return pages
