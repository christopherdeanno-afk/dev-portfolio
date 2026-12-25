# FILE: app/main.py
```
from __future__ import annotations

from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.requests import Request

from app.agents.math_buddy import run_chat_message
from app.config import get_settings
from app.llm import configure_agent_env, configure_openai_env, embeddings_enabled, get_embedding_client
from app.rag.chat_index import ChatMemoryIndex, ChatMemoryRecord
from app.rag.chat_retriever import format_chat_memory, retrieve_chat_memory
from app.rag.indexer import EXCLUDE_DIRS_DEFAULT, RagIndex, build_index
from app.rag.retriever import format_retrieved_chunks, retrieve_context
from app.services.library import LibraryStore, ingest_resource

app = FastAPI(title="Math Buddy")
BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent
TEMPLATES = Jinja2Templates(directory=str(BASE_DIR / "templates"))
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")


@app.on_event("startup")
def startup() -> None:
    settings = get_settings()

    if settings.llm_provider == "openai" and not settings.openai_api_key:
        raise RuntimeError("OPENAI_API_KEY is required for OpenAI mode.")

    settings.data_dir.mkdir(parents=True, exist_ok=True)
    settings.db_dir.mkdir(parents=True, exist_ok=True)
    settings.library_raw_dir.mkdir(parents=True, exist_ok=True)
    settings.library_text_dir.mkdir(parents=True, exist_ok=True)

    library_store = LibraryStore(settings.library_db_path)
    chat_index = ChatMemoryIndex(settings.chat_memory_db_path)

    app.state.settings = settings
    app.state.library_store = library_store
    app.state.chat_index = chat_index
    app.state.agent_db = settings.agent_db_path


@app.get("/")
def index(request: Request):
    return TEMPLATES.TemplateResponse("index.html", {"request": request})


@app.get("/api/status")
def status():
    settings = app.state.settings
    library_store: LibraryStore = app.state.library_store

    app_index = RagIndex(settings.app_index_path)
    library_index = RagIndex(settings.library_index_path)

    return {
        "app_name": settings.app_name,
        "provider_default": settings.llm_provider,
        "openai_model_default": settings.openai_model,
        "openai_models": settings.openai_model_choices,
        "local_model_default": settings.local_model,
        "openai_key_set": bool(settings.openai_api_key),
        "embeddings_enabled": embeddings_enabled(settings),
        "embedding_provider": settings.embedding_provider,
        "app_rag_chunks": app_index.count(),
        "library_rag_chunks": library_index.count(),
        "library_resources": library_store.list_resources(),
        "help_mode_default": settings.help_mode_default,
    }


@app.post("/api/library/upload")
async def upload_resource(
    file: UploadFile = File(...),
    title: str = Form("")
):
    settings = app.state.settings
    library_store: LibraryStore = app.state.library_store

    if not file.filename:
        raise HTTPException(status_code=400, detail="Missing filename.")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Empty upload.")

    try:
        result = ingest_resource(
            store=library_store,
            raw_dir=settings.library_raw_dir,
            text_dir=settings.library_text_dir,
            file_name=file.filename,
            file_bytes=content,
            title=title,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    if embeddings_enabled(settings):
        client = get_embedding_client(settings)
        if client is None:
            raise HTTPException(status_code=400, detail="Embeddings unavailable.")
        build_index(
            root=settings.library_text_dir,
            db_path=settings.library_index_path,
            embed_model=settings.embedding_model,
            client=client,
            exclude_dirs=set(),
        )

    return result


@app.post("/api/library/reindex")
def reindex_library():
    settings = app.state.settings
    if not embeddings_enabled(settings):
        raise HTTPException(status_code=400, detail="Embeddings disabled.")
    client = get_embedding_client(settings)
    if client is None:
        raise HTTPException(status_code=400, detail="Embeddings unavailable.")
    count = build_index(
        root=settings.library_text_dir,
        db_path=settings.library_index_path,
        embed_model=settings.embedding_model,
        client=client,
        exclude_dirs=set(),
    )
    return {"chunks_indexed": count}


@app.delete("/api/library/{resource_id}")
def delete_resource(resource_id: int):
    settings = app.state.settings
    library_store: LibraryStore = app.state.library_store

    resource = library_store.delete_resource(resource_id)
    if resource is None:
        raise HTTPException(status_code=404, detail="Resource not found.")

    Path(resource["raw_path"]).unlink(missing_ok=True)
    Path(resource["text_path"]).unlink(missing_ok=True)

    if embeddings_enabled(settings):
        client = get_embedding_client(settings)
        if client is not None:
            build_index(
                root=settings.library_text_dir,
                db_path=settings.library_index_path,
                embed_model=settings.embedding_model,
                client=client,
                exclude_dirs=set(),
            )

    return {"deleted": resource_id}


@app.post("/api/rag/reindex")
def reindex_app():
    settings = app.state.settings
    if not embeddings_enabled(settings):
        raise HTTPException(status_code=400, detail="Embeddings disabled.")
    client = get_embedding_client(settings)
    if client is None:
        raise HTTPException(status_code=400, detail="Embeddings unavailable.")
    count = build_index(
        root=PROJECT_DIR,
        db_path=settings.app_index_path,
        embed_model=settings.embedding_model,
        client=client,
        exclude_dirs=EXCLUDE_DIRS_DEFAULT | {"data"},
    )
    return {"chunks_indexed": count}


@app.post("/api/chat")
async def chat(payload: dict):
    settings = app.state.settings
    chat_index: ChatMemoryIndex = app.state.chat_index

    message = str(payload.get("message", "")).strip()
    if not message:
        raise HTTPException(status_code=400, detail="Message is required.")

    provider = str(payload.get("provider", settings.llm_provider)).strip().lower()
    if provider not in {"local", "openai"}:
        raise HTTPException(status_code=400, detail="Provider must be local or openai.")

    model = str(payload.get("model", "")).strip()
    if not model:
        model = settings.openai_model if provider == "openai" else settings.local_model

    help_mode = bool(payload.get("help_mode", settings.help_mode_default))
    library_mode = bool(payload.get("library_mode", True))
    sandbox_mode = bool(payload.get("sandbox_mode", True))

    recent_chat = ""
    try:
        recent_rows = chat_index.list_recent(limit=10)
        if recent_rows:
            lines = []
            for row in reversed(recent_rows):
                role = str(row["role"])
                content = str(row["content"])
                lines.append(f"{role}: {content}")
            recent_chat = "\n".join(lines)
    except Exception:
        recent_chat = ""

    memory_context = ""
    app_rag_context = None
    library_rag_context = None

    embed_client = get_embedding_client(settings)
    rerank_enabled = bool(settings.openai_api_key)

    if rerank_enabled:
        try:
            configure_openai_env(settings)
        except ValueError:
            rerank_enabled = False

    if embed_client is not None:
        try:
            memory_chunks = await retrieve_chat_memory(
                query=message,
                db_path=settings.chat_memory_db_path,
                embed_model=settings.embedding_model,
                rerank_model=settings.rerank_model if rerank_enabled else None,
                client=embed_client,
                top_k=8,
                prefilter_k=20,
                history_days=365,
                enable_rerank=rerank_enabled,
            )
            memory_context = format_chat_memory(memory_chunks)
        except Exception:
            memory_context = ""

    if help_mode:
        try:
            chunks = await retrieve_context(
                query=message,
                db_path=settings.app_index_path,
                embed_model=settings.embedding_model,
                rerank_model=settings.rerank_model if rerank_enabled else None,
                client=embed_client,
                enable_rerank=rerank_enabled,
            )
            app_rag_context = format_retrieved_chunks(chunks)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    if library_mode:
        try:
            chunks = await retrieve_context(
                query=message,
                db_path=settings.library_index_path,
                embed_model=settings.embedding_model,
                rerank_model=settings.rerank_model if rerank_enabled else None,
                client=embed_client,
                enable_rerank=rerank_enabled,
            )
            library_rag_context = format_retrieved_chunks(chunks)
        except Exception:
            library_rag_context = None

    try:
        model_name = configure_agent_env(settings, provider, model)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    reply = await run_chat_message(
        settings=settings,
        message=message,
        help_mode=help_mode,
        library_mode=library_mode,
        sandbox_mode=sandbox_mode,
        app_rag_context=app_rag_context,
        library_rag_context=library_rag_context,
        session_db_path=str(app.state.agent_db),
        recent_chat=recent_chat or None,
        memory_context=memory_context or None,
        model_name=model_name,
    )

    created_at = datetime.utcnow().isoformat()
    try:
        embeddings = None
        if embed_client is not None:
            embeddings = embed_client.embeddings.create(
                model=settings.embedding_model,
                input=[message, reply],
            )
        if embeddings is not None:
            records = [
                ChatMemoryRecord(
                    role="user",
                    content=message,
                    embedding=embeddings.data[0].embedding,
                    created_at=created_at,
                ),
                ChatMemoryRecord(
                    role="assistant",
                    content=reply,
                    embedding=embeddings.data[1].embedding,
                    created_at=created_at,
                ),
            ]
        else:
            records = [
                ChatMemoryRecord(
                    role="user",
                    content=message,
                    embedding=[],
                    created_at=created_at,
                ),
                ChatMemoryRecord(
                    role="assistant",
                    content=reply,
                    embedding=[],
                    created_at=created_at,
                ),
            ]
        chat_index.insert_records(records)
    except Exception:
        pass

    return {"reply": reply}
```

# FILE: app/rag/__init__.py
```
```

# FILE: app/rag/chat_index.py
```
from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable


@dataclass
class ChatMemoryRecord:
    role: str
    content: str
    embedding: list[float]
    created_at: str


class ChatMemoryIndex:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS chat_memory (
                    id INTEGER PRIMARY KEY,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    embedding TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )

    def insert_records(self, records: Iterable[ChatMemoryRecord]) -> int:
        with self._connect() as conn:
            count = 0
            for record in records:
                conn.execute(
                    """
                    INSERT INTO chat_memory (role, content, embedding, created_at)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        record.role,
                        record.content,
                        json.dumps(record.embedding),
                        record.created_at,
                    ),
                )
                count += 1
            return count

    def list_records_since(self, since_iso: str) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, role, content, embedding, created_at
                FROM chat_memory
                WHERE created_at >= ?
                ORDER BY created_at DESC
                """,
                (since_iso,),
            ).fetchall()
            return [dict(row) for row in rows]

    def list_recent(self, limit: int = 10) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, role, content, embedding, created_at
                FROM chat_memory
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
            return [dict(row) for row in rows]

    def count(self) -> int:
        with self._connect() as conn:
            row = conn.execute("SELECT COUNT(*) AS count FROM chat_memory").fetchone()
            return int(row["count"])
```

# FILE: app/rag/chat_retriever.py
```
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

from openai import OpenAI

from app.agents.memory_reranker import rerank_memory
from app.rag.chat_index import ChatMemoryIndex


@dataclass
class RetrievedMemory:
    role: str
    content: str
    created_at: str
    score: float


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def _embed_query(client: OpenAI, model: str, query: str) -> list[float]:
    response = client.embeddings.create(model=model, input=[query])
    return response.data[0].embedding


def _since_iso(days: int) -> str:
    since = datetime.utcnow() - timedelta(days=days)
    return since.isoformat()


async def retrieve_chat_memory(
    *,
    query: str,
    db_path: str | Path,
    embed_model: str,
    rerank_model: str | None,
    client: OpenAI | None,
    top_k: int = 8,
    prefilter_k: int = 20,
    history_days: int = 365,
    enable_rerank: bool = True,
) -> list[RetrievedMemory]:
    if client is None:
        return []

    chat_index = ChatMemoryIndex(Path(db_path))
    rows = chat_index.list_records_since(_since_iso(history_days))
    if not rows:
        return []

    query_embedding = _embed_query(client, embed_model, query)

    scored: list[RetrievedMemory] = []
    for row in rows:
        embedding = json.loads(row["embedding"])
        if not embedding:
            continue
        score = _cosine_similarity(query_embedding, embedding)
        scored.append(
            RetrievedMemory(
                role=row["role"],
                content=row["content"],
                created_at=row["created_at"],
                score=score,
            )
        )

    scored.sort(key=lambda item: item.score, reverse=True)
    prefiltered = scored[:prefilter_k]

    if enable_rerank and rerank_model and prefiltered:
        indices = await rerank_memory(query, [item.__dict__ for item in prefiltered], rerank_model)
        if indices:
            reranked = [prefiltered[i] for i in indices if i < len(prefiltered)]
            return reranked[:top_k]

    return prefiltered[:top_k]


def format_chat_memory(chunks: list[RetrievedMemory]) -> str:
    if not chunks:
        return ""
    lines = []
    for chunk in chunks:
        lines.append(f"{chunk.role} ({chunk.created_at}): {chunk.content}")
    return "\n".join(lines)
```

# FILE: app/rag/indexer.py
```
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable

from openai import OpenAI


EXCLUDE_DIRS_DEFAULT = {".git", ".venv", "__pycache__"}
INCLUDE_EXTS_DEFAULT = {".py", ".md", ".html", ".css", ".js", ".txt"}
MAX_FILE_SIZE_BYTES = 2_000_000


@dataclass
class RagChunk:
    path: str
    start_line: int
    end_line: int
    content: str
    embedding: list[float]


class RagIndex:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self):
        import sqlite3

        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS rag_chunks (
                    id INTEGER PRIMARY KEY,
                    path TEXT NOT NULL,
                    start_line INTEGER NOT NULL,
                    end_line INTEGER NOT NULL,
                    content TEXT NOT NULL,
                    embedding TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )

    def clear(self) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM rag_chunks")

    def insert_chunks(self, chunks: Iterable[RagChunk]) -> int:
        now = datetime.utcnow().isoformat()
        with self._connect() as conn:
            count = 0
            for chunk in chunks:
                conn.execute(
                    """
                    INSERT INTO rag_chunks (path, start_line, end_line, content, embedding, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        chunk.path,
                        chunk.start_line,
                        chunk.end_line,
                        chunk.content,
                        json.dumps(chunk.embedding),
                        now,
                    ),
                )
                count += 1
            return count

    def list_chunks(self) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, path, start_line, end_line, content, embedding FROM rag_chunks"
            ).fetchall()
            return [dict(row) for row in rows]

    def count(self) -> int:
        with self._connect() as conn:
            row = conn.execute("SELECT COUNT(*) AS count FROM rag_chunks").fetchone()
            return int(row["count"])


def _iter_files(
    root: Path,
    *,
    exclude_dirs: set[str],
    include_exts: set[str],
) -> Iterable[Path]:
    for path in root.rglob("*"):
        if path.is_symlink():
            continue
        if path.is_dir() and path.name in exclude_dirs:
            continue
        if not path.is_file():
            continue
        if path.suffix.lower() not in include_exts:
            continue
        if any(part in exclude_dirs for part in path.parts):
            continue
        try:
            if path.stat().st_size > MAX_FILE_SIZE_BYTES:
                continue
        except OSError:
            continue
        yield path


def _chunk_text(text: str, max_chars: int = 1200, overlap: int = 200) -> list[tuple[int, int, str]]:
    lines = text.splitlines()
    chunks = []
    start = 0
    while start < len(lines):
        current = []
        length = 0
        idx = start
        while idx < len(lines) and length + len(lines[idx]) + 1 <= max_chars:
            current.append(lines[idx])
            length += len(lines[idx]) + 1
            idx += 1
        if not current:
            current.append(lines[idx])
            idx += 1
        end = idx
        chunk_text = "\n".join(current)
        chunks.append((start + 1, end, chunk_text))
        if end >= len(lines):
            break
        step_back = max(1, overlap // max(1, len(lines[end - 1])))
        next_start = max(0, end - step_back)
        if next_start <= start:
            next_start = start + 1
        start = next_start
    return chunks


def _embed_texts(client: OpenAI, model: str, texts: list[str]) -> list[list[float]]:
    response = client.embeddings.create(model=model, input=texts)
    return [item.embedding for item in response.data]


def build_index(
    *,
    root: Path,
    db_path: Path,
    embed_model: str,
    client: OpenAI,
    exclude_dirs: set[str] | None = None,
    include_exts: set[str] | None = None,
) -> int:
    if client is None:
        raise ValueError("Embedding client unavailable.")

    rag_index = RagIndex(db_path)
    rag_index.clear()

    exclude_dirs = exclude_dirs or EXCLUDE_DIRS_DEFAULT
    include_exts = include_exts or INCLUDE_EXTS_DEFAULT

    all_files = _iter_files(root, exclude_dirs=exclude_dirs, include_exts=include_exts)
    batch_texts: list[str] = []
    batch_meta: list[tuple[str, int, int]] = []
    inserted = 0

    def flush_batch() -> None:
        nonlocal batch_texts, batch_meta, inserted
        if not batch_texts:
            return
        embeddings = _embed_texts(client, embed_model, batch_texts)
        chunks: list[RagChunk] = []
        for (path, start_line, end_line), emb, content in zip(batch_meta, embeddings, batch_texts):
            chunks.append(
                RagChunk(
                    path=path,
                    start_line=start_line,
                    end_line=end_line,
                    content=content,
                    embedding=emb,
                )
            )
        inserted += rag_index.insert_chunks(chunks)
        batch_texts = []
        batch_meta = []

    for file_path in all_files:
        text = file_path.read_text(encoding="utf-8", errors="ignore")
        if file_path.is_absolute():
            try:
                relative_path = str(file_path.relative_to(root))
            except ValueError:
                relative_path = str(file_path)
        else:
            relative_path = str(file_path)
        for start_line, end_line, content in _chunk_text(text):
            batch_texts.append(content)
            batch_meta.append((relative_path, start_line, end_line))
            if len(batch_texts) >= 16:
                flush_batch()
    flush_batch()

    return inserted
```

