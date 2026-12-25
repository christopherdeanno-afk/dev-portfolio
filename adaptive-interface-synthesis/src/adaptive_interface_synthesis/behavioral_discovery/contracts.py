"""Contracts for the bounded PASS 10 behavioral challenger."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class BehavioralBudget:
    max_probes: int = 50
    max_depth: int = 3
    timeout_seconds: float = 8.0
    max_stdout_bytes: int = 262_144
    max_stderr_bytes: int = 262_144
    allow_safe_examples: bool = True

    def validate(self) -> None:
        if not 1 <= self.max_probes <= 200:
            raise ValueError("max_probes must be between 1 and 200")
        if not 0 <= self.max_depth <= 5:
            raise ValueError("max_depth must be between 0 and 5")
        if not 0.25 <= self.timeout_seconds <= 60:
            raise ValueError("timeout_seconds must be between 0.25 and 60")
        if self.max_stdout_bytes < 1024 or self.max_stderr_bytes < 1024:
            raise ValueError("stream ceilings must be at least 1024 bytes")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class BehavioralArgument:
    name: str
    flags: tuple[str, ...]
    positional: bool
    required: bool
    action: str
    value_type: str
    choices: tuple[str, ...] | None
    metavar: str | None
    nargs: str | int | None
    help: str
    evidence: tuple[str, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["flags"] = list(self.flags)
        payload["choices"] = list(self.choices) if self.choices is not None else None
        payload["evidence"] = list(self.evidence)
        return payload


@dataclass(frozen=True)
class BehavioralOperation:
    operation_id: str
    display_name: str
    description: str
    command_path: tuple[str, ...]
    arguments: tuple[BehavioralArgument, ...]
    child_commands: tuple[str, ...]
    help_probe_id: str
    evidence: tuple[str, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict[str, Any]:
        return {
            "operation_id": self.operation_id,
            "display_name": self.display_name,
            "description": self.description,
            "command_path": list(self.command_path),
            "arguments": [item.to_dict() for item in self.arguments],
            "child_commands": list(self.child_commands),
            "help_probe_id": self.help_probe_id,
            "evidence": list(self.evidence),
        }
