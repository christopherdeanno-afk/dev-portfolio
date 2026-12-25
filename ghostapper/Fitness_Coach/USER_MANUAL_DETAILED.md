# Fitness Coach - Detailed User Manual

Current, high-detail operations guide for daily use and advanced workflows.

## 1. Purpose

Fitness Coach is a local-first assistant that combines:
- deterministic nutrition/workout tools
- retrieval from your truth corpus (`research/`)
- retrieval from scientific text (`scientific_papers/txt/`)
- self-awareness from indexed app code/docs
- persistent memory from prior chats

The app is designed to answer in two quality modes:
- verified (citation-backed)
- explicitly unverified fallback (when evidence validation fails)

## 2. Setup and Run

### 2.1 Environment

```bash
cd ~/Desktop/Fitness_Coach
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Required `.env` keys:
- `OPENAI_API_KEY`
- `OPENAI_MODEL` (default: `gpt-5.5`)
- `EMBEDDING_MODEL` (default: `text-embedding-3-small`)
- `RERANK_MODEL` (default: `gpt-4.1`)

### 2.2 Index Build

```bash
./run.sh --index
```

Indexing creates/refreshes:
- `data/db/rag_index.sqlite`
- embeddings table (`chunks`)
- lexical table (`chunks_fts`, FTS5/BM25)
- metadata row set (model, count, timestamp)

### 2.3 Start App

Web:
```bash
./run.sh
```
Open `http://127.0.0.1:8000`.

CLI:
```bash
./run.sh --cli
```

## 3. What the App Indexes

Included file types:
- `.py`, `.md`, `.html`, `.css`, `.js`, `.txt`, `.json`, `.yaml`, `.yml`

Excluded folders:
- `.git`, `.venv`, `data`, `__pycache__`, `node_modules`, `.pytest_cache`
- `scientific_papers/meta` (only normalized text in `scientific_papers/txt/`)
- `temp_audit*` folders

Archived docs with first-line marker `ARCHIVE NOTE (...)` are intentionally skipped to prevent stale retrieval contamination.

## 4. Truth Priority

For health/nutrition truth claims:
1. `research/` files (your authored corpus)
2. `scientific_papers/txt/`
3. local app nutrition logic where relevant
4. app code/docs for capability/meta explanations

For app self-questions (memory behavior, buttons, endpoints):
- app code/docs are preferred first.

## 5. Conversation Behavior

### 5.1 Social Turn Handling

Short social turns (example: `hello im christopher`) bypass strict citation gating for better UX.

### 5.2 Profile Update Handling

Profile-only statements without a direct request (example: `im 325 lbs...`) are treated as memory updates.
The app acknowledges and stores them without forcing calculators.

### 5.3 Evidence Modes

- Verified path: normal answer with citations
- Unverified path: starts with `Evidence status: UNVERIFIED`

Control flag:
- `ALLOW_UNVERIFIED_FALLBACK=true|false`

## 6. Memory Model

Memory has two lanes:

1. Recent lane:
- recent messages are injected directly each turn (short-term continuity)

2. Long-term semantic lane:
- historical chat records are embedded and searched by semantic relevance
- candidates are reranked for context quality

Storage:
- `data/db/chat_memory.sqlite`
- canonical table: `chat_memory`

Notes:
- UI “Clear Chat” is local UI cleanup, not DB wipe
- memory survives app restarts

## 7. Retrieval Pipeline

For each user message the app does:
1. semantic prefilter over embeddings
2. lexical prefilter over FTS5 BM25
3. hybrid merge/scoring
4. cross-rerank via `RERANK_MODEL`
5. prompt packing to fit context budget

Core knobs:
- `TOP_K`
- `SEMANTIC_PREFILTER_K`
- `LEXICAL_PREFILTER_K`
- `RERANK_PREFILTER_K`
- `RAG_CONTEXT_MAX_CHARS`
- `RAG_CHUNK_MAX_CHARS`
- `MEMORY_PREFILTER_K`
- `MEMORY_TOP_K`

## 8. Nutrition Tools

### 8.1 `calculate_protein_target(weight_kg, activity_level)`

Current behavior is fat-first carnivore oriented:
- non-active: approx `0.7–1.0 g/kg`
- active: approx `0.9–1.2 g/kg`

Returns:
- `min_grams`
- `optimal_grams`
- `max_grams`
- rationale string

### 8.2 `calculate_macro_targets(...)`

Inputs:
- `weight_kg`, `height_cm`, `age`, `sex`, `activity_level`
- optional: `goal` (`maintain|cut|bulk`)
- optional: `diet_mode` (`strict_carnivore|keto`)

Strict carnivore behavior:
- target calories from BMR/TDEE + goal adjustment
- carbs = 0
- protein target starts at ~20% calories
- protein floor enforced from `calculate_protein_target(min_grams)`
- remaining calories assigned to fat (roughly ~80% fat scenario)

Keto behavior:
- protein from `calculate_protein_target(optimal_grams)`
- carbs fixed at 20g
- remainder to fat

### 8.3 `approve_food(food_name, diet_mode)`

- checks forbidden foods (seed oils, grains, sugar, etc.)
- checks known carnivore food table
- optionally allows keto transitional foods in keto mode

### 8.4 `track_macros(food_items, servings)`

- sums macros from known local food entries
- unknown foods are flagged in output breakdown

### 8.5 `suggest_meal(...)`

- returns practical meal suggestions based on protein target, time, equipment, and diet mode

## 9. Workout Tools

### 9.1 `generate_workout(location, duration_min, equipment, difficulty, focus)`

- filters exercise library by constraints
- attempts balanced full-body selection when requested
- estimates time and outputs warmup, exercise list, cooldown

### 9.2 `list_exercises(category, location, equipment)`

- returns filtered exercise options with metadata

## 10. API Endpoints

- `GET /` web interface
- `GET /api` app metadata
- `GET /api/status` model/chunk/memory status
- `POST /api/chat` chat orchestration entry
- `POST /api/index` rebuild index
- `GET /api/chat/history?limit=N` recent chat history

## 11. UI Behavior

Current UI provides:
- chat stream
- hint buttons
- sidebar stats:
  - message count
  - tools used
  - recent tools
  - recent sources
  - model + rag chunk count

Current UI does not provide:
- model dropdown
- built-in reindex button
- dedicated help-mode toggle

## 12. Adding New Research Safely

Workflow:
1. place files in `research/`
2. run `./run.sh --index`
3. restart app
4. ask a source-check question to confirm retrieval/citation

Recommended file hygiene:
- clear, descriptive filenames
- stable structure
- avoid duplicate copies of same draft in many variants

## 13. Troubleshooting

### 13.1 Answers cite stale docs

- ensure stale docs are marked archive and excluded
- rebuild index: `./run.sh --index`

### 13.2 App gives `UNVERIFIED` too often

- verify relevant sources are in `research/` or `scientific_papers/txt/`
- increase retrieval prefilter sizes
- reindex after corpus changes

### 13.3 Memory recall weak

- verify chat records are being written to `chat_memory.sqlite`
- provide explicit personal detail first, then ask recall

### 13.4 Wrong macro philosophy

- inspect `app/services/nutrition.py`
- verify currently loaded code after restart

## 14. Operational Discipline

To preserve capability and knowledge depth:
- never delete long-form docs without explicit approval
- prefer additive docs (`*_DETAILED.md`) over replacement
- preserve both concise and deep-reference manuals

## 15. Fast Command Reference

```bash
# setup check
python3 check_setup.py

# rebuild index
./run.sh --index

# web run
./run.sh

# cli run
./run.sh --cli

# api status
curl http://127.0.0.1:8000/api/status

# sample chat call
curl -X POST http://127.0.0.1:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"How does your memory work?"}'
```
