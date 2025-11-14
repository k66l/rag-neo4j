"""FastAPI surface for the Neo4j + LangChain + Gemini POC."""
from __future__ import annotations

from typing import List

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from knowledge.rag_core import (
    KnowledgeNode,
    RagQueryRequest,
    RagResponse,
    engine,
    graph_client,
)

app = FastAPI(title="Neo4j × LangChain RAG", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/graph/context", response_model=List[KnowledgeNode])
def get_graph_context(topic: str = Query(..., min_length=2)):
    """Return a ranked slice of Neo4j context for UI previews."""
    return graph_client.topic_search(topic, limit=5)


@app.post("/api/rag/query", response_model=RagResponse)
def run_rag(payload: RagQueryRequest):
    if not payload.prompt.strip():
        raise HTTPException(status_code=400, detail="prompt is required")
    return engine.generate(payload)


@app.get("/api/status")
def status_probe():
    vector_status = "enabled" if graph_client.vector_store else "disabled"
    return {
        "neo4j": graph_client.status,
        "llm": engine.llm_name,
        "vector_store": vector_status,
    }


@app.post("/api/vector/build")
def build_vector_index():
    """Build or rebuild the FAISS vector index from Neo4j knowledge nodes."""
    try:
        graph_client.build_vector_index()
        return {
            "status": "success",
            "message": "FAISS index built successfully",
            "indexed": graph_client.vector_store is not None
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to build index: {str(e)}")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)
