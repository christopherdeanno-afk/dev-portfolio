"""Clean customer-wrapper assembly and reproducible ZIP export."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

from .capability import REPRODUCIBLE_TIMESTAMP
from .templates import ADAPTER_SOURCE, GUI_SOURCE, LAUNCHER_SOURCE, START_APPLICATION
from .package_integrity import finalize_package, normalize_modes, scan_structure, write_deterministic_zip
from .util import safe_slug, write_json
from .verification import public_help_summary


PACKAGE_VERSION = "0.5.0-dev5"


class CustomerPackageBuilder:
    def __init__(self, output_root: Path) -> None:
        self.output_root = output_root.resolve()
        self.output_root.mkdir(parents=True, exist_ok=True)

    def build(
        self,
        *,
        job_id: str,
        source: Path,
        source_sha256: str,
        capability_model: dict[str, Any],
        gui_contract: dict[str, Any],
        facts: list[dict[str, Any]],
        rules: list[dict[str, Any]],
        help_probe: dict[str, Any] | None,
    ) -> tuple[Path, Path]:
        package_name = f"{safe_slug(source.stem)}-adaptive-wrapper"
        package_root = self.output_root / package_name
        if package_root.exists():
            shutil.rmtree(package_root)

        paths = {
            "original": package_root / "application" / "original_program",
            "model": package_root / "application" / "capability_model",
            "rules": package_root / "application" / "verified_rules",
            "adapter": package_root / "application" / "generated_adapter",
            "gui": package_root / "application" / "adaptive_gui_runtime",
            "runtime": package_root / "application" / "runtime",
            "launcher": package_root / "application" / "launchers",
            "docs": package_root / "documentation",
            "verification": package_root / "verification",
        }
        for path in paths.values():
            path.mkdir(parents=True, exist_ok=True)

        original_target = paths["original"] / source.name
        shutil.copyfile(source, original_target)
        original_target.chmod(0o444)
        write_json(paths["model"] / "capability_model.json", capability_model)
        write_json(paths["gui"] / "gui_contract.json", gui_contract)
        write_json(
            paths["rules"] / "verified_rules.json",
            {"schema_version": 3, "rules": rules, "mutation_summary": {"status": "NOT_RUN"}, "evolution_summary": {"status": "NOT_RUN"}},
        )
        (paths["adapter"] / "adapter.py").write_text(ADAPTER_SOURCE, encoding="utf-8")
        (paths["gui"] / "gui.py").write_text(GUI_SOURCE, encoding="utf-8")
        shutil.copyfile(Path(__file__).resolve().parent / "execution_supervisor.py", paths["runtime"] / "execution_supervisor.py")
        (paths["launcher"] / "run_gui.py").write_text(LAUNCHER_SOURCE, encoding="utf-8")
        start = package_root / "START_APPLICATION"
        start.write_text(START_APPLICATION, encoding="utf-8")
        start.chmod(0o755)
        (package_root / "VERSION").write_text(PACKAGE_VERSION + "\n", encoding="utf-8")
        (paths["docs"] / "README.md").write_text(self._readme(capability_model, source.name), encoding="utf-8")
        (paths["verification"] / "supported_test_results.txt").write_text(
            self._verification_summary(capability_model, help_probe), encoding="utf-8"
        )
        write_json(
            paths["verification"] / "source_evidence_summary.json",
            {
                "schema_version": 2,
                "job_id": job_id,
                "source_name": source.name,
                "source_sha256": source_sha256,
                "fact_status_counts": self._status_counts(facts),
                "help_probe": public_help_summary(help_probe),
                "mutation_campaign": {"status": "NOT_RUN"},
                "evolution_campaign": {"status": "NOT_RUN"},
                "privacy_boundary": "Internal absolute paths, raw mutation history, and Russian Doll records are intentionally omitted.",
            },
        )
        manifest = {
            "schema_version": 2,
            "package_name": package_name,
            "package_version": PACKAGE_VERSION,
            "built_at_utc": REPRODUCIBLE_TIMESTAMP,
            "timestamp_policy": "fixed_reproducible_package_timestamp_not_wall_clock",
            "source_name": source.name,
            "source_sha256": source_sha256,
            "capability_truth_status": capability_model["truth_status"],
            "file_count_excluding_manifest": 0,
            "customer_boundary": "clean_generated_wrapper_no_internal_factory",
            "launch_command": "./START_APPLICATION",
            "reproducible_zip": True,
        }
        write_json(paths["verification"] / "release_manifest.json", manifest)
        zip_path = self.output_root / f"{package_name}.zip"
        self.finalize(package_root, zip_path)
        return package_root, zip_path

    @staticmethod
    def record_mutation_summary(package_root: Path, summary: dict[str, Any]) -> None:
        evidence_path = package_root / "verification" / "source_evidence_summary.json"
        evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
        evidence["mutation_campaign"] = summary
        write_json(evidence_path, evidence)
        rules_path = package_root / "application" / "verified_rules" / "verified_rules.json"
        rules = json.loads(rules_path.read_text(encoding="utf-8"))
        rules["mutation_summary"] = summary
        write_json(rules_path, rules)

    @staticmethod
    def record_evolution_summary(package_root: Path, summary: dict[str, Any]) -> None:
        """Attach only the customer-safe evolutionary campaign receipt."""
        evidence_path = package_root / "verification" / "source_evidence_summary.json"
        evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
        evidence["evolution_campaign"] = summary
        write_json(evidence_path, evidence)
        rules_path = package_root / "application" / "verified_rules" / "verified_rules.json"
        rules = json.loads(rules_path.read_text(encoding="utf-8"))
        rules["evolution_summary"] = summary
        write_json(rules_path, rules)

    def finalize(self, package_root: Path, zip_path: Path) -> None:
        finalize_package(package_root, zip_path)

    @staticmethod
    def _status_counts(facts: list[dict[str, Any]]) -> dict[str, int]:
        counts: dict[str, int] = {}
        for fact in facts:
            status = str(fact.get("status", "unknown"))
            counts[status] = counts.get(status, 0) + 1
        return counts

    @staticmethod
    def _readme(model: dict[str, Any], source_name: str) -> str:
        limitations = "\n".join(f"- {item}" for item in model["limitations"])
        relationship_count = len(model["operations"][0].get("relationships", []))
        return f"""# Generated Adaptive Wrapper

This package wraps `{source_name}` with a deterministic Python adapter and a tkinter GUI generated from a bounded capability model.

## Start

From this directory on Linux:

```bash
./START_APPLICATION
```

The original program is preserved read-only under `application/original_program/`. The adapter validates required/default semantics and {relationship_count} discovered argument relationship(s), executes the program directly without a shell, and on POSIX hosts supervises a fresh process group for timeout and cancellation.

## Verified boundary

Capability truth status: `{model['truth_status']}`.

This package was generated only for the PASS 05 trusted single-file Python `argparse` grammar. It is not evidence of general Python or general CLI support.

## Limitations

{limitations}

## Diagnostics

The interface displays the exact command preview, standard output, standard error, and exit status. Verification records and checksums are in `verification/`.
"""

    @staticmethod
    def _verification_summary(model: dict[str, Any], help_probe: dict[str, Any] | None) -> str:
        probe_status = (help_probe or {}).get("status", "NOT_RUN")
        return (
            "ADAPTIVE INTERFACE SYNTHESIS — GENERATED WRAPPER\n"
            f"Capability truth status: {model['truth_status']}\n"
            f"Controlled --help probe: {probe_status}\n"
            "Static discovery imported target: NO\n"
            "Generated adapter shell execution: NO\n"
            "GUI contract structural validation: REQUIRED\n"
            "POSIX timeout process-group supervision: IMPLEMENTED_AND_TESTED\n"
            "Visual desktop verification: NOT PERFORMED\n"
            "Kernel-level sandbox/network isolation: NOT IMPLEMENTED\n"
            "General program support: NOT CLAIMED\n"
        )

    @staticmethod
    def _normalize_modes(package_root: Path) -> None:
        """Compatibility alias for historical callers; canonical logic lives in package_integrity."""
        normalize_modes(package_root)

    @staticmethod
    def _scan_structure(package_root: Path) -> None:
        """Compatibility alias for historical callers; canonical logic lives in package_integrity."""
        scan_structure(package_root)

    @staticmethod
    def _write_deterministic_zip(package_root: Path, zip_path: Path) -> None:
        """Compatibility alias for historical callers; canonical logic lives in package_integrity."""
        write_deterministic_zip(package_root, zip_path)
