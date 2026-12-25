# Fitness Coach - Technical Readme

Architecture and code map for the current implementation.

## Snapshot Date

Updated for code state on April 29, 2026.

## Stack

- Python 3.10+
- FastAPI (`app/main.py`)
- OpenAI Chat Completions + Embeddings (`openai` SDK)
- SQLite for RAG index and chat memory
- Vanilla HTML/CSS/JS frontend

## Runtime Entry Points

- Web/API server: `./run.sh` -> `uvicorn app.main:app`
- CLI chat: `./run.sh --cli` -> `python3 -m app.cli`
- Index build: `./run.sh --index` -> `app.rag.indexer.build_index(...)`

## Directory Map

```text
app/
  main.py                     FastAPI routes and startup checks
  config.py                   Pydantic settings + runtime directories
  cli.py                      terminal chat runner
  agents/
    fitness_coach_v2.py       main orchestration loop
    citation_gate.py          response validation rules
    rag_reranker.py           chunk reranking helper
    memory_reranker.py        memory reranking helper
    app_brain.py              legacy helper (still indexed)
  rag/
    indexer.py                corpus scanning, chunking, embeddings, FTS5
    retriever.py              hybrid retrieval + rerank + prompt packing
    prompt_packer.py          context compression/packing
    chat_index.py             chat memory persistence/migration
    chat_retriever.py         recent + semantic memory retrieval
  services/
    nutrition.py              deterministic nutrition functions
    workouts.py               deterministic workout functions
    local_llm.py              local GGUF llama.cpp runtime bridge
  templates/index.html        web UI layout
  static/style.css            web styling
  static/app.js               frontend runtime
```

## High-Level Request Flow

1. Client sends chat message to `POST /api/chat`
2. `run_chat_with_brain_and_memory(...)` executes in `fitness_coach_v2.py`
3. Context lanes are built:
   - recent chat lane (`retrieve_recent_chat`)
   - long-term memory lane (`retrieve_relevant_memory`)
   - knowledge lane (`retrieve_app_context`)
4. Dynamic system instructions are assembled
5. LLM runs with tool-calling enabled
   - in `local` mode, GGUF path is used for text generation
6. Tools execute if called (`nutrition.py`, `workouts.py`)
7. Non-tool long answers go through citation gate
8. If gate fails and fallback enabled: return explicit `UNVERIFIED` answer
9. If enabled, gate failures create a pending knowledge gap record
10. User can reply in natural language to resolve that gap into a saved note
11. User and assistant turns are stored to `chat_memory.sqlite`
12. Response returns with telemetry (`chunks_used`, `tools_used`, metadata)

## Retrieval Architecture

### Indexing (`app/rag/indexer.py`)

- Scans indexable files by extension
- Excludes runtime/system dirs (`.venv`, `.git`, `data`, caches, etc.)
- Chunks text by character target with overlap
- Embeds chunks with `EMBEDDING_MODEL`
- Stores in `chunks` table
- Builds FTS5 index `chunks_fts` for lexical retrieval

Key defaults:

- `TARGET_CHARS=1200`
- `OVERLAP_CHARS=200`
- `EMBED_BATCH_SIZE=64`

### Query-Time Retrieval (`app/rag/retriever.py`)

Hybrid pipeline:

1. Embed query
2. Semantic scoring against `chunks.embedding`
3. Lexical search via FTS5 + BM25
4. Merge candidates with weighted hybrid score
5. LLM cross-rerank (`RERANK_MODEL`)
6. Prompt pack selected chunks for bounded context

Primary controls from env:

- `TOP_K`
- `SEMANTIC_PREFILTER_K`
- `LEXICAL_PREFILTER_K`
- `RERANK_PREFILTER_K`
- `RAG_CONTEXT_MAX_CHARS`
- `RAG_CHUNK_MAX_CHARS`

## Memory Architecture

### Storage

DB: `data/db/chat_memory.sqlite`

Canonical table:

```sql
CREATE TABLE chat_memory (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  role TEXT NOT NULL,
  content TEXT NOT NULL,
  embedding TEXT,
  created_at TEXT NOT NULL
);
```

`chat_index.init_chat_memory()` auto-migrates legacy `chat_messages` rows when present.

### Retrieval

- Recent lane: direct SQL fetch of latest N turns (default 10)
- Semantic lane:
  - embed current query
  - cosine prefilter over stored message embeddings
  - rerank with memory reranker model

Knobs:

- `MEMORY_PREFILTER_K`
- `MEMORY_TOP_K`

## Citation Gate

`app/agents/citation_gate.py` enforces:

- claims must include citations
- no-evidence answers must acknowledge insufficient evidence
- low-relevance contexts must include uncertainty language
- citation format checks
- citation-to-retrieved-chunk matching with tolerant line overlap

If gate fails and `ALLOW_UNVERIFIED_FALLBACK=true`, the app returns a clearly labeled unverified response instead of hard-failing user experience.

If `ENABLE_KNOWLEDGE_CAPTURE=true`, gate failures also create a pending gap in `data/db/knowledge_gaps.sqlite` and offer a teach-now flow. When user provides a natural-language answer, the app writes a note into `research/user_knowledge_notes/` and marks the gap resolved.

## API Surface

Implemented in `app/main.py`:

- `GET /`
- `GET /api`
- `GET /api/status`
- `POST /api/chat`
- `POST /api/index`
- `GET /api/chat/history`

`POST /api/chat` accepts optional `mode`:
- `openai` (default)
- `local`

## Frontend Notes

- No framework; `app/static/app.js` drives interactions
- UI surfaces telemetry:
  - tools used
  - recent sources
  - model and indexed chunk count
- Output text is HTML-escaped before markdown-like formatting

## Configuration

`app/config.py` loads `.env` via Pydantic Settings.

Important defaults:

- `openai_model=gpt-5.5`
- `manager_model=o3`
- `embedding_model=text-embedding-3-small`
- `rerank_model=gpt-4.1`
- `allow_unverified_fallback=true`
- `default_chat_mode=openai`
- `enable_o3_parallel_manager=true`
- `enable_knowledge_capture=true`
- `knowledge_gaps_db_path=data/db/knowledge_gaps.sqlite`
- `knowledge_notes_dir=research/user_knowledge_notes`
- `local_model_path=models/llm/SmolLM2-360M-Instruct-Q4_K_M.gguf`
- `local_llama_server_bin=runtime/llama_cpp/bin/llama-server`

## Operational Notes

- Reindex after corpus/code changes that should affect answers.
- `run.sh` currently serves on `127.0.0.1:8000`.
- Chat memory is local SQLite and persists across server restarts.
