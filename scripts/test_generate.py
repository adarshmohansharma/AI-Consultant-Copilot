import requests
import json
import warnings
warnings.filterwarnings('ignore')

payload = {
    "questionnaire": {
      "company_info": {
        "industry": "Financial Services",
        "business_model": "FinTech",
        "company_size": {
          "category": "Enterprise",
          "employee_count": 5000
        }
      },
      "problem_definition": {
        "primary_problem": "High manual processing costs due to legacy systems and lack of automation in loan origination",
        "business_function": "Operations",
        "challenges": [
          "Manual document verification taking 3-5 days"
        ]
      },
      "data_and_systems": {
        "data_types": ["Structured Database"],
        "tools_platforms": ["Salesforce"]
      },
      "goals_and_constraints": {
        "desired_outcomes": [
          "Reduce loan processing time from 5 days to 24 hours"
        ],
        "constraints": {
          "budget": "High"
        }
      },
      "ai_readiness": {
        "automation_level": "High - Full Automation"
      }
    }
}

try:
    r = requests.post('http://127.0.0.1:8000/generate', json=payload, timeout=60)
    print("Status code:", r.status_code)
    print("Response:", r.json())
except Exception as e:
    print("Error:", e)
