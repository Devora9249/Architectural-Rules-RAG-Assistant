# Architectural-Rules-RAG-Assistant

This project implements a professional, agentic coding knowledge system. It ingests markdown-based workflows (instructions, tasks, specs, plans, insights) from different tools, consolidates them into a unified RAG knowledge layer, and provides query and insight capabilities over that combined context.

Key features:
- Markdown workflow ingestion (tool-specific docs + rules)
- Vectorized indexing via Pinecone
- Cohere embeddings + LLMs for intent classification & response generation
- Two modes: `mvp` (basic index/query) and `workflow` (rules-aware router)

---

## 🔧 Requirements

- Python 3.10+
- Virtual environment (`venv`) recommended
- `pip install -r requirements.txt` (if missing, make one from `pip freeze`)
- Pinecone account + API key
- Cohere account + API key

---

## 🗂️ Repo layout

- `mvp/`
  - `config.py`: Cohere setup
  - `loader.py`: load docs into nodes
  - `database.py`: Pinecone index create/lookup
  - `interface.py`: UI
  - `main.py`: index refresh + query engine run
- `workflow/`
  - `config.py`: Cohere setup
  - `database.py`: Pinecone integration
  - `workflow_manager.py`: RAG workflow with:
    - `router` (RULES vs CONTENT)
    - `generate_from_rules`
    - `retrieve`/`validate`/`generate_from_rag`
  - `main.py`: workflow runner (`RAGWorkflow`)
  - `project_knowledge.json` (optional rules source)

---

## 🛠️ Environment variables (`.env`)

Create `.env` at root with:

- `COHERE_API_KEY=...`
- `PINECONE_API_KEY=...`
- (optionally Pinecone environment var if required, e.g., `PINECONE_ENV=...`)

---

## ▶️ Run MVP path

1. Activate venv: `venv\Scripts\activate` (Windows)
2. Install dependencies: `pip install -r requirements.txt`
3. `cd mvp`
4. Run: `python main.py`

Note: first run can upload docs into Pinecone.

---

## ▶️ Run Workflow path

1. Activate venv
2. Install dependencies
3. `cd workflow`
4. Run: `python main.py`

Path behavior:
- classifies user query with LLM into `RULES` or `CONTENT`
- `RULES` loads from `project_knowledge.json` and uses structured rule generation
- `CONTENT` uses Pinecone retrieval + generative response

---

## 🧩 Behavior details

- `router`:
  - `RULES` if input matches architecture/rules style query
  - `CONTENT` otherwise

- `generate_from_rules`:
  - formats extracted rules and sends prompt to LLM

- `retrieve` + `validate`:
  - uses Pinecone RAG with minimum quality threshold

- `generate_from_rag`:
  - assembles node content and asks LLM to answer


---


