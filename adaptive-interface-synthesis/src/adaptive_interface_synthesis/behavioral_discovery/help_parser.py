"""Parse conventional argparse-style help without importing target source."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from .contracts import BehavioralArgument

_SECTION = re.compile(r"^[A-Za-z][^:\n]*:\s*$")
_ENTRY = re.compile(r"^(\s{2,})(\S.*?)(?:\s{2,}(.*))?$")
_FLAG = re.compile(r"(?<!\w)(--?[A-Za-z0-9][A-Za-z0-9_-]*)")
_CHOICES = re.compile(r"\{([^{}]+)\}")


@dataclass(frozen=True)
class ParsedHelp:
    usage: str
    description: str
    arguments: tuple[BehavioralArgument, ...]
    child_commands: tuple[str, ...]
    raw_sections: dict[str, list[dict[str, str]]]


def _usage(lines: list[str]) -> tuple[str, int]:
    for index, line in enumerate(lines):
        if line.lower().startswith("usage:"):
            parts = [line.strip()]
            cursor = index + 1
            while cursor < len(lines) and lines[cursor].startswith(" ") and lines[cursor].strip():
                parts.append(lines[cursor].strip())
                cursor += 1
            return " ".join(parts), cursor
    return "", 0


def _sections(lines: list[str]) -> dict[str, list[dict[str, str]]]:
    sections: dict[str, list[dict[str, str]]] = {}
    current: str | None = None
    active: dict[str, str] | None = None
    for line in lines:
        stripped = line.strip()
        if line == line.lstrip() and _SECTION.match(stripped):
            current = stripped[:-1].lower()
            sections.setdefault(current, [])
            active = None
            continue
        if current is None or not stripped:
            continue
        match = _ENTRY.match(line)
        if match and len(match.group(1)) <= 6:
            spec = match.group(2).strip()
            desc = (match.group(3) or "").strip()
            active = {"spec": spec, "description": desc, "indent": str(len(match.group(1)))}
            sections[current].append(active)
        elif active is not None and line.startswith(" "):
            continuation = stripped
            if continuation:
                active["description"] = (active["description"] + " " + continuation).strip()
    return sections


def _description(lines: list[str], usage_end: int) -> str:
    parts: list[str] = []
    for line in lines[usage_end:]:
        stripped = line.strip()
        if line == line.lstrip() and _SECTION.match(stripped):
            break
        if stripped:
            parts.append(stripped)
    return " ".join(parts)


def _command_choices(sections: dict[str, list[dict[str, str]]]) -> tuple[str, ...]:
    choices: list[str] = []
    for section, entries in sections.items():
        if "positional" not in section and "command" not in section:
            continue
        for entry in entries:
            spec = entry["spec"]
            match = _CHOICES.search(spec)
            if match:
                for item in match.group(1).split(","):
                    token = item.strip()
                    if token and token not in choices:
                        choices.append(token)
    return tuple(choices)


def _required_from_usage(usage: str, token: str, positional: bool) -> bool:
    if not usage:
        return False
    if positional:
        if f"[{token}" in usage or f"[{token.upper()}" in usage:
            return False
        return token in usage or token.upper() in usage
    # argparse usually brackets optional switches; unbracketed switches are treated as required.
    long_token = token if token.startswith("--") else None
    if long_token and long_token in usage:
        return f"[{long_token}" not in usage
    return False


def _value_type(name: str, metavar: str | None, help_text: str) -> str:
    text = " ".join((name, metavar or "", help_text)).lower()
    if any(token in text for token in ("file", "filename", "path", "directory", "folder")):
        return "path"
    if any(token in text for token in ("count", "number", "integer", "indent", "width", "height", "dpi")):
        return "integer"
    if any(token in text for token in ("scale", "ratio", "float")):
        return "number"
    return "string"


def _option_argument(spec: str, description: str, usage: str, evidence: str) -> BehavioralArgument | None:
    flags = tuple(dict.fromkeys(_FLAG.findall(spec)))
    if not flags:
        return None
    if any(flag in {"-h", "--help", "-V", "-v", "--version"} for flag in flags) and "version" in description.lower() or "help message" in description.lower():
        return None
    choice_match = _CHOICES.search(spec)
    choices = tuple(item.strip() for item in choice_match.group(1).split(",")) if choice_match else None
    remainder = spec
    for flag in sorted(flags, key=len, reverse=True):
        remainder = remainder.replace(flag, " ")
    remainder = remainder.replace(",", " ").strip()
    metavar: str | None = None
    if choices is None:
        tokens = [item for item in remainder.split() if item and not item.startswith("-")]
        if tokens:
            metavar = tokens[-1].strip("[]")
    name = next((flag[2:].replace("-", "_") for flag in flags if flag.startswith("--")), flags[-1].lstrip("-").replace("-", "_"))
    action = "store" if metavar or choices else "store_true"
    value_type = "boolean" if action == "store_true" else _value_type(name, metavar, description)
    required = _required_from_usage(usage, next((flag for flag in flags if flag.startswith("--")), flags[0]), False)
    return BehavioralArgument(name, flags, False, required, action, value_type, choices, metavar, None, description, (evidence,))


def _positional_argument(spec: str, description: str, usage: str, evidence: str) -> BehavioralArgument | None:
    if _CHOICES.fullmatch(spec.strip()):
        return None
    optional = spec.startswith("[") or f"[{spec}" in usage
    cleaned = spec.strip("[] ")
    spec_has_ellipsis = cleaned.endswith("...")
    repeated = spec_has_ellipsis or bool(re.search(rf"\[{re.escape(cleaned)}\s+\.\.\.\]", usage, flags=re.IGNORECASE)) or bool(re.search(rf"\b{re.escape(cleaned)}\s+\.\.\.", usage, flags=re.IGNORECASE))
    cleaned = cleaned[:-3].strip() if spec_has_ellipsis else cleaned
    if not cleaned or cleaned.startswith("{"):
        return None
    name = re.sub(r"\W+", "_", cleaned).strip("_").lower()
    nargs: str | int | None = "*" if repeated and optional else "+" if repeated else "?" if optional else None
    required = not optional
    inferred_choices = None
    match = re.search(r"one of\s+(.+)", description, flags=re.IGNORECASE)
    if match:
        candidates = [item.strip(" .\"'`") for item in re.split(r",|\bor\b", match.group(1))]
        filtered = tuple(item for item in candidates if item and " " not in item)
        inferred_choices = filtered or None
    return BehavioralArgument(name, (name,), True, required, "store", _value_type(name, cleaned, description), inferred_choices, cleaned, nargs, description, (evidence,))


def parse_help(text: str, *, probe_id: str) -> ParsedHelp:
    lines = text.replace("\r\n", "\n").splitlines()
    usage, usage_end = _usage(lines)
    sections = _sections(lines)
    description = _description(lines, usage_end)
    commands = _command_choices(sections)
    arguments: list[BehavioralArgument] = []
    seen: set[str] = set()
    for section, entries in sections.items():
        if "option" not in section and "positional" not in section and "argument" not in section:
            continue
        for entry in entries:
            spec = entry["spec"]
            if spec in commands or (_CHOICES.search(spec) and "positional" in section):
                continue
            evidence = f"behavioral_help:{probe_id}:{section}:{spec}"
            argument = _option_argument(spec, entry["description"], usage, evidence) if spec.startswith("-") else _positional_argument(spec, entry["description"], usage, evidence)
            if argument is not None and argument.name not in seen:
                arguments.append(argument)
                seen.add(argument.name)
    return ParsedHelp(usage, description, tuple(arguments), commands, sections)
