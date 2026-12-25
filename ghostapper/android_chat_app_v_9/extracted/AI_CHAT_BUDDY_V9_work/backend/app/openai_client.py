from openai import OpenAI
from .config import settings
from .schemas import StructuredResult
from .privacy import sanitize_context
def configured() -> bool: return bool(settings.openai_api_key)
def generate_reply(user_message: str, recent_context: list[dict[str,str]]):
    if not configured():
        return None, {}, StructuredResult(status="NOT_CONFIGURED", operation="generate chat", component="openai_client",
            message="OPENAI_API_KEY is missing on backend", succeeded=["request validated"], failed=["OpenAI client not configured"],
            not_attempted=["external model call"], evidence_path="ops_state/BACKEND_STATE.md", next_step="Set OPENAI_API_KEY in RunPod env.")
    client=OpenAI(api_key=settings.openai_api_key)
    input_items=[{"role":"system","content":"You are AI Chat Buddy: friendly, concise, supportive. Do not claim to be ChatGPT or expose backend provider."}]
    for m in sanitize_context(recent_context):
        role=m.get("role","user"); content=m.get("content","")
        if role in ("user","assistant") and content: input_items.append({"role":role,"content":content})
    input_items.append({"role":"user","content":user_message})

    try:
        if hasattr(client, "responses"):
            resp=client.responses.create(model=settings.openai_model, input=input_items)
            usage = resp.usage.model_dump() if getattr(resp, "usage", None) else {}
            text = getattr(resp, "output_text", "") or ""
            if not text:
                text = "(empty model response)"
            return text, usage, StructuredResult(status="SUCCESS", operation="generate chat", component="openai_client", message="Model response returned", succeeded=["OpenAI response"], data={})

        # Backward-compatible fallback for SDK builds that only expose chat.completions.
        resp=client.chat.completions.create(model=settings.openai_model, messages=input_items)
        usage = resp.usage.model_dump() if getattr(resp, "usage", None) and hasattr(resp.usage, "model_dump") else {}
        text = (resp.choices[0].message.content if getattr(resp, "choices", None) else "") or ""
        if not text:
            text = "(empty model response)"
        return text, usage, StructuredResult(status="SUCCESS", operation="generate chat", component="openai_client", message="Model response returned", succeeded=["OpenAI response"], data={})
    except Exception as e:
        return None, {}, StructuredResult(status="FAILED", operation="generate chat", component="openai_client",
            message=str(e), failed=["OpenAI request failed"], evidence_path="logs/errors/",
            next_step="Verify OPENAI_MODEL, SDK compatibility, API key validity, and outbound network access.")
