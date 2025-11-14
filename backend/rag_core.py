"""Compatibility shim to expose the RAG utilities at the module root."""
from knowledge.rag_core import *  # noqa: F401,F403

__all__ = [name for name in globals().keys() if not name.startswith("_")]
