"""Core RAG utilities shared by the FastAPI surface."""
from __future__ import annotations

import logging
import os
import time
from typing import Dict, List, Optional

from dotenv import load_dotenv
from pydantic import BaseModel, ConfigDict, Field

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))
load_dotenv()  # also attempt default .env in repo root

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("neo4j_langchain_poc")

try:  # LangChain imports are optional so the demo can boot without deps installed yet.
    from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
except Exception:  # pragma: no cover - demo safety
    ChatGoogleGenerativeAI = None  # type: ignore
    GoogleGenerativeAIEmbeddings = None  # type: ignore

try:
    from langchain_core.messages import AIMessage
    from langchain_core.prompts import ChatPromptTemplate
except Exception:  # pragma: no cover - demo safety
    AIMessage = None  # type: ignore
    ChatPromptTemplate = None  # type: ignore

try:
    from langchain_community.graphs import Neo4jGraph
except Exception:  # pragma: no cover - demo safety
    Neo4jGraph = None  # type: ignore

try:
    from langchain_community.vectorstores import FAISS
    from langchain_community.docstore.in_memory import InMemoryDocstore
    from langchain_core.documents import Document
    import faiss
except Exception:  # pragma: no cover - demo safety
    FAISS = None  # type: ignore
    InMemoryDocstore = None  # type: ignore
    Document = None  # type: ignore
    faiss = None  # type: ignore

import pickle
from pathlib import Path


DEMO_CONTEXT = [
    {
        "id": "neo4j-rag",
        "title": "Neo4j graph memory",
        "summary": "Graph neighborhoods keep higher-signal context chunks for the LLM.",
        "score": 0.92,
        "sourceUrl": "https://neo4j.com/"
    },
    {
        "id": "langchain-routing",
        "title": "LangChain RAG routing",
        "summary": "LangChain pipelines orchestrate retrieval, reasoning, and final synthesis.",
        "score": 0.84,
        "sourceUrl": "https://python.langchain.com/"
    },
    {
        "id": "gemini",
        "title": "Gemini flash",
        "summary": "Gemini completes grounded answers with cost-efficient latency.",
        "score": 0.81,
        "sourceUrl": "https://ai.google.dev/"
    },
]


class Settings:
    """Quick-and-dirty env loader to keep the vibe lightweight."""

    def __init__(self) -> None:
        logger.info("Loading settings...")
        self.neo4j_uri = os.getenv("NEO4J_URI")
        # Accept both the updated NEO4J_USERNAME and the legacy NEO4J_USER key.
        self.neo4j_username = os.getenv("NEO4J_USERNAME") or os.getenv("NEO4J_USER")
        self.neo4j_password = os.getenv("NEO4J_PASSWORD")
        self.neo4j_database = os.getenv("NEO4J_DATABASE")
        self.aura_instance_id = os.getenv("AURA_INSTANCEID")
        self.aura_instance_name = os.getenv("AURA_INSTANCENAME")
        self.google_api_key = os.getenv("GOOGLE_API_KEY")
        self.gemini_model = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
        

class KnowledgeNode(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    title: str
    summary: str
    score: float = Field(ge=0, le=1)
    source_url: Optional[str] = Field(default=None, alias="sourceUrl")


class RagQueryRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    prompt: str = Field(..., min_length=4)
    retrieval_mode: str = Field(default="hybrid", alias="retrievalMode")
    context_ids: Optional[List[str]] = Field(default=None, alias="contextIds")
    temperature: Optional[float] = Field(default=None, ge=0, le=1)


class RagResponse(BaseModel):
    answer: str
    reasoning: List[str]
    citations: List[KnowledgeNode]
    retrieval_time_ms: float = Field(..., alias="retrievalTimeMs")
    llm_time_ms: float = Field(..., alias="llmTimeMs")
    flow_diagram: str = Field(..., alias="flowDiagram")
    llm_prompt: str = Field(..., alias="llmPrompt")

    class Config:
        populate_by_name = True


class DemoLLM:
    """Fallback LLM so the server can still narrate when Gemini creds are absent."""

    def __init__(self) -> None:
        self.model = "demo-gemini"

    def invoke(self, messages):  # type: ignore[override]
        if isinstance(messages, list) and messages:
            tail = messages[-1].content if hasattr(messages[-1], "content") else str(messages[-1])
        else:
            tail = str(messages)
        text = (
            "(offline Gemini demo) I parsed the graph context and prompt and crafted "
            f"a concise answer. Core payload: {tail[:220]}"
        )
        if AIMessage is not None:
            return AIMessage(content=text)
        return text


class GraphClient:
    def __init__(self, settings: Settings):
        self.graph = None
        self.status = "neo4j:offline"
        self.settings = settings
        self.vector_store = None
        self.embeddings = None
        
        logger.info(
            "Attempting Neo4j connection uri=%s database=%s",
            settings.neo4j_uri,
            settings.neo4j_database or "neo4j",
        )
        if Neo4jGraph and settings.neo4j_uri and settings.neo4j_username and settings.neo4j_password:
            try:
                self.graph = Neo4jGraph(
                    url=settings.neo4j_uri,
                    username=settings.neo4j_username,
                    password=settings.neo4j_password,
                    database=settings.neo4j_database or None,
                )
                # Tiny ping to surface validation in the guide.
                self.graph.query("RETURN 'ok' AS status")
                self.status = "neo4j:ready"
                logger.info("Neo4j connection ready.")
            except Exception as exc:  # pragma: no cover
                print(f"[graph] fallback engaged: {exc}")
                self.graph = None
                self.status = "neo4j:fallback"
                logger.warning("Neo4j connection failed; falling back to demo context: %s", exc)
        else:
            logger.warning("Neo4j credentials missing or driver unavailable; staying offline.")
        
        # Initialize FAISS vector store
        self._init_vector_store()
    
    def _init_vector_store(self):
        """Initialize or load FAISS vector store for semantic search."""
        vector_store_path = Path(__file__).parent / "faiss_index"
        
        if not FAISS or not faiss:
            logger.warning("FAISS vector store disabled: faiss-cpu not installed")
            return
        
        if not GoogleGenerativeAIEmbeddings or not self.settings.google_api_key:
            logger.warning("FAISS vector store disabled: missing GoogleGenerativeAIEmbeddings or API key")
            return
        
        try:
            self.embeddings = GoogleGenerativeAIEmbeddings(
                model="models/embedding-001",
                google_api_key=self.settings.google_api_key
            )
            
            # Try to load existing index
            if vector_store_path.exists():
                logger.info("Loading existing FAISS index from %s", vector_store_path)
                self.vector_store = FAISS.load_local(
                    str(vector_store_path),
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
                logger.info("FAISS vector store loaded successfully")
            else:
                logger.info("No existing FAISS index found, will build on first query")
                self.vector_store = None
        except Exception as exc:
            logger.error("Failed to initialize FAISS vector store: %s", exc)
            self.vector_store = None
    
    def build_vector_index(self):
        """Build FAISS index from Neo4j knowledge nodes."""
        if not FAISS or not faiss:
            logger.warning("Cannot build vector index: faiss-cpu not installed")
            return
        
        if not self.embeddings or not self.graph:
            logger.warning("Cannot build vector index: missing embeddings or graph connection")
            return
        
        try:
            # Fetch all knowledge nodes from Neo4j
            cypher = """
                MATCH (n:Knowledge)
                OPTIONAL MATCH (n)-[:TAGGED_WITH]->(t:Topic)
                WITH n, collect(t.name) AS tags
                RETURN n.id AS id, 
                       coalesce(n.title, 'Untitled') AS title,
                       coalesce(n.summary, '') AS summary,
                       n.source_url AS source_url,
                       tags
            """
            records = self.graph.query(cypher)
            
            if not records:
                logger.warning("No knowledge nodes found in Neo4j for indexing")
                return
            
            # Create documents for FAISS
            documents = []
            for row in records:
                content = f"{row['title']}. {row['summary']}"
                metadata = {
                    "id": row["id"],
                    "title": row["title"],
                    "summary": row["summary"],
                    "source_url": row.get("source_url"),
                    "tags": row.get("tags", [])
                }
                doc = Document(page_content=content, metadata=metadata)
                documents.append(doc)
            
            logger.info("Building FAISS index with %s documents", len(documents))
            self.vector_store = FAISS.from_documents(documents, self.embeddings)
            
            # Save index
            vector_store_path = Path(__file__).parent / "faiss_index"
            self.vector_store.save_local(str(vector_store_path))
            logger.info("FAISS index built and saved to %s", vector_store_path)
            
        except Exception as exc:
            logger.error("Failed to build FAISS index: %s", exc)
    
    def vector_search(self, query: str, limit: int = 5) -> List[KnowledgeNode]:
        """Perform vector similarity search using FAISS."""
        if not self.vector_store:
            # Try to build index if it doesn't exist
            self.build_vector_index()
            if not self.vector_store:
                logger.warning("Vector search unavailable, returning empty results")
                return []
        
        try:
            # Search for similar documents
            docs_with_scores = self.vector_store.similarity_search_with_score(query, k=limit)
            
            results = []
            for doc, score in docs_with_scores:
                # Convert distance to similarity score (lower distance = higher similarity)
                # FAISS returns L2 distance, normalize to 0-1 range
                normalized_score = 1.0 / (1.0 + score)
                
                results.append(
                    KnowledgeNode(
                        id=doc.metadata["id"],
                        title=doc.metadata["title"],
                        summary=doc.metadata["summary"],
                        source_url=doc.metadata.get("source_url"),
                        score=round(normalized_score, 2)
                    )
                )
            
            logger.info("Vector search found %s results", len(results))
            return results
            
        except Exception as exc:
            logger.error("Vector search failed: %s", exc)
            return []
    
    def hybrid_search(self, query: str, limit: int = 5) -> List[KnowledgeNode]:
        """Combine vector search and graph search using Reciprocal Rank Fusion."""
        # Perform both searches with higher limits for better fusion
        vector_results = self.vector_search(query, limit=limit * 2)
        graph_results = self.topic_search(query, limit=limit * 2)
        
        # DEBUG: Log what each search found
        logger.info("HYBRID SEARCH DEBUG - Query: %s", query)
        logger.info("Vector results: %s", [f"{node.id}:{node.title}" for node in vector_results[:5]])
        logger.info("Graph results: %s", [f"{node.id}:{node.title}" for node in graph_results[:5]])
        
        # Reciprocal Rank Fusion (RRF)
        k = 60  # RRF constant
        scores: Dict[str, float] = {}
        node_map: Dict[str, KnowledgeNode] = {}
        
        # Add vector search scores
        for rank, node in enumerate(vector_results, start=1):
            rrf_score = 1.0 / (k + rank)
            scores[node.id] = scores.get(node.id, 0) + rrf_score
            node_map[node.id] = node
        
        # Add graph search scores
        for rank, node in enumerate(graph_results, start=1):
            rrf_score = 1.0 / (k + rank)
            scores[node.id] = scores.get(node.id, 0) + rrf_score
            if node.id not in node_map:
                node_map[node.id] = node
        
        # Sort by combined score
        ranked_ids = sorted(scores.keys(), key=lambda x: scores[x], reverse=True)
        
        # Return top results with normalized scores
        max_score = max(scores.values()) if scores else 1.0
        results = []
        for node_id in ranked_ids[:limit]:
            node = node_map[node_id]
            node.score = round(scores[node_id] / max_score, 2)
            results.append(node)
        
        logger.info("Hybrid search merged %s vector + %s graph results into %s final results",
                   len(vector_results), len(graph_results), len(results))
        return results

    def topic_search(self, topic: str, limit: int = 5, mode: str = "graph") -> List[KnowledgeNode]:
        logger.info("Graph topic search topic=%s limit=%s status=%s", topic, limit, self.status)
        if self.graph is None:
            return self._demo_slice(topic, limit)
        try:
            # DIVIDE: Detect category from the query
            category = self._detect_category(topic)
            keywords = self._extract_keywords(topic)
            logger.info("Detected category=%s, keywords=%s", category, keywords)
            
            if not keywords:
                keywords = [topic.lower()]
            
            # Remove category keyword from search keywords to avoid redundancy
            if category:
                keywords = [kw for kw in keywords if kw != category]
            
            # CONQUER: Build category-filtered search
            if category:
                # Narrow search to specific category
                match_clause = f"MATCH (n:Knowledge)-[:BELONGS_TO]->(cat:Knowledge {{id: $category}})"
                params = {"category": category}
            else:
                # Broad search without category filter
                match_clause = "MATCH (n:Knowledge)"
                params = {}
            
            # Build scoring expression for remaining keywords
            if keywords:
                score_parts = []
                for i, kw in enumerate(keywords):
                    score_parts.append(
                        f"CASE WHEN toLower(n.title) CONTAINS toLower($kw_{i}) THEN 5 ELSE 0 END + "
                        f"CASE WHEN toLower(n.summary) CONTAINS toLower($kw_{i}) THEN 2 ELSE 0 END + "
                        f"CASE WHEN EXISTS {{MATCH (n)-[:TAGGED_WITH]->(t:Topic) WHERE toLower(t.name) CONTAINS toLower($kw_{i})}} THEN 3 ELSE 0 END"
                    )
                    params[f"kw_{i}"] = kw
                
                score_expression = " + ".join(score_parts)
                
                # Build WHERE clause for keywords
                where_clauses = []
                for i, kw in enumerate(keywords):
                    where_clauses.append(
                        f"(toLower(n.title) CONTAINS toLower($kw_{i}) OR "
                        f"toLower(n.summary) CONTAINS toLower($kw_{i}) OR "
                        f"EXISTS {{MATCH (n)-[:TAGGED_WITH]->(t:Topic) WHERE toLower(t.name) CONTAINS toLower($kw_{i})}})"
                    )
                where_condition = " OR ".join(where_clauses)
                
                cypher = (
                    f"{match_clause}\n"
                    f"WHERE {where_condition}\n"
                    f"WITH n, ({score_expression}) AS relevance_score\n"
                    f"WHERE relevance_score > 0\n"
                    f"OPTIONAL MATCH (n)-[:TAGGED_WITH]->(t:Topic)\n"
                    f"WITH n, relevance_score, collect(t.name) AS tags\n"
                    f"RETURN n.id AS id, n.source_url AS source_url, "
                    f"coalesce(n.title,'Untitled') AS title, "
                    f"coalesce(n.summary, '') AS summary, "
                    f"tags, "
                    f"relevance_score\n"
                    f"ORDER BY relevance_score DESC\n"
                    f"LIMIT $limit"
                )
            else:
                # No keywords, just return top nodes from category
                cypher = (
                    f"{match_clause}\n"
                    f"OPTIONAL MATCH (n)-[:TAGGED_WITH]->(t:Topic)\n"
                    f"WITH n, collect(t.name) AS tags\n"
                    f"RETURN n.id AS id, n.source_url AS source_url, "
                    f"coalesce(n.title,'Untitled') AS title, "
                    f"coalesce(n.summary, '') AS summary, "
                    f"tags, "
                    f"1 AS relevance_score\n"
                    f"LIMIT $limit"
                )
            
            params["limit"] = limit
            
            records = self.graph.query(cypher, params)
            hydrated = []
            for idx, row in enumerate(records):
                relevance = row.get("relevance_score", 1)
                # Normalize score to 0-1 range
                max_score = len(keywords) * 10 if keywords else 1
                normalized_score = min(1.0, relevance / max_score)
                hydrated.append(
                    KnowledgeNode(
                        id=str(row.get("id", f"neo4j-{idx}")),
                        title=row.get("title", "Neo4j node"),
                        summary=row.get("summary", ""),
                        score=round(normalized_score, 2),
                        source_url=row.get("source_url"),
                    )
                )
            logger.info("Found %s nodes from Neo4j (category=%s)", len(hydrated), category or "any")
            return hydrated or self._demo_slice(topic, limit)
        except Exception as exc:  # pragma: no cover
            print(f"[graph] query fallback: {exc}")
            self.status = "neo4j:error"
            logger.error("Neo4j query failed (%s); returning demo slice.", exc)
            return self._demo_slice(topic, limit)
    
    def _detect_category(self, text: str) -> str | None:
        """Detect primary category from query text."""
        text_lower = text.lower()
        # Check for explicit category mentions
        categories = {
            "movies": ["movie", "movies", "film", "films", "cinema"],
            "music": ["music", "song", "songs", "artist", "artists", "band", "bands", "album", "albums"],
            "cars": ["car", "cars", "vehicle", "vehicles", "automotive", "auto"]
        }
        
        for category_id, keywords in categories.items():
            if any(kw in text_lower for kw in keywords):
                return category_id
        
        return None
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract meaningful keywords from a text prompt."""
        # Remove common question words and punctuation
        stop_words = {"what", "how", "why", "when", "where", "who", "which", "the", "a", "an", 
                      "is", "are", "was", "were", "be", "been", "being", "have", "has", "had",
                      "do", "does", "did", "will", "would", "could", "should", "may", "might",
                      "can", "about", "make", "makes", "tell", "me", "similar", "to", "and", "or"}
        
        # Clean and split text
        words = text.lower().replace("?", "").replace("!", "").replace(",", "").split()
        
        # Filter out stop words and short words
        keywords = [w for w in words if w not in stop_words and len(w) > 2]
        
        # Return unique keywords (limit to 5 most relevant)
        return list(dict.fromkeys(keywords))[:5]

    def _demo_slice(self, topic: str, limit: int) -> List[KnowledgeNode]:
        filtered = [n for n in DEMO_CONTEXT if topic.lower() in n["title"].lower() or topic.lower() in n["summary"].lower()]
        pool = filtered or DEMO_CONTEXT
        return [KnowledgeNode(**node) for node in pool[:limit]]

    def fetch_relations(self, node_ids: List[str]) -> List[Dict[str, str]]:
        if not node_ids:
            return []
        if self.graph is None:
            return self._demo_relations(node_ids)
        try:
            cypher = (
                "MATCH (a:Knowledge)-[r]->(b:Knowledge) "
                "WHERE a.id IN $ids AND b.id IN $ids "
                "RETURN a.id AS source, type(r) AS type, b.id AS target"
            )
            rows = self.graph.query(cypher, {"ids": node_ids})
            return [
                {
                    "source": row.get("source"),
                    "target": row.get("target"),
                    "type": row.get("type", "RELATES_TO"),
                }
                for row in rows
                if row.get("source") and row.get("target")
            ]
        except Exception as exc:  # pragma: no cover
            logger.error("Failed to fetch relations: %s", exc)
            return self._demo_relations(node_ids)

    def _demo_relations(self, node_ids: List[str]) -> List[Dict[str, str]]:
        edges = []
        for idx in range(len(node_ids) - 1):
            edges.append({"source": node_ids[idx], "target": node_ids[idx + 1], "type": "DEMO_LINK"})
        return edges


class RagEngine:
    def __init__(self, graph_client: GraphClient, settings: Settings):
        self.graph_client = graph_client
        self.settings = settings
        self.llm = self._build_llm(settings)
        self.prompt = (
            ChatPromptTemplate.from_messages(
                [
                    ("system", "You are a graph-grounded AI that cites Neo4j findings."),
                    (
                        "human",
                        "Prompt: {question}\nGraph context:\n{context}\n"
                        "Reply with a concise answer that references node titles.",
                    ),
                ]
            )
            if ChatPromptTemplate
            else None
        )

    def _build_llm(self, settings: Settings):
        if ChatGoogleGenerativeAI and settings.google_api_key:
            try:
                return ChatGoogleGenerativeAI(
                    model=settings.gemini_model,
                    google_api_key=settings.google_api_key,
                    temperature=0.2,
                )
            except Exception as exc:  # pragma: no cover
                print(f"[llm] falling back to demo after error: {exc}")
                logger.error("Gemini client init failed: %s; falling back to DemoLLM", exc)
        else:
            logger.warning("GOOGLE_API_KEY missing; DemoLLM will be used.")
        return DemoLLM()

    @property
    def llm_name(self) -> str:
        if hasattr(self.llm, "model"):
            return getattr(self.llm, "model")
        return self.llm.__class__.__name__

    def generate(self, payload: RagQueryRequest) -> RagResponse:
        topic_hint = payload.context_ids[0] if payload.context_ids else payload.prompt
        retrieval_start = time.perf_counter()
        
        # Select search strategy based on retrieval mode
        mode = payload.retrieval_mode.lower() if payload.retrieval_mode else "hybrid"
        
        if mode == "hybrid":
            citations = self.graph_client.hybrid_search(topic_hint, limit=4)
        elif mode == "vector":
            citations = self.graph_client.vector_search(topic_hint, limit=4)
        elif mode == "graph-first" or mode == "graph":
            citations = self.graph_client.topic_search(topic_hint, limit=4)
        else:
            # Default to hybrid
            citations = self.graph_client.hybrid_search(topic_hint, limit=4)
        
        retrieval_time_ms = (time.perf_counter() - retrieval_start) * 1000
        relations = self.graph_client.fetch_relations([node.id for node in citations])
        context_text = "\n".join(f"- {node.title}: {node.summary}" for node in citations)
        run_temperature = payload.temperature if payload.temperature is not None else 0.2
        if hasattr(self.llm, "temperature"):
            setattr(self.llm, "temperature", run_temperature)  # vibe: mutate on the fly for demos.

        if self.prompt:
            messages = self.prompt.format_messages(question=payload.prompt, context=context_text)
            # Extract the formatted prompt for frontend display
            llm_prompt = f"Question: {payload.prompt}\nContext: {context_text}"
        else:
            messages = [f"Prompt: {payload.prompt}\nContext: {context_text}"]
            llm_prompt = f"Prompt: {payload.prompt}\nContext: {context_text}"

        llm_start = time.perf_counter()
        raw_answer = self.llm.invoke(messages)
        llm_time_ms = (time.perf_counter() - llm_start) * 1000
        answer_text = self._extract_content(raw_answer)
        reasoning = [
            f"retrieval_mode={payload.retrieval_mode}",
            f"context_nodes={len(citations)}",
            f"llm_model={self.llm_name}",
        ]
        logger.info(
            "RAG attempt prompt_len=%s context_nodes=%s llm=%s graph_status=%s",
            len(payload.prompt),
            len(citations),
            self.llm_name,
            self.graph_client.status,
        )
        flow_diagram = build_flow_diagram(payload.retrieval_mode, citations, relations)
        return RagResponse(
            answer=answer_text,
            reasoning=reasoning,
            citations=citations,
            retrieval_time_ms=round(retrieval_time_ms, 2),
            llm_time_ms=round(llm_time_ms, 2),
            flow_diagram=flow_diagram,
            llm_prompt=llm_prompt,
        )

    @staticmethod
    def _extract_content(raw) -> str:
        if AIMessage is not None and isinstance(raw, AIMessage):
            return raw.content
        if isinstance(raw, dict) and "content" in raw:
            return str(raw["content"])
        return str(raw)


def build_flow_diagram(mode: str, citations: List[KnowledgeNode], relations: List[Dict[str, str]]) -> str:
    """Render a mermaid diagram describing the retrieval flow using actual context nodes."""
    lines = ["graph TB"]
    
    # Build node ID mapping
    mermaid_ids: Dict[str, str] = {}
    for idx, node in enumerate(citations, start=1):
        safe_id = sanitize_mermaid_id(f"{node.id}_{idx}")
        mermaid_ids[node.id] = safe_id
    
    if mode == "hybrid":
        # Hybrid: Vector + Graph combined with RRF
        lines.extend([
            "    prompt([User Prompt])",
            "    prompt --> path1[Path 1: Vector Search]",
            "    prompt --> path2[Path 2: Graph Search]",
            "    ",
            "    path1 --> embed[Google Embeddings]",
            "    embed --> faiss[(FAISS Index)]",
            "    faiss --> vec_results[Vector Results]",
            "    ",
            "    path2 --> detect[Category Detection]",
            "    detect --> extract[Keyword Extraction]",
            "    extract --> cypher[Cypher Query]",
            "    cypher --> neo4j[(Neo4j Graph)]",
            "    neo4j --> graph_results[Graph Results]",
            "    ",
            "    vec_results --> rrf[RRF Fusion]",
            "    graph_results --> rrf",
            "    rrf --> ranked[Ranked Results]",
        ])
        
        # Add retrieved nodes
        for idx, node in enumerate(citations, start=1):
            safe_id = mermaid_ids[node.id]
            label = node.title.replace('"', "'")
            lines.append(f"    ranked --> {safe_id}[\"{label}\"]")
        
        if citations:
            # Show relationships between nodes
            for rel in relations:
                source = mermaid_ids.get(rel.get("source"))
                target = mermaid_ids.get(rel.get("target"))
                if source and target:
                    relation_label = rel.get("type", "RELATES_TO").replace("_", " ")
                    lines.append(f"    {source} -.->|{relation_label}| {target}")
            
            # Connect to synthesis
            lines.append("    ranked --> context[Build Context]")
        else:
            lines.append("    ranked --> context[Build Context]")
            
    elif mode == "graph-first":
        # Graph-first: Start with graph traversal, expand via relationships
        lines.extend([
            "    prompt([User Prompt]) --> parse[Parse Entities]",
            "    parse --> match[Match in Graph]",
            "    match --> kg[(Neo4j Knowledge Graph)]",
            "    kg --> traverse[Traverse Relationships]",
        ])
        
        # Add retrieved nodes with relationships
        if citations:
            first_node = mermaid_ids[citations[0].id]
            first_label = citations[0].title.replace('"', "'")
            lines.append(f"    traverse --> {first_node}[\"{first_label}\"]")
            lines.append(f"    {first_node} --> expand[Expand Neighborhood]")
            
            # Show other nodes as expansions
            for idx, node in enumerate(citations[1:], start=2):
                safe_id = mermaid_ids[node.id]
                label = node.title.replace('"', "'")
                lines.append(f"    expand --> {safe_id}[\"{label}\"]")
            
            # Show relationships
            for rel in relations:
                source = mermaid_ids.get(rel.get("source"))
                target = mermaid_ids.get(rel.get("target"))
                if source and target:
                    relation_label = rel.get("type", "RELATES_TO").replace("_", " ")
                    lines.append(f"    {source} -.->|{relation_label}| {target}")
            
            lines.append("    expand --> context[Build Context]")
        else:
            lines.append("    traverse --> context[Build Context]")
    
    elif mode == "vector":
        # Vector-only: Pure semantic search
        lines.extend([
            "    prompt([User Prompt]) --> embed[Google Embeddings]",
            "    embed --> faiss[(FAISS Vector Index)]",
            "    faiss --> similarity[Similarity Search]",
            "    similarity --> ranked[Top-K Results]",
        ])
        
        # Add retrieved nodes
        for idx, node in enumerate(citations, start=1):
            safe_id = mermaid_ids[node.id]
            label = node.title.replace('"', "'")
            lines.append(f"    ranked --> {safe_id}[\"{label}\"]")
        
        if citations:
            first_key = mermaid_ids[citations[0].id]
            lines.append(f"    {first_key} --> context[Build Context]")
        else:
            lines.append("    ranked --> context[Build Context]")
    
    else:
        # Default/other modes
        lines.extend([
            "    prompt([User Prompt]) --> retrieval[Retrieval Engine]",
            "    retrieval --> kg[(Neo4j Knowledge Graph)]",
        ])
        
        for idx, node in enumerate(citations, start=1):
            safe_id = mermaid_ids[node.id]
            label = node.title.replace('"', "'")
            lines.append(f"    kg --> {safe_id}[\"{label}\"]")
        
        if citations:
            first_key = mermaid_ids[citations[0].id]
            lines.append(f"    {first_key} --> context[Build Context]")
        else:
            lines.append("    kg --> context[Build Context]")
    
    # Final synthesis steps (common to all modes)
    lines.extend([
        "    context --> llm[LLM Generation]",
        "    llm --> answer([Answer])",
        "    answer --> user((User))",
    ])
    
    return "\n".join(lines)


def sanitize_mermaid_id(value: str) -> str:
    return "".join(ch if ch.isalnum() else "_" for ch in value)


settings = Settings()
graph_client = GraphClient(settings)
engine = RagEngine(graph_client, settings)
