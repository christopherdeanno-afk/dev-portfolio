"""Deterministic clean packaging for PASS 06 and PASS 07 project wrappers."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

from .capability import REPRODUCIBLE_TIMESTAMP
from .contracts import (
    CURRENT_PACKAGE_MANIFEST_SCHEMA, CURRENT_PASS_ID, CURRENT_RULE_STORE_SCHEMA,
    CURRENT_SOURCE_EVIDENCE_SCHEMA, CURRENT_VERSION,
)
from .component_registry import component_registry
from .package_integrity import finalize_package
from .project_templates import ENTRYPOINT_LAUNCHER_SOURCE, PROJECT_ADAPTER_SOURCE, PROJECT_GUI_SOURCE, PROJECT_LAUNCHER_SOURCE, START_PROJECT_APPLICATION
from .util import safe_slug, write_json

PACKAGE_VERSION = "0.6.0-dev6"  # Historical default; current pipeline passes CURRENT_VERSION explicitly.


class ProjectCustomerPackageBuilder:
    def __init__(self, output_root: Path) -> None:
        self.output_root = output_root.resolve()
        self.output_root.mkdir(parents=True, exist_ok=True)

    def build(
        self,
        *,
        job_id: str,
        source_root: Path,
        source_name: str,
        source_tree_sha256: str,
        model: dict[str, Any],
        gui_contract: dict[str, Any],
        facts: list[dict[str, Any]],
        rules: list[dict[str, Any]],
        help_report: dict[str, Any] | None,
        package_version: str = PACKAGE_VERSION,
        pass_id: str = "PASS_06_REAL_PROJECT_INGESTION",
    ) -> tuple[Path, Path]:
        package_name = f"{safe_slug(source_name)}-adaptive-wrapper"
        package_root = self.output_root / package_name
        if package_root.exists():
            shutil.rmtree(package_root)
        original = package_root / "application/original_program"
        model_dir = package_root / "application/capability_model"
        rules_dir = package_root / "application/verified_rules"
        adapter_dir = package_root / "application/generated_adapter"
        gui_dir = package_root / "application/adaptive_gui_runtime"
        runtime_dir = package_root / "application/runtime"
        launchers = package_root / "application/launchers"
        docs = package_root / "documentation"
        verification = package_root / "verification"
        workspace = package_root / "runtime_workspace"
        state = package_root / "runtime_state"
        for path in (original, model_dir, rules_dir, adapter_dir, gui_dir, runtime_dir, launchers, docs, verification, workspace, state):
            path.mkdir(parents=True, exist_ok=True)
        for path in sorted(source_root.rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts and path.suffix not in {".pyc", ".pyo"}:
                target = original / path.relative_to(source_root)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, target)
        write_json(model_dir / "capability_model.json", model)
        write_json(gui_dir / "gui_contract.json", gui_contract)
        write_json(gui_dir / "component_registry.json", component_registry())
        current_pass = pass_id == CURRENT_PASS_ID
        operational_pass = pass_id.startswith(("PASS_07", "PASS_08")) or current_pass
        rule_schema = CURRENT_RULE_STORE_SCHEMA if current_pass else (6 if pass_id.startswith("PASS_08") else (5 if operational_pass else 4))
        write_json(rules_dir / "verified_rules.json", {"schema_version": rule_schema, "pass_id": pass_id, "rules": rules})
        (adapter_dir / "adapter.py").write_text(PROJECT_ADAPTER_SOURCE, encoding="utf-8")
        (adapter_dir / "entrypoint_launcher.py").write_text(ENTRYPOINT_LAUNCHER_SOURCE, encoding="utf-8")
        (gui_dir / "gui.py").write_text(PROJECT_GUI_SOURCE, encoding="utf-8")
        # Copy the same stdlib-only runtime used by factory verification into the customer package.
        source_package = Path(__file__).resolve().parent
        shutil.copyfile(source_package / "execution_supervisor.py", runtime_dir / "execution_supervisor.py")
        shutil.copyfile(source_package / "output_interpretation.py", runtime_dir / "output_interpretation.py")
        (launchers / "run_gui.py").write_text(PROJECT_LAUNCHER_SOURCE, encoding="utf-8")
        (package_root / "START_APPLICATION").write_text(START_PROJECT_APPLICATION, encoding="utf-8")
        (package_root / "VERSION").write_text(package_version + "\n", encoding="utf-8")
        (workspace / "README.txt").write_text("Generated program outputs are observed here by default. You may select paths elsewhere through the GUI.\n", encoding="utf-8")
        (state / "README.txt").write_text("The wrapper stores bounded local presets and execution history here. This directory is not part of the target program workspace.\n", encoding="utf-8")
        (docs / "README.md").write_text(self._readme(model), encoding="utf-8")
        write_json(verification / "source_evidence_summary.json", {
            "schema_version": CURRENT_SOURCE_EVIDENCE_SCHEMA if current_pass else (3 if pass_id.startswith("PASS_08") else (2 if operational_pass else 1)),
            "job_id": job_id,
            "source_name": source_name,
            "source_tree_sha256": source_tree_sha256,
            "source_fact_count": len(facts),
            "operation_count": len(model["operations"]),
            "help_probe": {"status": (help_report or {}).get("status", "NOT_RUN"), "operation_count": len((help_report or {}).get("operations", []))},
            "runtime": "shared_bounded_execution_supervisor" if operational_pass else "project_adapter_supervision",
            "privacy_boundary": "Raw source paths, internal factory evidence, counterexamples, probe outputs, benchmarks, and Russian Doll records are omitted.",
        })
        write_json(verification / "release_manifest.json", {
            "schema_version": CURRENT_PACKAGE_MANIFEST_SCHEMA if current_pass else (5 if pass_id.startswith("PASS_08") else (4 if operational_pass else 3)),
            "pass_id": pass_id,
            "package_name": package_name,
            "package_version": package_version,
            "built_at_utc": REPRODUCIBLE_TIMESTAMP,
            "timestamp_policy": "fixed_reproducible_package_timestamp_not_wall_clock",
            "source_tree_sha256": source_tree_sha256,
            "operation_count": len(model["operations"]),
            "customer_boundary": "clean_project_wrapper_no_internal_factory",
            "launch_command": "./START_APPLICATION",
            "reproducible_zip": True,
            "canonical_packaging_owner": "package_integrity.finalize_package" if current_pass else "historical_compatible_builder",
            "file_count_excluding_manifest": 0,
        })
        zip_path = self.output_root / f"{package_name}.zip"
        self.finalize(package_root, zip_path)
        return package_root, zip_path

    @staticmethod
    def _readme(model: dict[str, Any]) -> str:
        operations = "\n".join(f"- `{item['operation_id']}` — {item['description']}" for item in model["operations"])
        limitations = "\n".join(f"- {item}" for item in model["limitations"])
        runtime = model.get("runtime_policy", {})
        runtime_text = (
            "The shared runtime streams stdout and stderr live, enforces bounded captures and timeout/cancel escalation, "
            "records workspace changes, interprets structured output, and stores bounded local presets/history."
            if runtime else
            "The adapter executes without a shell, validates argument relationships and path shape, supervises a POSIX process group, and records workspace changes."
        )
        return f"""# Generated Adaptive Project Wrapper

This package preserves a trusted Python project unchanged and drives it through a reusable, schema-driven Tk GUI.

## Start

```bash
./START_APPLICATION
```

## Discovered operations

{operations}

The GUI renders each operation from `application/capability_model/capability_model.json`. {runtime_text}

## Honest boundary

Capability truth: `{model['truth_status']}`.

{limitations}
"""

    def finalize(self, package_root: Path, zip_path: Path) -> None:
        for path in sorted(package_root.rglob("__pycache__"), reverse=True):
            shutil.rmtree(path)
        for path in package_root.rglob("*.pyc"):
            path.unlink()
        finalize_package(
            package_root,
            zip_path,
            writable_roots=(package_root / "runtime_workspace", package_root / "runtime_state"),
        )
