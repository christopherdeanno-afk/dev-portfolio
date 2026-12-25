# Fitness Coach - Detailed Technical Readme

Deep technical reference for architecture, data flow, behavior gates, and extension points.

## 1. Architecture Summary

Runtime is a FastAPI app with local SQLite state and OpenAI API integration.

Main components:
- API server and route layer (`app/main.py`)
- orchestration layer (`app/agents/fitness_coach_v2.py`)
- retrieval stack (`app/rag/*`)
- tool services (`app/services/nutrition.py`, `app/services/workouts.py`)
- web frontend (`app/templates/index.html`, `app/static/*`)

## 2. Configuration Model

`app/config.py` (`Settings`) provides:
- model settings (`openai_model`, `embedding_model`, `rerank_model`)
- retrieval knobs (`top_k`, prefilter values, context limits)
- memory knobs (`memory_prefilter_k`, `memory_top_k`)
- safety behavior (`allow_unverified_fallback`)
- data paths (`rag_db_path`, `chat_memory_db_path`)

Startup creates required runtime directories.

## 3. API Layer (`app/main.py`)

### 3.1 Startup Checks
- requires `OPENAI_API_KEY`
- warns if RAG DB is absent

### 3.2 Endpoints
- `GET /` -> serves HTML UI
- `GET /api` -> metadata and feature list
- `GET /api/status` -> model + retrieval + memory status
- `POST /api/chat` -> main assistant invocation
- `POST /api/index` -> full index rebuild
- `GET /api/chat/history` -> recent persisted history

### 3.3 Status Endpoint internals
- counts `chunks` table in RAG DB
- counts `chat_memory` table in memory DB
- returns active model settings and feature flags

## 4. Orchestration Layer (`fitness_coach_v2.py`)

This file drives behavior policy and response assembly.

### 4.1 Intent-sensitive bypasses

Two user-experience bypasses exist before strict evidence logic:

1. Social-turn bypass
- short greetings/intro/thanks can skip citation enforcement

2. Profile-update bypass
- personal stat statements without explicit request are stored and acknowledged
- avoids accidental unsolicited macro/protein output

### 4.2 Normal chat pipeline

For non-bypassed turns:
1. retrieve recent chat lane
2. retrieve semantic long-term memory lane
3. retrieve knowledge lane (hybrid RAG)
4. build dynamic system instructions
5. run model with tool-calling enabled
6. execute any selected tools
7. enforce citation gate (non-tool long factual replies)
8. apply unverified fallback if configured
9. persist both user and assistant messages to memory DB
10. return reply + telemetry

### 4.3 Tool contract

Declared function tools:
- `calculate_protein_target`
- `calculate_macro_targets`
- `approve_food`
- `track_macros`
- `suggest_meal`
- `generate_workout`
- `list_exercises`

The final model reply is optionally generated after tool execution.

## 5. Retrieval Stack

### 5.1 Indexer (`app/rag/indexer.py`)

Responsibilities:
- file discovery with extension and directory filters
- chunking by characters + overlap
- embedding generation in batches
- SQLite insert into `chunks`
- FTS5 table refresh into `chunks_fts`
- metadata update (model, count, timestamp)

Important logic:
- excludes `temp_audit*`
- excludes docs marked `ARCHIVE NOTE (...)`

### 5.2 Retriever (`app/rag/retriever.py`)

`RagRetriever.retrieve()` does:
1. query embedding
2. semantic scoring over chunk embeddings (cosine similarity)
3. lexical candidate retrieval from FTS5 (BM25)
4. merge candidates by chunk id
5. hybrid pre-rank (`0.7 semantic + 0.3 lexical`)
6. cross-rerank via LLM
7. select top K results with metadata

### 5.3 Prompt packer (`app/rag/prompt_packer.py`)

Purpose:
- keep evidence context within bounded prompt budgets
- dedupe identical source ranges
- preserve retrieval order while truncating long chunk text

### 5.4 Reranker prompt policy (`app/agents/rag_reranker.py`)

Reranker instructions explicitly prefer:
- app runtime code/docs
- `research/`
- `scientific_papers/txt/`

and de-prioritize historical planning/build snapshots unless history is requested.

## 6. Memory System

### 6.1 Storage (`app/rag/chat_index.py`)

Canonical table:
```sql
chat_memory(id, role, content, embedding, created_at)
```

Features:
- auto-init table
- backward migration from old `chat_messages` if present
- per-message embedding optional during insert

### 6.2 Retrieval (`app/rag/chat_retriever.py`)

Recent lane:
- latest N messages (default 10)

Semantic lane:
- embed current query
- cosine rank records with embeddings
- prefilter top candidates
- memory reranker reorder

## 7. Citation Gate (`app/agents/citation_gate.py`)

Validation checks include:
- claims without citations
- no-evidence cases requiring explicit insufficiency language
- low-similarity uncertainty requirement
- citation format checks
- citation-source match against retrieved chunks

Matching behavior is tolerant:
- supports path normalization
- accepts in-range and overlap line references
- uses semantic relevance where available

## 8. Nutrition Service Internals

### 8.1 Energy model
- BMR by Mifflin-St Jeor
- TDEE by activity multiplier
- goal adjustments:
  - cut: `0.8 * TDEE`
  - maintain: `1.0 * TDEE`
  - bulk: `1.1 * TDEE`

### 8.2 Protein model
Fat-first targets (post-fix):
- non-active: ~0.7-1.0 g/kg
- active: ~0.9-1.2 g/kg

### 8.3 Strict carnivore macros
- carbs = 0
- baseline protein from ~20% calories
- protein floor enforced from min g/kg estimate
- remaining calories to fat

### 8.4 Food model
- local in-code dictionaries:
  - `CARNIVORE_FOODS`
  - `KETO_FOODS`
  - `FORBIDDEN_FOODS`

No external USDA ingestion is used in current runtime path.

## 9. Workout Service Internals

Exercise library is static in-code with metadata:
- category (`push/pull/legs/core/full_body`)
- location (`in_cab/catwalk/parking_lot`)
- equipment (`none/resistance_bands`)
- difficulty (`beginner/intermediate/advanced`)
- sets/reps/rest/instructions/form cues/progression

`generate_workout()` applies constraint filters and constructs a practical routine.

## 10. Frontend Runtime

`app/static/app.js` behavior highlights:
- fetches `/api/status` at init
- posts messages to `/api/chat`
- renders tools used + sources + telemetry
- escapes HTML before markdown-like transformations
- local-only clear chat (does not wipe server memory DB)

## 11. Data Stores

### 11.1 `data/db/rag_index.sqlite`
- `chunks` (content + embedding + source metadata)
- `chunks_fts` (FTS5 lexical index)
- `metadata`

### 11.2 `data/db/chat_memory.sqlite`
- `chat_memory`

## 12. Operational Guardrails

### 12.1 Reindex triggers
Run reindex after:
- research updates
- scientific text updates
- code/doc changes affecting self-awareness or citations

### 12.2 Known failure patterns
- stale chunks after major doc changes -> reindex required
- no API key -> startup fails
- small corpus coverage -> frequent unverified answers

### 12.3 Integrity checks
- `python3 -m py_compile ...` for syntax
- DB chunk counts via SQLite
- spot-check retrieval outputs with capability and corpus prompts

## 13. Extension Points

### 13.1 Retrieval behavior
- tune prefilter values in `.env`
- adjust hybrid weights in retriever
- customize reranker prompt policy

### 13.2 Behavior policy
- social/profile bypass heuristics in orchestration layer
- citation enforcement thresholds in gate
- unverified fallback on/off

### 13.3 Data expansion
- add user research files to `research/`
- add normalized paper text to `scientific_papers/txt/`
- keep naming conventions clear and stable

## 14. Engineering Policy (Docs)

To prevent capability loss:
- do not replace detailed docs with compact versions without explicit approval
- add `*_DETAILED.md` alongside concise docs
- retain historical docs as archive-marked artifacts
- reindex after doc changes to synchronize model context
