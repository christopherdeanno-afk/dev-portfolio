# Math Buddy - User Manual

## Overview
Math Buddy is a local-first math tutor with:
- A chat UI for problem solving.
- A sandboxed math toolset (safe SymPy).
- Optional RAG over your uploaded math resources.
- Optional App Brain help context.
- Provider toggle: Local (Qwen) or OpenAI.

This app runs locally and uses no internet by default unless your chosen model provider does.

## Quick Start
1) Install dependencies:
```bash
cd /home/deanno/Desktop/meta_math/Math_Buddy
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```
2) Configure environment:
```bash
cp .env.example .env
```
Edit `.env` to choose provider and set your OpenAI key if needed.
3) Run:
```bash
./run.sh
```
Open `http://127.0.0.1:8000`.

## UI Tour
### Header
- Status pill: shows RAG chunk counts for App Brain + Library.

### Left Panel: Model & Modes
- **Provider**: Local (Qwen) or OpenAI.
- **OpenAI Model**: default list is `gpt-4.1`, `gpt-5.1` (editable in `.env`).
- **Local Model**: your local model name (e.g. `qwen2.5-3b-instruct`).
- **Help Mode (App Brain)**: injects app help context into answers.
- **Library Mode (RAG)**: uses your uploaded resources as context.
- **Sandbox Mode**: forces tool use for non-trivial math.

### Left Panel: Resource Library
- Upload PDF/TXT/MD notes for math context.
- Reindex Library rebuilds the library RAG index.
- Reindex App Brain rebuilds the app RAG index.
- Delete removes the file from disk and reindexes.

### Right Panel: Chat
- Type a problem and send.
- Messages are stored in local chat memory (embeddings optional).

## Using Math Buddy
### Typical prompts
- "Solve 2x^2 - 5x - 3 = 0."
- "Differentiate sin(x^2)."
- "Integrate (3x^2 + 2x) dx."
- "Simplify (x^2 - 1)/(x - 1)."

### Tool-backed results
When Sandbox Mode is enabled, Math Buddy uses the math tools for verification:
- Calculate / simplify
- Solve equations
- Differentiate / integrate
- Factor / expand

### Library Mode
If you upload resources, Math Buddy can:
- Quote relevant formulas or definitions.
- Summarize a concept from your notes.
- Ground answers in the content you provided.

### Help Mode
App Brain adds usage help when you ask about running or configuring the app.

## Providers and Models
### Local (Qwen)
- Requires an OpenAI-compatible server endpoint.
- Set `LOCAL_BASE_URL` in `.env` to the server base URL ending in `/v1`.
- Set `LOCAL_MODEL` to the served model name.
- Choose **Local** in the UI.

### OpenAI
- Set `OPENAI_API_KEY` in `.env`.
- Choose **OpenAI** in the UI.
- Select `gpt-4.1` or `gpt-5.1`.

## Embeddings and RAG
- Embeddings are required for App Brain, Library RAG, and chat memory retrieval.
- Default provider is OpenAI (`EMBEDDING_PROVIDER=openai`).
- If no OpenAI key is set, embeddings are disabled and RAG features will not work.
- You can still chat without RAG.

## Troubleshooting
- **"Status unavailable"**: server is down; rerun `./run.sh`.
- **OpenAI key missing**: set `OPENAI_API_KEY` in `.env` or switch to Local.
- **Local model not responding**: verify your local server and `LOCAL_BASE_URL`.
- **PDF upload fails**: install `poppler-utils` (provides `pdftotext`).
- **No RAG results**: reindex App Brain and Library.

## Data Locations
- `data/db/` — chat memory, RAG indices.
- `data/library/raw/` — original uploads.
- `data/library/text/` — extracted text.

## Privacy
All content stays on your machine unless your chosen model provider sends data externally.

