# BACKEND PRD GUIDE

## Scope
- Spin up a FastAPI façade (`backend/neo4j_langchain_poc/main.py`) that mirrors the frontend expectations documented in `frontend/guides`.
- Lean on LangChain primitives (`backend/neo4j_langchain_poc/rag_core.py`) to orchestrate Neo4j retrieval and Gemini completions.
- Keep configuration frictionless: plain environment variables, no extra tooling.

## Architecture Notes
1. **Graph intake** – `GraphClient.topic_search` prefers live Neo4j queries through `Neo4jGraph`; absent creds fall back to the curated `DEMO_CONTEXT` nodes so the UI still renders citations.
2. **RAG core** – `RagEngine` builds a micro LangChain prompt (system + human) and streams it into Gemini via `ChatGoogleGenerativeAI` or the built-in `DemoLLM` stub.
3. **API layer** – FastAPI exposes `/api/rag/query`, `/api/graph/context`, and `/api/status`, mapping exactly to the frontend contract in `frontend/guides/openapi.yaml`.
4. **Config** – Environment variables (`NEO4J_*`, `GOOGLE_API_KEY`, `GEMINI_MODEL`) are parsed once in `Settings`; everything else mutates in-memory for quick demos.
5. **Knowledge ingestion** – `knowledge/knowledge.json` plus `knowledge/ingest.py` seed Neo4j with demo nodes (`Knowledge`, `Topic`, simple relationships) so `/api/graph/context` always has content. PDF drops under `knowledge/docs/` are auto-summarized and ingested alongside the JSON entries.

## Endpoint Behaviors
- `GET /api/graph/context?topic=neo4j` – surfaces up to 5 `KnowledgeNode` objects for the topic (live Neo4j slice or fallback demo nodes).
    - `POST /api/rag/query` – accepts `prompt`, optional `retrievalMode`, `contextIds`, `temperature`. Response mirrors `RagResponse` (answer, reasoning, citations) plus `retrievalTimeMs`, `llmTimeMs`, and a `flowDiagram` Mermaid string generated from the actual Neo4j nodes/edges returned during retrieval.
- `GET /api/status` – quick probe reporting Neo4j status (`neo4j:ready|fallback|offline`) and the active LLM id (e.g., `gemini-1.5-flash`).

## Validation Log
1. **FastAPI ↔ Neo4j hookup** – `graph_client.status` is currently `neo4j:offline` because no database credentials are configured. After installing dependencies, run:
   ```bash
   python - <<'PY'
   from neo4j_langchain_poc.rag_core import graph_client
   print(graph_client.status)
   print([node.dict() for node in graph_client.topic_search('neo4j')])
   PY
   ```
   Expect fallback demo nodes when Neo4j is unreachable; the status flips to `neo4j:ready` once credentials are valid.
2. **LangChain ↔ Gemini** – `RagEngine.generate` executed with the built-in `DemoLLM` because `GOOGLE_API_KEY` is unset, keeping the pipeline deterministic. Once a real key is present, the same code path switches to `ChatGoogleGenerativeAI` automatically; monitor `/api/status` to confirm the handoff.
3. **End-to-end** – Issue `curl -s -X POST localhost:8000/api/rag/query -H 'Content-Type: application/json' -d '{"prompt":"How does Neo4j ground LangChain?"}'` after installing deps; expect a structured JSON reply with three reasoning notes and demo citations.
4. **Knowledge ingest** – After setting Neo4j creds, drop any PDFs under `knowledge/docs/` (optional) and run `uv run python knowledge/ingest.py` inside `backend/`. The script auto-loads `.env` (repo root or backend), purges existing `Knowledge`/`Topic` nodes, then inserts the JSON + PDF dataset. Check the console for `Ingesting ... records` and call `/api/graph/context?topic=neo4j` to confirm the upserts are visible.
