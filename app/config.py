"""
app/config.py — Centralised settings loaded from .env
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root (two levels up from this file)
_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(_ROOT / ".env")


def _require(key: str) -> str:
    value = os.getenv(key)
    if not value:
        raise EnvironmentError(
            f"Missing required environment variable '{key}'. "
            f"Please set it in your .env file."
        )
    return value


# ── API Keys ────────────────────────────────────────────────────────────────
LLM_API_KEY: str = _require("LLM_API_KEY")
NEWS_API_KEY: str = os.getenv("NEWS_API_KEY", "")
MARKET_API_KEY: str = os.getenv("MARKET_API_KEY", "")

# ── File Paths ───────────────────────────────────────────────────────────────
RAW_PDFS_DIR: Path = _ROOT / os.getenv("RAW_PDFS_DIR", "data/raw_pdfs")
VECTOR_STORE_DIR: Path = _ROOT / os.getenv("VECTOR_STORE_DIR", "data/vector_store")
OUTPUT_DIR: Path = _ROOT / os.getenv("OUTPUT_DIR", "output")

# Ensure directories exist at startup
for _d in (RAW_PDFS_DIR, VECTOR_STORE_DIR, OUTPUT_DIR):
    _d.mkdir(parents=True, exist_ok=True)

# ── RAG Settings ─────────────────────────────────────────────────────────────
CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "600"))
CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "100"))
TOP_K_RESULTS: int = int(os.getenv("TOP_K_RESULTS", "5"))

# ── LLM Settings ─────────────────────────────────────────────────────────────
LLM_MODEL: str = os.getenv("LLM_MODEL", "gemini-2.5-flash")
EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")

# OpenAI-compatible base URL — change this to point at a different provider
LLM_BASE_URL: str = os.getenv(
    "LLM_BASE_URL",
    "https://generativelanguage.googleapis.com/v1beta/openai/",
)

# Paths for FAISS artefacts
FAISS_INDEX_PATH: Path = VECTOR_STORE_DIR / "index.faiss"
FAISS_METADATA_PATH: Path = VECTOR_STORE_DIR / "metadata.json"
