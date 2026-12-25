# Math Buddy - Developer Manual

## Architecture
- **FastAPI** backend serving HTML + JSON.
- **OpenAI Agents SDK** for the math agent.
- **SymPy sandbox** for safe math tools.
- **SQLite** for chat memory and RAG indices.
- **RAG** for App Brain (code/docs) and Library resources.

## Repo Layout
```
Math_Buddy/
  app/
    agents/
      app_brain.py
      math_buddy.py
      memory_reranker.py
      rag_reranker.py
    rag/
      chat_index.py
      chat_retriever.py
      indexer.py
      retriever.py
    services/
      math_sandbox.py
      library.py
      parsing/pdf_parser.py
    static/
      app.css
      app.js
    templates/
      index.html
    config.py
    llm.py
    main.py
  data/
  README.md
  USER_MANUAL.md
  DEV_MANUAL.md
  requirements.txt
  run.sh
  .env.example
```

## Core Runtime Flow
1) **Startup** (`app/main.py`)
   - Load settings.
   - Create data + db directories.
   - Initialize `LibraryStore` and `ChatMemoryIndex`.

2) **Chat** (`POST /api/chat`)
   - Validate provider and model.
   - Build short-term memory from recent chat.
   - Optional RAG retrieval for App Brain and Library.
   - Configure environment for provider (OpenAI or local).
   - Run Agents SDK agent with math tools.
   - Log chat and embeddings (if enabled).

3) **Library**
   - Upload PDF/TXT/MD.
   - Extract text (PDF -> `pdftotext`).
   - Index text for RAG.

4) **Reindex**
   - App Brain: re-embed all source files.
   - Library: re-embed extracted text.

## Configuration
All config is in `.env` (see `.env.example`).

### Provider
- `LLM_PROVIDER=local | openai`
- `OPENAI_API_KEY` required for OpenAI provider.
- `LOCAL_BASE_URL` for your local OpenAI-compatible server (ends in `/v1`).
- `LOCAL_MODEL` name for local model.

### Embeddings / RAG
- `EMBEDDING_PROVIDER=openai | local | none`
- `EMBEDDING_MODEL` default `text-embedding-3-small`
- `RERANK_MODEL` default `gpt-4.1-mini`

If no OpenAI key is present and embeddings provider is `openai`, RAG is disabled.

## Important Files
- `app/main.py` — API routes and orchestration.
- `app/agents/math_buddy.py` — agent instructions + tools.
- `app/services/math_sandbox.py` — SymPy parser and safe math ops.
- `app/services/library.py` — resource ingestion and storage.
- `app/rag/indexer.py` — embed + store chunks.
- `app/rag/retriever.py` — similarity + optional rerank.
- `app/rag/chat_retriever.py` — memory retrieval.
- `app/llm.py` — provider switching and env configuration.

## Provider Switching
The Agents SDK uses environment variables for OpenAI-compatible endpoints:
- OpenAI: `OPENAI_API_KEY` set, `OPENAI_BASE_URL` unset.
- Local: `OPENAI_API_KEY` set to a dummy value, `OPENAI_BASE_URL` set to local base URL.

This is handled in `configure_agent_env` (called per chat).

## RAG Details
### App Brain (code/docs)
- Indexed from the project root.
- Excludes `.venv`, `.git`, `__pycache__`, `data`.

### Library
- Indexed from `data/library/text/`.

### Embeddings
- Uses `OpenAI().embeddings.create` with configured model.
- If embeddings are disabled, RAG + memory retrieval are skipped.

## Sandbox Math Tools
The math sandbox:
- Parses expressions with SymPy.
- Enables implicit multiplication and `^` as exponent.
- Restricts expression length to reduce abuse.

Tools exposed to the agent:
- `calculate_expression`
- `simplify_expression`
- `solve_equation`
- `differentiate`
- `integrate`
- `factor`
- `expand`

## APIs
### `GET /`
Returns the UI.

### `GET /api/status`
Returns provider defaults, RAG counts, library resources.

### `POST /api/chat`
Body:
```json
{
  "message": "Solve 2x^2 - 5x - 3 = 0",
  "provider": "local|openai",
  "model": "qwen2.5-3b-instruct",
  "help_mode": true,
  "library_mode": true,
  "sandbox_mode": true
}
```

### `POST /api/library/upload`
Multipart form: `file`, optional `title`.

### `POST /api/library/reindex`
Rebuild library embeddings.

### `DELETE /api/library/{resource_id}`
Delete resource + files; reindex.

### `POST /api/rag/reindex`
Rebuild App Brain embeddings.

## Local Model Compatibility
Any OpenAI-compatible Chat Completions server should work:
- vLLM
- llama.cpp server
- Ollama (with OpenAI compatibility mode)

Set `LOCAL_BASE_URL` and `LOCAL_MODEL` accordingly.

## Common Dev Tasks
### Run the server
```bash
./run.sh
```

### Rebuild embeddings
- From UI: use Reindex buttons.
- Or call `POST /api/rag/reindex` and `POST /api/library/reindex`.

### Add a new tool
1) Implement in `app/services/math_sandbox.py`.
2) Expose in `app/agents/math_buddy.py` with `@function_tool`.
3) Update instructions if needed.

### Add a new UI control
- Update `app/templates/index.html`, `app/static/app.js`, `app/static/app.css`.

## Testing Notes
- Simple smoke test: run server, open UI, send a math prompt.
- If local provider is down, OpenAI provider can be used for fallback.

