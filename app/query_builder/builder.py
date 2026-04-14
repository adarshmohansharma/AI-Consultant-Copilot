"""
app/query_builder/builder.py
Convert structured questionnaire answers into a semantic query string for RAG retrieval.
"""
from __future__ import annotations
from app.questionnaire.schema import QuestionnaireResponse


def build_query(answers: QuestionnaireResponse) -> str:
    """
    Synthesise a focused semantic query from the questionnaire response.

    Example output:
      "AI automation strategies for an Enterprise FinTech company to resolve
       high manual processing costs in the Finance function, with structured
       database and CRM data, targeting cost reduction with a Medium budget
       and 6-month timeline."
    """
    ci = answers.company_info
    pd = answers.problem_definition
    ds = answers.data_and_systems
    gc = answers.goals_and_constraints
    ar = answers.ai_readiness

    outcomes = ", ".join(gc.desired_outcomes) if gc.desired_outcomes else "business improvement"
    challenges = "; ".join(pd.challenges) if pd.challenges else "operational challenges"
    data_types = ", ".join(ds.data_types) if ds.data_types else "various data sources"
    tools = ", ".join(ds.tools_platforms) if ds.tools_platforms else "existing tools"
    budget = gc.constraints.budget or "unspecified"
    timeline = gc.constraints.timeline or "flexible timeline"
    compliance = (
        ", ".join(gc.constraints.compliance_requirements)
        if gc.constraints.compliance_requirements
        else "standard compliance"
    )
    size_label = ci.company_size.category
    if ci.company_size.employee_count:
        size_label += f" ({ci.company_size.employee_count} employees)"

    query = (
        f"AI and digital transformation strategies for a {size_label} "
        f"{ci.business_model} company in the {ci.industry} industry. "
        f"Primary problem: {pd.primary_problem}. "
        f"Business function impacted: {pd.business_function}. "
        f"Key challenges: {challenges}. "
        f"Available data: {data_types}. Current tools: {tools}. "
        f"Desired outcomes: {outcomes}. "
        f"Budget: {budget}. Timeline: {timeline}. "
        f"Compliance requirements: {compliance}. "
        f"AI automation preference: {ar.automation_level}."
    )
    if ar.additional_notes:
        query += f" Additional context: {ar.additional_notes}"

    return query
