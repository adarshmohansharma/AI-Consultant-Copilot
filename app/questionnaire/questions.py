"""
app/questionnaire/questions.py
Full JSON Schema definition for the AI Consultant Copilot intake questionnaire.
"""

QUESTIONNAIRE_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "AI Consultant Copilot Questionnaire",
    "type": "object",
    "required": [
        "company_info",
        "problem_definition",
        "data_and_systems",
        "goals_and_constraints",
        "ai_readiness",
    ],
    "properties": {
        "company_info": {
            "type": "object",
            "required": ["industry", "business_model", "company_size"],
            "properties": {
                "industry": {"type": "string", "minLength": 2},
                "business_model": {
                    "type": "string",
                    "enum": ["SaaS", "E-commerce", "FinTech", "Healthcare", "EdTech", "Other"],
                },
                "company_size": {
                    "type": "object",
                    "required": ["category"],
                    "properties": {
                        "category": {
                            "type": "string",
                            "enum": ["Startup", "SMB", "Enterprise"],
                        },
                        "employee_count": {"type": "integer", "minimum": 1},
                    },
                },
            },
        },
        "problem_definition": {
            "type": "object",
            "required": ["primary_problem", "business_function", "challenges"],
            "properties": {
                "primary_problem": {"type": "string", "minLength": 10},
                "business_function": {
                    "type": "string",
                    "enum": [
                        "Sales",
                        "Operations",
                        "Customer Success",
                        "Engineering",
                        "Finance",
                        "Marketing",
                        "Other",
                    ],
                },
                "challenges": {
                    "type": "array",
                    "items": {"type": "string"},
                    "minItems": 1,
                },
            },
        },
        "data_and_systems": {
            "type": "object",
            "required": ["data_types", "tools_platforms"],
            "properties": {
                "data_types": {
                    "type": "array",
                    "items": {
                        "type": "string",
                        "enum": [
                            "Structured Database",
                            "Unstructured PDFs",
                            "Logs",
                            "CRM Data",
                            "Spreadsheets",
                            "APIs",
                            "Other",
                        ],
                    },
                    "minItems": 1,
                },
                "tools_platforms": {
                    "type": "array",
                    "items": {"type": "string"},
                },
            },
        },
        "goals_and_constraints": {
            "type": "object",
            "required": ["desired_outcomes", "constraints"],
            "properties": {
                "desired_outcomes": {
                    "type": "array",
                    "items": {"type": "string"},
                    "minItems": 1,
                },
                "constraints": {
                    "type": "object",
                    "properties": {
                        "budget": {
                            "type": "string",
                            "enum": ["Low", "Medium", "High", "Not Defined"],
                        },
                        "timeline": {"type": "string"},
                        "compliance_requirements": {
                            "type": "array",
                            "items": {"type": "string"},
                        },
                        "technical_limitations": {
                            "type": "array",
                            "items": {"type": "string"},
                        },
                    },
                },
            },
        },
        "ai_readiness": {
            "type": "object",
            "required": ["automation_level"],
            "properties": {
                "automation_level": {
                    "type": "string",
                    "enum": [
                        "Low - Insights Only",
                        "Medium - Recommendations",
                        "High - Full Automation",
                    ],
                },
                "additional_notes": {"type": "string"},
            },
        },
        "metadata": {
            "type": "object",
            "properties": {
                "user_id": {"type": "string"},
                "timestamp": {"type": "string", "format": "date-time"},
                "session_id": {"type": "string"},
            },
        },
    },
}
