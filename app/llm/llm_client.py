"""
app/llm/llm_client.py

LLM client using the OpenAI Python SDK (openai>=1.30) pointed at Google's
OpenAI-compatible endpoint. The same LLM_API_KEY and model name are used —
no OpenAI account or credits required.

Google's compatibility base URL:
  https://generativelanguage.googleapis.com/v1beta/openai/

Docs: https://ai.google.dev/gemini-api/docs/openai
"""
from __future__ import annotations
import json
import re
from typing import Any, Dict

from openai import OpenAI

from app import config

# ── Client — instantiated once, reused for every call ────────────────────────
# `base_url` redirects the SDK to Google's servers.
# `api_key`  is your LLM_API_KEY — not an OpenAI key.
_client = OpenAI(
    api_key=config.LLM_API_KEY,
    base_url=config.LLM_BASE_URL,
)

# ── Generation parameters ─────────────────────────────────────────────────────
_TEMPERATURE = 0.3        # Low = deterministic / factual (good for reports)
_TOP_P = 0.9
_MAX_TOKENS = 4096


def generate_text(prompt: str) -> str:
    """
    Send a plain-text prompt via the OpenAI Chat Completions API
    and return the assistant's reply as a string.

    Maps to:  POST /v1/chat/completions
    Role flow: system (empty) → user (prompt) → assistant reply
    """
    response = _client.chat.completions.create(
        model=config.LLM_MODEL,
        temperature=_TEMPERATURE,
        top_p=_TOP_P,
        max_tokens=_MAX_TOKENS,
        messages=[
            {"role": "user", "content": prompt},
        ],
    )
    # response.choices[0].message.content holds the text
    return response.choices[0].message.content or ""


def generate_json(prompt: str) -> Dict[str, Any]:
    """
    Send a prompt that instructs the model to return a JSON object.
    Parses the response and returns a Python dict.

    Strategy:
      1. Ask the model with response_format={"type":"json_object"} so it
         tries to return pure JSON without markdown fences.
      2. If the model still wraps it in ```json ... ```, strip the fences.
      3. Fall back to regex extraction if json.loads still fails.
      4. Return a structured error dict rather than raising an exception.
    """
    response = _client.chat.completions.create(
        model=config.LLM_MODEL,
        temperature=_TEMPERATURE,
        top_p=_TOP_P,
        max_tokens=_MAX_TOKENS,
        # Instructs the model to output a valid JSON object only.
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a JSON-only responder. "
                    "Output a single valid JSON object with no extra text."
                ),
            },
            {"role": "user", "content": prompt},
        ],
    )

    raw: str = (response.choices[0].message.content or "").strip()

    # ── Strip markdown code fences that some models still add ────────────────
    raw = re.sub(r"^```(?:json)?\s*", "", raw, flags=re.MULTILINE)
    raw = re.sub(r"\s*```$", "", raw, flags=re.MULTILINE)
    raw = raw.strip()

    # ── Parse ─────────────────────────────────────────────────────────────────
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        # Last resort: extract the first {...} block from any surrounding prose
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass

        # Graceful error dict — server stays up, caller logs the issue
        return {
            "summary": "Error parsing LLM response.",
            "insights": [],
            "recommendations": [],
            "action_plan": [],
            "_parse_error": str(exc),
            "_raw_response": raw[:500],
        }
