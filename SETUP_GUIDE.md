# 🚀 Local Setup Guide — AI Consultant Copilot

> **Who is this for?** A complete beginner who just forked/cloned this project from GitHub and wants to get it running on their own machine. You only need basic Python knowledge.

---

## 📋 Table of Contents

1. [Prerequisites — What You Need Installed](#1-prerequisites)
2. [Step 1 — Clone the Project](#2-step-1--clone-the-project)
3. [Step 2 — Create a Virtual Environment](#3-step-2--create-a-virtual-environment)
4. [Step 3 — Install All Dependencies](#4-step-3--install-all-dependencies)
5. [Step 4 — Get Your API Keys](#5-step-4--get-your-api-keys)
6. [Step 5 — Set Up the .env File](#6-step-5--set-up-the-env-file)
7. [Step 6 — Add Your PDF Knowledge Base](#7-step-6--add-your-pdf-knowledge-base)
8. [Step 7 — Ingest the PDFs into the Database](#8-step-7--ingest-the-pdfs-into-the-database)
9. [Step 8 — Start the Server](#9-step-8--start-the-server)
10. [Step 9 — Test the API](#10-step-9--test-the-api)
11. [Troubleshooting Common Errors](#11-troubleshooting-common-errors)
12. [Understanding the Enum Fields (Valid Input Values)](#12-understanding-the-enum-fields-valid-input-values)

---

## 1. Prerequisites
<a id="1-prerequisites"></a>

Before anything else, make sure you have these installed on your machine:

| Tool | Why You Need It | How to Check | Download |
|------|-----------------|--------------|----------|
| **Python 3.13+** | Runs all the code | `python --version` | [python.org](https://www.python.org/downloads/) |
| **Git** | Clone the project | `git --version` | [git-scm.com](https://git-scm.com/) |
| **pip** | Install libraries | `pip --version` | Comes bundled with Python |

> **Windows Tip:** After installing Python, make sure you checked "Add Python to PATH" during installation. If not, re-run the installer.

---

## 2. Step 1 — Clone the Project
<a id="2-step-1--clone-the-project"></a>

Open a terminal (PowerShell on Windows, Terminal on Mac/Linux) and run:

```bash
git clone https://github.com/YOUR_USERNAME/ai-consultant-copilot.git
cd ai-consultant-copilot
```

> 💡 Replace `YOUR_USERNAME` with the actual GitHub username where the repo lives.

After this, you should see a folder called `ai-consultant-copilot`. All following commands must be run **from inside this folder**.

---

## 3. Step 2 — Create a Virtual Environment
<a id="3-step-2--create-a-virtual-environment"></a>

A **virtual environment** is an isolated box for Python. It prevents library conflicts with other projects on your machine. Think of it as a clean room dedicated only to this project.

```bash
# Windows
py -3.13 -m venv venv

# Mac / Linux
python3.13 -m venv venv
```

Now **activate** the virtual environment so everything you install goes into it:

```bash
# Windows (PowerShell)
.\venv\Scripts\Activate.ps1

# Windows (Command Prompt)
.\venv\Scripts\activate.bat

# Mac / Linux
source venv/bin/activate
```

✅ **How to know it worked:** Your terminal prompt will change to show `(venv)` at the start, like:
```
(venv) PS D:\AI Consultant\ai-consultant-copilot>
```

> ⚠️ **Important:** You must activate the venv **every time** you open a new terminal to work on this project.

---

## 4. Step 3 — Install All Dependencies
<a id="4-step-3--install-all-dependencies"></a>

With your venv activated, run:

```bash
pip install -r requirements.txt
```

This installs all libraries listed in `requirements.txt`. It will take **3–10 minutes** the first time because it downloads large AI models like `sentence-transformers`.

✅ **How to know it worked:** The last lines will say `Successfully installed ...` with no red `ERROR` lines.

---

## 5. Step 4 — Get Your API Keys
<a id="5-step-4--get-your-api-keys"></a>

This project talks to three external services. Here's where to get the keys:

### 🔴 Required: Google Gemini (the AI brain)

1. Go to **[aistudio.google.com](https://aistudio.google.com)**
2. Sign in with a Google account
3. Click **"Get API Key"** → **"Create API key"**
4. Copy the key (it looks like `AIzaSy...`)

> This is FREE. Google provides a generous free tier — enough for hundreds of test report generations.

---

### 🟡 Optional: NewsAPI (live news context)

1. Go to **[newsapi.org/register](https://newsapi.org/register)**
2. Sign up with any email
3. You'll receive your API key instantly on the dashboard

> Free tier: **100 requests/day**. If you skip this, the system uses a fallback stub and still works.

---

### 🟡 Optional: Alpha Vantage (market data)

1. Go to **[alphavantage.co/support/#api-key](https://www.alphavantage.co/support/#api-key)**
2. Enter your email and click "GET FREE API KEY"
3. Copy the key from the page

> Free tier: **25 requests/day**. If you skip this, the system uses a fallback stub and still works.

---

## 6. Step 5 — Set Up the .env File
<a id="6-step-5--set-up-the-env-file"></a>

The `.env` file is where you store all your secret keys. It is **never committed to Git** (it's in `.gitignore`) so your keys stay private.

In the project root, create a file named `.env` (note: just `.env`, no other name). Paste this into it and fill in your values:

```env
# =============================================
#   AI Consultant Copilot — Environment Config
# =============================================

# REQUIRED — Get from aistudio.google.com
LLM_API_KEY=paste_your_api_key_here

# OPTIONAL — Get from newsapi.org (leave blank if you don't have one)
NEWS_API_KEY=paste_your_newsapi_key_here

# OPTIONAL — Get from alphavantage.co (leave blank if you don't have one)
MARKET_API_KEY=paste_your_alpha_vantage_key_here

# --- These settings have good defaults. Only change if you need to. ---

# Folder paths (relative to project root)
RAW_PDFS_DIR=data/raw_pdfs
VECTOR_STORE_DIR=data/vector_store
OUTPUT_DIR=output

# How to split PDF text into chunks
CHUNK_SIZE=600
CHUNK_OVERLAP=100

# How many PDF chunks to retrieve for each query
TOP_K_RESULTS=5

# Which LLM model to use
LLM_MODEL=gemini-2.5-flash

# OpenAI-compatible base URL (Google's endpoint by default)
LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/

# Which embedding model to use (this runs locally, no API key needed)
EMBEDDING_MODEL=all-MiniLM-L6-v2
```

> 💡 **What is `.env`?** It's a plain text file that the Python library `python-dotenv` reads at startup. It loads these values into the program as environment variables so that hardcoded secrets never appear in your source code.

---

## 7. Step 6 — Add Your PDF Knowledge Base
<a id="7-step-6--add-your-pdf-knowledge-base"></a>

This is the "brain" of the consulting system. The AI retrieves information from these PDFs when generating reports.

**Where to put them:**
```
ai-consultant-copilot/
└── data/
    └── raw_pdfs/        ← DROP YOUR PDF FILES HERE
```

**What kind of PDFs?**
- Industry reports (e.g. McKinsey, Deloitte, Gartner)
- Strategy frameworks
- Technical whitepapers
- Any domain-specific documents relevant to your consulting niche

**How many?** As many as you want! The system handles multiple files automatically. More, higher-quality PDFs → better, more grounded report output.

> ⚠️ **Can I skip this?** Yes! If you add no PDFs, the system still works — the AI will just rely on its own training data instead of your custom knowledge base. The line in the server log will say `FAISS index not found. Proceeding without RAG context.`

---

## 8. Step 7 — Ingest the PDFs into the Database
<a id="8-step-7--ingest-the-pdfs-into-the-database"></a>

Once your PDFs are in `data/raw_pdfs/`, you need to run the **ingestion pipeline**. This is a one-time process (or repeat it whenever you add new PDFs).

With your venv **activated**, run from the project root:

```bash
# Windows
.\venv\Scripts\python.exe scripts\ingest.py

# Mac / Linux
./venv/bin/python scripts/ingest.py
```

**What this does step-by-step:**
1. 📖 **Reads** every `.pdf` file from `data/raw_pdfs/`
2. ✂️ **Splits** all text into overlapping chunks of 600 words
3. 🔢 **Converts** each chunk into a vector (an array of 384 numbers) using the `all-MiniLM-L6-v2` model
4. 💾 **Saves** the vector database to `data/vector_store/index.faiss` and `data/vector_store/metadata.json`

**Expected output:**
```
============================================================
  AI Consultant Copilot — Ingestion Pipeline
============================================================
[loader] Reading: my_strategy_report.pdf
[loader] Total pages extracted: 312
[chunking] Total chunks created: 847
[embedding] Embedding 847 chunks ...
[indexer] FAISS index saved → data/vector_store/index.faiss
[ingest] ✅ Ingestion complete!
         Total chunks in index: 847
```

> ⏱️ **How long does this take?** A 400-page PDF takes roughly 2–5 minutes on the first run because it also downloads the embedding model (~90MB). Subsequent runs are faster.

---

## 9. Step 8 — Start the Server
<a id="9-step-8--start-the-server"></a>

Now start the FastAPI web server using Uvicorn:

```bash
# Windows
.\venv\Scripts\uvicorn.exe app.main:app --reload

# Mac / Linux
./venv/bin/uvicorn app.main:app --reload
```

**What `--reload` does:** The server automatically restarts whenever you edit a Python file. Great for development.

✅ **How to know it worked:** You'll see this in your terminal:
```
INFO:     Started server process [xxxxx]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

> ⚠️ **Keep this terminal open.** The server stops when you close it or press `CTRL+C`.

---

## 10. Step 9 — Test the API
<a id="10-step-9--test-the-api"></a>

### The Easy Way: Interactive Docs (Recommended for Beginners)

Open your browser and go to: **http://localhost:8000/docs**

You'll see a beautiful Swagger UI listing all endpoints. You can click any endpoint, hit **"Try it out"**, fill in values, and click **"Execute"** to test it live — no code needed!

---

### Test 1: Health Check (is the server alive?)

Open **http://localhost:8000/** in your browser. You should see:
```json
{"status": "ok", "service": "AI Consultant Copilot"}
```

---

### Test 2: Get the Questionnaire Schema

Open **http://localhost:8000/questions** — this returns the full JSON schema showing what fields the `/generate` endpoint expects.

---

### Test 3: Generate a Full Report (the main feature)

In the Swagger UI at `/docs`, expand `POST /generate`, click "Try it out", and paste this example body:

```json
{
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
      "primary_problem": "High manual processing costs due to legacy systems",
      "business_function": "Operations",
      "challenges": [
        "Manual document verification taking 3-5 days",
        "High error rate in data entry",
        "Lack of real-time decisioning"
      ]
    },
    "data_and_systems": {
      "data_types": ["Structured Database", "Unstructured PDFs", "CRM Data"],
      "tools_platforms": ["Salesforce", "Oracle ERP"]
    },
    "goals_and_constraints": {
      "desired_outcomes": [
        "Reduce loan processing time from 5 days to 24 hours",
        "Cut operational costs by 40%"
      ],
      "constraints": {
        "budget": "High",
        "timeline": "12 months",
        "compliance_requirements": ["SOX", "GDPR"],
        "technical_limitations": ["Cannot replace core banking system"]
      }
    },
    "ai_readiness": {
      "automation_level": "High - Full Automation",
      "additional_notes": "Board-level approval already obtained"
    },
    "metadata": {
      "user_id": "test-user-001",
      "session_id": "session-abc123"
    }
  }
}
```

**Expected response:**
```json
{
  "status": "success",
  "report": {
    "summary": "...",
    "insights": ["...", "..."],
    "recommendations": ["...", "..."],
    "action_plan": ["Phase 1: ...", "Phase 2: ..."]
  },
  "pdf_path": "output/consulting_report_20250414_123456_abc123.pdf",
  "tools_used": ["news_api", "market_api"]
}
```

The PDF is saved inside your `output/` folder. You can download it via:
**http://localhost:8000/download/consulting_report_20250414_123456_abc123.pdf**

---

## 11. Troubleshooting Common Errors
<a id="11-troubleshooting-common-errors"></a>

| Error Message | What it Means | How to Fix |
|---|---|---|
| `Missing required environment variable 'LLM_API_KEY'` | Your `.env` file is missing or the key is empty | Open `.env` and paste your API key |
| `Could not find import of 'dotenv'` | `python-dotenv` package not installed | Run `pip install -r requirements.txt` inside your activated venv |
| `FAISS index not found. Proceeding without RAG context.` | You haven't ingested PDFs yet | Run `python scripts/ingest.py` — or it's fine to ignore if you have no PDFs |
| `No PDF files found in 'data/raw_pdfs/'` | The PDF folder is empty | Add `.pdf` files to `data/raw_pdfs/` |
| `Error 422 Unprocessable Entity` | The JSON you sent has invalid values | Check the enum fields section below |
| `(venv)` not showing in terminal | Virtual environment not activated | Re-run the activate command for your OS |
| `uvicorn: command not found` | Running uvicorn outside venv | Use `.\venv\Scripts\uvicorn.exe` (Windows) or `./venv/bin/uvicorn` (Mac/Linux) |

---

## 12. Understanding the Enum Fields (Valid Input Values)
<a id="12-understanding-the-enum-fields-valid-input-values"></a>

Several fields in the questionnaire only accept **specific, exact values** (called enums). If you type anything else, the API returns a `422 Validation Error`. Here are all the restricted fields:

### `company_info.business_model` — pick exactly one:
```
SaaS | E-commerce | FinTech | Healthcare | EdTech | Other
```

### `company_info.company_size.category` — pick exactly one:
```
Startup | SMB | Enterprise
```

### `problem_definition.business_function` — pick exactly one:
```
Sales | Operations | Customer Success | Engineering | Finance | Marketing | Other
```

### `data_and_systems.data_types` — array of these values only:
```
Structured Database | Unstructured PDFs | Logs | CRM Data | Spreadsheets | APIs | Other
```

### `goals_and_constraints.constraints.budget` — pick exactly one:
```
Low | Medium | High | Not Defined
```

### `ai_readiness.automation_level` — pick exactly one:
```
Low - Insights Only | Medium - Recommendations | High - Full Automation
```

---

## ✅ Setup Checklist

Use this as a quick reference before your first run:

- [ ] Python 3.13+ installed and accessible via `py -3.13` or `python3.13`
- [ ] Project cloned from GitHub
- [ ] Virtual environment created (`venv/` folder exists in project root)
- [ ] Virtual environment **activated** (see `(venv)` in terminal)
- [ ] `pip install -r requirements.txt` completed without errors
- [ ] `.env` file created with at least `GEMINI_API_KEY` filled in
- [ ] (Optional) PDFs placed in `data/raw_pdfs/`
- [ ] (Optional) `python scripts/ingest.py` run successfully
- [ ] Server started: `uvicorn app.main:app --reload`
- [ ] Browser opened to **http://localhost:8000/docs**

---

*If you hit any issues not covered here, re-read the error message carefully — most Python errors tell you exactly what's wrong and on what line.*
