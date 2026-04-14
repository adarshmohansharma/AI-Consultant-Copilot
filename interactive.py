import os
import sys
from pathlib import Path

# Add project root to sys path so we can import 'app' modules directly
sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.questionnaire.schema import (
    QuestionnaireResponse,
    CompanyInfo,
    CompanySize,
    ProblemDefinition,
    DataAndSystems,
    GoalsAndConstraints,
    Constraints,
    AiReadiness,
)
from app.questionnaire.static_questions import INTAKE_QUESTIONS
from app.llm.orchestrator import run_pipeline
from app.output.pdf_generator import generate_pdf

def prompt_single(q_dict: dict) -> str:
    """Prompts for a single string or an enum choice."""
    prompt = q_dict["text"]
    options = q_dict.get("options")
    
    if options:
        print(f"\n{prompt}")
        for i, opt in enumerate(options, 1):
            print(f"  {i}. {opt}")
        while True:
            choice = input(f"Select [1-{len(options)}]: ")
            if choice.isdigit() and 1 <= int(choice) <= len(options):
                return options[int(choice)-1]
            print("  [!] Invalid selection.")
    else:
        while True:
            ans = input(f"\n{prompt}\n> ").strip()
            if ans:
                return ans
            print("  [!] This field cannot be empty.")

def prompt_list(q_dict: dict) -> list[str]:
    """Prompts for a comma-separated list of items."""
    prompt = q_dict["text"]
    options = q_dict.get("options")
    
    print(f"\n{prompt}")
    if options:
        print("(Valid options available below. Enter comma-separated values)")
        for opt in options:
            print(f"  - {opt}")
    else:
        print("(Enter comma-separated values. e.g. Item1, Item2)")
        
    while True:
        ans = input("> ").strip()
        if ans:
            items = [x.strip() for x in ans.split(",") if x.strip()]
            if items:
                if options:
                    # Enforce strict enum matching for lists if options exist
                    enforced = []
                    for item in items:
                        match = next((v for v in options if v.lower() == item.lower()), "Other")
                        enforced.append(match)
                    return enforced
                return items
        print("  [!] Please provide at least one item.")


def main():
    print("======================================================")
    print("   🚀 AI Consultant Copilot - Intake Framework")
    print("======================================================\n")
    print("Please answer the following 10 strategic questions to generate your report.")

    answers = {}

    # Iterate over the 10 static questions
    for q_id, q_data in INTAKE_QUESTIONS.items():
        key = q_data["key"]
        
        # Need list parsing for these keys
        is_list = key in ["challenges", "data_types", "tools_platforms", "desired_outcomes"]
        
        if is_list:
            answers[key] = prompt_list(q_data)
        elif key == "employee_count":
            # Special case for integer validation
            while True:
                try:
                    ans = prompt_single(q_data)
                    emp_count = int(ans)
                    if emp_count < 1:
                        raise ValueError
                    answers[key] = emp_count
                    
                    # Auto-calculate the company size category
                    if emp_count < 50:
                        answers["company_category"] = "Startup"
                    elif emp_count < 1000:
                        answers["company_category"] = "SMB"
                    else:
                        answers["company_category"] = "Enterprise"
                    break
                except ValueError:
                    print("  [!] Please enter a valid positive number.")
        else:
            answers[key] = prompt_single(q_data)

    # Automatically set budget to Not Defined as we compressed it out for 10 questions
    answers["budget"] = "Not Defined"

    # Assemble the final Pydantic request object
    try:
        q_resp = QuestionnaireResponse(
            company_info=CompanyInfo(
                industry=answers["industry"],
                business_model=answers["business_model"],
                company_size=CompanySize(
                    category=answers["company_category"], 
                    employee_count=answers["employee_count"]
                )
            ),
            problem_definition=ProblemDefinition(
                primary_problem=answers["primary_problem"],
                business_function=answers["business_function"],
                challenges=answers["challenges"]
            ),
            data_and_systems=DataAndSystems(
                data_types=answers["data_types"], 
                tools_platforms=answers["tools_platforms"]
            ),
            goals_and_constraints=GoalsAndConstraints(
                desired_outcomes=answers["desired_outcomes"],
                constraints=Constraints(budget=answers["budget"])
            ),
            ai_readiness=AiReadiness(
                automation_level=answers["automation_level"]
            )
        )
    except Exception as e:
        print("\n[!] Failed to validate questionnaire inputs internally:")
        print(e)
        return

    print("\n======================================================")
    print("   [Step 1] Ingesting Knowledge Base (PDFs)")
    print("======================================================")
    
    try:
        from app.ingestion.loader import load_pdfs
        from app.ingestion.chunking import chunk_pages
        from app.ingestion.embedding import embed_chunks
        from app.ingestion.indexer import build_and_save_index
        
        pages = load_pdfs()
        if pages:
            print(f"→ Found {len(pages)} pages across PDFs. Chunking & Indexing locally...")
            chunks = chunk_pages(pages)
            embeddings, metadata = embed_chunks(chunks)
            build_and_save_index(embeddings, metadata)
            print(f"→ FAISS Vector DB successfully built with {len(metadata)} context chunks.")
        else:
            print("→ No PDFs found in 'data/raw_pdfs'. Proceeding with general knowledge & Live APIs.")
    except Exception as e:
        print(f"⚠️ Ingestion Warning: {e}")

    print("\n======================================================")
    print("   [Step 2] Architecting Strategic Report (LLM)")
    print("======================================================")
    
    try:
        print("→ Triggering external Tools (Market/News APIs) if applicable...")
        report_dict, tools_used = run_pipeline(q_resp)
        
        print("→ Formatting professional PDF...")
        pdf_path = generate_pdf(
            report=report_dict,
            client_name=answers["industry"],
            industry=answers["business_model"],
        )
        print(f"\n🎉 DONE! Your comprehensive AI Consulting Report is ready.")
        print(f"👉 Open your folder to view: {pdf_path}")
        print(f"🛠️  Live Plugins Used: {', '.join(tools_used) if tools_used else 'None'}\n")
    except Exception as e:
        print(f"\n❌ FATAL ERROR during report generation: {e}")

if __name__ == "__main__":
    main()
