"""End-to-end bounded synthesis pipeline."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .argparse_ast import extract_argparse_spec
from .capability import build_capability_model, build_facts
from .errors import AISError
from .gui_contract import build_gui_contract
from .identification import identify_program
from .intake import IntakeManager
from .models import SynthesisResult
from .mutation import public_mutation_summary, run_mutation_and_repair_campaign
from .packaging import CustomerPackageBuilder
from .rules import select_controls
from .util import utc_now, write_json
from .validation import validate_capability_model
from .verification import probe_help, verify_generated_package


PASS_ID = "PASS_05_COMPOSITIONAL_RULE_EXPANSION"


class SynthesisPipeline:
    """Build one clean wrapper for the explicitly bounded PASS 05 program class."""

    def __init__(self, project_root: Path) -> None:
        self.project_root = project_root.resolve()

    def run(
        self,
        source: Path,
        output_root: Path,
        *,
        allow_help_probe: bool = False,
        verification_values: dict[str, Any] | None = None,
        expected_stdout: str | None = None,
        run_mutation_campaign: bool = False,
    ) -> SynthesisResult:
        if run_mutation_campaign and verification_values is None:
            raise ValueError("run_mutation_campaign requires verification_values")
        started = utc_now()
        receipt = IntakeManager(self.project_root).accept(source)
        safe_source = Path(receipt.safe_copy)
        evidence_path = (
            self.project_root
            / "23_EVIDENCE_AND_AUDIT"
            / "evidence_store"
            / "verification_evidence"
            / f"{receipt.job_id}-pass05.json"
        )
        try:
            identity = identify_program(safe_source)
            parser_spec = extract_argparse_spec(safe_source)
            parser_spec, rule_selection = select_controls(parser_spec)
            help_report = probe_help(safe_source, parser_spec) if allow_help_probe else None
            facts = build_facts(receipt, identity, parser_spec, help_probe=help_report)
            gui_contract = build_gui_contract(parser_spec)
            model = build_capability_model(
                receipt,
                identity,
                parser_spec,
                facts,
                gui_contract,
                help_probe=help_report,
            )
            model_validation = validate_capability_model(model)

            self._retain_internal_artifacts(
                receipt.job_id,
                identity,
                parser_spec.to_dict(),
                facts,
                rule_selection,
                model,
                gui_contract,
                help_report,
            )
            package_builder = CustomerPackageBuilder(output_root)
            package_root, package_zip = package_builder.build(
                job_id=receipt.job_id,
                source=safe_source,
                source_sha256=receipt.source_sha256,
                capability_model=model,
                gui_contract=gui_contract,
                facts=facts,
                rules=rule_selection,
                help_probe=help_report,
            )

            mutation_report: dict[str, Any] | None = None
            if run_mutation_campaign:
                assert verification_values is not None
                mutation_report = run_mutation_and_repair_campaign(
                    package_root,
                    values=verification_values,
                    expected_stdout=expected_stdout,
                )
                write_json(
                    self.project_root / "28_EXPERIMENTS" / "mutation_reports" / f"{receipt.job_id}-pass05.json",
                    mutation_report,
                )
                # Preserve the PASS 02 report path for existing automation and zero-context consumers.
                # Preserve historical report aliases for existing automation and zero-context consumers.
                write_json(
                    self.project_root / "28_EXPERIMENTS" / "mutation_reports" / f"{receipt.job_id}-pass04.json",
                    mutation_report,
                )
                write_json(
                    self.project_root / "28_EXPERIMENTS" / "mutation_reports" / f"{receipt.job_id}-pass03.json",
                    mutation_report,
                )
                write_json(
                    self.project_root / "28_EXPERIMENTS" / "mutation_reports" / f"{receipt.job_id}-pass02.json",
                    mutation_report,
                )
            mutation_summary = public_mutation_summary(mutation_report)
            package_builder.record_mutation_summary(package_root, mutation_summary)

            package_verification = verify_generated_package(
                package_root,
                values=verification_values,
                expected_stdout=expected_stdout,
            )
            acceptance = {
                **package_verification,
                "mutation_campaign": mutation_summary,
                "customer_boundary": "raw mutation history and internal factory evidence excluded",
            }
            write_json(package_root / "verification" / "package_acceptance.json", acceptance)
            package_builder.finalize(package_root, package_zip)

            if verification_values is not None and mutation_report is not None:
                verification_status = "ADAPTER_EXECUTION_AND_MUTATION_REPAIR_VERIFIED"
            elif verification_values is not None:
                verification_status = "ADAPTER_EXECUTION_VERIFIED"
            else:
                verification_status = "PACKAGE_STATIC_VERIFIED"
            report = {
                "schema_version": 5,
                "pass_id": PASS_ID,
                "status": "PASS",
                "started_at_utc": started,
                "completed_at_utc": utc_now(),
                "job_id": receipt.job_id,
                "boundary": receipt.boundary,
                "intake": receipt.to_dict(),
                "identity": identity,
                "parser": parser_spec.to_dict(),
                "facts": facts,
                "rule_selection": rule_selection,
                "gui_contract": gui_contract,
                "capability_truth_status": model["truth_status"],
                "capability_model_validation": model_validation,
                "help_probe": help_report or {"status": "NOT_RUN"},
                "mutation_campaign": mutation_report or {"status": "NOT_RUN"},
                "package_verification": package_verification,
                "package_zip": str(package_zip),
                "verified_claim": (
                    "For the retained bounded PASS 05 inputs only, the system preserved source, statically extracted literal argparse arguments, sections, and mutex relationships without importing it; "
                    "generated and validated a capability/GUI contract, adapter, tkinter GUI, and reproducible customer ZIP; completed every applicable retained mutation operator with evidence-ranked repair and fresh reexecution when authorized; and supervised POSIX timeout termination through a fresh process group."
                ),
                "not_claimed": [
                    "General Python support",
                    "General argparse support",
                    "General autonomous repair beyond retained operators",
                    "Kernel sandboxing despite POSIX process-group supervision",
                    "Subcommand support",
                    "Untrusted program safety",
                    "Sandbox or network isolation",
                    "Visual GUI or accessibility conformance",
                    "Windows or macOS support",
                    "Release readiness",
                ],
            }
            write_json(evidence_path, report)
            return SynthesisResult(
                job_id=receipt.job_id,
                status="PASS",
                package_directory=package_root,
                package_zip=package_zip,
                capability_model=package_root / "application" / "capability_model" / "capability_model.json",
                evidence_report=evidence_path,
                verification_status=verification_status,
                mutation_status=mutation_summary["status"],
            )
        except Exception as exc:
            details = exc.details if isinstance(exc, AISError) else {}
            write_json(
                evidence_path,
                {
                    "schema_version": 5,
                    "pass_id": PASS_ID,
                    "status": "FAIL",
                    "started_at_utc": started,
                    "completed_at_utc": utc_now(),
                    "job_id": receipt.job_id,
                    "error_type": type(exc).__name__,
                    "error": str(exc),
                    "details": details,
                    "truth": "Failure retained; no generated-wrapper success claim is allowed for this job.",
                },
            )
            raise

    def _retain_internal_artifacts(
        self,
        job_id: str,
        identity: dict[str, Any],
        parser: dict[str, Any],
        facts: list[dict[str, Any]],
        rules: list[dict[str, Any]],
        model: dict[str, Any],
        gui_contract: dict[str, Any],
        help_report: dict[str, Any] | None,
    ) -> None:
        write_json(self.project_root / "04_PROGRAM_IDENTIFICATION" / "identification_reports" / f"{job_id}.json", identity)
        write_json(self.project_root / "05_DISCOVERY_ENGINE" / "discovery_reports" / f"{job_id}.json", parser)
        write_json(self.project_root / "06_FACT_SYSTEM" / "fact_store" / f"{job_id}.json", {"schema_version": 2, "facts": facts})
        write_json(self.project_root / "09_RULE_VALIDATION_AND_SELECTION" / "verified_rule_store" / f"{job_id}.json", {"schema_version": 2, "rules": rules})
        write_json(self.project_root / "12_CAPABILITY_MODEL" / "generated_models" / f"{job_id}.json", model)
        write_json(self.project_root / "15_ADAPTIVE_GUI_RUNTIME" / "generated_gui_contracts" / f"{job_id}.json", gui_contract)
        if help_report is not None:
            write_json(self.project_root / "11_ORACLE_AND_VERIFICATION_ENGINE" / "verification_reports" / f"{job_id}-help.json", help_report)
