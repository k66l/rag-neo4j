"""Neo4j + LangChain RAG backend package."""
from .main import app  # re-export for uvicorn convenience

__all__ = ["app"]
