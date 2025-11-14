# Neo4j + LangChain RAG Lab (Frontend)

A pared-back Vite + React interface for showcasing how a Retrieval-Augmented Generation (RAG) flow can send prompts to a Neo4j + LangChain backend. The experience now mirrors a minimal playground: question box, retrieval-mode selector, single action button, and answer readout.

## Experience Highlights
- Light, distraction-free canvas so focus stays on the prompt, returned answer, and the new retrieval diagram.
- Retrieval mode selector documents which orchestration path the backend should take.
- Inline helper text, validation logs (see console), and Mermaid flow visualization narrate each API touch point.

## UI Composition
1. `Layout` – centers content on a bright, minimal stack.
2. `PromptPanel` – textarea plus retrieval selector and “Generate answer” CTA.
3. `ResultPanel` – compact output card for the assistant answer and retrieval metrics plus flow diagram.

## Retrieval Modes
- **Graph-first** – optimized for exact keyword/category filters (e.g., “Show me famous Korean movies”).
- **Vector** – semantic intent searches driven by tone or concepts (“Find stories about questioning reality and illusions”).
- **Hybrid** – reciprocal rank fusion of both signals, best for multi-domain or comparative prompts (“Compare The Matrix and Inception - what themes do they share?”).

## Updated Knowledge Questions
- **Movie queries:** “What makes *Inception* similar to *The Matrix*?”, “Tell me about Christopher Nolan's sci-fi films”, “What are some classic crime movies?”, “Which movies explore themes of reality and dreams?”
- **Music queries:** “What do you know about Taylor Swift's music?”, “Tell me about popular hip-hop artists”, “Which artists are known for experimental music?”, “What makes The Beatles influential?”
- **Car queries:** “What are the best electric vehicles?”, “Tell me about reliable compact cars”, “Which trucks are good for work?”, “What makes Porsche 911 special?”
- **Cross-domain queries:** “What are some popular entertainment options?”, “Tell me about American cultural icons.”

### Featured Test Prompts
Mirroring the backend RAG test plan, the UI surfaces quick-select prompts spanning all twelve categories, including:
1. “Show me famous Korean movies” (graph-first)
2. “What are the best sci-fi movies in the database?” (graph-first)
3. “Find stories about questioning reality and illusions” (vector)
4. “What are some heartbreaking emotional ballads?” (vector)
5. “What Korean content is available?” (hybrid)
6. “What vehicles use cutting-edge electric technology?” (hybrid)
7. “Compare The Matrix and Inception - what themes do they share?” (hybrid)
8. “How has electric vehicle technology evolved?” (hybrid)
9. “I love Christopher Nolan movies. What music would match that vibe?” (hybrid)
10. “What are reliable and efficient transportation options for daily commuting?” (hybrid)
11. “Show me the fastest trains in the world” (graph-first)
12. “What are the most fuel-efficient commercial aircraft?” (graph-first)
13. “Find famous ocean liners from history” (graph-first)
14. “What transportation options offer the highest speeds and performance?” (vector)
15. “What are the most luxurious ways to travel?” (vector)
16. “What transportation technologies represent cutting-edge innovation?” (vector)
17. “What Japanese transportation options are available?” (hybrid)
18. “What represents the best of European transportation?” (hybrid)
19. “How has long-distance transportation evolved over time?” (hybrid)
20. “Compare high-speed rail versus air travel for medium distances” (hybrid)
21. “How has transportation technology influenced other sectors?” (hybrid)
22. “What are the most environmentally friendly transportation options?” (hybrid)
23. “What connects different continents and cultures?” (hybrid)
24. “How do military and civilian transportation technologies compare?” (hybrid)
25. “What transportation vehicles hold world records?” (hybrid)
26. “Show me fast things” (vector)
27. “What transportation options don't use fossil fuels?” (hybrid)
28. “If I needed to travel from Tokyo to Paris, what options would I have?” (hybrid)
29. “What are the most efficient, luxurious, and technologically advanced transportation options?” (hybrid)
30. “Tell me everything about modern transportation innovation” (hybrid)
31. “What technologies influenced modern electric vehicles?” (hybrid)
32. “How have transportation advances shaped culture and society?” (hybrid)
33. “What transportation technologies seem most futuristic?” (vector)
34. “What transportation options are most cost-effective for different use cases?” (hybrid)
35. “What are the safest and most reliable forms of transportation?” (hybrid)
36. “What transportation options work best in densely populated urban areas?” (hybrid)
37. “What transportation vehicles changed the world?” (hybrid)
38. “Compare the energy efficiency of different transportation modes” (hybrid)
39. “What are some specialized or unusual transportation technologies?” (vector)
40. “How do different transportation technologies work together in modern systems?” (hybrid)

## API Surface (Demo Contracts)
- `POST /api/rag/query`
  - Required: `prompt`
  - Optional: `retrievalMode`
  - Returns: `answer`, `reasoning[]`, `citations[]`
- `GET /api/graph/context?topic=foo`
  - Still documented for parity with earlier revisions though not surfaced in the UI.

Comments above each fetch call reiterate these contracts so the frontend doubles as an API handoff artifact.

## Testing Strategy
- `ragClient.test.ts` validates happy-path parsing and error handling through mocked fetch calls.
- `App.test.tsx` keeps a smoke test over the simplified layout.

Tests rely on mocked responses, so they remain speculative yet illustrative when a live backend is unavailable. Reasoning effort stays **medium** to balance clarity and demo-readiness.
