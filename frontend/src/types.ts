export type KnowledgeNode = {
  id: string;
  title: string;
  summary: string;
  score: number;
  sourceUrl?: string;
};

export type RagResponse = {
  answer: string;
  citations: KnowledgeNode[];
  reasoning: string[];
  retrievalTimeMs?: number;
  llmTimeMs?: number;
  flowDiagram?: string;
  llmPrompt?: string;
};
