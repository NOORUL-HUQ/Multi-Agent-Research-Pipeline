# Project Anti-Gravity: Multi-Agent Anti-Hallucination Pipeline

A production-grade multi-agent orchestration architecture utilizing **LangGraph** to enforce zero-hallucination data gathering, analytical cross-referencing, and executive report synthesis.

---

## 🏛️ Pipeline Topology

```
                  ┌────────────────────┐
                  │     User Query     │
                  └─────────┬──────────┘
                            │
                            ▼
                  ┌────────────────────┐
                  │  Researcher Agent  │ ◄──────────┐
                  │(Search & Source    │            │
                  │   Extraction)      │            │
                  └─────────┬──────────┘            │
                            │ research_data         │
                            ▼                       │ (DATA_INCOMPLETE)
                  ┌────────────────────┐            │
                  │   Analyst Agent    │ ───────────┘
                  │ (Cross-Reference)  │
                  └─────────┬──────────┘
                            │ analysis_notes (DATA_COMPLETE)
                            ▼
                  ┌────────────────────┐
                  │    Writer Agent    │
                  │ (Objective Report) │
                  └─────────┬──────────┘
                            │
                            ▼
                  ┌────────────────────┐
                  │    Final Report    │
                  └────────────────────┘
```

---

## 🔒 Agent Roles & Boundaries

| Agent | Responsibility | Boundary Enforcement |
| :--- | :--- | :--- |
| **Researcher** | Lead Data Gatherer. Retrieves raw facts, statistics, and verifiable source URLs. | **No summarization/analysis**. Structured schema only (`research_data`). |
| **Analyst** | Lead Systems Analyst. Cross-references facts and detects contradictions. | **No external search**. Emits `DATA_INCOMPLETE` flag to trigger re-query if data is insufficient. |
| **Writer** | Executive Technical Writer. Formats clear Markdown report. | **No external facts/opinions**. Strictly grounded in `analysis_notes`. |

---

## 📦 Setup & Usage

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Create or edit your `.env` file in the project directory:
```env
# Google Gemini (Recommended)
LLM_PROVIDER=google
LLM_MODEL=gemini-3.6-flash
GOOGLE_API_KEY=your_google_api_key_here

# Optional: OpenAI / Anthropic / Ollama
# LLM_PROVIDER=openai
# OPENAI_API_KEY=your_openai_key_here

# Optional: Tavily Search API key (DuckDuckGo fallback is automatic)
# TAVILY_API_KEY=your_tavily_key_here
```

### 3. Run Pipeline
```bash
# Using the virtual environment:
.\.venv\Scripts\python.exe main.py "What are the latest developments in humanoid robotics?"
```
