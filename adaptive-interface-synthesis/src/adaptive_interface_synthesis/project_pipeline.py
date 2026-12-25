"""PASS 06 end-to-end real Python project ingestion pipeline."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .errors import AISError
from .models import SynthesisResult
from .project_capability import build_project_capability_model
from .project_discovery import extract_project_argparse
from .project_identification import identify_project
from .project_intake import ProjectIntakeManager
from .project_packaging import ProjectCustomerPackageBuilder
from .project_validation import validate_project_model
from .project_verification import probe_project_help, verify_project_package
from .util import utc_now, write_json

PASS_ID = "PASS_06_REAL_PROJECT_INGESTION"


class ProjectSynthesisPipeline:
    """Generate one reusable multi-operation GUI wrapper for the bounded PASS 06 lane."""

    def __init__(self, project_root: Path) -> None:
        self.project_root = project_root.resolve()

    def run(
        self,
        source: Path,
        output_root: Path,
        *,
        allow_help_probe: bool = False,
        verification_cases: list[dict[str, Any]] | None = None,
        entry_point: str | None = None,
    ) -> SynthesisResult:
        started = utc_now()
        receipt = ProjectIntakeManager(self.project_root).accept(source)
        safe_root = Path(receipt.safe_copy)
        evidence_path = self.project_root / "23_EVIDENCE_AND_AUDIT/evidence_store/verification_evidence" / f"{receipt.job_id}-pass06.json"
        try:
            identity = identify_project(safe_root, entry_point=entry_point)
            project_spec = extract_project_argparse(safe_root, identity)
            help_report = probe_project_help(safe_root, identity, project_spec) if allow_help_probe else None
            model, gui_contract, facts, selected_rules = build_project_capability_model(receipt, identity, project_spec, help_report)
            model_validation = validate_project_model(model)
            self._retain(receipt.job_id, identity, project_spec.to_dict(), facts, selected_rules, model, gui_contract, help_report)
            builder = ProjectCustomerPackageBuilder(output_root)
            package_root, package_zip = builder.build(
                job_id=receipt.job_id,
                source_root=safe_root,
                source_name=receipt.source_name,
                source_tree_sha256=receipt.source_tree_sha256,
                model=model,
                gui_contract=gui_contract,
                facts=facts,
                rules=selected_rules,
                help_report=help_report,
            )
            package_verification = verify_project_package(package_root, verification_cases)
            acceptance = {
                **package_verification,
                "pass_id": PASS_ID,
                "customer_boundary": "original project copied read-only; internal discovery and campaign evidence excluded",
                "verified_claim": (
                    "For this retained trusted Linux Python project only, PASS 06 identified one project entry point, "
                    "traced a bounded multi-file argparse construction without importing the target, reconciled root and operation help when authorized, "
                    "generated a reusable multi-operation GUI/adapter, executed retained verification cases without a shell, and detected workspace file changes."
                ),
            }
            write_json(package_root / "verification/package_acceptance.json", acceptance)
            builder.finalize(package_root, package_zip)
            report = {
                "schema_version": 6,
                "pass_id": PASS_ID,
                "status": "PASS",
                "started_at_utc": started,
                "completed_at_utc": utc_now(),
                "job_id": receipt.job_id,
                "boundary": receipt.boundary,
                "intake": receipt.to_dict(),
                "identity": identity,
                "project_parser": project_spec.to_dict(),
                "model_validation": model_validation,
                "help_probe": help_report or {"status": "NOT_RUN"},
                "package_verification": package_verification,
                "package_zip": str(package_zip),
                "verified_claim": acceptance["verified_claim"],
                "not_claimed": [
                    "General Python project support", "General argparse support", "Nested or plugin-loaded subcommands",
                    "Hostile or untrusted target safety", "Kernel sandbox or network isolation", "Visual GUI verification",
                    "Windows or macOS support", "Release readiness",
                ],
            }
            write_json(evidence_path, report)
            return SynthesisResult(
                job_id=receipt.job_id,
                status="PASS",
                package_directory=package_root,
                package_zip=package_zip,
                capability_model=package_root / "application/capability_model/capability_model.json",
                evidence_report=evidence_path,
                verification_status="PROJECT_HELP_AND_EXECUTION_VERIFIED" if allow_help_probe and verification_cases else ("PROJECT_HELP_VERIFIED" if allow_help_probe else "PROJECT_STATIC_VERIFIED"),
                mutation_status="PASS_05_ACCEPTED_ENGINE_RETAINED_NOT_RERUN_FOR_PROJECT",
            )
        except Exception as exc:
            details = exc.details if isinstance(exc, AISError) else {}
            write_json(evidence_path, {
                "schema_version": 6, "pass_id": PASS_ID, "status": "FAIL", "started_at_utc": started,
                "completed_at_utc": utc_now(), "job_id": receipt.job_id, "error_type": type(exc).__name__,
                "error": str(exc), "details": details,
                "truth": "Failure retained; no real-project wrapper success claim is allowed for this job.",
            })
            raise

    def _retain(
        self,
        job_id: str,
        identity: dict[str, Any],
        parser: dict[str, Any],
        facts: list[dict[str, Any]],
        rules: list[dict[str, Any]],
        model: dict[str, Any],
        gui: dict[str, Any],
        help_report: dict[str, Any] | None,
    ) -> None:
        write_json(self.project_root / "04_PROGRAM_IDENTIFICATION/identification_reports" / f"{job_id}-pass06.json", identity)
        write_json(self.project_root / "05_DISCOVERY_ENGINE/discovery_reports" / f"{job_id}-pass06.json", parser)
        write_json(self.project_root / "06_FACT_SYSTEM/fact_store" / f"{job_id}-pass06.json", {"schema_version": 3, "facts": facts})
        write_json(self.project_root / "09_RULE_VALIDATION_AND_SELECTION/verified_rule_store" / f"{job_id}-pass06.json", {"schema_version": 4, "rules": rules})
        write_json(self.project_root / "12_CAPABILITY_MODEL/generated_models" / f"{job_id}-pass06.json", model)
        write_json(self.project_root / "15_ADAPTIVE_GUI_RUNTIME/generated_gui_contracts" / f"{job_id}-pass06.json", gui)
        if help_report is not None:
            write_json(self.project_root / "11_ORACLE_AND_VERIFICATION_ENGINE/verification_reports" / f"{job_id}-pass06-help.json", help_report)
