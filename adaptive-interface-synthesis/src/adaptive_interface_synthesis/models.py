"""Data contracts for the bounded synthesis implementation."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class IntakeReceipt:
    job_id: str
    accepted_at_utc: str
    source_name: str
    source_path: str
    source_sha256: str
    source_size_bytes: int
    immutable_copy: str
    safe_copy: str
    disposition: str = "accepted"
    boundary: str = "trusted_single_file_python_argparse_pass05"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ProjectIntakeReceipt:
    job_id: str
    accepted_at_utc: str
    source_name: str
    source_path: str
    source_tree_sha256: str
    source_size_bytes: int
    source_file_count: int
    input_kind: str
    immutable_copy: str
    safe_copy: str
    disposition: str = "accepted"
    boundary: str = "trusted_linux_python_project_argparse_current_pass09"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ArgumentSpec:
    name: str
    flags: list[str]
    positional: bool
    required: bool
    value_type: str
    action: str
    default: Any
    default_is_explicit: bool
    choices: list[Any] | None
    help: str
    metavar: str | None
    nargs: str | int | None
    control: str
    emit_policy: str
    section_id: str = "general"
    mutually_exclusive_group_id: str | None = None
    evidence: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ArgumentGroupSpec:
    group_id: str
    variable: str
    title: str
    description: str | None
    line: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class MutuallyExclusiveGroupSpec:
    group_id: str
    variable: str
    required: bool
    member_names: list[str]
    section_id: str
    line: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ParserSpec:
    prog: str | None
    description: str | None
    arguments: list[ArgumentSpec]
    argument_groups: list[ArgumentGroupSpec]
    mutually_exclusive_groups: list[MutuallyExclusiveGroupSpec]
    parser_variable: str
    parse_args_observed: bool
    source_lines: dict[str, int]

    def to_dict(self) -> dict[str, Any]:
        return {
            "prog": self.prog,
            "description": self.description,
            "arguments": [argument.to_dict() for argument in self.arguments],
            "argument_groups": [group.to_dict() for group in self.argument_groups],
            "mutually_exclusive_groups": [group.to_dict() for group in self.mutually_exclusive_groups],
            "parser_variable": self.parser_variable,
            "parse_args_observed": self.parse_args_observed,
            "source_lines": self.source_lines,
        }


@dataclass(frozen=True)
class SynthesisResult:
    job_id: str
    status: str
    package_directory: Path
    package_zip: Path
    capability_model: Path
    evidence_report: Path
    verification_status: str
    mutation_status: str = "NOT_RUN"

    def to_dict(self) -> dict[str, str]:
        return {
            "job_id": self.job_id,
            "status": self.status,
            "package_directory": str(self.package_directory),
            "package_zip": str(self.package_zip),
            "capability_model": str(self.capability_model),
            "evidence_report": str(self.evidence_report),
            "verification_status": self.verification_status,
            "mutation_status": self.mutation_status,
        }
