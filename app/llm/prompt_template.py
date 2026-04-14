"""
app/llm/prompt_template.py
Build the final prompt sent to the LLM.

The prompt strictly enforces a JSON-only response with 4 sections.
"""
from __future__ import annotations
from typing import List, Dict, Any

from app.questionnaire.schema import QuestionnaireResponse


_SYSTEM_INSTRUCTION = """You are a world-class AI strategy consultant.
Your task is to analyse the client's situation and produce a structured consulting report.

CRITICAL RULES:
1. Respond ONLY with a valid JSON object — no prose, no markdown, no explanation.
2. Use ONLY the information provided in the context sections below.
3. If the data is insufficient, write exactly "Not available" for that field.
4. Do NOT hallucinate facts, statistics, or company names.
5. Every insight, recommendation, and action step must be specific and actionable."""

_JSON_SCHEMA = """{
  "summary": "<2–3 sentence executive summary of the client situation and opportunity>",
  "insights": [
    "<specific insight 1 derived from the documents and context>",
    "<specific insight 2>",
    "<specific insight 3>",
    "<specific insight 4>",
    "<specific insight 5>"
  ],
  "recommendations": [
    "<concrete recommendation 1>",
    "<concrete recommendation 2>",
    "<concrete recommendation 3>",
    "<concrete recommendation 4>"
  ],
  "action_plan": [
    "<Phase 1 — immediate action with timeline>",
    "<Phase 2 — short-term action with timeline>",
    "<Phase 3 — medium-term action with timeline>",
    "<Phase 4 — long-term vision>"
  ]
}"""


def build_prompt(
    answers: QuestionnaireResponse,
    rag_chunks: List[Dict[str, Any]],
    tool_summaries: List[str],
) -> str:
    """
    Assemble the final LLM prompt from:
      - System instruction
      - Client questionnaire answers
      - RAG-retrieved document chunks
      - Tool calling outputs (news / market)
    """
    # ── Section 1: Client Profile ─────────────────────────────────────────────
    ci = answers.company_info
    pd = answers.problem_definition
    ds = answers.data_and_systems
    gc = answers.goals_and_constraints
    ar = answers.ai_readiness

    client_profile = f"""
COMPANY: {ci.industry} | {ci.business_model} | {ci.company_size.category}
  Employee count: {ci.company_size.employee_count or 'Not provided'}

PROBLEM:
  Primary issue: {pd.primary_problem}
  Business function: {pd.business_function}
  Challenges: {'; '.join(pd.challenges)}

DATA & SYSTEMS:
  Data types: {', '.join(ds.data_types)}
  Current tools: {', '.join(ds.tools_platforms) or 'Not specified'}

GOALS & CONSTRAINTS:
  Desired outcomes: {'; '.join(gc.desired_outcomes)}
  Budget: {gc.constraints.budget or 'Not defined'}
  Timeline: {gc.constraints.timeline or 'Not specified'}
  Compliance: {', '.join(gc.constraints.compliance_requirements) or 'Standard'}
  Technical limitations: {', '.join(gc.constraints.technical_limitations) or 'None stated'}

AI READINESS: {ar.automation_level}
{f'Additional notes: {ar.additional_notes}' if ar.additional_notes else ''}
""".strip()

    # ── Section 2: Document Context (RAG) ──────────────────────────────────────
    if rag_chunks:
        doc_lines = []
        for i, chunk in enumerate(rag_chunks, 1):
            src = f"{chunk['source']} (p.{chunk['page']})"
            doc_lines.append(f"[{i}] Source: {src}\n{chunk['content'][:600]}")
        doc_context = "\n\n".join(doc_lines)
    else:
        doc_context = "No document context available."

    # ── Section 3: Live Data from Tools ───────────────────────────────────────
    live_data = "\n\n".join(tool_summaries) if tool_summaries else "No live data retrieved."

    # ── Assemble ──────────────────────────────────────────────────────────────
    prompt = f"""{_SYSTEM_INSTRUCTION}

--- CLIENT PROFILE ---
{client_profile}

--- KNOWLEDGE BASE CONTEXT (from internal documents) ---
{doc_context}

--- LIVE MARKET & NEWS INTELLIGENCE ---
{live_data}

--- REQUIRED OUTPUT FORMAT ---
Return EXACTLY this JSON structure (no additional keys):
{_JSON_SCHEMA}

Your JSON response:"""

    return prompt
