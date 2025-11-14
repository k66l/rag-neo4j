import type { KnowledgeNode, RagResponse } from '../types';

export type RagQueryPayload = {
  prompt: string;
  contextIds?: string[];
  temperature?: number;
  retrievalMode?: string;
};

const API_BASE = 'http://localhost:8000/api';

export async function submitRagQuery(payload: RagQueryPayload): Promise<RagResponse> {
  // Purpose: request a Neo4j-grounded answer; requires prompt text plus optional context node ids and retrieval mode metadata.
  const response = await fetch(`${API_BASE}/rag/query`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });

  if (!response.ok) {
    throw new Error(`RAG query failed (${response.status})`);
  }

  const data = (await response.json()) as RagResponse;
  console.info('[validation] rag/query ok', { citations: data.citations.length, reasoning: data.reasoning.length });
  return data;
}

export async function fetchContextSeeds(topic: string): Promise<KnowledgeNode[]> {
  // Purpose: load a ranked slice of the Neo4j neighborhood; requires a topic string that maps to a graph pattern.
  const response = await fetch(`${API_BASE}/graph/context?topic=${encodeURIComponent(topic)}`);

  if (!response.ok) {
    throw new Error(`Context fetch failed (${response.status})`);
  }

  const data = (await response.json()) as KnowledgeNode[];
  console.info('[validation] graph/context ok', { nodes: data.length, topic });
  return data;
}
