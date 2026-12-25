from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from contextlib import asynccontextmanager
from fastapi.responses import JSONResponse
import uuid, hashlib
from .config import settings
from .database import init_db, get_db
from .models import User, Conversation, ChatMessage
from .schemas import *
from .auth import hash_password, verify_password, create_token, current_user
from . import openai_client, billing as billing_mod, ads as ads_mod
from .self_check import run_self_check
from .capabilities import load_registry
from .cost_tracking import log_cost
from .error_logging import append_error


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app=FastAPI(title="AI Chat Buddy Backend", version="9.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"] if settings.cors_origins=="*" else settings.cors_origins.split(","), allow_methods=["*"], allow_headers=["*"])


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={
        "status": "FAILED" if exc.status_code >= 500 else "BLOCKED",
        "operation": f"{request.method} {request.url.path}",
        "component": "backend",
        "message": str(exc.detail),
        "succeeded": [],
        "failed": ["request rejected"],
        "not_attempted": ["downstream unsafe continuation"],
        "evidence_path": "logs/errors/ when server exception is logged",
        "next_step": "Inspect response detail and redacted server logs."
    } if not isinstance(exc.detail, dict) else exc.detail)

@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    append_error(f"{request.method} {request.url.path}", "backend_unhandled", str(exc), {})
    return JSONResponse(status_code=500, content={
        "status": "FAILED",
        "operation": f"{request.method} {request.url.path}",
        "component": "backend_unhandled",
        "message": str(exc),
        "succeeded": [],
        "failed": ["unhandled server exception"],
        "not_attempted": ["unsafe continuation"],
        "evidence_path": "logs/errors/",
        "next_step": "Inspect redacted error log and reproduce with request_id if present."
    })

def iso(dt): return dt.isoformat().replace("+00:00","Z") if dt else ""
def conv_out(c): return ConversationOut(id=c.id,title=c.title,created_at=iso(c.created_at),updated_at=iso(c.updated_at))
def msg_out(m): return MessageOut(id=m.id,conversation_id=m.conversation_id,role=m.role,content=m.content,created_at=iso(m.created_at))

@app.get("/health")
def health(): return {"status":"SUCCESS","component":"backend","version":"9.0.0","timestamp":datetime.now(timezone.utc).isoformat().replace("+00:00","Z")}
@app.get("/api/status")
def status(): return {"status":"SUCCESS","openai":"ACTIVE" if settings.openai_api_key else "NOT_CONFIGURED","server_timestamp":datetime.now(timezone.utc).isoformat().replace("+00:00","Z")}
@app.post("/api/auth/register", response_model=AuthResponse)
def register(req:RegisterRequest, db:Session=Depends(get_db)):
    if db.query(User).filter(User.email==req.email).first(): raise HTTPException(409,"Email already registered")
    u=User(email=req.email, password_hash=hash_password(req.password)); db.add(u); db.commit(); db.refresh(u)
    return AuthResponse(token=create_token(u.id), user_id=u.id)
@app.post("/api/auth/login", response_model=AuthResponse)
def login(req:LoginRequest, db:Session=Depends(get_db)):
    u=db.query(User).filter(User.email==req.email, User.is_deleted==False).first()
    if not u or not verify_password(req.password,u.password_hash): raise HTTPException(401,"Invalid credentials")
    return AuthResponse(token=create_token(u.id), user_id=u.id)
@app.post("/api/auth/logout")
def logout(user=Depends(current_user)): return StructuredResult(status="SUCCESS", operation="logout", component="auth", message="Client should delete token.", succeeded=["token accepted"], evidence_path="ops_state/BACKEND_STATE.md")
@app.get("/api/auth/me")
def me(user=Depends(current_user)): return {"status":"SUCCESS","user_id":user.id,"email":user.email,"data_sharing_opt_out":user.data_sharing_opt_out}
@app.post("/api/auth/delete-account")
def delete_account(user=Depends(current_user), db:Session=Depends(get_db)):
    user.is_deleted=True; db.query(Conversation).filter(Conversation.user_id==user.id).update({"is_deleted":True}); db.commit()
    return StructuredResult(status="SUCCESS", operation="delete account", component="auth", message="Account marked deleted and conversations hidden.", succeeded=["user disabled","conversations hidden"], evidence_path="ops_state/USER_DATA_STATE.md")

@app.get("/api/conversations", response_model=list[ConversationOut])
def list_conversations(user=Depends(current_user), db:Session=Depends(get_db)):
    return [conv_out(c) for c in db.query(Conversation).filter(Conversation.user_id==user.id, Conversation.is_deleted==False).order_by(Conversation.updated_at.desc()).all()]
@app.post("/api/conversations", response_model=ConversationOut)
def create_conversation(req:ConversationCreateRequest, user=Depends(current_user), db:Session=Depends(get_db)):
    c=Conversation(id=str(uuid.uuid4()),user_id=user.id,title=req.title[:120]); db.add(c); db.commit(); db.refresh(c); return conv_out(c)
@app.patch("/api/conversations/{conversation_id}", response_model=ConversationOut)
def rename_conversation(conversation_id:str, req:ConversationRenameRequest, user=Depends(current_user), db:Session=Depends(get_db)):
    c=db.query(Conversation).filter(Conversation.id==conversation_id, Conversation.user_id==user.id, Conversation.is_deleted==False).first()
    if not c: raise HTTPException(404,"Conversation not found")
    c.title=req.title; c.updated_at=datetime.now(timezone.utc); db.commit(); db.refresh(c); return conv_out(c)
@app.delete("/api/conversations/{conversation_id}")
def delete_conversation(conversation_id:str, user=Depends(current_user), db:Session=Depends(get_db)):
    c=db.query(Conversation).filter(Conversation.id==conversation_id, Conversation.user_id==user.id).first()
    if not c: raise HTTPException(404,"Conversation not found")
    c.is_deleted=True; c.updated_at=datetime.now(timezone.utc); db.commit(); return StructuredResult(status="SUCCESS",operation="delete conversation",component="chat",message="Conversation hidden from normal lists.")
@app.get("/api/conversations/{conversation_id}/messages", response_model=list[MessageOut])
def get_messages(conversation_id:str, user=Depends(current_user), db:Session=Depends(get_db)):
    c=db.query(Conversation).filter(Conversation.id==conversation_id, Conversation.user_id==user.id, Conversation.is_deleted==False).first()
    if not c: raise HTTPException(404,"Conversation not found")
    if not settings.allow_server_chat_storage:
        return []
    return [msg_out(m) for m in db.query(ChatMessage).filter(ChatMessage.conversation_id==conversation_id, ChatMessage.user_id==user.id).order_by(ChatMessage.created_at.asc()).all()]

@app.post("/api/conversations/{conversation_id}/clear")
def clear_messages(conversation_id:str, user=Depends(current_user), db:Session=Depends(get_db)):
    deleted=db.query(ChatMessage).filter(ChatMessage.conversation_id==conversation_id, ChatMessage.user_id==user.id).delete(); db.commit()
    return StructuredResult(status="SUCCESS",operation="clear server conversation cache",component="chat",message="Server-side cached messages deleted if any existed. Default server chat storage is disabled.",succeeded=[f"deleted_rows={deleted}"],evidence_path="ops_state/USER_DATA_STATE.md")

@app.get("/api/export")
def export_data(user=Depends(current_user), db:Session=Depends(get_db)):
    convs=db.query(Conversation).filter(Conversation.user_id==user.id).all()
    msgs=db.query(ChatMessage).filter(ChatMessage.user_id==user.id).all() if settings.allow_server_chat_storage else []
    return {"status":"SUCCESS","user":{"id":user.id,"email":user.email},"conversations":[conv_out(c).model_dump() for c in convs],"messages":[msg_out(m).model_dump() for m in msgs],"privacy_note":"Backend does not persist raw chat content unless ALLOW_SERVER_CHAT_STORAGE=true."}
@app.post("/api/privacy/data-sharing-opt-out/{enabled}")
def privacy_opt_out(enabled:bool, user=Depends(current_user), db:Session=Depends(get_db)):
    user.data_sharing_opt_out=enabled; db.commit(); return StructuredResult(status="SUCCESS",operation="privacy opt out",component="privacy",message=f"Data sharing opt-out set to {enabled}.",data={"data_sharing_opt_out":enabled})

@app.post("/api/chat", response_model=ChatResponse)
def chat(req:ChatRequest, user=Depends(current_user), db:Session=Depends(get_db)):
    rid=str(uuid.uuid4())
    user_hash=hashlib.sha256(str(user.id).encode()).hexdigest()[:12]
    try:
        c=db.query(Conversation).filter(Conversation.id==req.conversation_id, Conversation.user_id==user.id, Conversation.is_deleted==False).first()
        if not c:
            c=Conversation(id=req.conversation_id or str(uuid.uuid4()), user_id=user.id, title=(req.user_message[:60] or "New chat")); db.add(c); db.commit(); db.refresh(c)

        if settings.allow_server_chat_storage:
            db.add(ChatMessage(id=str(uuid.uuid4()),conversation_id=c.id,user_id=user.id,role="user",content=req.user_message))
        c.updated_at=datetime.now(timezone.utc); db.commit()

        text, usage, safety = openai_client.generate_reply(req.user_message, req.recent_local_context)
        if safety.status!="SUCCESS":
            log_cost(rid, user_hash, settings.openai_model, {}, req.subscription_tier, "/api/chat", safety.status)
            raise HTTPException(503, safety.model_dump())

        if settings.allow_server_chat_storage:
            db.add(ChatMessage(id=str(uuid.uuid4()),conversation_id=c.id,user_id=user.id,role="assistant",content=text))
        c.updated_at=datetime.now(timezone.utc); db.commit()

        log_cost(rid, user_hash, settings.openai_model, usage, req.subscription_tier, "/api/chat", "SUCCESS")
        return ChatResponse(assistant_message=text, model_used=settings.openai_model, usage=usage or {"input_tokens":"UNKNOWN","output_tokens":"UNKNOWN"}, request_id=rid, conversation_id=c.id, safety=safety, server_timestamp=datetime.now(timezone.utc).isoformat().replace("+00:00","Z"))
    except HTTPException:
        raise
    except Exception as e:
        append_error("chat", "backend", str(e), {"request_id":rid})
        raise HTTPException(500, StructuredResult(status="FAILED", operation="chat", component="backend", message=str(e), failed=["chat request"], evidence_path="logs/errors/", next_step="Inspect redacted error log.").model_dump())

@app.post("/api/chat/stream")
def chat_stream(): return StructuredResult(status="NOT_IMPLEMENTED", operation="stream chat", component="chat", message="Streaming endpoint exists but is not implemented.", not_attempted=["model stream"], next_step="Implement SSE or WebSocket streaming.")
@app.get("/api/models/status")
def models_status(): return StructuredResult(status="ACTIVE" if settings.openai_api_key else "NOT_CONFIGURED", operation="model status", component="openai_client", message="OpenAI configuration status.", data={"model":settings.openai_model})
@app.get("/api/self-check")
def self_check(): return run_self_check()
@app.get("/api/capabilities")
def capabilities(): return load_registry()
@app.get("/api/costs")
def costs(): return {"status":"READ_ONLY","evidence_path":"ops_state/COST_USAGE.md"}
@app.get("/api/ads/personal-banner", response_model=AdBanner)
def personal_ad(): return ads_mod.personal_banner()
@app.post("/api/billing/verify", response_model=StructuredResult)
def billing_verify(req:BillingVerifyRequest, user=Depends(current_user)): return billing_mod.verify_purchase(req)
@app.get("/api/billing/status")
def billing_status(user=Depends(current_user)): return StructuredResult(status="NOT_CONFIGURED", operation="billing status", component="billing", message="Entitlements require Play Console and server verification setup.", evidence_path="ops_state/BILLING_STATE.md")
@app.post("/api/billing/webhook-or-reconcile-stub")
def billing_reconcile(): return StructuredResult(status="NOT_IMPLEMENTED", operation="billing reconcile", component="billing", message="Webhook/reconcile stub only.")
