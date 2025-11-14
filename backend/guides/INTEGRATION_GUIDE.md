# INTEGRATION_GUIDE

## Setup
1. Install dependencies from `pyproject.toml` (e.g., `pip install -e .`).
2. Export environment variables as needed:
   - `NEO4J_URI`, `NEO4J_USERNAME`, `NEO4J_PASSWORD`, `NEO4J_DATABASE` (optional) for live graph reads. Aura metadata (`AURA_INSTANCEID`, `AURA_INSTANCENAME`) is parsed for logging only.
   - `GOOGLE_API_KEY` and optional `GEMINI_MODEL` for Gemini access.
3. Launch with `uvicorn neo4j_langchain_poc.main:app --reload`.

## Phase A – FastAPI ↔ Neo4j Retrieval
- **Implementation**: `backend/neo4j_langchain_poc/rag_core.py::GraphClient` wraps `Neo4jGraph`. The API layer (`backend/neo4j_langchain_poc/main.py`) exposes `/api/graph/context` for the frontend preview pane.
- **Validation**: With no credentials, hitting `GET /api/status` returns `{"neo4j":"neo4j:offline"}`; after providing valid creds, the status flips to `neo4j:ready` and `GET /api/graph/context?topic=langchain` streams real nodes.

## Phase B – LangChain Prompting
- **Implementation**: `RagEngine` forms a micro `ChatPromptTemplate` (system + human messages) and pipes it through LangChain's runnable graph. Context rows are stitched into the prompt as bullet points so Gemini can cite each `KnowledgeNode`.
- **Validation**: Calling `engine.generate(RagQueryRequest(prompt="Why graphs?"))` inside a Python shell yields a JSON-ready `RagResponse` with reasoning logs, timing metrics (`retrievalTimeMs`, `llmTimeMs`), and a Mermaid `flowDiagram` generated from the retrieved Neo4j nodes and their relationships.

## Phase C – Gemini LLM Binding
- **Implementation**: The engine first tries `ChatGoogleGenerativeAI`, otherwise it falls back to `DemoLLM` so the API never explodes during a live demo.
- **Validation**: Observe `/api/status` → `{"llm":"gemini-1.5-flash"}` when `GOOGLE_API_KEY` is set, or `{"llm":"demo-gemini"}` locally (current result). The POST `/api/rag/query` payload always returns citations, even in fallback mode.

## Phase D – Knowledge Seeding
- **Implementation**: `knowledge/knowledge.json` defines the starter dataset, and `knowledge/ingest.py` reuses `Settings` + the official Neo4j Python driver to purge all existing `Knowledge`/`Topic` nodes before MERGE-ing the fresh entries. The script auto-loads `.env` from the repo (root or backend) so you don't have to re-export vars in a new shell. Any PDFs placed inside `knowledge/docs/` are parsed with `pypdf`, summarized (first ~600 chars), tagged `pdf`, and inserted as `Knowledge` nodes too.
- **Validation**: `uv run python knowledge/ingest.py` should log the targeted database (including Aura info when available) along with the count of PDF-derived entries before finishing with `Done.`. Because the script wipes the prior dataset, `MATCH (k:Knowledge) RETURN count(k)` should reflect exactly the entries in JSON+PDF, and `GET /api/graph/context?topic=graph` will surface the updated nodes.
