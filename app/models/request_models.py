"""
app/models/request_models.py — Pydantic request models for API endpoints
"""
from __future__ import annotations
from typing import Optional
from pydantic import BaseModel
from app.questionnaire.schema import QuestionnaireResponse


class GenerateRequest(BaseModel):
    questionnaire: QuestionnaireResponse


class IngestRequest(BaseModel):
    """Optional override — defaults from config are usually sufficient."""
    pdf_dir: Optional[str] = None
