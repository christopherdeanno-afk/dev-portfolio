#!/usr/bin/env python3
"""Private developer tool for profiling or sampling very large JSON exports.

This tool is deliberately outside customer product source.  It does not claim
that the supplied data is a supported ChatGPT export.  It operates on the
structural fact that the input is a top-level JSON array of objects.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import sys
import zipfile
from collections import Counter
from pathlib import Path
from contextlib import contextmanager
from typing import Any, Iterable, Iterator

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PRODUCT_SRC = PROJECT_ROOT / "51_PRODUCT_SOURCE" / "src"
if str(PRODUCT_SRC) not in sys.path:
    sys.path.insert(0, str(PRODUCT_SRC))

from conversation_foundry.hashing import sha256_file  # noqa: E402
from conversation_foundry.streaming_json import (  # noqa: E402
    StreamingJsonError,
    iter_top_level_array_objects,
    iter_top_level_array_objects_from_text,
)

TOOL_VERSION = "0.2.0-dev"


@contextmanager
def _source_records(source: Path) -> Iterator[tuple[Iterator[dict[str, Any]], dict[str, Any]]]:
    """Open raw JSON or a ZIP member named conversations.json for streaming."""

    source = Path(source)
    if source.suffix.lower() != ".zip":
        descriptor = {
            "source_filename": source.name,
            "source_size_bytes": source.stat().st_size,
            "source_container": "raw_json",
            "source_member": None,
        }
        yield iter_top_level_array_objects(source), descriptor
        return

    with zipfile.ZipFile(source, "r") as archive:
        candidates = [
            info
            for info in archive.infolist()
            if not info.is_dir() and Path(info.filename).name == "conversations.json"
        ]
        if len(candidates) != 1:
            raise ValueError(
                "ZIP must contain exactly one file whose basename is conversations.json; "
                f"found {len(candidates)}"
            )
        member = candidates[0]
        with archive.open(member, "r") as binary_handle:
            with io.TextIOWrapper(binary_handle, encoding="utf-8-sig", newline="") as text_handle:
                descriptor = {
                    "source_filename": source.name,
                    "source_size_bytes": source.stat().st_size,
                    "source_container": "zip",
                    "source_member": member.filename,
                    "source_member_size_bytes": member.file_size,
                    "source_member_compressed_size_bytes": member.compress_size,
                }
                yield iter_top_level_array_objects_from_text(text_handle), descriptor


def _type_name(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    return type(value).__name__


def _node_count_bucket(count: int) -> str:
    if count == 0:
        return "0"
    if count <= 10:
        return "1-10"
    if count <= 100:
        return "11-100"
    if count <= 1000:
        return "101-1000"
    return "1001+"


def _signature_hash(payload: dict[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()[:16]


def build_profile(source: Path, *, max_conversations: int | None = None) -> dict[str, Any]:
    """Return a low-content structural report without message/title/id values."""

    source = Path(source)
    top_level_keys: Counter[str] = Counter()
    mapping_types: Counter[str] = Counter()
    node_keys: Counter[str] = Counter()
    message_types: Counter[str] = Counter()
    message_keys: Counter[str] = Counter()
    author_roles: Counter[str] = Counter()
    content_types: Counter[str] = Counter()
    content_keys: Counter[str] = Counter()
    part_types: Counter[str] = Counter()
    node_counts: list[int] = []
    signature_counts: Counter[str] = Counter()
    signature_examples: dict[str, dict[str, Any]] = {}
    scanned = 0

    with _source_records(source) as (records, descriptor):
        for index, conversation in enumerate(records):
            if max_conversations is not None and scanned >= max_conversations:
                break
            scanned += 1
            top_level_keys.update(conversation.keys())

            mapping = conversation.get("mapping")
            mapping_types[_type_name(mapping)] += 1
            current_node_keys: set[str] = set()
            current_message_keys: set[str] = set()
            current_content_keys: set[str] = set()
            current_roles: set[str] = set()
            current_content_types: set[str] = set()
            current_part_types: set[str] = set()
            has_branching = False
            node_count = 0

            if isinstance(mapping, dict):
                node_count = len(mapping)
                parent_counts: Counter[str] = Counter()
                for node in mapping.values():
                    if not isinstance(node, dict):
                        continue
                    node_keys.update(node.keys())
                    current_node_keys.update(node.keys())
                    parent = node.get("parent")
                    if isinstance(parent, str):
                        parent_counts[parent] += 1
                    children = node.get("children")
                    if isinstance(children, list) and len(children) > 1:
                        has_branching = True

                    message = node.get("message")
                    message_types[_type_name(message)] += 1
                    if not isinstance(message, dict):
                        continue
                    message_keys.update(message.keys())
                    current_message_keys.update(message.keys())

                    author = message.get("author")
                    if isinstance(author, dict):
                        role = author.get("role")
                        if isinstance(role, str):
                            author_roles[role] += 1
                            current_roles.add(role)

                    content = message.get("content")
                    if isinstance(content, dict):
                        content_keys.update(content.keys())
                        current_content_keys.update(content.keys())
                        content_type = content.get("content_type")
                        if isinstance(content_type, str):
                            content_types[content_type] += 1
                            current_content_types.add(content_type)
                        parts = content.get("parts")
                        if isinstance(parts, list):
                            for part in parts:
                                part_type = _type_name(part)
                                part_types[part_type] += 1
                                current_part_types.add(part_type)
                if any(count > 1 for count in parent_counts.values()):
                    has_branching = True

            node_counts.append(node_count)
            signature_payload = {
                "conversation_keys": sorted(conversation.keys()),
                "mapping_type": _type_name(mapping),
                "node_count_bucket": _node_count_bucket(node_count),
                "node_keys": sorted(current_node_keys),
                "message_keys": sorted(current_message_keys),
                "content_keys": sorted(current_content_keys),
                "roles": sorted(current_roles),
                "content_types": sorted(current_content_types),
                "part_types": sorted(current_part_types),
                "has_branching": has_branching,
            }
            signature = _signature_hash(signature_payload)
            signature_counts[signature] += 1
            signature_examples.setdefault(
                signature,
                {
                    "first_index": index,
                    "shape": signature_payload,
                },
            )

    return {
        "tool": "Conversation Foundry private export fixture builder",
        "tool_version": TOOL_VERSION,
        "report_scope": "structural metadata; no titles, conversation IDs, message IDs, or message text intentionally emitted",
        "privacy_warning": "This is not a privacy certification. Review the report before sharing because provider-controlled enum strings and schema keys are retained.",
        **descriptor,
        "conversations_scanned": scanned,
        "scan_was_limited": max_conversations is not None,
        "max_conversations": max_conversations,
        "top_level_key_frequency": dict(sorted(top_level_keys.items())),
        "mapping_type_frequency": dict(sorted(mapping_types.items())),
        "node_key_frequency": dict(sorted(node_keys.items())),
        "message_type_frequency": dict(sorted(message_types.items())),
        "message_key_frequency": dict(sorted(message_keys.items())),
        "author_role_frequency": dict(sorted(author_roles.items())),
        "content_type_frequency": dict(sorted(content_types.items())),
        "content_key_frequency": dict(sorted(content_keys.items())),
        "content_part_type_frequency": dict(sorted(part_types.items())),
        "mapping_node_count": {
            "minimum": min(node_counts) if node_counts else None,
            "maximum": max(node_counts) if node_counts else None,
            "total": sum(node_counts),
        },
        "structural_signatures": [
            {
                "signature": signature,
                "count": signature_counts[signature],
                **signature_examples[signature],
            }
            for signature in sorted(signature_counts)
        ],
    }


def write_profile(
    source: Path,
    output: Path,
    *,
    max_conversations: int | None = None,
) -> dict[str, Any]:
    report = build_profile(source, max_conversations=max_conversations)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return report


def extract_records(
    source: Path,
    output: Path,
    *,
    indexes: Iterable[int] = (),
    first: int | None = None,
) -> dict[str, Any]:
    source = Path(source)
    output = Path(output)
    requested = sorted(set(indexes))
    if any(index < 0 for index in requested):
        raise ValueError("indexes must be zero or greater")
    if first is not None and first < 1:
        raise ValueError("first must be at least 1")
    if first is not None and requested:
        raise ValueError("use either first or indexes, not both")
    if first is None and not requested:
        raise ValueError("at least one index or --first is required")
    if source.resolve() == output.resolve():
        raise ValueError("output must not overwrite the source export")

    selected_indexes: list[int] = []
    requested_set = set(requested)
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(output.suffix + ".tmp")
    descriptor: dict[str, Any]

    try:
        with _source_records(source) as (records, descriptor):
            with temporary.open("w", encoding="utf-8", newline="\n") as handle:
                handle.write("[\n")
                wrote_any = False
                for index, conversation in enumerate(records):
                    selected = index < first if first is not None else index in requested_set
                    if selected:
                        if wrote_any:
                            handle.write(",\n")
                        json.dump(
                            conversation,
                            handle,
                            ensure_ascii=False,
                            sort_keys=False,
                            separators=(",", ":"),
                        )
                        wrote_any = True
                        selected_indexes.append(index)

                    if first is not None and index + 1 >= first:
                        break
                    if first is None and requested_set.issubset(selected_indexes):
                        break
                handle.write("\n]\n")
        temporary.replace(output)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise

    missing = sorted(requested_set - set(selected_indexes))
    if missing:
        output.unlink(missing_ok=True)
        raise ValueError(f"requested indexes were not present: {missing}")

    manifest = {
        "tool": "Conversation Foundry private export fixture builder",
        "tool_version": TOOL_VERSION,
        **descriptor,
        "selected_zero_based_indexes": selected_indexes,
        "selected_record_count": len(selected_indexes),
        "sample_filename": output.name,
        "sample_sha256": sha256_file(output),
        "preservation_statement": "Selected JSON record values are preserved after decode/re-encode; original byte formatting/whitespace is not preserved.",
        "privacy_warning": "Exact samples retain the selected conversations' data values. Review before sharing.",
    }
    manifest_path = output.with_name(output.name + ".manifest.json")
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return manifest


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Profile or sample a large top-level JSON conversation export without loading the entire file into memory."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    profile = sub.add_parser("profile", help="write a low-content structural profile")
    profile.add_argument("--source", required=True, type=Path)
    profile.add_argument("--output", required=True, type=Path)
    profile.add_argument("--max-conversations", type=int)

    extract = sub.add_parser("extract", help="extract exact selected top-level records")
    extract.add_argument("--source", required=True, type=Path)
    extract.add_argument("--output", required=True, type=Path)
    selector = extract.add_mutually_exclusive_group(required=True)
    selector.add_argument("--first", type=int)
    selector.add_argument("--index", dest="indexes", type=int, action="append")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "profile":
            report = write_profile(
                args.source,
                args.output,
                max_conversations=args.max_conversations,
            )
            print(
                json.dumps(
                    {
                        "output": str(args.output),
                        "conversations_scanned": report["conversations_scanned"],
                        "structural_signature_count": len(report["structural_signatures"]),
                    },
                    indent=2,
                    sort_keys=True,
                )
            )
            return 0

        manifest = extract_records(
            args.source,
            args.output,
            indexes=args.indexes or (),
            first=args.first,
        )
        print(json.dumps(manifest, indent=2, sort_keys=True))
        return 0
    except (OSError, StreamingJsonError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
