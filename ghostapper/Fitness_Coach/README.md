# Fitness Coach

Self-aware AI health assistant with local memory, hybrid retrieval, and citation-gated answers.

## Current State (April 29, 2026)

This is the current implemented build in this folder:

- FastAPI backend with web UI and CLI
- Tool-using coach for nutrition + workout generation
- Hybrid RAG retrieval: semantic embeddings + BM25 lexical search + LLM cross-rerank
- Prompt packing for cleaner, bounded context windows
- Citation gate enforcement on non-tool factual answers
- Human-style `UNVERIFIED` fallback when evidence is insufficient (configurable)
- Persistent chat memory in local SQLite (`data/db/chat_memory.sqlite`)
- Canonical user research corpus in `research/`
- Runtime mode toggle: `OpenAI` (default) or local GGUF model
- Parallel O3 manager lane for quality/fallback supervision

## Quick Start

1. Install:
```bash
cd ~/Desktop/Fitness_Coach
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Configure:
```bash
cp .env.example .env
nano .env
```

3. Build index:
```bash
./run.sh --index
```

4. Run app:
```bash
./run.sh
```
Open `http://127.0.0.1:8000`.

CLI mode:
```bash
./run.sh --cli
```

## Core Features

- Self-awareness: agent can cite and explain behavior from indexed app code
- Research Q&A with file:line citations
- Nutrition tools:
  - protein target
  - full macro targets
  - food approval
  - macro tracking
  - meal suggestion
- Workout tools:
  - workout generation by location/time/equipment
  - exercise listing
- Memory:
  - short-term lane (recent turns)
  - long-term lane (semantic retrieval over stored chat memory)

## Data Layout

- `research/`: your source-of-truth research files
- `scientific_papers/txt/`: normalized scientific paper text
- `nutrition_data_2000/`: integrated food dataset package (CSV + SQLite + scripts)
- `data/db/rag_index.sqlite`: retrieval index
- `data/db/chat_memory.sqlite`: persistent chat memory

## Indexing Notes

`./run.sh --index` indexes text/code/docs from this project, excluding runtime/system folders like `.venv`, `.git`, `data`, and cache dirs.

Reindex whenever you:
- add/modify files in `research/`
- add/modify files in `scientific_papers/txt/`
- change app code or docs that should affect self-awareness answers

Nutrition integration:
- `track_macros` now falls back to `nutrition_data_2000/output/nutrition.db` for foods not in built-in maps.

## Environment Variables

See `.env.example` for full list. Main knobs:

- `OPENAI_MODEL` (default `gpt-5.5`)
- `EMBEDDING_MODEL` (default `text-embedding-3-small`)
- `RERANK_MODEL` (default `gpt-4.1`)
- `ALLOW_UNVERIFIED_FALLBACK` (`true`/`false`)
- `DEFAULT_CHAT_MODE` (`openai` or `local`)
- `ENABLE_O3_PARALLEL_MANAGER` (`true`/`false`)
- `MANAGER_MODEL` (default `o3`)
- `LOCAL_MODEL_PATH` (default `models/llm/SmolLM2-360M-Instruct-Q4_K_M.gguf`)
- `LOCAL_LLAMA_SERVER_BIN` (default `runtime/llama_cpp/bin/llama-server`)
- Retrieval tuning: `TOP_K`, `SEMANTIC_PREFILTER_K`, `LEXICAL_PREFILTER_K`, `RERANK_PREFILTER_K`

## Documentation

- `QUICKSTART.md`: shortest path to running
- `LAYMAN_GUIDE.md`: simple usage guide
- `USER_MANUAL.md`: full user operations guide
- `TECHNICAL_README.md`: architecture + code map
- `TESTING_GUIDE.md`: validation checklist
- `RESEARCH_INDEX.md`: indexed research/source manifest

## Important

- This app is designed around your local corpus as truth sources.
- If you change corpus content, run `./run.sh --index` again.
