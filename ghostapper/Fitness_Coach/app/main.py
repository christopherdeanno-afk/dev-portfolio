"""FastAPI backend - Phase 1: Nutrition Q&A with citation enforcement."""

from __future__ import annotations

import logging
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from pathlib import Path

from app.agents.fitness_coach_v2 import run_chat_with_brain_and_memory
from app.config import get_settings
from app.rag.chat_index import latest_messages
from app.rag.indexer import build_index
from app.services.nutrition import integrated_nutrition_db_status

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Fitness Coach",
    description="Self-aware AI health assistant with citation enforcement",
    version="1.0.0"
)

# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

settings = get_settings()


class ChatRequest(BaseModel):
    """Chat request payload."""
    message: str
    mode: str | None = None


class ChatResponse(BaseModel):
    """Chat response payload."""
    success: bool
    reply: str
    chunks_used: list[str] | None = None
    tools_used: list[dict] | None = None
    metadata: dict | None = None
    error: str | None = None
    reason: str | None = None


@app.on_event("startup")
async def startup_event():
    """Validate configuration on startup."""
    if not settings.openai_api_key:
        logger.error("OPENAI_API_KEY not set in environment")
        raise RuntimeError(
            "OPENAI_API_KEY is required. Set it in .env file or environment variables."
        )
    
    if not settings.rag_db_path.exists():
        logger.warning(
            f"RAG index not found at {settings.rag_db_path}. "
            "Run indexing first: POST /api/index"
        )
    
    logger.info(f"Fitness Coach v1.0.0 - Complete AI Health Assistant")
    logger.info(f"Model: {settings.openai_model}")
    logger.info(f"Embedding: {settings.embedding_model}")
    logger.info(f"Citation gate: ENABLED")
    logger.info(f"Function tools: 7 available")


@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the web interface."""
    html_path = Path("app/templates/index.html")
    if html_path.exists():
        return html_path.read_text()
    else:
        return """
        <html>
            <body>
                <h1>Fitness Coach</h1>
                <p>Web interface not found. Use API at /docs</p>
            </body>
        </html>
        """

@app.get("/api")
async def api_info():
    """API information endpoint."""
    return {
        "app": "Fitness Coach",
        "version": "1.0.0",
        "description": "Complete AI Health Assistant with Citation Enforcement",
        "status": "Production Ready",
        "features": [
            "Nutrition Q&A with research citations",
            "Macro calculations (BMR, TDEE, protein targets)",
            "Food approval (carnivore/keto compliance)",
            "Meal suggestions (time/equipment based)",
            "Workout generation (location/duration based)",
            "Exercise library (in-cab, catwalk, parking lot)",
            "Runtime mode toggle (OpenAI / Local GGUF)",
            "Citation gate enforcement (zero hallucination)",
        ],
        "endpoints": {
            "GET /": "Web interface",
            "GET /api": "This info",
            "GET /api/status": "System status & features",
            "POST /api/chat": "Chat with agent (auto tool-calling)",
            "POST /api/index": "Build RAG index",
            "GET /api/chat/history": "Recent chat history",
        },
        "documentation": "/docs"
    }


@app.get("/api/status")
async def status():
    """Get system status."""
    import sqlite3
    
    # Check RAG index
    rag_chunks = 0
    if settings.rag_db_path.exists():
        try:
            conn = sqlite3.connect(settings.rag_db_path)
            row = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()
            rag_chunks = row[0] if row else 0
            conn.close()
        except Exception as e:
            logger.error(f"Error reading RAG index: {e}")
    
    # Check chat memory
    chat_messages = 0
    if settings.chat_memory_db_path.exists():
        try:
            conn = sqlite3.connect(settings.chat_memory_db_path)
            row = conn.execute("SELECT COUNT(*) FROM chat_memory").fetchone()
            chat_messages = row[0] if row else 0
            conn.close()
        except Exception as e:
            logger.error(f"Error reading chat memory: {e}")
    
    return {
        "model": settings.openai_model,
        "manager_model": settings.manager_model,
        "embedding_model": settings.embedding_model,
        "rerank_model": settings.rerank_model,
        "allow_unverified_fallback": settings.allow_unverified_fallback,
        "enable_knowledge_capture": settings.enable_knowledge_capture,
        "default_chat_mode": settings.default_chat_mode,
        "local_model_path": str(settings.local_model_path),
        "enable_o3_parallel_manager": settings.enable_o3_parallel_manager,
        "integrated_nutrition_db": integrated_nutrition_db_status(),
        "rag_chunks": rag_chunks,
        "chat_messages": chat_messages,
        "citation_gate_enabled": True,
        "version": "1.0.0 - Complete",
        "features": {
            "nutrition_qa": True,
            "macro_calculations": True,
            "food_approval": True,
            "meal_suggestions": True,
            "workout_generation": True,
            "exercise_library": True,
            "progression_tracking": True,
            "citation_enforcement": True,
            "knowledge_gap_capture": settings.enable_knowledge_capture,
            "parallel_o3_manager": settings.enable_o3_parallel_manager,
            "function_tools": True,
        },
        "tools_available": [
            "calculate_protein_target",
            "calculate_macro_targets",
            "approve_food",
            "track_macros",
            "suggest_meal",
            "generate_workout",
            "list_exercises",
        ]
    }


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Chat with the complete AI health assistant.
    
    Features:
    - Nutrition Q&A with research citations
    - Automatic tool calling for calculations
    - Workout generation
    - Meal planning
    - Citation gate enforcement
    
    The agent will automatically use the appropriate tools based on your question.
    """
    message = request.message.strip()
    if not message:
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    
    if len(message) > 5000:
        raise HTTPException(status_code=400, detail="Message too long (max 5000 chars)")
    
    # Run chat with app brain, memory weighting, and citation gate
    result = await run_chat_with_brain_and_memory(
        message=message,
        settings=settings,
        runtime_mode=request.mode,
    )
    
    # Note: Chat memory is stored automatically in run_chat_with_brain_and_memory
    
    return ChatResponse(**result)


@app.post("/api/index")
async def index_knowledge_base():
    """
    Build the RAG index from research files, scientific papers, and app code.
    
    This can take 5-10 minutes depending on content size.
    """
    try:
        root = Path(".").resolve()
        chunk_count = build_index(
            root=root,
            db_path=settings.rag_db_path,
            embed_model=settings.embedding_model,
        )
        
        return {
            "success": True,
            "chunks_indexed": chunk_count,
            "message": f"Successfully indexed {chunk_count} chunks",
        }
        
    except Exception as e:
        logger.error(f"Indexing failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Indexing failed: {str(e)}"
        )


@app.get("/api/chat/history")
async def chat_history(limit: int = 20):
    """Get recent chat history."""
    if limit < 1 or limit > 100:
        raise HTTPException(status_code=400, detail="Limit must be between 1 and 100")
    
    try:
        messages = latest_messages(
            db_path=settings.chat_memory_db_path,
            limit=limit,
        )
        
        return {
            "messages": [
                {
                    "role": msg.role,
                    "content": msg.content,
                    "created_at": msg.created_at,
                }
                for msg in messages
            ]
        }
        
    except Exception as e:
        logger.error(f"Failed to retrieve chat history: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve history: {str(e)}"
        )


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "internal_server_error",
            "detail": str(exc),
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
