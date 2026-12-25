"""Regenerable human-readable views of canonical conversations inside Foundry Vault."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import shutil
import uuid

from .storage import LibraryStorage
from .vault import FoundryVault

_PROVIDER_DIRS = {"chatgpt": "ChatGPT", "claude": "Claude", "gemini": "Gemini"}


def _safe_component(value: str, limit: int = 100) -> str:
    cleaned = value.replace("/", "_").replace("\\", "_")
    cleaned = re.sub(r"[\x00-\x1f\x7f]", "_", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" .")
    return (cleaned[:limit].rstrip(" .") or "Untitled")


class VaultProjector:
    """Build derived Markdown conversation views; the database remains authoritative."""

    def __init__(self, library_root: Path):
        self.library_root = Path(library_root)
        self.storage = LibraryStorage(self.library_root)
        self.vault = FoundryVault(self.library_root)

    def _provider_dir(self, provider: str) -> str:
        return _PROVIDER_DIRS.get(provider.casefold(), "Other")

    def _render(self, canonical_conversation_id: str) -> tuple[str, str, str]:
        stored = self.storage.retrieve_conversation(canonical_conversation_id)
        conversation = stored.conversation
        provider_dir = self._provider_dir(conversation.provider)
        title = _safe_component(conversation.title)
        suffix = hashlib.sha256(canonical_conversation_id.encode("utf-8")).hexdigest()[:12]
        filename = f"{title}__{suffix}.md"
        lines = [
            f"# {conversation.title}",
            "",
            f"- Provider: {conversation.provider}",
            f"- Canonical conversation ID: `{conversation.canonical_conversation_id}`",
            f"- Source conversation ID: `{conversation.source_conversation_id}`",
            "- View status: derived human-readable projection; database remains authoritative",
            "",
        ]
        for message in conversation.messages:
            role = message.role or "unknown"
            lines.extend(
                [
                    f"## {role.title()} - message {message.sequence_index}",
                    "",
                    message.content_text,
                    "",
                ]
            )
        return provider_dir, filename, "\n".join(lines).rstrip() + "\n"

    def project(self, conversation_ids: tuple[str, ...] | list[str]) -> tuple[Path, ...]:
        self.vault.ensure()
        written: list[Path] = []
        for canonical_id in conversation_ids:
            provider_dir, filename, text = self._render(canonical_id)
            directory = self.vault.root / "Conversations" / provider_dir / "Library"
            directory.mkdir(parents=True, exist_ok=True)
            destination = directory / filename
            temporary = destination.with_name(destination.name + f".tmp-{uuid.uuid4().hex}")
            temporary.write_text(text, encoding="utf-8")
            temporary.replace(destination)
            written.append(destination)
        self.write_index()
        return tuple(written)

    def rebuild_all(self) -> tuple[Path, ...]:
        self.vault.ensure()
        for provider_dir in ("ChatGPT", "Claude", "Gemini", "Other"):
            owned = self.vault.root / "Conversations" / provider_dir / "Library"
            if owned.exists():
                if owned.is_symlink() or not owned.is_dir():
                    raise RuntimeError(f"generated Vault conversation view is not a real directory: {owned}")
                shutil.rmtree(owned)
            owned.mkdir(parents=True, exist_ok=True)
        ids = tuple(item.canonical_conversation_id for item in self.storage.list_conversations())
        return self.project(ids)

    def write_index(self) -> Path:
        self.vault.ensure()
        entries: list[dict[str, str]] = []
        for item in self.storage.list_conversations():
            provider_dir, filename, _ = self._render(item.canonical_conversation_id)
            entries.append(
                {
                    "canonical_conversation_id": item.canonical_conversation_id,
                    "provider": item.provider,
                    "title": item.title,
                    "relative_path": f"Conversations/{provider_dir}/Library/{filename}",
                }
            )
        path = self.vault.root / "Conversations" / "_INDEX.json"
        path.write_text(json.dumps(entries, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        return path
