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

app = FastAPI(title="AI Calculator")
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

@app.get("/chat-buddy")
def chat_buddy(request: Request):
    return TEMPLATES.TemplateResponse("chat_buddy.html", {"request": request})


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
    import uuid
    settings = app.state.settings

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

    recent_chat = str(payload.get("recent_chat", "")).strip()
    memory_context = str(payload.get("memory_context", "")).strip()

    app_rag_context = None
    library_rag_context = None

    embed_client = get_embedding_client(settings)
    rerank_enabled = bool(settings.openai_api_key)

    if rerank_enabled:
        try:
            configure_openai_env(settings)
        except ValueError:
            rerank_enabled = False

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
        session_id=f"stateless-{uuid.uuid4().hex}"
    )

    return {"reply": reply}
