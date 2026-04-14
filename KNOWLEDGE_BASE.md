# AI Consultant Copilot — Knowledge Base (KT)

Welcome to the **Knowledge Base** for the AI Consultant Copilot! This document is designed for developers of all skill levels. If you only know basic Python, don't worry—this guide explains every concept, technology, and line of critical logic in plain English.

By the end of this guide, you will understand exactly how we take a user's problem, search through thousands of pages of PDFs, pull live web data, and use Artificial Intelligence to write a consulting report.

## 📑 Table of Contents

1. [The Big Picture: What Does This App Do?](#1-the-big-picture-what-does-this-app-do)
2. [Tech Stack Explained](#2-tech-stack-explained)
3. [Architecture and Workflow](#3-architecture-and-workflow)
4. [Deep Dive: Retrieval-Augmented Generation (RAG)](#4-deep-dive-retrieval-augmented-generation-rag)
5. [Deep Dive: The LLM Intelligence (Gemini)](#5-deep-dive-the-llm-intelligence-gemini)
6. [Generating the PDF Report](#6-generating-the-pdf-report)

---

## 1. The Big Picture: What Does This App Do?
<a id="1-the-big-picture-what-does-this-app-do"></a>

Imagine a consultant diagnosing a company's problem. 
1. They ask the client a series of questions.
2. They consult their internal knowledge base (textbooks, past reports).
3. They check current market trends or news.
4. Finally, they synthesise all this into a structured action plan.

Your code builds a machine that automates this exact process!
- It accepts a **Questionnaire** via an API.
- It "reads" your customized **Knowledge Base (PDFs)** to find similar situations.
- It looks at **News/Market APIs** to get current context.
- It feeds all of this to **Google Gemini (an LLM)** to write a structured analysis.
- It converts the response into a beautifully formatted **PDF**.

---

## 2. Tech Stack Explained
<a id="2-tech-stack-explained"></a>

If you only know Python, here is what the other tools do:

* **FastAPI:** A modern Python web framework. It handles the "traffic". When a user wants to generate a report, they send an HTTP request to an "endpoint" (like a URL) created by FastAPI.
* **Uvicorn:** The actual server that runs FastAPI. Fast API writes the rules; Uvicorn executes them and listens for internet traffic.
* **Pydantic:** A library that enforces rules on your data. If a user says their budget is `"Five Dollars"`, but Pydantic expects an integer like `5`, Pydantic gracefully stops the program and returns a readable error.
* **Google Gemini (LLM):** A Large Language Model by Google. It reads text and generates text. We use it as our "brain" to understand the context and formulate a professional response.
* **Sentence-Transformers (HuggingFace):** Converts words and sentences into long arrays of numbers (called vector embeddings) so that a computer can calculate mathematically if two sentences have similar meanings.
* **FAISS (Facebook AI Similarity Search):** A database specialized in storing the aforementioned "vector embeddings" and searching through them incredibly fast.
* **ReportLab:** A library to programmatically draw and create PDF files in Python.

---

## 3. Architecture and Workflow
<a id="3-architecture-and-workflow"></a>

Here is the exact journey of data through your codebase when someone requests a report:

```mermaid
graph TD
    A[User Submits Questionnaire JSON] -->|FastAPI Endpoint| B(Query Builder)
    B -->|Translates Answers into a Search Query| C{FAISS Database}
    C -->|Returns Similar Chunks of Text from PDFs| D[Tool Orchestrator]
    D -->|Fetches Live Data| E[News API / Market API]
    E --> F[Prompt Builder]
    F -->|Formats all info neatly| G[Google Gemini API]
    G -->|Returns a beautiful JSON string| H[Reportlab PDF Generator]
    H -->|Saves PDF to disk| I[Returns Download Link to User]
```

Everything starts in `app/main.py`. The `POST /generate` endpoint is the front door. Once triggered, it hands off the work to the **Orchestrator** (`app/llm/orchestrator.py`).

---

## 4. Deep Dive: Retrieval-Augmented Generation (RAG)
<a id="4-deep-dive-retrieval-augmented-generation-rag"></a>

LLMs (like Gemini) only know what they were trained on. If you ask it about a top-secret company PDF, it has no idea what you're talking about. **RAG** solves this.

**Conceptual Workflow:**
1. **Ingestion (`app/ingestion/`):** We read your PDFs, split them into chunks of 600 words, and use our Sentence-Transformer to turn the text into numbers (vectors). We save this into the FAISS database.
2. **Retrieval (`app/retrieval/retriever.py`):** When a user asks a question, we turn their *question* into a vector too. FAISS compares the question's vector against all the PDF chunk vectors. It finds the top 5 closest matches and returns the original text.
3. We then attach those 5 chunks of text to the prompt we send to Gemini! "Hey Gemini, answer this question using *only* this attached text."

---

## 5. Deep Dive: The LLM Intelligence (Gemini)
<a id="5-deep-dive-the-llm-intelligence-gemini"></a>

This is the brain of the project. It happens in two files: `app/llm/orchestrator.py` and `app/llm/llm_client.py`.

### Concept: What is an LLM Call?
When you talk to ChatGPT, you type text, and it types text back. Using an LLM programmatically is exactly the same, but we are extremely strict about *how* it talks back. We don't want a conversational "Sure, here's your answer!". We want machine-readable JSON data so our Python code can parse it easily.

### Code Walkthrough

Take a look at `app/llm/llm_client.py`. This is where we talk to the LLM:

```python
_GENERATION_CONFIG = genai.types.GenerationConfig(
    temperature=0.3,          # Low temperature → more deterministic / factual
    top_p=0.9,
    max_output_tokens=4096,
)
```
**What does this do?** `temperature` controls creativity. A temperature of `1.0` makes the AI highly creative and slightly random (great for poetry). A temperature of `0.3` makes it focused, repetitive, and exact (great for strict consulting reports!).

Here is the function that actually asks Gemini for the response:
```python
def generate_json(prompt: str) -> Dict[str, Any]:
    model = _get_model()
    response = model.generate_content(prompt)
    raw = response.text.strip()
```
The python string `prompt` contains:
1. The user's goal.
2. The extracted PDF texts (RAG).
3. Live data from News API.

**Why does the system extract the JSON dynamically?**
LLMs are chatty. Even if you tell them to return strictly JSON, they might return:
```text
Here is the JSON you requested:
```json
{ "summary": "Great company." }
```
```
Python's `json.loads()` will crash if it sees the words "Here is the JSON".
Our code specifically scrubs those markdown code blocks using **Regular Expressions (Regex)** so our app never crashes!

```python
    # Strip markdown code fences if present
    raw = re.sub(r"^```(?:json)?\s*", "", raw, flags=re.MULTILINE)
    raw = re.sub(r"\s*```$", "", raw, flags=re.MULTILINE)
```
If the LLM totally malfunctions, we catch the `json.JSONDecodeError` and gracefully return a hardcoded dictionary rather than crashing the whole server.

### The Orchestrator
In `app/llm/orchestrator.py`, the `run_pipeline()` function is the manager. 
1. It gathers the query.
2. It gathers the FAISS chunks.
3. It conditionally runs the Tools (like fetching AlphaVantage Market data).
4. It calls the `generate_json()` function from the `llm_client`.
5. It performs a safety check to ensure Gemini didn't forget key sections like `"action_plan"`.

---

## 6. Generating the PDF Report
<a id="6-generating-the-pdf-report"></a>

Once Gemini returns a clean python Dictionary consisting of the `summary`, `insights`, `recommendations`, and `action_plan`, Python passes this to `app/output/pdf_generator.py`.

The `ReportLab` library acts like an invisible printer. We map out X and Y coordinates (like a graph) and tell Python to draw the title text, then drop down 20 pixels, draw a paragraph, drop down 20 pixels, and draw a bullet point.

Once the drawing is complete, the physical `.pdf` file is saved to the `output/` directory, and your FastAPI server returns the URL to the user!
