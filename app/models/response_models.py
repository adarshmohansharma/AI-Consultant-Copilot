"""
app/models/response_models.py — Pydantic response models for API endpoints
"""
from __future__ import annotations
from typing import Any, Dict, List, Optional
from pydantic import BaseModel


class IngestResponse(BaseModel):
    status: str
    chunks_indexed: int
    message: str


class ConsultingReport(BaseModel):
    summary: str
    insights: List[str]
    recommendations: List[str]
    action_plan: List[str]


class GenerateResponse(BaseModel):
    status: str
    report: ConsultingReport
    pdf_path: Optional[str] = None
    tools_used: List[str] = []
