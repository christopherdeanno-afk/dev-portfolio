from __future__ import annotations

from typing import Iterable

from app.config import Settings


APP_BRAIN_SUMMARY = """\
App Map Summary
- Runs locally as a mobile web app acting as an Android Calculator.
- UI lives at http://127.0.0.1:8000
- Initial Screen: Login Screen overlay
- Main App:
  - Bottom Navigation: Switches between Calculator View and Meta Math View
  - Calculator View: Advanced scientific calculator interface with history display.
  - Meta Math View: Chat interface for AI math assistance and memory retrieval.
  - Settings Panel: Hidden under the 'settings' icon in Meta Math header.
"""


APP_BRAIN_SECTIONS = {
    "calculator": """\
Calculator Features
- Standard operations: +, -, *, /
- Scientific operations: sin, cos, tan, sqrt, ln, log, pi, x^y
- Memory operations: MC, MR, M+, M-
- History display above the main output screen.
""",
    "metamath": """\
Meta Math Features
- AI Math Buddy that remembers previous calculations and chats.
- Accessible via the 'Meta Math' bottom navigation tab.
""",
    "settings": """\
Settings Panel
- Accessible via the gear icon in the Meta Math header.
- Toggles for App Brain, Context Memory, and Sandbox Mode.
- Provider selection: Local (Qwen) vs OpenAI.
- Reindex button to refresh App Brain embeddings.
""",
    "login": """\
Login Screen
- Simple overlay to simulate app user accounts.
- Currently bypasses to main app after entering any credentials.
""",
    "rag": """\
App Brain (Help Mode)
- Injects app usage context into responses when the user asks how to use the app.
""",
    "sandbox": """\
Sandbox mode
- When on, the assistant uses Python REPL math tools for non-trivial calculations.
""",
    "memory": """\
Context Memory
- Last 10 turns are injected as short-term context.
- Persistent memory RAG retrieves older relevant turns to act as a "Brain Sync".
""",
}


KEYWORD_MAP: dict[str, Iterable[str]] = {
    "calculator": ["calculator", "calc", "math", "scientific", "sin", "cos"],
    "metamath": ["meta math", "chat", "assistant", "buddy", "ai"],
    "settings": ["settings", "options", "model", "modes"],
    "login": ["login", "sign in", "account", "user"],
    "rag": ["rag", "reindex", "app brain", "help mode"],
    "sandbox": ["sandbox", "tool", "compute"],
    "memory": ["memory", "recall", "history", "brain sync"],
}


def build_app_context(*, settings: Settings, message: str) -> str:
    sections = [APP_BRAIN_SUMMARY]
    lower = message.lower() if message else ""

    for key, keywords in KEYWORD_MAP.items():
        if any(word in lower for word in keywords):
            sections.append(APP_BRAIN_SECTIONS[key])

    settings_block = "\n".join(
        [
            "Defaults",
            f"- Provider: {settings.llm_provider}",
            f"- OpenAI model: {settings.openai_model}",
            f"- Local model: {settings.local_model}",
        ]
    )
    sections.append(settings_block)
    return "\n\n".join(sections)
