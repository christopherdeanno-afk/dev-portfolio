# Fitness Coach - User Manual

Operational guide for the current build.

## Current Build (April 29, 2026)

This manual matches the implemented app in this folder as of April 29, 2026.

## 1. Setup

### Requirements

- Python 3.10+
- OpenAI API key
- Internet access for OpenAI API calls

### Install

```bash
cd ~/Desktop/Fitness_Coach
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Configure

```bash
cp .env.example .env
nano .env
```

Minimum values:

```env
OPENAI_API_KEY=sk-proj-YOUR_KEY_HERE
OPENAI_MODEL=gpt-5.5
EMBEDDING_MODEL=text-embedding-3-small
RERANK_MODEL=gpt-4.1
```

### Verify

```bash
python3 check_setup.py
```

## 2. Run Modes

### Web UI

```bash
./run.sh
```

Open `http://127.0.0.1:8000`.

### CLI

```bash
./run.sh --cli
```

### Build/Rebuild Index

```bash
./run.sh --index
```

Run reindex when you add/update research, scientific paper text, or app/docs content.

## 3. What Gets Indexed

The index includes text/code/docs across this project (except excluded folders like `.venv`, `.git`, `data`, caches).

Primary truth sources you care about:

- `research/` (your research)
- `scientific_papers/txt/` (paper text)
- `app/` (self-awareness about capabilities)

## 4. Core App Behavior

### Runtime Mode Toggle

- `OpenAI` mode: default; full tool-calling workflow.
- `Local Model` mode: uses local GGUF model runtime for response generation.

UI selector: sidebar `Chat Mode`.

### Evidence Modes

1. Verified mode:
- normal response with citations

2. Unverified mode:
- response starts with `Evidence status: UNVERIFIED`
- used when strict citation validation fails and fallback is enabled

3. Teach-and-capture mode:
- on citation failure, app can open a pending knowledge gap
- you can answer in plain language
- app saves your response to `research/user_knowledge_notes/`
- after reindex, your note becomes retrievable/citable

Toggle with:

```env
ALLOW_UNVERIFIED_FALLBACK=true
ENABLE_KNOWLEDGE_CAPTURE=true
```

### Memory Behavior

- Recent-turn memory: last ~10 messages are injected directly
- Long-term memory: semantic retrieval from stored chat messages
- Storage: `data/db/chat_memory.sqlite`

Important: UI “Clear Chat” does not wipe DB memory; it only clears visible chat bubbles.

## 5. Available Tools

The assistant can call these functions automatically:

- `calculate_protein_target`
- `calculate_macro_targets`
- `approve_food`
- `track_macros`
- `suggest_meal`
- `generate_workout`
- `list_exercises`

## 6. Retrieval Stack

Current retrieval is hybrid:

- semantic prefilter (embedding similarity)
- lexical prefilter (SQLite FTS5 BM25)
- hybrid merge
- LLM cross-rerank (`RERANK_MODEL`, default `gpt-4.1`)
- prompt packing for context limits

Useful tuning knobs in `.env`:

- `TOP_K`
- `SEMANTIC_PREFILTER_K`
- `LEXICAL_PREFILTER_K`
- `RERANK_PREFILTER_K`
- `RAG_CONTEXT_MAX_CHARS`
- `RAG_CHUNK_MAX_CHARS`
- `MEMORY_PREFILTER_K`
- `MEMORY_TOP_K`

## 7. UI Reference (Current)

Main page includes:

- chat window
- hint buttons
- sidebar metrics:
  - Messages
  - Tools Used
  - Recent Tools
  - Recent Sources
  - Model and RAG chunk count

Not present in this build:

- model dropdown
- reindex button
- help mode toggle

## 8. API Endpoints

- `GET /` web interface
- `GET /api` API overview
- `GET /api/status` model/chunk/memory status
- `POST /api/chat` main chat endpoint
- `POST /api/index` rebuild index
- `GET /api/chat/history?limit=N` recent history

## 9. Common Operations

### Add New Research

1. Drop file into `research/`
2. Reindex:
```bash
./run.sh --index
```
3. Restart app

### Check System Status

```bash
curl http://127.0.0.1:8000/api/status
```

### Quick Chat Test

```bash
curl -X POST http://127.0.0.1:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"How does your memory work?"}'
```

## 10. Troubleshooting

### `OPENAI_API_KEY is required`

- ensure `.env` exists
- ensure key value is real (not placeholder)
- rerun `./run.sh`

### `RAG index not found`

- run `./run.sh --index`

### Slow/weak retrieval quality

- increase prefilter depth values
- verify your target files are in `research/` or `scientific_papers/txt/`
- reindex after corpus changes

### Memory questions answered poorly

- verify `data/db/chat_memory.sqlite` is growing
- ask at least one turn containing the personal detail first
- then ask recall questions

## 11. File Paths You Will Use Most

- `research/`
- `scientific_papers/txt/`
- `data/db/rag_index.sqlite`
- `data/db/chat_memory.sqlite`
- `.env`
