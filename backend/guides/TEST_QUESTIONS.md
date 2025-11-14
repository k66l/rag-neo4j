# RAG Test Questions

This document contains 10 carefully crafted questions to test different aspects of the hybrid search system (vector search, graph search, and hybrid RRF fusion).

## Test Setup

```bash
# Start the backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Or use the test script provided at the end
```

---

## Category 1: Exact Keyword Matching (Graph Search Advantage)

### Q1: Korean Cinema
**Question:** "Show me famous Korean movies"

**Best Mode:** `graph-first`

**Why:** Clear category detection ("movies") + exact keyword match ("korean")

**Expected Results:**
- Parasite (2019) - High relevance

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Show me famous Korean movies", "retrievalMode": "graph-first"}'
```

---

### Q2: Genre-Specific Search
**Question:** "What are the best sci-fi movies in the database?"

**Best Mode:** `graph-first`

**Why:** Tag-based search ("sci-fi") + category filter ("movies")

**Expected Results:**
- The Matrix (1999)
- Inception (2010)
- Interstellar (2014)
- Blade Runner 2049 (2017)

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What are the best sci-fi movies in the database?", "retrievalMode": "graph-first"}'
```

---

## Category 2: Semantic/Conceptual Queries (Vector Search Advantage)

### Q3: Conceptual Theme Search
**Question:** "Find stories about questioning reality and illusions"

**Best Mode:** `vector`

**Why:** No exact keywords, requires semantic understanding of themes

**Expected Results:**
- The Matrix (1999) - Simulated reality
- Inception (2010) - Dream layers
- Potentially: Fight Club, Blade Runner 2049

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Find stories about questioning reality and illusions", "retrievalMode": "vector"}'
```

---

### Q4: Emotional/Mood-Based Search
**Question:** "What are some heartbreaking emotional ballads?"

**Best Mode:** `vector`

**Why:** Requires understanding of emotional tone, not explicit genre tags

**Expected Results:**
- Adele - Known for emotional ballads
- Taylor Swift - Narrative emotional songs
- Potentially: Ed Sheeran, The Weeknd

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What are some heartbreaking emotional ballads?", "retrievalMode": "vector"}'
```

---

## Category 3: Hybrid Advantage (Best of Both)

### Q5: Multi-Faceted Query
**Question:** "What Korean content is available?"

**Best Mode:** `hybrid`

**Why:** Keyword match ("korean") + needs to span multiple categories (movies, music)

**Expected Results:**
- Parasite (2019) - Korean movie
- BTS - Korean boy band
- Spirited Away - Japanese (related Asian cinema)

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What Korean content is available?", "retrievalMode": "hybrid"}'
```

---

### Q6: Technology + Innovation Query
**Question:** "What vehicles use cutting-edge electric technology?"

**Best Mode:** `hybrid`

**Why:** Semantic understanding ("cutting-edge") + keyword matching ("electric")

**Expected Results:**
- Tesla Model S
- Lucid Air
- Rivian R1T
- Hyundai Ioniq 5
- Kia EV6

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What vehicles use cutting-edge electric technology?", "retrievalMode": "hybrid"}'
```

---

## Category 4: Reasoning & Comparison Questions

### Q7: Comparative Analysis
**Question:** "Compare The Matrix and Inception - what themes do they share?"

**Best Mode:** `hybrid`

**Why:** Requires finding specific items + understanding conceptual relationships

**Expected Results:**
- Both movies found
- LLM should identify: reality questioning, layered worlds, action sequences
- Relationship: SIMILAR_TO edge between them

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Compare The Matrix and Inception - what themes do they share?", "retrievalMode": "hybrid"}'
```

---

### Q8: Evolution & Trend Query
**Question:** "How has electric vehicle technology evolved?"

**Best Mode:** `hybrid`

**Why:** Temporal understanding + category filtering

**Expected Results:**
- Early: Nissan Leaf (pioneering)
- Mid: Tesla Model S, BMW i3
- Recent: Lucid Air, Rivian R1T (luxury/adventure)

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "How has electric vehicle technology evolved?", "retrievalMode": "hybrid"}'
```

---

## Category 5: Complex Multi-Domain Queries

### Q9: Cross-Domain Recommendation
**Question:** "I love Christopher Nolan movies. What music would match that vibe?"

**Best Mode:** `hybrid`

**Why:** Cross-domain reasoning, semantic mood matching

**Expected Results:**
- Nolan movies: Inception, Interstellar, The Dark Knight
- Music suggestions: Radiohead (experimental), Daft Punk (soundscapes), Hans Zimmer references

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "I love Christopher Nolan movies. What music would match that vibe?", "retrievalMode": "hybrid"}'
```

---

### Q10: Attribute-Based Reasoning
**Question:** "What are reliable and efficient transportation options for daily commuting?"

**Best Mode:** `hybrid`

**Why:** Attribute matching (reliable, efficient) + use-case understanding

**Expected Results:**
- Toyota Corolla - "reliable, efficient, mass-market"
- Honda Civic - "efficient daily drivers"
- Toyota Prius - "fuel-saving, efficient"
- Potentially: Nissan Leaf (electric commuter)

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What are reliable and efficient transportation options for daily commuting?", "retrievalMode": "hybrid"}'
```

---

## Automated Test Script

Save as `test_rag.sh`:

```bash
#!/bin/bash

BASE_URL="http://localhost:8000/api/rag/query"

echo "🧪 RAG System Test Suite"
echo "========================"
echo ""

test_query() {
  local num=$1
  local prompt=$2
  local mode=$3
  
  echo "Test $num: $prompt"
  echo "Mode: $mode"
  
  response=$(curl -s -X POST "$BASE_URL" \
    -H "Content-Type: application/json" \
    -d "{\"prompt\": \"$prompt\", \"retrievalMode\": \"$mode\"}")
  
  echo "Citations found: $(echo $response | jq -r '.citations | length')"
  echo "Retrieval time: $(echo $response | jq -r '.retrievalTimeMs')ms"
  echo "LLM time: $(echo $response | jq -r '.llmTimeMs')ms"
  echo "Top citation: $(echo $response | jq -r '.citations[0].title')"
  echo ""
  echo "---"
  echo ""
}

# Run tests
test_query 1 "Show me famous Korean movies" "graph-first"
test_query 2 "What are the best sci-fi movies in the database?" "graph-first"
test_query 3 "Find stories about questioning reality and illusions" "vector"
test_query 4 "What are some heartbreaking emotional ballads?" "vector"
test_query 5 "What Korean content is available?" "hybrid"
test_query 6 "What vehicles use cutting-edge electric technology?" "hybrid"
test_query 7 "Compare The Matrix and Inception - what themes do they share?" "hybrid"
test_query 8 "How has electric vehicle technology evolved?" "hybrid"
test_query 9 "I love Christopher Nolan movies. What music would match that vibe?" "hybrid"
test_query 10 "What are reliable and efficient transportation options for daily commuting?" "hybrid"

echo "✅ Test suite complete!"
```

Make executable and run:
```bash
chmod +x test_rag.sh
./test_rag.sh
```

---

## Expected Behavior Comparison

| Query Type | Graph-First | Vector | Hybrid |
|------------|------------|--------|--------|
| Exact keywords | ⭐⭐⭐ | ⭐ | ⭐⭐⭐ |
| Category filtering | ⭐⭐⭐ | ⭐ | ⭐⭐⭐ |
| Semantic similarity | ⭐ | ⭐⭐⭐ | ⭐⭐⭐ |
| Conceptual themes | ⭐ | ⭐⭐⭐ | ⭐⭐ |
| Cross-domain reasoning | ⭐ | ⭐⭐ | ⭐⭐⭐ |
| Relationship-aware | ⭐⭐⭐ | ⭐ | ⭐⭐⭐ |

## Success Metrics

- **Precision**: Did you get the expected items?
- **Relevance**: Are results ranked correctly?
- **Speed**: Check `retrievalTimeMs` + `llmTimeMs`
- **Coverage**: Does hybrid find more relevant items than single mode?
- **Reasoning**: Does the LLM properly cite retrieved context?

## Debugging Tips

1. **Low relevance scores?**
   - Check vector index exists: `GET /api/status`
   - Rebuild index: `POST /api/vector/build`

2. **Wrong category results?**
   - Verify category detection in logs
   - Check Neo4j relationships are correct

3. **Missing expected results?**
   - Increase `limit` parameter in query
   - Check node content in `knowledge.json`

4. **Slow queries?**
   - Hybrid searches take 150-500ms (normal)
   - Check Neo4j connection latency
   - FAISS should be <100ms for vector search

---

## Category 6: Transportation-Specific Tests (Graph Search Advantage)

### Q11: High-Speed Rail Search
**Question:** "Show me the fastest trains in the world"

**Best Mode:** `graph-first`

**Why:** Exact keyword matching ("trains") + category detection

**Expected Results:**
- Shinkansen (320 km/h)
- TGV (574.8 km/h record)
- ICE (300 km/h)
- Maglev (430 km/h)

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Show me the fastest trains in the world", "retrievalMode": "graph-first"}'
```

---

### Q12: Aviation Efficiency Query
**Question:** "What are the most fuel-efficient commercial aircraft?"

**Best Mode:** `graph-first`

**Why:** Category-specific search with exact keywords

**Expected Results:**
- Boeing 787 Dreamliner (20% fuel efficiency)
- Airbus A350 XWB (25% fuel efficiency)

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What are the most fuel-efficient commercial aircraft?", "retrievalMode": "graph-first"}'
```

---

### Q13: Maritime History Search
**Question:** "Find famous ocean liners from history"

**Best Mode:** `graph-first`

**Why:** Historical category + exact keyword matching

**Expected Results:**
- RMS Titanic (1912 disaster)
- RMS Queen Mary (luxury liner, now hotel)

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Find famous ocean liners from history", "retrievalMode": "graph-first"}'
```

---

## Category 7: Transportation Semantic Queries (Vector Search Advantage)

### Q14: Speed & Performance Query
**Question:** "What transportation options offer the highest speeds and performance?"

**Best Mode:** `vector`

**Why:** Semantic understanding of "speed" and "performance" concepts

**Expected Results:**
- Concorde (supersonic Mach 2.04)
- Maglev train (430 km/h)
- Shinkansen (320 km/h)
- TGV (speed record holder)

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What transportation options offer the highest speeds and performance?", "retrievalMode": "vector"}'
```

---

### Q15: Luxury Travel Query
**Question:** "What are the most luxurious ways to travel?"

**Best Mode:** `vector`

**Why:** Requires understanding of "luxury" concept across domains

**Expected Results:**
- Concorde (luxury supersonic)
- RMS Queen Mary (luxury liner)
- Lucid Air (luxury electric car)
- Boeing 787 (passenger comfort)

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What are the most luxurious ways to travel?", "retrievalMode": "vector"}'
```

---

### Q16: Innovation & Technology Query
**Question:** "What transportation technologies represent cutting-edge innovation?"

**Best Mode:** `vector`

**Why:** Semantic understanding of "innovation" and "cutting-edge"

**Expected Results:**
- Maglev train (magnetic levitation)
- Nuclear submarine (advanced underwater)
- Boeing 787 (composite materials)
- Concorde (supersonic technology)

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What transportation technologies represent cutting-edge innovation?", "retrievalMode": "vector"}'
```

---

## Category 8: Cross-Domain Transportation Queries (Hybrid Advantage)

### Q17: International Transportation Query
**Question:** "What Japanese transportation options are available?"

**Best Mode:** `hybrid`

**Why:** Keyword match ("japanese") + semantic understanding across categories

**Expected Results:**
- Shinkansen (Japanese train)
- Spirited Away (Japanese animated film - cultural connection)
- Toyota/Lexus cars (Japanese automotive)

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What Japanese transportation options are available?", "retrievalMode": "hybrid"}'
```

---

### Q18: European Transportation Excellence
**Question:** "What represents the best of European transportation?"

**Best Mode:** `hybrid`

**Why:** Regional search + semantic understanding of "excellence"

**Expected Results:**
- TGV (French high-speed train)
- Airbus A350 (European aircraft)
- ICE (German train)
- Porsche/BMW (European cars)

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What represents the best of European transportation?", "retrievalMode": "hybrid"}'
```

---

### Q19: Transportation Evolution Timeline
**Question:** "How has long-distance transportation evolved over time?"

**Best Mode:** `hybrid`

**Why:** Temporal understanding + cross-domain comparison

**Expected Results:**
- Ocean liners (Titanic/Queen Mary - early 20th century)
- Concorde (supersonic era)
- Modern aircraft (787/A350)
- High-speed rail (Shinkansen/TGV)

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "How has long-distance transportation evolved over time?", "retrievalMode": "hybrid"}'
```

---

## Category 9: Advanced Reasoning & Comparison

### Q20: Transportation Mode Comparison
**Question:** "Compare high-speed rail versus air travel for medium distances"

**Best Mode:** `hybrid`

**Why:** Requires finding specific items + comparative analysis

**Expected Results:**
- TGV vs Airbus A350 (direct competitors)
- Speed, efficiency, environmental impact comparison
- Relationship: COMPETES_WITH edge between them

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Compare high-speed rail versus air travel for medium distances", "retrievalMode": "hybrid"}'
```

---

### Q21: Technology Transfer Analysis
**Question:** "How has transportation technology influenced other sectors?"

**Best Mode:** `hybrid`

**Why:** Cross-domain relationship analysis

**Expected Results:**
- Maglev → Tesla (revolutionary technology)
- Concorde → Lucid Air (luxury transportation)
- Shinkansen → Maglev (technology influence)

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "How has transportation technology influenced other sectors?", "retrievalMode": "hybrid"}'
```

---

### Q22: Environmental Impact Query
**Question:** "What are the most environmentally friendly transportation options?"

**Best Mode:** `hybrid`

**Why:** Semantic understanding of "environmental" + factual data

**Expected Results:**
- Electric vehicles (Tesla, Nissan Leaf)
- High-speed rail (efficient mass transit)
- Modern aircraft (fuel efficient)

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What are the most environmentally friendly transportation options?", "retrievalMode": "hybrid"}'
```

---

## Category 10: Complex Multi-Modal Queries

### Q23: Global Transportation Network
**Question:** "What connects different continents and cultures?"

**Best Mode:** `hybrid`

**Why:** Multi-domain semantic search

**Expected Results:**
- Boeing 787/A350 (international flights)
- Ocean liners (historical global connections)
- Cultural exchanges through transportation

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What connects different continents and cultures?", "retrievalMode": "hybrid"}'
```

---

### Q24: Military & Civilian Applications
**Question:** "How do military and civilian transportation technologies compare?"

**Best Mode:** `hybrid`

**Why:** Cross-sector analysis

**Expected Results:**
- Nuclear submarine (military)
- Commercial aircraft (civilian)
- Technology crossover and differences

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "How do military and civilian transportation technologies compare?", "retrievalMode": "hybrid"}'
```

---

### Q25: Speed Records & Achievements
**Question:** "What transportation vehicles hold world records?"

**Best Mode:** `hybrid`

**Why:** Factual search + semantic understanding of "records"

**Expected Results:**
- TGV (conventional train speed record)
- Concorde (supersonic passenger record)
- Maglev (operational speed records)

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What transportation vehicles hold world records?", "retrievalMode": "hybrid"}'
```

---

## Category 11: Edge Cases & Ambiguity Tests

### Q26: Ambiguous Category Query
**Question:** "Show me fast things"

**Best Mode:** `vector`

**Why:** Highly ambiguous, requires semantic disambiguation

**Expected Results:**
- Mix of fast transportation (trains, planes)
- Possibly fast cars
- Tests semantic understanding capabilities

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Show me fast things", "retrievalMode": "vector"}'
```

---

### Q27: Negative Constraint Query
**Question:** "What transportation options don't use fossil fuels?"

**Best Mode:** `hybrid`

**Why:** Complex negative reasoning

**Expected Results:**
- Electric vehicles
- Nuclear submarine
- Maglev (electric)
- High-speed rail (electric)

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What transportation options don't use fossil fuels?", "retrievalMode": "hybrid"}'
```

---

### Q28: Hypothetical Scenario Query
**Question:** "If I needed to travel from Tokyo to Paris, what options would I have?"

**Best Mode:** `hybrid`

**Why:** Scenario-based reasoning + location awareness

**Expected Results:**
- Airbus A350/Boeing 787 (flights)
- Historical context (ocean liners)
- Ground transportation connections

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "If I needed to travel from Tokyo to Paris, what options would I have?", "retrievalMode": "hybrid"}'
```

---

## Category 12: Performance & Stress Tests

### Q29: Complex Multi-Constraint Query
**Question:** "What are the most efficient, luxurious, and technologically advanced transportation options?"

**Best Mode:** `hybrid`

**Why:** Multiple attribute constraints + semantic understanding

**Expected Results:**
- Boeing 787 (efficient + advanced)
- Lucid Air (luxury + electric)
- Concorde (luxury + advanced - historic)
- Maglev (advanced + efficient)

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What are the most efficient, luxurious, and technologically advanced transportation options?", "retrievalMode": "hybrid"}'
```

---

### Q30: Comprehensive Domain Query
**Question:** "Tell me everything about modern transportation innovation"

**Best Mode:** `hybrid`

**Why:** Broadest possible query, tests comprehensive retrieval

**Expected Results:**
- All transportation categories
- Technology evolution
- Cross-domain relationships
- Multiple citations across domains

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Tell me everything about modern transportation innovation", "retrievalMode": "hybrid"}'
```

---

### Q31: Relationship Traversal Test
**Question:** "What technologies influenced modern electric vehicles?"

**Best Mode:** `hybrid`

**Why:** Tests relationship graph traversal

**Expected Results:**
- Maglev → Tesla (revolutionary tech)
- Early EVs → Modern EVs
- Technology evolution chains

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What technologies influenced modern electric vehicles?", "retrievalMode": "hybrid"}'
```

---

### Q32: Cultural Impact Query
**Question:** "How have transportation advances shaped culture and society?"

**Best Mode:** `hybrid`

**Why:** Tests cross-domain cultural connections

**Expected Results:**
- Movies inspired by transportation (Titanic)
- Music connections (global travel)
- Social impact analysis

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "How have transportation advances shaped culture and society?", "retrievalMode": "hybrid"}'
```

---

### Q33: Future Technology Query
**Question:** "What transportation technologies seem most futuristic?"

**Best Mode:** `vector`

**Why:** Semantic understanding of "futuristic" concept

**Expected Results:**
- Maglev (magnetic levitation)
- Nuclear submarine (advanced underwater)
- Concorde (supersonic - ahead of its time)
- Electric vehicles (future of cars)

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What transportation technologies seem most futuristic?", "retrievalMode": "vector"}'
```

---

### Q34: Economic Impact Query
**Question:** "What transportation options are most cost-effective for different use cases?"

**Best Mode:** `hybrid`

**Why:** Economic reasoning + use-case analysis

**Expected Results:**
- Toyota Corolla/Prius (daily commuting)
- High-speed rail (mass transit)
- Electric vehicles (long-term savings)

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What transportation options are most cost-effective for different use cases?", "retrievalMode": "hybrid"}'
```

---

### Q35: Safety & Reliability Query
**Question:** "What are the safest and most reliable forms of transportation?"

**Best Mode:** `hybrid`

**Why:** Multi-attribute search (safety + reliability)

**Expected Results:**
- Commercial aircraft (safest statistics)
- Toyota cars (reliability reputation)
- Modern trains (safety record)

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What are the safest and most reliable forms of transportation?", "retrievalMode": "hybrid"}'
```

---

### Q36: Geographic Specificity Test
**Question:** "What transportation options work best in densely populated urban areas?"

**Best Mode:** `hybrid`

**Why:** Geographic reasoning + use-case matching

**Expected Results:**
- Electric cars (urban commuting)
- High-speed rail (connecting cities)
- Efficient public transportation concepts

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What transportation options work best in densely populated urban areas?", "retrievalMode": "hybrid"}'
```

---

### Q37: Historical Significance Query
**Question:** "What transportation vehicles changed the world?"

**Best Mode:** `hybrid`

**Why:** Historical impact assessment

**Expected Results:**
- Titanic (maritime safety changes)
- Concorde (supersonic travel)
- Shinkansen (high-speed rail revolution)
- Model T equivalent (if present)

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What transportation vehicles changed the world?", "retrievalMode": "hybrid"}'
```

---

### Q38: Comparative Efficiency Query
**Question:** "Compare the energy efficiency of different transportation modes"

**Best Mode:** `hybrid`

**Why:** Multi-domain quantitative comparison

**Expected Results:**
- Electric trains (most efficient)
- Modern aircraft (improving efficiency)
- Electric vehicles (high efficiency)
- Ocean liners (least efficient)

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Compare the energy efficiency of different transportation modes", "retrievalMode": "hybrid"}'
```

---

### Q39: Niche Technology Query
**Question:** "What are some specialized or unusual transportation technologies?"

**Best Mode:** `vector`

**Why:** Niche concept identification

**Expected Results:**
- Maglev (magnetic levitation)
- Nuclear submarine (underwater nuclear)
- Concorde (supersonic passenger)
- Possibly unique car technologies

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What are some specialized or unusual transportation technologies?", "retrievalMode": "vector"}'
```

---

### Q40: Comprehensive Integration Query
**Question:** "How do different transportation technologies work together in modern systems?"

**Best Mode:** `hybrid`

**Why:** Systems thinking + integration analysis

**Expected Results:**
- Multi-modal transportation networks
- Air-rail connections
- Last-mile solutions
- Integrated systems thinking

**Test Command:**
```bash
curl -X POST "http://localhost:8000/api/rag/query" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "How do different transportation technologies work together in modern systems?", "retrievalMode": "hybrid"}'
```
