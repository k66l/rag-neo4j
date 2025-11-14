# Neo4j + LangChain RAG Demo

Minimal end-to-end Retrieval-Augmented Generation (RAG) playground that combines:

- **Backend**: FastAPI server using **Neo4j**, **LangChain**, **FAISS**, and **Gemini**
- **Frontend**: React + TypeScript app (Vite) for exploring graph context and RAG responses

The goal is to show how Neo4j graph lookups can ground LangChain workflows that call Gemini models, with a visual understanding of which nodes/relationships were touched during retrieval.

---

## Project Structure

- **`backend/`** – FastAPI API for RAG, Neo4j integration, and knowledge ingestion
- **`frontend/`** – React + Vite UI for querying the RAG backend and visualizing context/flows

Each folder is self-contained with its own tooling and can be developed independently.

---

## Prerequisites

- **Python**: 3.10+
- **Node.js**: 18+ (recommended for Vite)
- **Package managers**:
  - Backend: [`uv`](https://github.com/astral-sh/uv) for dependency management and running
  - Frontend: `pnpm` (suggested from `pnpm-lock.yaml`) or `npm`/`yarn`
- **Neo4j**:
  - Either a local Neo4j instance
  - Or Neo4j Aura (managed Neo4j in the cloud)
- **Google Generative AI API key** (for Gemini-based LLM + embeddings)

---

## Backend (FastAPI + Neo4j + LangChain)

Backend lives in `backend/`.

### Tech stack

- FastAPI
- Neo4j Python driver
- LangChain + `langchain-community`
- `langchain-google-genai` (Gemini)
- `faiss-cpu` (vector similarity search)
- `pypdf` (PDF ingestion)
- `python-dotenv`

See `backend/pyproject.toml` for full dependency list.

### Environment configuration

1. Copy the example env file:
   ```bash
   cd backend
   cp .env.example .env
   ```
2. Edit `.env` and fill in the values:
   - **Neo4j**
     - `NEO4J_URI`
     - `NEO4J_USERNAME`
     - `NEO4J_PASSWORD`
     - `NEO4J_DATABASE` (optional, defaults to `neo4j`)
   - **Neo4j Aura metadata** (optional, for logging):
     - `AURA_INSTANCEID`
     - `AURA_INSTANCENAME`
   - **Google Generative AI**
     - `GOOGLE_API_KEY` – required for Gemini LLM + embeddings
     - `GEMINI_MODEL` – e.g. `gemini-1.5-flash`, `gemini-1.5-pro`, `gemini-2.0-flash-exp`

Feature flags (from `.env.example`):

- Without `GOOGLE_API_KEY`:
  - Graph search + relationship traversal still work
  - Vector search and real LLM calls are disabled (Demo LLM fallback)
- With `GOOGLE_API_KEY` + `faiss-cpu` installed:
  - Full hybrid search (vector + graph + RRF fusion)
  - Semantic similarity search
  - Real Gemini completions

### Install backend dependencies

From the `backend/` folder:

```bash
uv run --script pip install -e .
```

This installs the package in editable mode along with all dependencies.

### Run the backend

From the `backend/` folder:

```bash
uv run uvicorn main:app --reload
```

- App will be available at: `http://localhost:8000`
- Open API docs: `http://localhost:8000/docs`

### Key endpoints

- `GET /api/status` – health probe; returns:
  - Neo4j connection status
  - LLM name
  - Vector store status
- `GET /api/graph/context?topic=...` – returns a ranked slice of Neo4j context for UI previews
- `POST /api/rag/query` – runs the RAG pipeline
- `POST /api/vector/build` – (re)builds the FAISS vector index from Neo4j knowledge nodes

### Knowledge ingestion

Backend includes a small knowledge ingestion pipeline under `backend/knowledge/`.

Typical workflow:

1. **Edit graph + documents**
   - Update `backend/knowledge/knowledge.json` with additional nodes, tags, or relationships.
   - Drop PDFs into `backend/knowledge/docs/`.
     - The ingestion script extracts summaries via `pypdf` and stores them as `Knowledge` nodes tagged with `pdf`.
2. **Ingest into Neo4j**
   - From `backend/`:
     ```bash
     uv run python knowledge/ingest.py
     ```
   - The script:
     - Loads `.env`
     - Wipes prior `Knowledge`/`Topic` nodes
     - Reuses the same Neo4j credentials as the API
     - Inserts the refreshed dataset
3. **Rebuild vector index (optional but recommended)**
   - Call:
     ```bash
     curl -X POST http://localhost:8000/api/vector/build
     ```
4. **Verify**
   - Refresh the UI or call `GET /api/graph/context` to confirm the new knowledge is discoverable.

---

## Frontend (React + Vite)

Frontend lives in `frontend/`.

### Tech stack

- React 18
- TypeScript
- Vite
- Mermaid (for flow diagrams visualizing retrieval paths)
- Vitest + Testing Library for tests

See `frontend/package.json` for details.

### Install frontend dependencies

From the `frontend/` folder (using `pnpm` as an example):

```bash
pnpm install
```

You can also use `npm install` or `yarn`, but `pnpm` is recommended because of the existing `pnpm-lock.yaml`.

### Run the frontend

From the `frontend/` folder:

```bash
pnpm dev
```

- The dev server runs (by default) at `http://localhost:5173` (see `vite.config.ts`).

### Build / preview / test

From `frontend/`:

```bash
# Production build
pnpm build

# Preview built app
pnpm preview

# Run tests
pnpm test
```

---

## Running the full demo

1. **Start Neo4j**
   - Ensure your local Neo4j instance or Neo4j Aura database is running and reachable.
2. **Configure environment**
   - In `backend/`, create and fill `.env` as described above.
3. **Ingest knowledge** (optional but recommended for a richer demo)
   - From `backend/`:
     ```bash
     uv run python knowledge/ingest.py
     ```
4. **Start backend**
   - From `backend/`:
     ```bash
     uv run uvicorn main:app --reload
     ```
5. **Start frontend**
   - From `frontend/`:
     ```bash
     pnpm dev
     ```
6. **Open the UI**
   - Visit `http://localhost:5173` in your browser.
   - Use the playground to:
     - Inspect graph context slices from Neo4j
     - Submit RAG queries
     - View response metadata like retrieval time, LLM time, and a Mermaid flow diagram describing which Neo4j nodes/relationships were touched.

---

## Development notes

- The backend package name is `neo4j_langchain_poc` and is configured via `backend/pyproject.toml`.
- Uvicorn can also be run directly via `python -m uvicorn main:app` if you prefer not to use `uv`, but the recommended flow uses `uv` for reproducible environments.
- CORS is configured in `backend/main.py` to allow `*`, making local frontend integration straightforward.

---

## Troubleshooting

- **Cannot connect to Neo4j**
  - Check `NEO4J_URI`, `NEO4J_USERNAME`, `NEO4J_PASSWORD`, and that the database is reachable from your machine.
- **LLM / vector search disabled**
  - Ensure `GOOGLE_API_KEY` is set and `faiss-cpu` is installed.
- **Frontend cannot reach backend**
  - Verify backend is running at `http://localhost:8000`.
  - Check browser dev tools for failing network requests.

---

## License / Attribution

This is a proof-of-concept RAG demo for educational and experimental use. Adapt, extend, and integrate into your own projects as needed.
