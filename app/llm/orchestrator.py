"""
app/llm/orchestrator.py
Central pipeline: questionnaire → query → RAG → tools → LLM → structured report.
"""
from __future__ import annotations
from typing import List, Dict, Any, Tuple

from app.questionnaire.schema import QuestionnaireResponse
from app.query_builder.builder import build_query
from app.retrieval.retriever import retrieve
from app.tools.news_api import NewsAPITool
from app.tools.market_api import MarketAPITool
from app.tools.base import ToolResult
from app.llm.prompt_template import build_prompt
from app.llm.llm_client import generate_json


# Register all available tools here
_TOOLS = [NewsAPITool(), MarketAPITool()]


def run_pipeline(
    answers: QuestionnaireResponse,
) -> Tuple[Dict[str, Any], List[str]]:
    """
    Execute the full RAG + Tool + LLM pipeline.

    Returns:
        (report_dict, tools_used_names)

    report_dict has keys: summary, insights, recommendations, action_plan
    """
    # 1. Build semantic query from questionnaire
    query = build_query(answers)
    print(f"[orchestrator] Query: {query[:120]}...")

    # 2. Retrieve relevant chunks from FAISS
    try:
        rag_chunks = retrieve(query)
        print(f"[orchestrator] Retrieved {len(rag_chunks)} chunks.")
    except FileNotFoundError:
        print("[orchestrator] WARNING: FAISS index not found. Proceeding without RAG context.")
        rag_chunks = []

    # 3. Run tools (rule-based triggering)
    tool_summaries: List[str] = []
    tools_used: List[str] = []

    for tool in _TOOLS:
        if tool.should_run(query):
            print(f"[orchestrator] Running tool: {tool.name}")
            result: ToolResult = tool.run(query)
            if result.success:
                tool_summaries.append(result.summary)
                tools_used.append(tool.name)
            else:
                print(f"[orchestrator] Tool '{tool.name}' failed: {result.error}")

    # 4. Build prompt and call LLM
    prompt = build_prompt(answers, rag_chunks, tool_summaries)
    print("[orchestrator] Sending prompt to LLM ...")
    report = generate_json(prompt)

    # 5. Ensure required keys exist (safety net)
    for key in ("summary", "insights", "recommendations", "action_plan"):
        if key not in report:
            report[key] = [] if key != "summary" else "Not available."

    return report, tools_used
