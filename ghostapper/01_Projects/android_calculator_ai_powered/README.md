# Math Buddy

Local-first math tutor built on the OpenAI Agents SDK with RAG, chat memory, and sandboxed math tools.

## What it does
- Chat with a rigorous math tutor that uses tools for verified results.
- Symbolic + numeric math via a safe SymPy sandbox.
- Upload PDF/TXT/MD resources and retrieve them with RAG.
- App Brain Help Mode for built-in guidance.
- Chat memory: last 10 turns + optional memory retrieval.
- Model toggle: Local Qwen (OpenAI-compatible endpoint) or OpenAI.

## Setup (one-time)
```bash
cd /home/deanno/Desktop/meta_math/Math_Buddy
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
cp .env.example .env
```
Edit `.env` and set your provider and API key.

## Run
```bash
./run.sh
```
Open `http://127.0.0.1:8000`.

## Notes
- PDF uploads require `pdftotext` (package: poppler-utils).
- RAG + memory embeddings default to OpenAI. If you do not provide `OPENAI_API_KEY`, those features are disabled.
- Local mode expects an OpenAI-compatible server (e.g. vLLM, llama.cpp server, Ollama) with a Chat Completions endpoint.

## Suggested local Qwen setup (example)
- Run your local server with a Qwen instruct model.
- Set `LOCAL_BASE_URL` to the server base URL (ending in `/v1`).
- Set `LOCAL_MODEL` to the served model name.
- Keep `LLM_PROVIDER=local` in `.env` or choose Local in the UI.
