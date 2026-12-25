"""Bounded black-box discovery provider for trusted CLI targets.

This provider is an experimental challenger.  It never promotes facts, edits targets,
installs dependencies, or bypasses the canonical supervisor.
"""
from __future__ import annotations

import json
import re
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from adaptive_interface_synthesis.contracts import CURRENT_PASS_ID, CURRENT_VERSION, FactStatus
from adaptive_interface_synthesis.errors import UnsupportedProgram
from adaptive_interface_synthesis.execution_supervisor import ExecutionPolicy, run_supervised
from adaptive_interface_synthesis.project_identification import identify_project
from adaptive_interface_synthesis.project_templates import ENTRYPOINT_LAUNCHER_SOURCE
from adaptive_interface_synthesis.project_verification import _environment, _launch_prefix
from adaptive_interface_synthesis.util import safe_slug, sha256_bytes

from .contracts import BehavioralBudget, BehavioralOperation
from .help_parser import ParsedHelp, parse_help

DANGEROUS = {"delete", "remove", "trash", "purge", "destroy", "wipe", "unsafe", "install", "upload", "send"}


@dataclass
class _ProbeCounter:
    budget: BehavioralBudget
    count: int = 0

    def spend(self, label: str) -> str:
        if self.count >= self.budget.max_probes:
            raise RuntimeError(f"behavioral probe budget exhausted before {label}")
        self.count += 1
        return f"behavioral-probe-{self.count:03d}-{safe_slug(label)}"


class BehavioralDiscoveryProvider:
    provider_id = "bounded_black_box_challenger_v1"

    def __init__(self, budget: BehavioralBudget | None = None) -> None:
        self.budget = budget or BehavioralBudget()
        self.budget.validate()

    def discover(self, source_root: Path, *, entry_point: str | None = None, run_safe_examples: bool | None = None) -> dict[str, Any]:
        source_root = source_root.resolve()
        run_examples = self.budget.allow_safe_examples if run_safe_examples is None else run_safe_examples
        try:
            identity = identify_project(source_root, entry_point=entry_point)
        except UnsupportedProgram as exc:
            catalog = (exc.details or {}).get("entry_points", []) if isinstance(exc.details, dict) else []
            if catalog:
                return self._catalog_report(source_root, catalog, str(exc))
            raise
        counter = _ProbeCounter(self.budget)
        observations: list[dict[str, Any]] = []
        operations: list[BehavioralOperation] = []
        safe_executions: list[dict[str, Any]] = []
        with tempfile.TemporaryDirectory(prefix="ais-pass10-behavioral-") as temp:
            root = Path(temp)
            launcher = root / "entrypoint_launcher.py"
            launcher.write_text(ENTRYPOINT_LAUNCHER_SOURCE, encoding="utf-8")
            env = _environment(identity, source_root, root / "home")
            prefix = _launch_prefix(identity, source_root, launcher)
            queue: list[tuple[str, ...]] = [()]
            visited: set[tuple[str, ...]] = set()
            while queue:
                command_path = queue.pop(0)
                if command_path in visited:
                    continue
                visited.add(command_path)
                if len(command_path) > self.budget.max_depth:
                    continue
                probe_id = counter.spend("help-" + ("root" if not command_path else "-".join(command_path)))
                result = self._execute(prefix + [*command_path, "--help"], root, env)
                combined = result["stdout"] if result["stdout"].strip() else result["stderr"]
                parsed = parse_help(combined, probe_id=probe_id)
                observations.append(self._observation(probe_id, "help", command_path, result))
                if result["returncode"] != 0 or not parsed.usage:
                    continue
                if parsed.child_commands and len(command_path) < self.budget.max_depth:
                    for child in parsed.child_commands:
                        queue.append((*command_path, child))
                else:
                    operation_id = "root" if not command_path else ".".join(command_path)
                    operations.append(BehavioralOperation(
                        operation_id=operation_id,
                        display_name=command_path[-1].replace("-", " ").title() if command_path else identity["launch"]["display_command"],
                        description=parsed.description or f"Behaviorally observed command {' '.join(command_path) or identity['launch']['display_command']}",
                        command_path=command_path,
                        arguments=parsed.arguments,
                        child_commands=parsed.child_commands,
                        help_probe_id=probe_id,
                        evidence=(f"runtime_help:{probe_id}",),
                    ))
            # Low-risk generic diagnostics for the root only. Hierarchical command
            # discovery already exercises the no-argument/help surface extensively, so
            # omit the redundant no-argument probe there. This keeps the retained
            # root + nested hierarchy campaign inside its bounded execution envelope.
            diagnostic_specs = (("invalid-option", ["--ais-invalid-option-7f4d"]), ("version", ["--version"])) if any(item.command_path for item in operations) else (("no-arguments", []), ("invalid-option", ["--ais-invalid-option-7f4d"]), ("version", ["--version"]))
            for label, suffix in diagnostic_specs:
                if counter.count >= self.budget.max_probes:
                    break
                probe_id = counter.spend(label)
                result = self._execute(prefix + suffix, root, env)
                observations.append(self._observation(probe_id, label, (), result))
            if run_examples:
                for operation in operations:
                    if counter.count >= self.budget.max_probes:
                        break
                    example = self._safe_example(operation, root)
                    if example is None:
                        safe_executions.append({"operation_id": operation.operation_id, "status": "NOT_RUN", "reason": "no bounded safe value synthesis"})
                        continue
                    probe_id = counter.spend("safe-example-" + operation.operation_id)
                    result = self._execute(prefix + [*operation.command_path, *example], root, env)
                    observations.append(self._observation(probe_id, "safe_example", operation.command_path, result))
                    safe_executions.append({
                        "operation_id": operation.operation_id,
                        "status": "PASS" if result["returncode"] == 0 else "FAIL",
                        "argv_suffix": self._redact_example(example, root),
                        "returncode": result["returncode"],
                        "stdout_sha256": sha256_bytes(result["stdout"].encode("utf-8")),
                        "stderr_sha256": sha256_bytes(result["stderr"].encode("utf-8")),
                        "workspace_changes": result["workspace_changes"],
                        "probe_id": probe_id,
                    })
        facts = self._facts(identity, operations)
        status = "DISCOVERED" if operations else "INCONCLUSIVE"
        return {
            "schema_version": 1,
            "pass_id": CURRENT_PASS_ID,
            "version": CURRENT_VERSION,
            "provider_id": self.provider_id,
            "provider_status": "EXPERIMENTAL_DISABLED_BY_DEFAULT",
            "status": status,
            "source_root_name": source_root.name,
            "identity": identity,
            "budget": self.budget.to_dict(),
            "probe_count": counter.count,
            "operations": [item.to_dict() for item in operations],
            "observations": observations,
            "facts": facts,
            "safe_executions": safe_executions,
            "promotion": {
                "allowed": False,
                "status": "NOT_PROMOTED",
                "barrier": "Behavioral observations require independent reconciliation, holdouts, regression, and transactional promotion before customer support.",
            },
            "safety_boundary": {
                "trusted_target_required": True,
                "target_mutation": False,
                "dependency_installation": False,
                "network_isolation": False,
                "kernel_sandbox": False,
                "shell": False,
                "stdin": "DEVNULL",
            },
        }

    def _catalog_report(self, source_root: Path, catalog: list[dict[str, Any]], message: str) -> dict[str, Any]:
        return {
            "schema_version": 1,
            "pass_id": CURRENT_PASS_ID,
            "version": CURRENT_VERSION,
            "provider_id": self.provider_id,
            "provider_status": "EXPERIMENTAL_DISABLED_BY_DEFAULT",
            "status": "CATALOG_ONLY",
            "source_root_name": source_root.name,
            "entry_point_catalog": catalog,
            "probe_count": 0,
            "operations": [],
            "observations": [],
            "facts": [{
                "fact_id": "behavioral.entry_point_catalog",
                "status": FactStatus.OBSERVED.value,
                "category": "entry_point_catalog",
                "value": catalog,
                "evidence": ["distribution_metadata:console_scripts"],
            }],
            "diagnostic": message,
            "promotion": {"allowed": False, "status": "NOT_PROMOTED"},
        }

    def _execute(self, argv: list[str], root: Path, env: dict[str, str]) -> dict[str, Any]:
        return run_supervised(
            argv,
            cwd=root,
            env=env,
            policy=ExecutionPolicy(
                timeout_seconds=self.budget.timeout_seconds,
                max_stdout_bytes=self.budget.max_stdout_bytes,
                max_stderr_bytes=self.budget.max_stderr_bytes,
            ),
            workspace_root=root,
        )

    @staticmethod
    def _observation(probe_id: str, kind: str, command_path: tuple[str, ...], result: dict[str, Any]) -> dict[str, Any]:
        return {
            "probe_id": probe_id,
            "kind": kind,
            "command_path": list(command_path),
            "returncode": result["returncode"],
            "timed_out": result["timed_out"],
            "stdout": result["stdout"],
            "stderr": result["stderr"],
            "streams": result["streams"],
            "workspace_changes": result["workspace_changes"],
        }

    @staticmethod
    def _facts(identity: dict[str, Any], operations: list[BehavioralOperation]) -> list[dict[str, Any]]:
        facts: list[dict[str, Any]] = [{
            "fact_id": "behavioral.entry_point",
            "status": FactStatus.OBSERVED.value,
            "category": "entry_point",
            "value": identity["launch"],
            "evidence": ["project_identification:distribution_metadata"],
        }]
        for operation in operations:
            facts.append({
                "fact_id": f"behavioral.operation.{operation.operation_id}",
                "status": FactStatus.RESTRICTED.value,
                "category": "operation",
                "value": operation.to_dict(),
                "evidence": list(operation.evidence),
            })
            for argument in operation.arguments:
                facts.append({
                    "fact_id": f"behavioral.operation.{operation.operation_id}.argument.{argument.name}",
                    "status": FactStatus.RESTRICTED.value,
                    "category": "argument",
                    "value": argument.to_dict(),
                    "evidence": list(argument.evidence),
                })
        return facts

    @staticmethod
    def _safe_example(operation: BehavioralOperation, root: Path) -> list[str] | None:
        combined = " ".join([operation.operation_id, operation.description, *(arg.help for arg in operation.arguments)]).lower()
        if any(word in combined for word in DANGEROUS):
            return None
        argv: list[str] = []
        optional_output: tuple[str, Path] | None = None
        format_choice: tuple[str, str] | None = None
        for argument in operation.arguments:
            if not argument.positional:
                if argument.action == "store_true":
                    continue
                text = " ".join((argument.name, argument.help, argument.metavar or "")).lower()
                if "output" in text and argument.flags:
                    suffix = ".svg" if "svg" in combined else ".txt"
                    optional_output = (next((f for f in argument.flags if f.startswith("--")), argument.flags[0]), root / f"behavioral-output{suffix}")
                elif argument.choices and "format" in text:
                    choice = "svg" if "svg" in argument.choices else argument.choices[0]
                    format_choice = (next((f for f in argument.flags if f.startswith("--")), argument.flags[0]), choice)
                continue
            value = BehavioralDiscoveryProvider._value_for(argument, combined, root)
            if value is None:
                if argument.required:
                    return None
                continue
            if isinstance(value, list):
                argv.extend(value)
            else:
                argv.append(value)
        if format_choice:
            argv.extend(format_choice)
        if optional_output:
            argv.extend([optional_output[0], str(optional_output[1])])
        return argv

    @staticmethod
    def _value_for(argument: Any, combined: str, root: Path) -> str | list[str] | None:
        text = " ".join((argument.name, argument.help, argument.metavar or "")).lower()
        if "version1" in text:
            return "1.2.3"
        if "version2" in text:
            return "2.0.0"
        if argument.name == "version" or ("version" in text and "file" not in text):
            return "1.2.3"
        if argument.value_type == "path":
            if "mrc" in text:
                return None
            if "svg" in combined:
                path = root / "behavioral-input.svg"
                path.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="2" height="2"><rect width="2" height="2" fill="black"/></svg>\n', encoding="utf-8")
                return str(path)
            if "json" in combined or "json" in text:
                path = root / "behavioral-input.json"
                path.write_text("{answer: 42}\n", encoding="utf-8")
                return str(path)
            path = root / "behavioral-input.txt"
            path.write_text("adaptive interface synthesis\n", encoding="utf-8")
            return str(path)
        if argument.choices:
            return argument.choices[0]
        if argument.value_type == "integer":
            return "1"
        if argument.value_type == "number":
            return "1.0"
        if argument.required:
            return "example"
        return None

    @staticmethod
    def _redact_example(argv: list[str], root: Path) -> list[str]:
        prefix = str(root)
        return ["<behavioral_workspace>/" + str(Path(item).relative_to(root)) if item.startswith(prefix) else item for item in argv]
