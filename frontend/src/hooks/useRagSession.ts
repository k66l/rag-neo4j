import { useCallback, useState } from 'react';
import type { RagResponse } from '../types';
import { submitRagQuery, type RagQueryPayload } from '../services/ragClient';

const demoResponse: RagResponse = {
  answer:
    "For the intense, complex, and dark vibe of Christopher Nolan films like *Inception (2010)* and *The Dark Knight (2008)*, you'd likely enjoy cinematic orchestral scores, dark ambient, or industrial music. These styles often mirror the tension found in *Thriller & Horror Movies*.",
  reasoning: ['retrieval_mode=hybrid', 'context_nodes=4', 'llm_model=models/gemini-2.5-flash'],
  citations: [
    {
      id: 'movie_inception',
      title: 'Inception (2010)',
      summary:
        'Christopher Nolan sci-fi heist film exploring dream layers, subconscious heists, and ambiguous reality.',
      score: 1,
      sourceUrl: 'https://www.imdb.com/title/tt1375666/'
    },
    {
      id: 'movie_dark_knight',
      title: 'The Dark Knight (2008)',
      summary: 'Gritty superhero film where Batman confronts the Joker’s escalating chaos in Gotham City.',
      score: 0.96,
      sourceUrl: 'https://www.imdb.com/title/tt0468569/'
    },
    {
      id: 'movie_whiplash',
      title: 'Whiplash (2014)',
      summary: 'Intense drama about a jazz drummer and his abusive, perfectionist instructor.',
      score: 0.92,
      sourceUrl: 'https://www.imdb.com/title/tt2582802/'
    },
    {
      id: 'tag_movies_thriller',
      title: 'Thriller & Horror Movies',
      summary: 'Films designed to create tension, suspense, or fear through psychological or physical peril.',
      score: 0.49,
      sourceUrl: 'https://www.imdb.com/search/title/?genres=thriller,horror'
    }
  ],
  retrievalTimeMs: 1244.1,
  llmTimeMs: 5777.89,
  flowDiagram: `graph TB
    prompt([User Prompt])
    prompt --> path1[Path 1: Vector Search]
    prompt --> path2[Path 2: Graph Search]
    
    path1 --> embed[Google Embeddings]
    embed --> faiss[(FAISS Index)]
    faiss --> vec_results[Vector Results]
    
    path2 --> detect[Category Detection]
    detect --> extract[Keyword Extraction]
    extract --> cypher[Cypher Query]
    cypher --> neo4j[(Neo4j Graph)]
    neo4j --> graph_results[Graph Results]
    
    vec_results --> rrf[RRF Fusion]
    graph_results --> rrf
    rrf --> ranked[Ranked Results]
    ranked --> movie_inception_1["Inception (2010)"]
    ranked --> movie_dark_knight_2["The Dark Knight (2008)"]
    ranked --> movie_whiplash_3["Whiplash (2014)"]
    ranked --> tag_movies_thriller_4["Thriller & Horror Movies"]
    ranked --> context[Build Context]
    context --> llm[LLM Generation]
    llm --> answer([Answer])
    answer --> user((User))`,
  llmPrompt: `Question: I love Christopher Nolan movies. What music would match that vibe?
Context: - Inception (2010): Christopher Nolan sci-fi heist film exploring dream layers, subconscious heists, and ambiguous reality.
- The Dark Knight (2008): Gritty superhero film where Batman confronts the Joker’s escalating chaos in Gotham City.
- Whiplash (2014): Intense drama about a jazz drummer and his abusive, perfectionist instructor.
- Thriller & Horror Movies: Films designed to create tension, suspense, or fear through psychological or physical peril.`
};

export type RetrievalMode = 'hybrid' | 'graph-first' | 'vector';

const useRagSession = () => {
  const [prompt, setPrompt] = useState('Show me famous Korean movies');
  const [lastQuestion, setLastQuestion] = useState('Show me famous Korean movies');
  const [answer, setAnswer] = useState<RagResponse | null>(demoResponse);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const runQuery = useCallback(
    async (retrievalMode: RetrievalMode) => {
      setIsLoading(true);
      setError(null);
      setLastQuestion(prompt);
      try {
        const payload: RagQueryPayload = {
          prompt,
          retrievalMode
        };
        const response = await submitRagQuery(payload);
        console.info('[validation] rag response accepted', { answerChars: response.answer.length });
        setAnswer(response);
      } catch (queryError) {
        console.warn('[validation] rag fallback engaged', queryError);
        setError('Showing demo answer because the API is offline.');
        setAnswer(demoResponse);
      } finally {
        setIsLoading(false);
      }
    },
    [prompt]
  );

  return {
    prompt,
    setPrompt,
    lastQuestion,
    answer,
    isLoading,
    error,
    runQuery
  };
};

export default useRagSession;
