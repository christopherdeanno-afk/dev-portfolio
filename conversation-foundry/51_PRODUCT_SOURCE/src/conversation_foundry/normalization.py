"""Provider records -> canonical Conversation Foundry records."""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from typing import Iterable, Iterator

from .models import CanonicalConversation, CanonicalMessage
from .providers.chatgpt import ParsedConversation

_NAMESPACE = uuid.UUID("7f3d4f11-fd1b-4e8d-81c4-7794cc0aa122")


def _iso_from_unix(value: float | int | None) -> str | None:
    if value is None:
        return None
    return datetime.fromtimestamp(float(value), tz=timezone.utc).isoformat().replace(
        "+00:00", "Z"
    )


def normalize_chatgpt_conversation(
    conversation: ParsedConversation,
    *,
    import_id: str,
) -> CanonicalConversation:
    canonical_conversation_id = str(
        uuid.uuid5(
            _NAMESPACE,
            f"conversation:{import_id}:{conversation.source_conversation_id}",
        )
    )
    messages: list[CanonicalMessage] = []
    for sequence_index, message in enumerate(conversation.messages):
        canonical_message_id = str(
            uuid.uuid5(
                _NAMESPACE,
                f"message:{import_id}:{conversation.source_conversation_id}:{message.source_node_id}",
            )
        )
        messages.append(
            CanonicalMessage(
                canonical_message_id=canonical_message_id,
                source_message_id=message.source_message_id,
                source_node_id=message.source_node_id,
                parent_source_node_id=message.parent_source_node_id,
                sequence_index=sequence_index,
                role=message.role,
                created_at_utc=_iso_from_unix(message.created_at),
                content_text=message.content_text,
                source_record_json=json.dumps(
                    message.raw_record,
                    ensure_ascii=False,
                    separators=(",", ":"),
                    sort_keys=True,
                ),
            )
        )
    return CanonicalConversation(
        canonical_conversation_id=canonical_conversation_id,
        provider="chatgpt",
        source_conversation_id=conversation.source_conversation_id,
        title=conversation.title,
        created_at_utc=_iso_from_unix(conversation.created_at),
        updated_at_utc=_iso_from_unix(conversation.updated_at),
        current_node_id=conversation.current_node_id,
        source_record_json=json.dumps(
            conversation.raw_record,
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
        ),
        messages=tuple(messages),
    )


def iter_normalize_chatgpt(
    parsed: Iterable[ParsedConversation],
    *,
    import_id: str,
) -> Iterator[CanonicalConversation]:
    for conversation in parsed:
        yield normalize_chatgpt_conversation(conversation, import_id=import_id)


def normalize_chatgpt(
    parsed: Iterable[ParsedConversation],
    *,
    import_id: str,
) -> tuple[CanonicalConversation, ...]:
    """Compatibility helper that materializes normalized conversations."""

    return tuple(iter_normalize_chatgpt(parsed, import_id=import_id))
