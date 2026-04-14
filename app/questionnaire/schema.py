"""
app/questionnaire/schema.py
Pydantic v2 models mirroring the full questionnaire JSON schema.
"""
from __future__ import annotations
from typing import List, Optional
from pydantic import BaseModel, Field, field_validator
from datetime import datetime


# ── Nested models ─────────────────────────────────────────────────────────────

class CompanySize(BaseModel):
    category: str = Field(..., pattern="^(Startup|SMB|Enterprise)$")
    employee_count: Optional[int] = Field(None, ge=1)


class CompanyInfo(BaseModel):
    industry: str = Field(..., min_length=2)
    business_model: str = Field(
        ...,
        pattern="^(SaaS|E-commerce|FinTech|Healthcare|EdTech|Other)$",
    )
    company_size: CompanySize


class ProblemDefinition(BaseModel):
    primary_problem: str = Field(..., min_length=10)
    business_function: str = Field(
        ...,
        pattern="^(Sales|Operations|Customer Success|Engineering|Finance|Marketing|Other)$",
    )
    challenges: List[str] = Field(..., min_length=1)

    @field_validator("challenges")
    @classmethod
    def at_least_one_challenge(cls, v: List[str]) -> List[str]:
        if not v:
            raise ValueError("At least one challenge must be provided.")
        return v


class DataAndSystems(BaseModel):
    data_types: List[str] = Field(..., min_length=1)
    tools_platforms: List[str] = []

    @field_validator("data_types")
    @classmethod
    def valid_data_types(cls, v: List[str]) -> List[str]:
        allowed = {
            "Structured Database",
            "Unstructured PDFs",
            "Logs",
            "CRM Data",
            "Spreadsheets",
            "APIs",
            "Other",
        }
        for item in v:
            if item not in allowed:
                raise ValueError(f"'{item}' is not a valid data type. Choose from {allowed}")
        return v


class Constraints(BaseModel):
    budget: Optional[str] = Field(None, pattern="^(Low|Medium|High|Not Defined)$")
    timeline: Optional[str] = None
    compliance_requirements: List[str] = []
    technical_limitations: List[str] = []


class GoalsAndConstraints(BaseModel):
    desired_outcomes: List[str] = Field(..., min_length=1)
    constraints: Constraints = Field(default_factory=Constraints)

    @field_validator("desired_outcomes")
    @classmethod
    def at_least_one_outcome(cls, v: List[str]) -> List[str]:
        if not v:
            raise ValueError("At least one desired outcome must be provided.")
        return v


class AiReadiness(BaseModel):
    automation_level: str = Field(
        ...,
        pattern="^(Low - Insights Only|Medium - Recommendations|High - Full Automation)$",
    )
    additional_notes: Optional[str] = None


class Metadata(BaseModel):
    user_id: Optional[str] = None
    timestamp: Optional[datetime] = None
    session_id: Optional[str] = None


# ── Root model ────────────────────────────────────────────────────────────────

class QuestionnaireResponse(BaseModel):
    company_info: CompanyInfo
    problem_definition: ProblemDefinition
    data_and_systems: DataAndSystems
    goals_and_constraints: GoalsAndConstraints
    ai_readiness: AiReadiness
    metadata: Optional[Metadata] = None
