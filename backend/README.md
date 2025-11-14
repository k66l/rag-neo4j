# Neo4j + LangChain RAG Demo

Minimal FastAPI backend showing how Neo4j graph lookups can ground LangChain workflows that call Gemini models. Pair this with the frontend playground for a cohesive Retrieval-Augmented Generation walkthrough.

## Quickstart

1. `uv run --script pip install -e .` – install editable deps inside this folder.
2. Copy `.env.example` to `.env` (or export the vars using your shell) and fill in Neo4j + Gemini credentials.
3. `uv run uvicorn main:app --reload` – launch the API (`main:app` and `neo4j_langchain_poc.main:app` now resolve to the same instance). Responses now include `retrievalTimeMs`, `llmTimeMs`, and a `flowDiagram` (Mermaid) that is dynamically generated from the actual Neo4j nodes/relations touched during retrieval.
4. Hit `http://localhost:8000/docs` to explore the endpoints.

## Knowledge ingestion

1. Update `knowledge/knowledge.json` with additional nodes, tags, or relationships.
2. Drop supporting PDFs into `knowledge/docs/` (the script auto-extracts summaries via `pypdf` and stores them as `Knowledge` nodes tagged with `pdf`).
3. Run `uv run python knowledge/ingest.py` (from the `backend/` directory). The script auto-loads `.env` from the repo root/backend folder, wipes prior `Knowledge`/`Topic` nodes, then reuses the same Neo4j credentials as the API to insert the refreshed dataset.
4. Refresh the UI or call `/api/graph/context` to confirm the new knowledge is discoverable.
