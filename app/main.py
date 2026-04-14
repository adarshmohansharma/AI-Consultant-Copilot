"""
app/main.py
FastAPI application — 3 endpoints:
  GET  /questions  → returns the questionnaire JSON schema
  POST /ingest     → runs the PDF ingestion pipeline
  POST /generate   → full RAG + tools + LLM → PDF report
"""
from __future__ import annotations
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse, FileResponse

from app.questionnaire.questions import QUESTIONNAIRE_SCHEMA
from app.models.request_models import GenerateRequest, IngestRequest
from app.models.response_models import IngestResponse, GenerateResponse, ConsultingReport
from app.llm.orchestrator import run_pipeline
from app.output.pdf_generator import generate_pdf

app = FastAPI(
    title="AI Consultant Copilot",
    description=(
        "RAG-powered consulting report generator using an LLM, FAISS, "
        "and live API tool calling."
    ),
    version="1.0.0",
)


# ── Health ─────────────────────────────────────────────────────────────────────
@app.get("/", tags=["Health"])
async def root():
    return {"status": "ok", "service": "AI Consultant Copilot"}


# ── Questionnaire ──────────────────────────────────────────────────────────────
@app.get("/questions", tags=["Questionnaire"])
async def get_questions():
    """Return the full questionnaire JSON schema."""
    return JSONResponse(content=QUESTIONNAIRE_SCHEMA)


# ── Ingest ────────────────────────────────────────────────────────────────────
@app.post("/ingest", response_model=IngestResponse, tags=["Ingestion"])
async def ingest(request: IngestRequest = None):
    """
    Trigger the PDF ingestion pipeline.
    Loads all PDFs from data/raw_pdfs/, chunks, embeds, and saves a FAISS index.
    """
    try:
        from app.ingestion.loader import load_pdfs
        from app.ingestion.chunking import chunk_pages
        from app.ingestion.embedding import embed_chunks
        from app.ingestion.indexer import build_and_save_index
        from app import config

        pdf_dir = Path(request.pdf_dir) if (request and request.pdf_dir) else None
        pages = load_pdfs(pdf_dir)

        if not pages:
            return IngestResponse(
                status="warning",
                chunks_indexed=0,
                message="No PDFs found. Add PDF files to data/raw_pdfs/ and retry.",
            )

        chunks = chunk_pages(pages)
        embeddings, metadata = embed_chunks(chunks)
        build_and_save_index(embeddings, metadata)

        return IngestResponse(
            status="success",
            chunks_indexed=len(metadata),
            message=f"Successfully indexed {len(metadata)} chunks from {len(set(c['source'] for c in metadata))} PDF(s).",
        )

    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(exc)}")


# ── Generate ──────────────────────────────────────────────────────────────────
@app.post("/generate", response_model=GenerateResponse, tags=["Report"])
async def generate(request: GenerateRequest):
    """
    Full pipeline:
      1. Build semantic query from questionnaire
      2. Retrieve relevant chunks from FAISS (RAG)
      3. Trigger live API tools (News, Market)
      4. Call LLM to generate structured report
      5. Export report as PDF
    """
    try:
        report_dict, tools_used = run_pipeline(request.questionnaire)

        # Generate PDF
        ci = request.questionnaire.company_info
        pdf_path = generate_pdf(
            report=report_dict,
            client_name=ci.industry,
            industry=ci.business_model,
        )

        return GenerateResponse(
            status="success",
            report=ConsultingReport(**{
                "summary": report_dict.get("summary", "Not available."),
                "insights": report_dict.get("insights", []),
                "recommendations": report_dict.get("recommendations", []),
                "action_plan": report_dict.get("action_plan", []),
            }),
            pdf_path=pdf_path,
            tools_used=tools_used,
        )

    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(exc)}")


# ── Download PDF ──────────────────────────────────────────────────────────────
@app.get("/download/{filename}", tags=["Report"])
async def download_pdf(filename: str):
    """Download a generated PDF report by filename."""
    from app import config
    file_path = config.OUTPUT_DIR / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found.")
    return FileResponse(str(file_path), media_type="application/pdf", filename=filename)
