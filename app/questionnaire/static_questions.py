"""
app/questionnaire/static_questions.py
A static repository of exactly 10 consulting questions asked to the user.
"""

INTAKE_QUESTIONS = {
    "q1": {
        "key": "industry",
        "text": "1. What is your specific industry? (e.g. Healthcare, Investment Banking)",
    },
    "q2": {
        "key": "business_model",
        "text": "2. Select your primary Business Model:",
        "options": ["SaaS", "E-commerce", "FinTech", "Healthcare", "EdTech", "Other"]
    },
    "q3": {
        "key": "employee_count",
        "text": "3. How many employees are currently in your organization? (Enter a number)",
    },
    "q4": {
        "key": "primary_problem",
        "text": "4. Describe the main operational bottleneck or problem you wish to solve with AI:",
    },
    "q5": {
        "key": "business_function",
        "text": "5. Which business function is most heavily affected by this bottleneck?",
        "options": ["Sales", "Operations", "Customer Success", "Engineering", "Finance", "Marketing", "Other"]
    },
    "q6": {
        "key": "challenges",
        "text": "6. List the specific negative impacts this problem causes (comma-separated):",
    },
    "q7": {
        "key": "data_types",
        "text": "7. What types of data do you have available for AI processing?",
        "options": ["Structured Database", "Unstructured PDFs", "Logs", "CRM Data", "Spreadsheets", "APIs", "Other"]
    },
    "q8": {
        "key": "tools_platforms",
        "text": "8. What software platforms or tools are currently in your tech stack? (comma-separated, e.g. Salesforce, AWS)",
    },
    "q9": {
        "key": "desired_outcomes",
        "text": "9. What are your specific business goals for this AI transformation? (comma-separated)",
    },
    "q10": {
        "key": "automation_level",
        "text": "10. What level of AI autonomy and integration are you comfortable with?",
        "options": ["Low - Insights Only", "Medium - Recommendations", "High - Full Automation"]
    }
}
