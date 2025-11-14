# Hybrid Search Implementation Guide

## Overview

This implementation provides **true hybrid search** combining:
- **Vector Search**: Semantic similarity using FAISS + Google Embeddings
- **Graph Search**: Keyword-based Cypher queries with category detection
- **Reciprocal Rank Fusion (RRF)**: Merges results from both approaches

## Architecture

```
┌─────────────────┐
│  User Query     │
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
┌───▼───┐ ┌──▼────┐
│Vector │ │ Graph │
│Search │ │Search │
└───┬───┘ └──┬────┘
    │        │
    └────┬───┘
         │
    ┌────▼────┐
    │   RRF   │
    │ Fusion  │
    └────┬────┘
         │
    ┌────▼────┐
    │ Results │
    └─────────┘
```

## Search Modes

### 1. Hybrid (Default)
Combines vector + graph search using RRF scoring.

```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "famous korean movies", "retrievalMode": "hybrid"}'
```

**How it works:**
1. Embeds query → vector search in FAISS
2. Extracts keywords → graph search in Neo4j
3. RRF merges both result sets
4. Returns top-k ranked by combined score

### 2. Vector-Only
Pure semantic similarity search.

```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "movies about reality and dreams", "retrievalMode": "vector"}'
```

**Best for:**
- Conceptual/semantic queries
- Queries with synonyms
- Multi-lingual understanding

### 3. Graph-First
Keyword + category detection + relationship traversal.

```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "show me sci-fi movies", "retrievalMode": "graph-first"}'
```

**Best for:**
- Exact keyword matches
- Category-specific queries
- Relationship-aware search

## Setup Instructions

### 1. Install Dependencies

Add to `pyproject.toml`:
```toml
dependencies = [
    "faiss-cpu>=1.7.4",
    "langchain-google-genai>=1.0.0",
    # ... existing deps
]
```

Then install:
```bash
pip install -e .
# or
uv pip install -e .
```

### 2. Configure Environment

Add to `.env`:
```bash
GOOGLE_API_KEY=your-google-api-key-here  # Required for embeddings
NEO4J_URI=neo4j+s://your-instance.databases.neo4j.io
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your-password
```

### 3. Build Vector Index

The FAISS index is **automatically built** when you run the ingestion script:

```bash
uv run python knowledge/ingest.py
```

Output:
```
Ingesting 79 records into neo4j+s://...
✓ Neo4j ingestion complete.

Building FAISS vector index...
  ✓ FAISS index built successfully

Done.
```

**Manual rebuild** (if needed):
```bash
# Method 1: Via API
curl -X POST "http://localhost:8000/api/vector/build"

# Method 2: Via Python
python -c "from knowledge.rag_core import graph_client; graph_client.build_vector_index()"
```

This creates `backend/knowledge/faiss_index/` containing:
- `index.faiss` - FAISS index file
- `index.pkl` - Metadata pickle

### 4. Verify Status

```bash
curl -X GET "http://localhost:8000/api/status"
```

Expected output:
```json
{
  "neo4j": "neo4j:ready",
  "llm": "models/gemini-2.5-flash",
  "vector_store": "enabled"
}
```

## Reciprocal Rank Fusion (RRF)

RRF formula: `score = 1 / (k + rank)`

Where:
- `k = 60` (RRF constant)
- `rank` = position in result list (1, 2, 3, ...)

**Example:**
```
Vector Results:           Graph Results:
1. Parasite (rank=1)     1. Inception (rank=1)
2. Inception (rank=2)    2. Parasite (rank=2)
3. Matrix (rank=3)       3. Matrix (rank=3)

RRF Scores:
Parasite: 1/(60+1) + 1/(60+2) = 0.0328
Inception: 1/(60+2) + 1/(60+1) = 0.0328
Matrix: 1/(60+3) + 1/(60+3) = 0.0317

Final Ranking: Parasite, Inception, Matrix
```

## Performance Considerations

### Vector Search
- **Build time**: ~5-10s for 100 nodes
- **Query time**: ~50-200ms
- **Memory**: ~50MB for 100 nodes

### Graph Search
- **Query time**: ~100-300ms (with relationships)
- **Depends on**: Index coverage, query complexity

### Hybrid Search
- **Query time**: ~150-500ms (both in parallel)
- **Best balance**: Accuracy + relevance

## Updating the Index

After modifying `knowledge.json` or adding PDFs to `knowledge/docs/`:

```bash
# Ingest new data (automatically rebuilds FAISS index)
uv run python knowledge/ingest.py
```

The script will:
1. ✓ Purge existing Neo4j nodes
2. ✓ Insert updated knowledge nodes
3. ✓ Automatically rebuild FAISS index

**Manual rebuild** (if backend is already running):
```bash
curl -X POST "http://localhost:8000/api/vector/build"
```

## Troubleshooting

### "Vector search unavailable"
- Check `GOOGLE_API_KEY` is set in `.env`
- Verify API key has Generative AI API enabled
- Re-run ingestion to build index: `uv run python knowledge/ingest.py`
- Or manually rebuild: `POST /api/vector/build`

### "No knowledge nodes found"
- Run ingestion: `uv run python knowledge/ingest.py`
- Verify Neo4j connection: `GET /api/status`
- Check console output for ingestion errors

### Low-quality results
- Try different modes (hybrid/vector/graph)
- Increase limit parameter
- Check node content quality in Neo4j

## API Reference

### Build Vector Index
```http
POST /api/vector/build
```

Response:
```json
{
  "status": "success",
  "message": "FAISS index built successfully",
  "indexed": true
}
```

### Query with Different Modes
```http
POST /api/rag/query
Content-Type: application/json

{
  "prompt": "your query here",
  "retrievalMode": "hybrid|vector|graph-first",
  "temperature": 0.2
}
```

## Next Steps

1. ✅ Implement hybrid search with FAISS
2. ✅ Add RRF merging
3. ✅ Support multiple retrieval modes
4. 🔄 Add vector similarity threshold tuning
5. 🔄 Implement query expansion
6. 🔄 Add result re-ranking with cross-encoder
