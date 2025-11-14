"""Utility script to ingest demo knowledge nodes into Neo4j."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Iterable, List, Sequence

from neo4j import GraphDatabase, Driver

from pypdf import PdfReader

from dotenv import load_dotenv

from rag_core import Settings

DATASET_PATH = Path(__file__).with_name("knowledge.json")
DOCS_DIR = Path(__file__).with_name("docs")
PDF_SUMMARY_LEN = 600
REPO_ROOT = Path(__file__).resolve().parents[2]

for env_path in (REPO_ROOT / ".env", REPO_ROOT / "backend" / ".env"):
    if env_path.exists():
        load_dotenv(env_path, override=False)


def load_entries(path: Path = DATASET_PATH) -> List[Dict[str, Any]]:
    if not path.exists():
        raise FileNotFoundError(f"knowledge file not found: {path}")
    with path.open("r", encoding="utf-8") as fh:
        payload = json.load(fh)
    if not isinstance(payload, list):
        raise ValueError("knowledge payload must be a list of entries")
    return payload


def load_pdf_entries(docs_dir: Path = DOCS_DIR) -> List[Dict[str, Any]]:
    if not docs_dir.exists():
        return []
    entries: List[Dict[str, Any]] = []
    for pdf_path in sorted(docs_dir.glob("*.pdf")):
        entry = _pdf_to_entry(pdf_path)
        if entry:
            entries.append(entry)
    return entries


def _pdf_to_entry(pdf_path: Path) -> Dict[str, Any] | None:
    reader = PdfReader(str(pdf_path))
    pages = []
    for page in reader.pages:
        text = page.extract_text() or ""
        if text:
            pages.append(text.strip())
    combined = "\n".join(pages).strip()
    if not combined:
        return None
    summary = combined[:PDF_SUMMARY_LEN]
    title = pdf_path.stem.replace("_", " ").title()
    return {
        "id": f"pdf-{pdf_path.stem}",
        "title": title,
        "summary": summary,
        "source_url": str(pdf_path.name),
        "tags": ["pdf", "document"],
        "relations": [],
    }


def _validate_settings(settings: Settings) -> None:
    missing = []
    if not settings.neo4j_uri:
        missing.append("NEO4J_URI")
    if not settings.neo4j_username:
        missing.append("NEO4J_USERNAME")
    if not settings.neo4j_password:
        missing.append("NEO4J_PASSWORD")
    if missing:
        joined = ", ".join(missing)
        raise RuntimeError(f"Missing Neo4j env vars: {joined}")


def _driver(settings: Settings) -> Driver:
    auth = (settings.neo4j_username, settings.neo4j_password)
    return GraphDatabase.driver(settings.neo4j_uri, auth=auth)


def ingest(entries: Sequence[Dict[str, Any]], settings: Settings) -> None:
    _validate_settings(settings)
    driver = _driver(settings)
    database = settings.neo4j_database or None
    try:
        with driver.session(database=database) as session:
            session.execute_write(_purge_existing)
            for entry in entries:
                session.execute_write(_upsert_entry, entry)
    finally:
        driver.close()


def _purge_existing(tx):
    tx.run("MATCH (k:Knowledge) DETACH DELETE k")
    tx.run("MATCH (t:Topic) DETACH DELETE t")

def _upsert_entry(tx, entry: Dict[str, Any]):
    props = {
        "id": entry["id"],
        "title": entry.get("title", "Untitled"),
        "summary": entry.get("summary", ""),
        "source_url": entry.get("source_url"),
        "tags": entry.get("tags") or [],
        "relations": entry.get("relations") or [],
    }
    tx.run(
        """
        MERGE (k:Knowledge {id: $id})
        SET k.title = $title,
            k.summary = $summary,
            k.source_url = $source_url,
            k.updated_at = datetime()
        WITH k, $tags AS tags
        UNWIND tags AS tag
        MERGE (t:Topic {name: tag})
        MERGE (k)-[:TAGGED_WITH]->(t)
        """,
        **props,
    )
    for relation in props["relations"]:
        rel_type = relation.get("type", "RELATES_TO").upper().replace("-", "_")
        if not rel_type.isidentifier():
            rel_type = "RELATES_TO"
        tx.run(
            f"""
            MATCH (source:Knowledge {{id: $source_id}})
            MERGE (target:Knowledge {{id: $target_id}})
            MERGE (source)-[rel:{rel_type} {{description: $description}}]->(target)
            """,
            source_id=props["id"],
            target_id=relation.get("target"),
            description=relation.get("description"),
        )


def build_faiss_index(settings: Settings) -> None:
    """Build FAISS vector index after ingestion."""
    try:
        from rag_core import GraphClient, FAISS, faiss
        
        print("\nBuilding FAISS vector index...")
        
        # Check FAISS availability first
        if not FAISS or not faiss:
            print("  ⚠ Skipping vector index: faiss-cpu not installed")
            print("    Run: uv sync  (to install from pyproject.toml)")
            return
        
        # Check API key
        if not settings.google_api_key:
            print("  ⚠ Skipping vector index: GOOGLE_API_KEY not configured in .env")
            return
        
        client = GraphClient(settings)
        
        if not client.graph:
            print("  ⚠ Skipping vector index: Neo4j not connected")
            return
        
        if not client.embeddings:
            print("  ⚠ Skipping vector index: Failed to initialize embeddings")
            return
        
        client.build_vector_index()
        
        if client.vector_store:
            print("  ✓ FAISS index built successfully")
        else:
            print("  ⚠ FAISS index build failed")
            
    except Exception as exc:
        print(f"  ⚠ Vector index build failed: {exc}")


def main() -> None:
    settings = Settings()
    base_entries = load_entries()
    pdf_entries = load_pdf_entries()
    total = base_entries + pdf_entries
    print(f"Ingesting {len(total)} records into {settings.neo4j_uri} (db={settings.neo4j_database or 'neo4j'})")
    if pdf_entries:
        print(f"  • Loaded {len(pdf_entries)} entries from {DOCS_DIR}")
    if settings.aura_instance_name:
        print(f"Aura instance: {settings.aura_instance_name} ({settings.aura_instance_id})")
    
    # Ingest to Neo4j
    ingest(total, settings)
    print("✓ Neo4j ingestion complete.")
    
    # Build FAISS vector index
    build_faiss_index(settings)
    
    print("\nDone.")


if __name__ == "__main__":
    main()
