"""Bounded ChatGPT conversation-export parser.

Pass 06 extends the original synthetic fixture profile using structural evidence
from one private real-world ChatGPT export supplied by the project owner.  The
parser remains deliberately explicit and fail-closed: only observed/declaratively
supported content shapes are accepted, and provider records are retained raw so
the searchable text projection is never mistaken for the complete source record.

Accepted input containers:
- a UTF-8 JSON file containing the top-level conversations array; or
- a ZIP containing exactly one member whose basename is ``conversations.json``.

The top-level conversation array is streamed one object at a time.  The largest
individual conversation must still fit in memory.
"""

from __future__ import annotations

import io
import zipfile
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterator

from ..errors import MalformedSourceError, UnsupportedSourceError
from ..streaming_json import (
    StreamingJsonError,
    iter_top_level_array_objects,
    iter_top_level_array_objects_from_text,
)

PROVIDER = "chatgpt"
SYNTHETIC_FORMAT_PROFILE = "synthetic_chatgpt_conversations_v1"
OBSERVED_EXPORT_FORMAT_PROFILE = "chatgpt_conversations_json_observed_v1"
# Backward-compatible name used by Pass 01-05 callers/tests.
FORMAT_PROFILE = SYNTHETIC_FORMAT_PROFILE

SUPPORTED_CONTENT_TYPES = frozenset(
    {
        "text",
        "code",
        "execution_output",
        "multimodal_text",
        "reasoning_recap",
        "thoughts",
        "sonic_webpage",
        "tether_browsing_display",
        "tether_quote",
    }
)

SUPPORTED_MULTIMODAL_PART_TYPES = frozenset(
    {
        "image_asset_pointer",
        "audio_transcription",
        "real_time_user_audio_video_asset_pointer",
        "audio_asset_pointer",
    }
)


@dataclass(frozen=True, slots=True)
class ParsedMessage:
    source_node_id: str
    parent_source_node_id: str | None
    source_message_id: str
    role: str
    created_at: float | int | None
    content_text: str
    raw_record: dict[str, Any]


@dataclass(frozen=True, slots=True)
class ParsedConversation:
    source_conversation_id: str
    title: str
    created_at: float | int | None
    updated_at: float | int | None
    current_node_id: str | None
    raw_record: dict[str, Any]
    messages: tuple[ParsedMessage, ...]


def _require_dict(value: Any, context: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise MalformedSourceError(f"{context} must be an object")
    return value


def _require_string(value: Any, context: str) -> str:
    if not isinstance(value, str) or not value:
        raise MalformedSourceError(f"{context} must be a non-empty string")
    return value


def _optional_string(value: Any, context: str) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str):
        raise MalformedSourceError(f"{context} must be a string or null")
    return value


def _optional_number(value: Any, context: str) -> float | int | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise MalformedSourceError(f"{context} must be a number or null")
    return value


def _required_string_field(content: dict[str, Any], key: str, context: str) -> str:
    value = content.get(key)
    if not isinstance(value, str):
        raise MalformedSourceError(f"{context}.{key} must be a string")
    return value


def _joined_nonempty(parts: list[str]) -> str:
    return "\n".join(part for part in parts if part != "")


def _text_content_projection(message: dict[str, Any], context: str) -> str:
    """Build the searchable/display text projection for one observed content shape.

    The raw provider node remains preserved separately.  Asset pointers and rich
    metadata therefore do not disappear merely because they are not representable
    as plain searchable text in the current canonical message model.
    """

    content = _require_dict(message.get("content"), f"{context}.content")
    content_type = content.get("content_type")
    if not isinstance(content_type, str):
        raise MalformedSourceError(f"{context}.content.content_type must be a string")
    if content_type not in SUPPORTED_CONTENT_TYPES:
        raise UnsupportedSourceError(
            f"{context}.content_type {content_type!r} is outside current scope"
        )

    if content_type == "text":
        parts = content.get("parts")
        if not isinstance(parts, list):
            raise MalformedSourceError(f"{context}.content.parts must be an array")
        if not all(isinstance(part, str) for part in parts):
            raise UnsupportedSourceError(
                f"{context}.content.parts contains non-text content outside text profile"
            )
        return "\n".join(parts)

    if content_type in {"code", "execution_output"}:
        return _required_string_field(content, "text", f"{context}.content")

    if content_type == "reasoning_recap":
        return _required_string_field(content, "content", f"{context}.content")

    if content_type == "thoughts":
        thoughts = content.get("thoughts")
        if not isinstance(thoughts, list):
            raise MalformedSourceError(f"{context}.content.thoughts must be an array")
        rendered: list[str] = []
        for index, item in enumerate(thoughts):
            if not isinstance(item, dict):
                raise UnsupportedSourceError(
                    f"{context}.content.thoughts[{index}] is outside observed object shape"
                )
            summary = item.get("summary")
            body = item.get("content")
            if not isinstance(summary, str) or not isinstance(body, str):
                raise UnsupportedSourceError(
                    f"{context}.content.thoughts[{index}] fields are outside observed string shape"
                )
            if summary:
                rendered.append(summary)
            if body:
                rendered.append(body)
        return _joined_nonempty(rendered)

    if content_type == "multimodal_text":
        parts = content.get("parts")
        if not isinstance(parts, list):
            raise MalformedSourceError(f"{context}.content.parts must be an array")
        rendered: list[str] = []
        for index, part in enumerate(parts):
            if isinstance(part, str):
                rendered.append(part)
                continue
            if not isinstance(part, dict):
                raise UnsupportedSourceError(
                    f"{context}.content.parts[{index}] is outside observed multimodal shape"
                )
            part_type = part.get("content_type")
            if part_type not in SUPPORTED_MULTIMODAL_PART_TYPES:
                raise UnsupportedSourceError(
                    f"{context}.content.parts[{index}].content_type {part_type!r} "
                    "is outside current multimodal scope"
                )
            if part_type == "audio_transcription":
                text = part.get("text")
                if not isinstance(text, str):
                    raise UnsupportedSourceError(
                        f"{context}.content.parts[{index}].text is outside observed string shape"
                    )
                rendered.append(text)
            elif part_type == "image_asset_pointer":
                rendered.append("[image asset]")
            elif part_type == "audio_asset_pointer":
                rendered.append("[audio asset]")
            elif part_type == "real_time_user_audio_video_asset_pointer":
                rendered.append("[audio/video asset]")
        return _joined_nonempty(rendered)

    if content_type == "sonic_webpage":
        fields = ["title", "text", "snippet", "url"]
        values = [_required_string_field(content, key, f"{context}.content") for key in fields]
        return _joined_nonempty(values)

    if content_type == "tether_quote":
        fields = ["title", "text", "url"]
        values = [_required_string_field(content, key, f"{context}.content") for key in fields]
        return _joined_nonempty(values)

    if content_type == "tether_browsing_display":
        result = _required_string_field(content, "result", f"{context}.content")
        summary = _optional_string(content.get("summary"), f"{context}.content.summary")
        return _joined_nonempty([result, summary or ""])

    raise AssertionError(f"unhandled declared content type: {content_type}")


def _ordered_nodes(mapping: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    """Return deterministic parent-before-child preorder without Python recursion."""

    nodes: dict[str, dict[str, Any]] = {}
    for node_key, value in mapping.items():
        node = _require_dict(value, f"mapping[{node_key!r}]")
        node_id = _require_string(node.get("id", node_key), f"mapping[{node_key!r}].id")
        if node_id in nodes:
            raise MalformedSourceError(f"duplicate resolved node id: {node_id!r}")
        nodes[node_id] = node

    children_by_parent: dict[str | None, list[str]] = {}
    for node_id, node in nodes.items():
        parent = node.get("parent")
        if parent is not None and not isinstance(parent, str):
            raise MalformedSourceError(f"mapping[{node_id!r}].parent must be string/null")
        children_by_parent.setdefault(parent, []).append(node_id)

    def sort_key(node_id: str) -> tuple[float, str]:
        message = nodes[node_id].get("message")
        if isinstance(message, dict):
            created = message.get("create_time")
            if isinstance(created, (int, float)) and not isinstance(created, bool):
                return float(created), node_id
        return float("inf"), node_id

    for child_ids in children_by_parent.values():
        child_ids.sort(key=sort_key)

    roots = [node_id for node_id, node in nodes.items() if node.get("parent") not in nodes]
    roots.sort(key=sort_key)

    ordered: list[tuple[str, dict[str, Any]]] = []
    state: dict[str, int] = {}  # 1=active, 2=complete

    def walk(start: str) -> None:
        if state.get(start) == 2:
            return
        stack: list[tuple[str, bool]] = [(start, False)]
        while stack:
            node_id, exiting = stack.pop()
            if exiting:
                state[node_id] = 2
                continue

            node_state = state.get(node_id, 0)
            if node_state == 2:
                continue
            if node_state == 1:
                raise MalformedSourceError(
                    f"cycle detected in mapping parent/child relationships at {node_id!r}"
                )

            state[node_id] = 1
            ordered.append((node_id, nodes[node_id]))
            stack.append((node_id, True))
            children = children_by_parent.get(node_id, [])
            for child in reversed(children):
                child_state = state.get(child, 0)
                if child_state == 1:
                    raise MalformedSourceError(
                        f"cycle detected in mapping parent/child relationships at {child!r}"
                    )
                if child_state != 2:
                    stack.append((child, False))

    for root in roots:
        walk(root)
    for remaining in sorted((node_id for node_id in nodes if state.get(node_id) != 2), key=sort_key):
        walk(remaining)
    return ordered


def _parse_conversation(
    raw_conversation: dict[str, Any],
    conversation_index: int,
) -> ParsedConversation:
    context = f"conversation[{conversation_index}]"
    conversation = _require_dict(raw_conversation, context)
    source_conversation_id = _require_string(conversation.get("id"), f"{context}.id")
    title = conversation.get("title")
    if title is None:
        title = ""
    if not isinstance(title, str):
        raise MalformedSourceError(f"{context}.title must be a string/null")
    created_at = _optional_number(conversation.get("create_time"), f"{context}.create_time")
    updated_at = _optional_number(conversation.get("update_time"), f"{context}.update_time")
    current_node = conversation.get("current_node")
    if current_node is not None and not isinstance(current_node, str):
        raise MalformedSourceError(f"{context}.current_node must be string/null")
    mapping = _require_dict(conversation.get("mapping"), f"{context}.mapping")

    parsed_messages: list[ParsedMessage] = []
    for node_id, node in _ordered_nodes(mapping):
        raw_message = node.get("message")
        if raw_message is None:
            continue
        message = _require_dict(raw_message, f"{context}.mapping[{node_id!r}].message")
        source_message_id = _require_string(
            message.get("id"), f"{context}.mapping[{node_id!r}].message.id"
        )
        author = _require_dict(
            message.get("author"), f"{context}.mapping[{node_id!r}].message.author"
        )
        role = _require_string(
            author.get("role"), f"{context}.mapping[{node_id!r}].message.author.role"
        )
        created = _optional_number(
            message.get("create_time"),
            f"{context}.mapping[{node_id!r}].message.create_time",
        )
        parent = node.get("parent")
        content_text = _text_content_projection(
            message, f"{context}.mapping[{node_id!r}].message"
        )
        parsed_messages.append(
            ParsedMessage(
                source_node_id=node_id,
                parent_source_node_id=parent,
                source_message_id=source_message_id,
                role=role,
                created_at=created,
                content_text=content_text,
                raw_record=node,
            )
        )

    return ParsedConversation(
        source_conversation_id=source_conversation_id,
        title=title,
        created_at=created_at,
        updated_at=updated_at,
        current_node_id=current_node,
        raw_record=conversation,
        messages=tuple(parsed_messages),
    )


@contextmanager
def _source_records(path: Path) -> Iterator[Iterator[dict[str, Any]]]:
    source = Path(path)
    if source.suffix.lower() != ".zip":
        yield iter_top_level_array_objects(source)
        return

    try:
        archive = zipfile.ZipFile(source, "r")
    except (OSError, zipfile.BadZipFile) as exc:
        raise MalformedSourceError(f"unable to open ChatGPT export ZIP: {exc}") from exc

    with archive:
        candidates = [
            info
            for info in archive.infolist()
            if not info.is_dir() and Path(info.filename).name == "conversations.json"
        ]
        if len(candidates) != 1:
            raise MalformedSourceError(
                "ChatGPT export ZIP must contain exactly one member whose basename is "
                f"conversations.json; found {len(candidates)}"
            )
        member = candidates[0]
        if member.flag_bits & 0x1:
            raise UnsupportedSourceError("encrypted conversations.json ZIP members are unsupported")
        try:
            binary_handle = archive.open(member, "r")
        except (OSError, RuntimeError, zipfile.BadZipFile) as exc:
            raise MalformedSourceError(f"unable to open conversations.json ZIP member: {exc}") from exc
        with binary_handle:
            with io.TextIOWrapper(binary_handle, encoding="utf-8-sig", newline="") as text_handle:
                yield iter_top_level_array_objects_from_text(text_handle)


def iter_parse(path: Path) -> Iterator[ParsedConversation]:
    """Stream parsed conversations without materializing the complete export."""

    try:
        with _source_records(Path(path)) as records:
            for conversation_index, raw_conversation in enumerate(records):
                yield _parse_conversation(raw_conversation, conversation_index)
    except StreamingJsonError as exc:
        raise MalformedSourceError(str(exc)) from exc
    except UnicodeDecodeError as exc:
        raise MalformedSourceError("conversations.json is not valid UTF-8 JSON") from exc
    except (OSError, zipfile.BadZipFile) as exc:
        raise MalformedSourceError(f"unable to read ChatGPT export source: {exc}") from exc


def parse(path: Path) -> tuple[ParsedConversation, ...]:
    """Compatibility helper that materializes all parsed conversations."""

    return tuple(iter_parse(path))
