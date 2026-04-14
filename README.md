# AI Consultant Copilot

> A production-grade consulting report generator powered by **Google Gemini**, **FAISS RAG**, and live API tool calling.

---

## 🏗️ Architecture

```
User Questionnaire (JSON Schema)
        ↓
  Query Builder → Semantic Query
        ↓
  FAISS Retriever (RAG) ← PDF Knowledge Base
        ↓
  Tool Calling (News API + Market API)
        ↓
  Gemini 1.5 Flash LLM
        ↓
  Structured Report (JSON)
        ↓
  PDF Export (ReportLab)
```

---

## ⚡ Quick Start

### 1. Clone / Open the project
```bash
cd ai-consultant-copilot
```

### 2. Create virtual environment
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
Edit `.env` (already created at project root):
```env
LLM_API_KEY=your_llm_api_key_here             # Required — get free at aistudio.google.com
NEWS_API_KEY=your_newsapi_key_here             # Optional — free at newsapi.org
MARKET_API_KEY=your_alpha_vantage_key          # Optional — free at alphavantage.co
```

### 5. Add your PDFs
Place large knowledge base PDFs into:
```
data/raw_pdfs/
```
Supports multiple PDFs (~400 pages each). The system processes all files automatically.

### 6. Ingest PDFs into FAISS
```bash
python scripts/ingest.py
```
This will:
- Extract text from all PDFs page by page
- Split into 600-word overlapping chunks
- Generate embeddings (`all-MiniLM-L6-v2`)
- Save FAISS index to `data/vector_store/`

Optional: override PDF directory:
```bash
python scripts/ingest.py --pdf-dir path/to/my/pdfs
```

### 7. Start the server
```bash
uvicorn app.main:app --reload
```
Server runs at: **http://localhost:8000**

Interactive docs: **http://localhost:8000/docs**

---

## 🌐 API Endpoints

### `GET /questions`
Returns the full questionnaire JSON schema.
```bash
curl http://localhost:8000/questions
```

### `POST /ingest`
Triggers PDF ingestion (runs the same pipeline as `scripts/ingest.py`).
```bash
curl -X POST http://localhost:8000/ingest
```

### `POST /generate`
Full pipeline: questionnaire → RAG → tools → Gemini → PDF.

```bash
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{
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
          "Manual document verification taking 3-5 days",
          "High error rate in data entry",
          "Lack of real-time decisioning"
        ]
      },
      "data_and_systems": {
        "data_types": ["Structured Database", "Unstructured PDFs", "CRM Data"],
        "tools_platforms": ["Salesforce", "Oracle ERP", "Legacy COBOL systems"]
      },
      "goals_and_constraints": {
        "desired_outcomes": [
          "Reduce loan processing time from 5 days to 24 hours",
          "Cut operational costs by 40%",
          "Improve accuracy to 99.5%"
        ],
        "constraints": {
          "budget": "High",
          "timeline": "12 months",
          "compliance_requirements": ["SOX", "GDPR", "Basel III"],
          "technical_limitations": ["Cannot replace core banking system"]
        }
      },
      "ai_readiness": {
        "automation_level": "High - Full Automation",
        "additional_notes": "Board-level approval already obtained for AI transformation initiative"
      },
      "metadata": {
        "user_id": "consultant-001",
        "session_id": "session-abc123"
      }
    }
  }'
```

**Response:**
```json
{
  "status": "success",
  "report": {
    "summary": "...",
    "insights": ["...", "..."],
    "recommendations": ["...", "..."],
    "action_plan": ["Phase 1: ...", "Phase 2: ..."]
  },
  "pdf_path": "output/consulting_report_20250412_123456_abc123.pdf",
  "tools_used": ["news_api", "market_api"]
}
```

### `GET /download/{filename}`
Download a generated PDF:
```bash
curl -O http://localhost:8000/download/consulting_report_20250412_123456_abc123.pdf
```

---

## 📁 Project Structure

```
ai-consultant-copilot/
├── app/
│   ├── main.py                    # FastAPI app & endpoints
│   ├── config.py                  # Settings from .env
│   ├── dependencies.py            # Shared embedding model (cached)
│   ├── questionnaire/
│   │   ├── questions.py           # JSON Schema definition
│   │   └── schema.py              # Pydantic v2 models
│   ├── ingestion/
│   │   ├── loader.py              # PyPDF page extractor
│   │   ├── chunking.py            # Sliding window chunker
│   │   ├── embedding.py           # sentence-transformers encoder
│   │   └── indexer.py             # FAISS index builder/loader
│   ├── retrieval/
│   │   └── retriever.py           # Query → top-K chunks
│   ├── query_builder/
│   │   └── builder.py             # Questionnaire → semantic query
│   ├── tools/
│   │   ├── base.py                # BaseTool + ToolResult
│   │   ├── news_api.py            # NewsAPI tool
│   │   └── market_api.py          # Alpha Vantage / stub tool
│   ├── llm/
│   │   ├── llm_client.py          # LLM API client (OpenAI-compat SDK)
│   │   ├── prompt_template.py     # Strict JSON prompt builder
│   │   └── orchestrator.py        # Full pipeline coordinator
│   ├── output/
│   │   ├── formatter.py           # JSON → clean text
│   │   └── pdf_generator.py       # ReportLab PDF export
│   └── models/
│       ├── request_models.py      # FastAPI request schemas
│       └── response_models.py     # FastAPI response schemas
├── data/
│   ├── raw_pdfs/                  # ← Place your PDFs here
│   └── vector_store/              # FAISS index (auto-generated)
├── scripts/
│   └── ingest.py                  # CLI ingestion script
├── output/                        # Generated PDF reports
├── .env                           # API keys & settings
├── requirements.txt
└── README.md
```

---

## 🔧 Configuration Reference

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `LLM_API_KEY` | ✅ Yes | — | Get free at [aistudio.google.com](https://aistudio.google.com) |
| `NEWS_API_KEY` | Optional | — | Get free at [newsapi.org](https://newsapi.org) |
| `MARKET_API_KEY` | Optional | — | Get free at [alphavantage.co](https://www.alphavantage.co) |
| `CHUNK_SIZE` | No | 600 | Words per chunk |
| `CHUNK_OVERLAP` | No | 100 | Overlap between chunks |
| `TOP_K_RESULTS` | No | 5 | RAG results to retrieve |
| `LLM_MODEL` | No | `gemini-2.5-flash` | LLM model name |
| `LLM_BASE_URL` | No | Google compat URL | OpenAI-compat endpoint to use |
| `EMBEDDING_MODEL` | No | `all-MiniLM-L6-v2` | Sentence transformer model |

---

## 🧠 Questionnaire Schema

The questionnaire follows a strict JSON schema with 6 sections. Call `GET /questions` to retrieve it. The schema enforces:
- **company_info**: industry, business_model (enum), company_size
- **problem_definition**: primary_problem, business_function (enum), challenges (array)
- **data_and_systems**: data_types (enum array), tools_platforms
- **goals_and_constraints**: desired_outcomes, constraints (budget/timeline/compliance)
- **ai_readiness**: automation_level (enum), additional_notes
- **metadata**: user_id, timestamp, session_id (all optional)

---

## 🔑 Getting API Keys

| Service | URL | Free Tier | Used For |
|---------|-----|-----------|----------|
| Google Gemini | [aistudio.google.com](https://aistudio.google.com) | Yes (generous) | LLM generation |
| NewsAPI | [newsapi.org/register](https://newsapi.org/register) | 100 req/day | Latest news context |
| Alpha Vantage | [alphavantage.co/support](https://www.alphavantage.co/support/#api-key) | 25 req/day | Market intelligence |

> The system works fully without `NEWS_API_KEY` and `MARKET_API_KEY` — it uses smart stubs as fallback.

---

## 🧪 Testing

Run a quick validation after setup:
```bash
# 1. Check server health
curl http://localhost:8000/

# 2. Get questionnaire
curl http://localhost:8000/questions | python -m json.tool

# 3. Trigger ingestion
curl -X POST http://localhost:8000/ingest
```

---

*Generated by AI Consultant Copilot v1.0.0*
