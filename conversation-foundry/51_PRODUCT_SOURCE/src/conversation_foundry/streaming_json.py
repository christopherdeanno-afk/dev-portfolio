"""Bounded-memory readers for large top-level JSON arrays.

The reader deliberately supports only a JSON array whose top-level values are
objects. Conversation provider exports fit that boundary, and rejecting other
shapes early keeps provider parsers explicit rather than permissive.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterator, TextIO


class StreamingJsonError(ValueError):
    """The source cannot be consumed as the expected streamed JSON array."""


def iter_top_level_array_objects_from_text(
    handle: TextIO,
    *,
    chunk_size: int = 64 * 1024,
) -> Iterator[dict[str, Any]]:
    """Yield one object at a time from an already-open text stream.

    The caller owns ``handle``. Memory is bounded by the largest individual
    top-level object plus parser overhead; the complete source is never
    materialized as one Python object by this reader.
    """

    if chunk_size < 1:
        raise ValueError("chunk_size must be positive")

    started = False
    finished = False
    state = "value_or_end"
    in_value = False
    in_string = False
    escaped = False
    nesting_depth = 0
    value_chars: list[str] = []
    record_index = 0

    while True:
        try:
            chunk = handle.read(chunk_size)
        except UnicodeDecodeError as exc:
            raise StreamingJsonError("source is not valid UTF-8 JSON") from exc
        except OSError as exc:
            raise StreamingJsonError(f"unable to read JSON source: {exc}") from exc
        if chunk == "":
            break

        for character in chunk:
            if finished:
                if not character.isspace():
                    raise StreamingJsonError(
                        "unexpected non-whitespace content after top-level array"
                    )
                continue

            if not started:
                if character == "\ufeff":
                    continue
                if character.isspace():
                    continue
                if character != "[":
                    raise StreamingJsonError("top-level JSON value must be an array")
                started = True
                state = "value_or_end"
                continue

            if not in_value:
                if character.isspace():
                    continue

                if state == "separator_or_end":
                    if character == ",":
                        state = "value_only"
                        continue
                    if character == "]":
                        finished = True
                        continue
                    raise StreamingJsonError(
                        f"expected ',' or ']' after record {record_index - 1}"
                    )

                if character == "]":
                    if state == "value_only":
                        raise StreamingJsonError(
                            "trailing comma is not accepted in top-level array"
                        )
                    finished = True
                    continue

                if character != "{":
                    raise StreamingJsonError(
                        f"top-level array record {record_index} must be an object"
                    )

                in_value = True
                in_string = False
                escaped = False
                nesting_depth = 1
                value_chars = [character]
                continue

            value_chars.append(character)

            if in_string:
                if escaped:
                    escaped = False
                elif character == "\\":
                    escaped = True
                elif character == '"':
                    in_string = False
                continue

            if character == '"':
                in_string = True
                continue
            if character in "[{":
                nesting_depth += 1
                continue
            if character in "]}":
                nesting_depth -= 1
                if nesting_depth < 0:
                    raise StreamingJsonError(
                        f"unbalanced JSON structure in record {record_index}"
                    )
                if nesting_depth == 0:
                    raw_value = "".join(value_chars)
                    try:
                        decoded = json.loads(raw_value)
                    except json.JSONDecodeError as exc:
                        raise StreamingJsonError(
                            f"record {record_index} is not valid JSON: {exc.msg}"
                        ) from exc
                    if not isinstance(decoded, dict):
                        raise StreamingJsonError(
                            f"top-level array record {record_index} must be an object"
                        )
                    yield decoded
                    record_index += 1
                    in_value = False
                    value_chars = []
                    state = "separator_or_end"

    if not started:
        raise StreamingJsonError("source contains no top-level JSON array")
    if in_value:
        raise StreamingJsonError(
            f"unexpected end of file inside top-level record {record_index}"
        )
    if not finished:
        raise StreamingJsonError("top-level JSON array is not closed")


def iter_top_level_array_objects(
    path: Path,
    *,
    chunk_size: int = 64 * 1024,
) -> Iterator[dict[str, Any]]:
    """Open a UTF-8 JSON file and stream its top-level object records."""

    source_path = Path(path)
    try:
        handle = source_path.open("r", encoding="utf-8-sig", newline="")
    except (OSError, UnicodeError) as exc:
        raise StreamingJsonError(f"unable to open UTF-8 JSON source: {exc}") from exc
    try:
        yield from iter_top_level_array_objects_from_text(handle, chunk_size=chunk_size)
    finally:
        handle.close()
