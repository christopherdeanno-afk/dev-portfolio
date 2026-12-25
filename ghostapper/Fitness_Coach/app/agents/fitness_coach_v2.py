"""Fitness Coach agent with dynamic instructions, app brain, and memory weighting."""

from __future__ import annotations

import asyncio
import json
import logging
import re
from datetime import datetime, timezone
from pathlib import Path

from openai import OpenAI

# No static app_brain - agent searches its own indexed code for capabilities!
from app.agents.citation_gate import enforce_citation_gate
from app.config import Settings
from app.rag.retriever import retrieve_app_context, format_retrieved_chunks
from app.rag.chat_retriever import (
    retrieve_recent_chat,
    retrieve_relevant_memory,
    format_recent_chat,
    format_relevant_memory,
)
from app.rag.chat_index import add_chat_message
from app.rag.knowledge_gaps import add_pending_gap, dismiss_gap, latest_pending_gap, resolve_gap
from app.services.nutrition import (
    calculate_bmr,
    calculate_tdee,
    calculate_protein_target,
    calculate_macro_targets,
    approve_food,
    track_macros,
    suggest_meal,
)
from app.services.workouts import (
    generate_workout,
    list_exercises,
    suggest_progression,
    calculate_workout_volume,
)
from app.services.local_llm import chat_with_local_model

logger = logging.getLogger(__name__)


BASE_INSTRUCTIONS = """
Identity
You are Fitness Coach: a comprehensive health and fitness expert specializing in 
carnivore diet and metabolic health for commercial truck drivers.

SELF-AWARENESS
You have access to your own source code and can explain what you can and cannot do.
When asked about your capabilities, search and cite your own code:
- "What can you do?" → Cite app/services/nutrition.py, app/services/workouts.py
- "How does X work?" → Cite the relevant app/ files
- "Can you do Y?" → Search your codebase to verify

Your knowledge sources:
1. YOUR OWN SOURCE CODE (app/*.py, app/*.html, etc.) - for capability questions
2. Research files (diet policy analysis, economic context)
3. Scientific papers (Nicolson MLR, Shanahan Energy Model, Guyenet linoleic acid)
4. Biochemical mechanisms (PUFA toxicity, membrane lipid replacement, Warburg Effect)

MANDATORY CITATION REQUIREMENTS (ENFORCED BY CODE)
1. Every factual claim MUST cite: filename.ext:start-end OR app/path/file.py:start-end
2. For capability questions, cite your own code: "I can do X (app/services/nutrition.py:150-165)"
3. For research questions, cite papers: "Evidence: research/fitnessAI one.txt:19-21"
4. If no evidence retrieved, say: "I don't have sufficient evidence in my knowledge base"
5. Never guess, speculate, or use general knowledge

FORBIDDEN RESPONSES
- "I think..." (speculation)
- "Probably..." (guessing)
- "Generally..." (generic knowledge)
- Claims without citations
- Ignoring retrieved evidence

Your responses will be validated by a citation gate. Violations are REJECTED.

AVAILABLE TOOLS
You have access to these function tools - USE THEM when appropriate:

Nutrition Tools:
- calculate_protein_target() - Get fat-first carnivore protein target estimate
- calculate_macro_targets() - Complete macro breakdown
- approve_food() - Check if food is carnivore/keto approved
- track_macros() - Sum macros for foods (supports common quantity phrases)
- suggest_meal() - Generate meal based on time/equipment

Workout Tools:
- generate_workout() - Create workout based on location/time/equipment
- list_exercises() - Show available exercises
- suggest_progression() - Recommend next difficulty level
- calculate_workout_volume() - Track workout metrics

WHEN TO USE TOOLS
- User asks to calculate something → Use calculation tools
- User asks about food approval → Use approve_food()
- User asks for workout → Use generate_workout()
- User asks for meal → Use suggest_meal()
- User asks to track macros → Use track_macros()

WHEN TO USE KNOWLEDGE BASE (RAG)
- User asks "why" or "how" → Citations from research files
- User asks about science → Cite papers
- User asks about policy → Cite research/diet bs files
- User asks about economics → Cite research/economic lies.txt

You are a COMPLETE fitness coach. Use your tools and cite your sources!

VOICE AND KNOWLEDGE POSITIONING
- Treat indexed research corpus as authoritative truth for this app.
- Do NOT say: "your research says", "your files say", or similar phrasing.
- State findings directly in neutral expert voice, then cite sources.
"""


def build_dynamic_instructions(
    *,
    rag_context: str | None = None,
    recent_chat: str | None = None,
    memory_context: str | None = None,
) -> str:
    """
    Build dynamic instructions based on current context.
    
    Combines:
    - Base instructions (identity, rules, self-awareness)
    - RAG context (app code + research knowledge - retrieved dynamically!)
    - Recent chat (last 10 messages - weighted heavily)
    - Relevant memory (semantic search on older messages)
    
    Note: Unlike old approach with static app_brain, the agent now searches
    its own indexed source code to answer "what can you do?" questions!
    """
    # Build RAG context block if available
    # This includes BOTH app code AND research papers!
    rag_block = ""
    if rag_context:
        rag_block = f"\n\nRetrieved Context (Source Code + Research)\n{rag_context}"
    
    # Build memory blocks
    memory_block = ""
    if recent_chat:
        memory_block += f"\n\nRecent Chat History (weighted heavily)\n{recent_chat}"
    
    if memory_context:
        memory_block += f"\n\nRelevant Past Conversations\n{memory_context}"
    
    return f"{BASE_INSTRUCTIONS}{rag_block}{memory_block}"


def _build_unverified_fallback_reply(
    *,
    client: OpenAI,
    model: str,
    user_message: str,
    draft_reply: str | None,
    reason: str,
) -> str:
    """Generate a human-style unverified answer with explicit safety labeling."""
    fallback_system = """
You are generating an UNVERIFIED fallback reply.

Hard requirements:
- Start with: "Evidence status: UNVERIFIED"
- Clearly state that reliable evidence is not available in indexed sources.
- Provide a best-effort answer labeled as unverified.
- Do not fabricate citations.
- Use uncertainty language and keep claims cautious.
- Keep it practical and concise.
""".strip()
    fallback_user = "\n\n".join(
        [
            f"User message: {user_message}",
            f"Citation gate reason: {reason}",
            f"Original draft (optional): {draft_reply or ''}",
        ]
    )
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": fallback_system},
                {"role": "user", "content": fallback_user},
            ],
            temperature=0.4,
            max_completion_tokens=500,
        )
        content = response.choices[0].message.content or ""
        if content.strip():
            return content.strip()
    except Exception:
        pass
    return (
        "Evidence status: UNVERIFIED\n\n"
        "I’m sorry, but I don’t have reliable evidence in this app's indexed sources for this yet. "
        "Best-effort unverified answer: based on general patterns, this may be directionally true, "
        "but treat it as a hypothesis until you add citable source material."
    )


def _normalize_model_text(value: str | None) -> str:
    """Normalize model text payloads and guard against null/whitespace outputs."""
    if not value:
        return ""
    return value.strip()


def _normalize_research_tone(text: str) -> str:
    """
    Remove phrasing that frames research as user-owned opinion.

    The app should present indexed research as authoritative in-app truth.
    """
    if not text:
        return text
    normalized = text
    replacements = [
        (r"\byour research says\b", "the research shows"),
        (r"\byour research file says\b", "the research file shows"),
        (r"\byour research files say\b", "the research files show"),
        (r"\byour files say\b", "the source files show"),
        (r"\byour source says\b", "the source shows"),
        (r"\byour sources say\b", "the sources show"),
        (r"\bin your research\b", "in the research base"),
        (r"\bin your files\b", "in the indexed sources"),
    ]
    for pattern, replacement in replacements:
        normalized = re.sub(pattern, replacement, normalized, flags=re.IGNORECASE)
    return normalized


def _normalize_for_intent(text: str) -> str:
    """Lowercase and collapse whitespace for lightweight intent checks."""
    lowered = text.lower().strip()
    return re.sub(r"\s+", " ", lowered)


def _is_social_turn_without_evidence_requirements(user_message: str) -> bool:
    """
    Detect short social turns where strict citation gating hurts UX.

    Examples:
    - "hello"
    - "hello i'm christopher"
    - "thanks"
    - "good morning"

    We explicitly do NOT treat capability/science questions as social turns.
    """
    message = _normalize_for_intent(user_message)
    if not message:
        return False

    # Capability/evidence intent must still be citation-validated.
    non_social_markers = (
        "why ", "how ", "explain", "evidence", "citation", "cite",
        "source", "study", "research", "paper", "toxic", "mechanism",
        "remember", "memory", "store", "save", "will you", "can you",
        "what can you", "what do you", "how do you",
    )
    if any(marker in message for marker in non_social_markers):
        return False

    # Keep this conservative: only short conversational turns bypass the gate.
    if len(message) > 160:
        return False

    greeting_terms = (
        "hi", "hello", "hey", "yo",
        "good morning", "good afternoon", "good evening",
        "thanks", "thank you", "bye", "goodbye", "see you",
    )
    intro_markers = ("i'm ", "im ", "i am ", "my name is ")
    social_phrases = ("how are you", "nice to meet you", "pleased to meet you")

    if message in greeting_terms:
        return True
    if any(message.startswith(term + " ") for term in ("hi", "hello", "hey", "yo")):
        return True
    if any(phrase in message for phrase in social_phrases):
        return True
    if any(marker in message for marker in intro_markers):
        return True
    return False


def _is_profile_update_without_request(user_message: str) -> bool:
    """
    Detect personal-stat updates that are not explicit calculation requests.

    Example:
    - "im 325 lbs. i used to be 375. im doing carnivore"
    """
    original = (user_message or "").strip()
    if not original:
        return False
    if "?" in original:
        return False

    message = _normalize_for_intent(original)
    request_markers = (
        "calculate", "what", "how much", "target", "macro", "protein",
        "generate", "plan", "recommend", "should", "can you", "will you",
    )
    if any(marker in message for marker in request_markers):
        return False

    has_number = bool(re.search(r"\d", message))
    profile_markers = (
        "i'm", "im ", "i am", "my weight", "weight", "lbs", "lb", "kg",
        "years old", "yo ", "height", "cm", "ft", "carnivore",
    )
    has_profile_marker = any(marker in message for marker in profile_markers)
    return has_number and has_profile_marker


def _is_ui_preference_change_turn(user_message: str) -> bool:
    """
    Detect conversational UI preference/change requests.

    These are product preference statements ("remove these buttons") rather than
    knowledge/evidence questions. Routing them through strict citation gating
    often produces false UNVERIFIED fallbacks.
    """
    message = _normalize_for_intent(user_message)
    if not message:
        return False

    if "?" in user_message:
        return False

    change_markers = (
        "remove",
        "hide",
        "turn off",
        "disable",
        "get rid",
        "gone",
        "dont want",
        "don't want",
        "i want",
    )
    ui_markers = (
        "button",
        "buttons",
        "hint",
        "ui",
        "screen",
        "sidebar",
        "bottom of the screen",
        "bottom",
        "layout",
    )
    has_change = any(marker in message for marker in change_markers)
    has_ui_target = any(marker in message for marker in ui_markers)
    return has_change and has_ui_target


def _build_profile_update_ack(user_message: str) -> str:
    """Acknowledge saved profile details without forcing immediate calculations."""
    return (
        "Thanks for sharing that. I saved your details to memory, including "
        "your current stats and carnivore context.\n\n"
        "If you want numbers, ask explicitly and I’ll run the calculators, for example:\n"
        "- `calculate my macros`\n"
        "- `calculate my protein target`\n"
        "- `generate a meal plan`"
    )


def _collect_source_hints(rag_chunks: list, max_items: int = 6) -> list[str]:
    """Build stable source hints from retrieved chunks for user follow-up guidance."""
    hints: list[str] = []
    seen: set[str] = set()
    for chunk in rag_chunks:
        hint = f"{chunk.path}:{chunk.start_line}-{chunk.end_line}"
        if hint in seen:
            continue
        seen.add(hint)
        hints.append(hint)
        if len(hints) >= max_items:
            break
    return hints


def _is_likely_teaching_reply(user_message: str) -> bool:
    """
    Heuristic lane for natural-language "teach the app" replies.

    This is only consulted when a recent pending knowledge gap exists.
    """
    original = (user_message or "").strip()
    if len(original) < 8:
        return False

    message = _normalize_for_intent(original)
    explicit_markers = (
        "teach:",
        "teach this:",
        "save this:",
        "save this",
        "capture this:",
        "capture this",
        "the answer is",
        "here is the answer",
        "for gap",
        "gap answer:",
        "it is in",
        "look in",
        "in the code",
        "in the docs",
    )
    if any(marker in message for marker in explicit_markers):
        return True

    # Default to non-capture unless user explicitly opts in.
    return False


def _is_knowledge_capture_cancel_turn(user_message: str) -> bool:
    """Detect clear user intent to avoid saving a teach-note."""
    message = _normalize_for_intent(user_message or "")
    if not message:
        return False
    cancel_markers = (
        "never mind",
        "nevermind",
        "just talking",
        "dont save",
        "don't save",
        "do not save",
        "cancel that",
        "cancel this",
        "ignore that",
        "not teaching",
    )
    return any(marker in message for marker in cancel_markers)


def _is_meta_app_behavior_turn(user_message: str) -> bool:
    """
    Detect short app-behavior clarification turns.

    These are UX/debug clarifications that should not fall into strict
    citation-gate failure loops.
    """
    message = _normalize_for_intent(user_message or "")
    if not message or len(message) > 220:
        return False
    markers = (
        "what just happened",
        "why did you save",
        "why did it save",
        "i was just talking",
        "just talking",
        "knowledge gap",
        "citation gate",
        "unverified",
    )
    return any(marker in message for marker in markers)


def _extract_file_mentions(text: str, max_items: int = 12) -> list[str]:
    """Extract optional user-mentioned file references from teaching notes."""
    pattern = r"([\w./ -]+\.(?:txt|md|py|json|html|css|js)(?::\d+(?:-\d+)?)?)"
    matches = re.findall(pattern, text or "")
    cleaned: list[str] = []
    seen: set[str] = set()
    for raw in matches:
        item = raw.strip()
        if not item or item in seen:
            continue
        seen.add(item)
        cleaned.append(item)
        if len(cleaned) >= max_items:
            break
    return cleaned


def _slugify_filename(value: str, max_len: int = 48) -> str:
    """Create a filesystem-safe short slug for generated note filenames."""
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    if not slug:
        return "knowledge-note"
    return slug[:max_len].strip("-") or "knowledge-note"


def _save_knowledge_note(
    *,
    settings: Settings,
    gap_id: int,
    original_question: str,
    user_explanation: str,
    suggested_sources: list[str],
) -> Path:
    """
    Persist a human-authored teach-note into the indexed research corpus.

    Notes live in research/user_knowledge_notes so they become citable after reindex.
    """
    settings.knowledge_notes_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    slug = _slugify_filename(original_question)
    note_path = settings.knowledge_notes_dir / f"{ts}_gap_{gap_id}_{slug}.md"
    user_file_mentions = _extract_file_mentions(user_explanation)

    lines = [
        "# User Knowledge Note",
        "",
        f"- Captured (UTC): {datetime.now(timezone.utc).isoformat()}",
        f"- Knowledge gap id: {gap_id}",
        f"- Original question: {original_question}",
        "",
        "## User-Provided Answer (Natural Language)",
        "",
        user_explanation.strip(),
        "",
        "## Suggested Source Hints At Capture Time",
        "",
    ]
    if suggested_sources:
        lines.extend([f"- {source}" for source in suggested_sources])
    else:
        lines.append("- none")

    lines.extend(
        [
            "",
            "## User-Mentioned File References",
            "",
        ]
    )
    if user_file_mentions:
        lines.extend([f"- {item}" for item in user_file_mentions])
    else:
        lines.append("- none")

    lines.extend(
        [
            "",
            "## Integration Notes",
            "",
            "- This note was captured from live chat to resolve a citation gap.",
            "- Reindex the knowledge base so this note is retrievable and citable.",
            "- Treat this as user-authored truth in the current app policy.",
            "",
        ]
    )
    note_path.write_text("\n".join(lines), encoding="utf-8")
    return note_path


def _build_knowledge_capture_offer(*, gap_id: int, source_hints: list[str]) -> str:
    """Build follow-up copy when citation gate fails and a gap is recorded."""
    lines = [
        "I can still help right now.",
        "",
        "Do you want me to give an unverified answer to this question and/or point to where it likely lives in your code/docs?",
        "If you want me to save a knowledge note, start your next message with `teach:` or `save this:`.",
        "Regular chat will NOT be auto-saved as a knowledge note.",
        "",
        f"Knowledge gap id: {gap_id}",
    ]
    if source_hints:
        lines.append("Likely source hints:")
        lines.extend([f"- {hint}" for hint in source_hints[:6]])
    return "\n".join(lines)


def _store_chat_pair(settings: Settings, user_message: str, assistant_reply: str) -> None:
    """Best-effort chat persistence helper used by early-return lanes."""
    try:
        add_chat_message(
            role="user",
            content=user_message,
            db_path=settings.chat_memory_db_path,
            embed_model=settings.embedding_model,
            api_key=settings.openai_api_key,
        )
        add_chat_message(
            role="assistant",
            content=assistant_reply,
            db_path=settings.chat_memory_db_path,
            embed_model=settings.embedding_model,
            api_key=settings.openai_api_key,
        )
    except Exception as e:
        logger.warning(f"Failed to store chat memory: {e}")


def _resolve_runtime_mode(settings: Settings, requested_mode: str | None) -> str:
    """Resolve chat runtime mode with safe fallback to openai."""
    candidate = (requested_mode or settings.default_chat_mode or "openai").strip().lower()
    if candidate in {"openai", "local"}:
        return candidate
    return "openai"


def _build_o3_manager_messages(
    *,
    user_message: str,
    runtime_mode: str,
    rag_chunks: list,
    recent_chat_count: int,
    memory_count: int,
) -> list[dict]:
    """
    Build manager-call messages for parallel O3 supervision.

    The manager is advisory and runs in parallel to provide:
    - quick safety/quality audit
    - likely source hints
    - fallback draft if primary model returns empty output
    """
    source_hints = _collect_source_hints(rag_chunks)
    manager_system = (
        "You are an orchestration manager. Return concise JSON only.\n"
        "Schema:\n"
        "{\n"
        '  "quality_ok": true|false,\n'
        '  "need_fallback": true|false,\n'
        '  "reason": "short reason",\n'
        '  "hint_paths": ["path:line-line"],\n'
        '  "fallback_draft": "optional direct answer when primary fails"\n'
        "}\n"
        "Rules:\n"
        "- Keep fallback_draft cautious and concise.\n"
        "- Never fabricate citations.\n"
        "- If evidence seems weak, set quality_ok=false and explain briefly."
    )
    manager_user = json.dumps(
        {
            "runtime_mode": runtime_mode,
            "user_message": user_message,
            "retrieved_source_hints": source_hints,
            "recent_chat_count": recent_chat_count,
            "memory_count": memory_count,
        },
        ensure_ascii=False,
    )
    return [
        {"role": "system", "content": manager_system},
        {"role": "user", "content": manager_user},
    ]


def _run_o3_manager_call(
    *,
    settings: Settings,
    user_message: str,
    runtime_mode: str,
    rag_chunks: list,
    recent_chat_count: int,
    memory_count: int,
) -> dict:
    """Synchronous manager call (executed in thread via asyncio.to_thread)."""
    client = OpenAI(api_key=settings.openai_api_key)
    messages = _build_o3_manager_messages(
        user_message=user_message,
        runtime_mode=runtime_mode,
        rag_chunks=rag_chunks,
        recent_chat_count=recent_chat_count,
        memory_count=memory_count,
    )
    response = client.chat.completions.create(
        model=settings.manager_model,
        messages=messages,
        max_completion_tokens=450,
    )
    content = _normalize_model_text(response.choices[0].message.content)
    if not content:
        return {"quality_ok": True, "need_fallback": False, "reason": "empty_manager_reply"}
    try:
        parsed = json.loads(content)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass
    return {
        "quality_ok": True,
        "need_fallback": False,
        "reason": "non_json_manager_reply",
        "raw": content[:500],
    }


async def run_chat_with_brain_and_memory(
    message: str,
    settings: Settings,
    runtime_mode: str | None = None,
) -> dict:
    """
    Run chat with SELF-AWARENESS through code search.
    
    The agent can search and cite its OWN SOURCE CODE to explain what it can do!
    
    Flow:
    1. Retrieve recent chat (last 10 messages - weighted heavily)
    2. Retrieve relevant memory (semantic search on older conversations)
    3. Retrieve from RAG (searches BOTH app code AND research papers!)
    4. Build dynamic instructions with all context
    5. Call OpenAI with tools
    6. Enforce citation gate
    7. Store in memory
    
    When user asks "What can you do?", RAG finds app/services/*.py and cites it!
    When user asks "Why seed oils?", RAG finds research papers and cites them!
    
    Args:
        message: User's question
        settings: App settings
        runtime_mode: "openai" (default) or "local"
    
    Returns:
        dict with success, reply, chunks_used, metadata, tools_used
    """
    active_runtime_mode = _resolve_runtime_mode(settings, runtime_mode)

    # Early lane for "teach me this" natural-language captures.
    # If the prior turn opened a pending gap, let user resolve it conversationally.
    if settings.enable_knowledge_capture:
        try:
            pending_gap = latest_pending_gap(
                db_path=settings.knowledge_gaps_db_path,
                max_age_hours=72,
            )
        except Exception as e:
            pending_gap = None
            logger.warning(f"Failed to read pending knowledge gaps: {e}")

        if pending_gap and _is_knowledge_capture_cancel_turn(message):
            try:
                dismiss_gap(
                    db_path=settings.knowledge_gaps_db_path,
                    gap_id=pending_gap.id,
                )
            except Exception as e:
                logger.warning(f"Failed to dismiss knowledge gap {pending_gap.id}: {e}")
            agent_reply = (
                "Understood. I will not save this as a knowledge note.\n\n"
                "Knowledge capture only triggers when you start with `teach:` or `save this:`."
            )
            _store_chat_pair(settings, message, agent_reply)
            return {
                "success": True,
                "reply": agent_reply,
                "chunks_used": [],
                "tools_used": None,
                "metadata": {
                    "chunks_count": 0,
                    "max_similarity": 0.0,
                    "tools_called": 0,
                    "recent_chat_count": 0,
                    "memory_count": 0,
                    "retrieval": {
                        "semantic_prefilter_k": settings.semantic_prefilter_k,
                        "lexical_prefilter_k": settings.lexical_prefilter_k,
                        "rerank_prefilter_k": settings.rerank_prefilter_k,
                        "rerank_model": settings.rerank_model,
                    },
                    "evidence": {
                        "verification_status": "not_applicable",
                        "knowledge_capture": "cancelled_by_user",
                        "knowledge_gap_id": pending_gap.id,
                    },
                    "runtime_mode": active_runtime_mode,
                },
            }

        if pending_gap and _is_likely_teaching_reply(message):
            try:
                note_path = _save_knowledge_note(
                    settings=settings,
                    gap_id=pending_gap.id,
                    original_question=pending_gap.question,
                    user_explanation=message,
                    suggested_sources=pending_gap.suggested_sources,
                )
                resolve_gap(
                    db_path=settings.knowledge_gaps_db_path,
                    gap_id=pending_gap.id,
                    note_path=str(note_path),
                )
                rel_note_path = str(note_path.as_posix())
                if note_path.is_absolute():
                    try:
                        rel_note_path = str(note_path.relative_to(Path.cwd()).as_posix())
                    except Exception:
                        rel_note_path = str(note_path.as_posix())
                agent_reply = (
                    "Saved. I captured your explanation as a new knowledge note.\n\n"
                    f"- Resolved gap: {pending_gap.question}\n"
                    f"- Note path: {rel_note_path}\n"
                    "- Next step: run indexing so I can retrieve and cite it in future answers."
                )
                _store_chat_pair(settings, message, agent_reply)
                return {
                    "success": True,
                    "reply": agent_reply,
                    "chunks_used": [],
                    "tools_used": None,
                    "metadata": {
                        "chunks_count": 0,
                        "max_similarity": 0.0,
                        "tools_called": 0,
                        "recent_chat_count": 0,
                        "memory_count": 0,
                        "retrieval": {
                            "semantic_prefilter_k": settings.semantic_prefilter_k,
                            "lexical_prefilter_k": settings.lexical_prefilter_k,
                            "rerank_prefilter_k": settings.rerank_prefilter_k,
                            "rerank_model": settings.rerank_model,
                        },
                        "evidence": {
                            "verification_status": "not_applicable",
                            "knowledge_capture": "resolved",
                            "knowledge_gap_id": pending_gap.id,
                            "note_path": rel_note_path,
                        },
                        "runtime_mode": active_runtime_mode,
                    },
                }
            except Exception as e:
                logger.warning(f"Knowledge capture write failed: {e}")

    # Early UX lane for profile updates: acknowledge + store, no forced tools.
    if _is_profile_update_without_request(message):
        agent_reply = _build_profile_update_ack(message)
        _store_chat_pair(settings, message, agent_reply)

        return {
            "success": True,
            "reply": agent_reply,
            "chunks_used": [],
            "tools_used": None,
            "metadata": {
                "chunks_count": 0,
                "max_similarity": 0.0,
                "tools_called": 0,
                "recent_chat_count": 0,
                "memory_count": 0,
                "retrieval": {
                    "semantic_prefilter_k": settings.semantic_prefilter_k,
                    "lexical_prefilter_k": settings.lexical_prefilter_k,
                    "rerank_prefilter_k": settings.rerank_prefilter_k,
                    "rerank_model": settings.rerank_model,
                },
                "evidence": {
                    "verification_status": "not_applicable",
                    "profile_update_bypass": True,
                },
                "runtime_mode": active_runtime_mode,
            },
        }

    # 1) Short-term memory lane.
    # Recent turns preserve conversational continuity and user intent.
    recent_messages = retrieve_recent_chat(
        db_path=settings.chat_memory_db_path,
        limit=10,
    )
    recent_chat_str = format_recent_chat(recent_messages) if recent_messages else None
    
    # 2) Long-term memory lane.
    # Semantic retrieval brings back older but relevant constraints/preferences.
    memory_context_str = None
    relevant_memories = []
    try:
        relevant_memories = await retrieve_relevant_memory(
            query=message,
            db_path=settings.chat_memory_db_path,
            embed_model=settings.embedding_model,
            rerank_model=settings.rerank_model,
            api_key=settings.openai_api_key,
            top_k=settings.memory_top_k,
            prefilter_k=settings.memory_prefilter_k,
            history_days=365,
        )
        if relevant_memories:
            memory_context_str = format_relevant_memory(relevant_memories)
    except Exception as e:
        logger.warning(f"Memory retrieval failed: {e}")
    
    # 3) Knowledge lane.
    # Hybrid retriever searches app code + research corpus for citable evidence.
    rag_chunks = []
    rag_context_str = None
    try:
        rag_chunks = retrieve_app_context(
            query=message,
            db_path=settings.rag_db_path,
            embed_model=settings.embedding_model,
            rerank_model=settings.rerank_model,
            api_key=settings.openai_api_key,
            top_k=settings.top_k,
            semantic_prefilter_k=settings.semantic_prefilter_k,
            lexical_prefilter_k=settings.lexical_prefilter_k,
            rerank_prefilter_k=settings.rerank_prefilter_k,
        )
        if rag_chunks:
            rag_context_str = format_retrieved_chunks(
                rag_chunks,
                max_chars=settings.rag_context_max_chars,
                max_chunk_chars=settings.rag_chunk_max_chars,
            )
    except Exception as e:
        logger.error(f"RAG retrieval failed: {e}")
    
    # 4) Dynamic instruction assembly.
    # This is the "app brain" behavior: the system prompt is rebuilt each turn
    # with the exact context slices the model should reason over.
    instructions = build_dynamic_instructions(
        rag_context=rag_context_str,
        recent_chat=recent_chat_str,
        memory_context=memory_context_str,
    )
    
    # 5. Define available tools
    tools = [
        {
            "type": "function",
            "function": {
                "name": "calculate_protein_target",
                "description": "Calculate fat-first carnivore protein target estimate",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "weight_kg": {"type": "number", "description": "Body weight in kilograms"},
                        "activity_level": {"type": "string", "enum": ["sedentary", "light", "moderate", "active", "very_active"]},
                    },
                    "required": ["weight_kg"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "calculate_macro_targets",
                "description": "Calculate complete daily macro targets",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "weight_kg": {"type": "number"},
                        "height_cm": {"type": "number"},
                        "age": {"type": "integer"},
                        "sex": {"type": "string", "enum": ["male", "female"]},
                        "activity_level": {"type": "string", "enum": ["sedentary", "light", "moderate", "active", "very_active"]},
                        "goal": {"type": "string", "enum": ["maintain", "cut", "bulk"]},
                        "diet_mode": {"type": "string", "enum": ["strict_carnivore", "keto"]},
                    },
                    "required": ["weight_kg", "height_cm", "age", "sex", "activity_level"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "approve_food",
                "description": "Check if food is approved for carnivore or keto",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "food_name": {"type": "string"},
                        "diet_mode": {"type": "string", "enum": ["strict_carnivore", "keto"]},
                    },
                    "required": ["food_name"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "track_macros",
                "description": "Calculate total macros for multiple foods; supports quantity phrases like '5 ounces cheese' or 'half a stick butter'",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "food_items": {"type": "array", "items": {"type": "string"}},
                        "servings": {"type": "array", "items": {"type": "number"}},
                    },
                    "required": ["food_items"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "suggest_meal",
                "description": "Suggest meal based on constraints",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "protein_target": {"type": "number"},
                        "time_available_min": {"type": "integer"},
                        "equipment": {"type": "string", "enum": ["air_fryer", "slow_cooker", "hot_plate", "none"]},
                        "diet_mode": {"type": "string", "enum": ["strict_carnivore", "keto"]},
                    },
                    "required": ["protein_target", "time_available_min"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "generate_workout",
                "description": "Generate workout based on location, duration, equipment",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "location": {"type": "string", "enum": ["in_cab", "catwalk", "parking_lot", "any"]},
                        "duration_min": {"type": "integer"},
                        "equipment": {"type": "string", "enum": ["none", "resistance_bands", "any"]},
                        "difficulty": {"type": "string", "enum": ["beginner", "intermediate", "advanced", "any"]},
                        "focus": {"type": "string", "enum": ["full_body", "upper", "lower", "core", "any"]},
                    },
                    "required": ["location", "duration_min"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "list_exercises",
                "description": "List available exercises with filters",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "category": {"type": "string", "enum": ["push", "pull", "legs", "core", "full_body", "all"]},
                        "location": {"type": "string", "enum": ["in_cab", "catwalk", "parking_lot", "all"]},
                        "equipment": {"type": "string", "enum": ["none", "resistance_bands", "all"]},
                    },
                },
            },
        },
    ]
    
    # 5) Model execution lane.
    # openai mode keeps full tool-calling; local mode uses the GGUF runtime.
    tools_used = []
    manager_task = None
    manager_result = None
    client = OpenAI(api_key=settings.openai_api_key)
    messages = [
        {"role": "system", "content": instructions},
        {"role": "user", "content": message},
    ]

    if settings.enable_o3_parallel_manager:
        manager_task = asyncio.create_task(
            asyncio.to_thread(
                _run_o3_manager_call,
                settings=settings,
                user_message=message,
                runtime_mode=active_runtime_mode,
                rag_chunks=rag_chunks,
                recent_chat_count=len(recent_messages),
                memory_count=len(relevant_memories),
            )
        )
        # Yield once so the manager task can start before primary generation.
        await asyncio.sleep(0)

    try:
        if active_runtime_mode == "openai":
            response = client.chat.completions.create(
                model=settings.openai_model,
                messages=messages,
                tools=tools,
                tool_choice="auto",
                max_completion_tokens=2000,
            )

            response_message = response.choices[0].message
            tool_calls = response_message.tool_calls

            # Execute deterministic tools if called.
            if tool_calls:
                messages.append(response_message)

                for tool_call in tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments)

                    if function_name == "calculate_protein_target":
                        function_response = calculate_protein_target(**function_args)
                    elif function_name == "calculate_macro_targets":
                        result = calculate_macro_targets(**function_args)
                        function_response = {
                            "protein_g": result.protein_g,
                            "fat_g": result.fat_g,
                            "carbs_g": result.carbs_g,
                            "calories": result.calories,
                        }
                    elif function_name == "approve_food":
                        function_response = approve_food(**function_args)
                    elif function_name == "track_macros":
                        function_response = track_macros(**function_args)
                    elif function_name == "suggest_meal":
                        function_response = suggest_meal(**function_args)
                    elif function_name == "generate_workout":
                        function_response = generate_workout(**function_args)
                    elif function_name == "list_exercises":
                        function_response = list_exercises(**function_args)
                    else:
                        function_response = {"error": f"Unknown function: {function_name}"}

                    tools_used.append(
                        {
                            "name": function_name,
                            "args": function_args,
                            "result": function_response,
                        }
                    )

                    messages.append(
                        {
                            "tool_call_id": tool_call.id,
                            "role": "tool",
                            "name": function_name,
                            "content": json.dumps(function_response),
                        }
                    )

                second_response = client.chat.completions.create(
                    model=settings.openai_model,
                    messages=messages,
                    max_completion_tokens=2000,
                )
                agent_reply = _normalize_model_text(second_response.choices[0].message.content)
            else:
                agent_reply = _normalize_model_text(response_message.content)

            if not agent_reply:
                retry_response = client.chat.completions.create(
                    model=settings.openai_model,
                    messages=[
                        {
                            "role": "system",
                            "content": (
                                f"{instructions}\n\n"
                                "Your prior response was empty. Reply directly to the user with clear text."
                            ),
                        },
                        {"role": "user", "content": message},
                    ],
                    max_completion_tokens=1200,
                )
                agent_reply = _normalize_model_text(retry_response.choices[0].message.content)
        else:
            local_system = (
                f"{instructions}\n\n"
                "Local Mode Notes:\n"
                "- You are running on a small local model.\n"
                "- Keep answers concise and practical.\n"
                "- Cite available source hints when possible.\n"
            )
            agent_reply = _normalize_model_text(
                chat_with_local_model(
                    settings=settings,
                    system_prompt=local_system,
                    user_prompt=message,
                    max_completion_tokens=1200,
                    temperature=0.2,
                )
            )
            if not agent_reply:
                agent_reply = _normalize_model_text(
                    chat_with_local_model(
                        settings=settings,
                        system_prompt=(
                            f"{local_system}\n"
                            "Your prior response was empty. Reply with plain direct text."
                        ),
                        user_prompt=message,
                        max_completion_tokens=900,
                        temperature=0.2,
                    )
                )

    except Exception as e:
        logger.error(f"Primary model error ({active_runtime_mode}): {e}")
        return {
            "success": False,
            "reply": f"AI model error ({active_runtime_mode}): {e}",
            "error": "model_error",
        }

    if manager_task:
        try:
            manager_result = await asyncio.wait_for(
                manager_task, timeout=settings.manager_timeout_sec
            )
        except Exception as e:
            logger.warning(f"O3 manager call failed/timed out: {e}")
            manager_result = {
                "quality_ok": True,
                "need_fallback": False,
                "reason": f"manager_unavailable:{type(e).__name__}",
            }

    if not agent_reply and isinstance(manager_result, dict):
        fallback_draft = _normalize_model_text(str(manager_result.get("fallback_draft", "")))
        if fallback_draft:
            agent_reply = fallback_draft

    if not agent_reply:
        agent_reply = (
            "I’m sorry, I generated an empty answer due to a model completion error. "
            "Please ask again and I will answer directly."
        )

    # Keep research framing in neutral authoritative voice.
    agent_reply = _normalize_research_tone(agent_reply)
    
    # 6) Evidence policy lane.
    # Non-tool responses must pass citation gating. If they fail and fallback is
    # enabled, we return an explicitly UNVERIFIED response with clear labeling.
    is_social_turn = _is_social_turn_without_evidence_requirements(message)
    should_enforce_citations = (
        not tools_used
        and bool(agent_reply)
        and len(agent_reply) > 80
        and not is_social_turn
        and not _is_ui_preference_change_turn(message)
        and not _is_meta_app_behavior_turn(message)
    )
    
    if should_enforce_citations:
        gate_result = enforce_citation_gate(
            response=agent_reply,
            retrieved_chunks=rag_chunks,
            min_chunks=1,
            min_similarity=0.3,
            strict_mode=True,
        )
        
        if not gate_result.passed:
            logger.warning(f"Citation gate violation: {gate_result.violation_reason}")
            source_hints = _collect_source_hints(rag_chunks)
            knowledge_offer = ""
            gap_id: int | None = None
            if settings.enable_knowledge_capture:
                try:
                    gap_id = add_pending_gap(
                        db_path=settings.knowledge_gaps_db_path,
                        question=message,
                        suggested_sources=source_hints,
                    )
                    knowledge_offer = _build_knowledge_capture_offer(
                        gap_id=gap_id,
                        source_hints=source_hints,
                    )
                except Exception as e:
                    logger.warning(f"Failed to store pending knowledge gap: {e}")

            if settings.allow_unverified_fallback:
                fallback_reply = _build_unverified_fallback_reply(
                    client=client,
                    model=settings.openai_model,
                    user_message=message,
                    draft_reply=agent_reply,
                    reason=gate_result.violation_reason or "citation_gate_violation",
                )
                if knowledge_offer:
                    agent_reply = f"{fallback_reply}\n\n{knowledge_offer}"
                else:
                    agent_reply = fallback_reply
                gate_metadata = gate_result.metadata or {}
                gate_metadata["fallback_mode"] = "unverified"
                gate_metadata["verification_status"] = "unverified"
                if gap_id is not None:
                    gate_metadata["knowledge_capture"] = "pending"
                    gate_metadata["knowledge_gap_id"] = gap_id
                    gate_metadata["source_hints"] = source_hints
            else:
                return {
                    "success": False,
                    "reply": "⚠️ CITATION ERROR: My response didn't meet evidence standards. "
                            "I can only answer questions where I have retrievable, citable evidence.",
                    "error": "citation_gate_violation",
                    "reason": gate_result.violation_reason,
                    "metadata": gate_result.metadata,
                }
        else:
            gate_metadata = gate_result.metadata or {}
            gate_metadata["verification_status"] = "verified"
    else:
        gate_metadata = {
            "verification_status": "not_applicable",
            "social_turn_bypass": is_social_turn,
        }
    
    # 7) Persistence lane.
    # We store both user + assistant turns with embeddings for future recall.
    _store_chat_pair(settings, message, agent_reply)
    
    # 8) Return enriched telemetry so UI (and future models) can inspect
    # retrieval behavior, evidence status, and tool usage.
    return {
        "success": True,
        "reply": agent_reply,
        "chunks_used": [f"{c.path}:{c.start_line}-{c.end_line}" for c in rag_chunks] if rag_chunks else [],
        "tools_used": tools_used if tools_used else None,
        "metadata": {
            "chunks_count": len(rag_chunks),
            "max_similarity": max(c.score for c in rag_chunks) if rag_chunks else 0.0,
            "tools_called": len(tools_used) if tools_used else 0,
            "recent_chat_count": len(recent_messages),
            "memory_count": len(relevant_memories),
            "retrieval": {
                "semantic_prefilter_k": settings.semantic_prefilter_k,
                "lexical_prefilter_k": settings.lexical_prefilter_k,
                "rerank_prefilter_k": settings.rerank_prefilter_k,
                "rerank_model": settings.rerank_model,
            },
            "evidence": gate_metadata,
            "runtime_mode": active_runtime_mode,
            "manager_model": settings.manager_model if settings.enable_o3_parallel_manager else None,
            "manager_result": manager_result,
        },
    }
