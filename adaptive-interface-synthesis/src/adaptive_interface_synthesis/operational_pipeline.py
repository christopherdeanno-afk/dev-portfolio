"""PASS 07 operationally hardened real-project synthesis pipeline."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .autonomous_probes import execute_autonomous_probes
from .benchmarks import BenchmarkRecorder, write_benchmark
from .diagnostics import build_diagnostic_bundle, sanitized_diagnostic_summary
from .errors import AISError, VerificationError
from .models import SynthesisResult
from .project_capability import apply_pass07_probe_evidence, build_project_capability_model, upgrade_model_for_pass07
from .project_discovery import extract_project_argparse
from .project_identification import identify_project
from .project_intake import ProjectIntakeManager
from .project_packaging import ProjectCustomerPackageBuilder
from .project_validation import validate_project_model
from .project_verification import probe_project_help, verify_project_package
from .util import utc_now, write_json

PASS_ID = "PASS_07_OPERATIONAL_HARDENING"
VERSION = "0.7.0-dev7"


class OperationalProjectSynthesisPipeline:
    """Build one PASS 07 wrapper with autonomous verification and shared runtime."""

    def __init__(self, project_root: Path) -> None:
        self.project_root = project_root.resolve()

    def run(
        self,
        source: Path,
        output_root: Path,
        *,
        allow_help_probe: bool = True,
        allow_autonomous_probe: bool = False,
        require_autonomous_target_success: bool = False,
        verification_cases: list[dict[str, Any]] | None = None,
        entry_point: str | None = None,
    ) -> SynthesisResult:
        started = utc_now()
        benchmark = BenchmarkRecorder()
        benchmark.begin("intake")
        receipt = ProjectIntakeManager(self.project_root).accept(source)
        benchmark.end("intake")
        safe_root = Path(receipt.safe_copy)
        evidence_path = self.project_root / "23_EVIDENCE_AND_AUDIT/evidence_store/verification_evidence" / f"{receipt.job_id}-pass07.json"
        diagnostic_path = self.project_root / "22_DIAGNOSTICS_AND_OBSERVABILITY/diagnostic_bundles" / f"{receipt.job_id}-pass07.json"
        benchmark_path = self.project_root / "30_BENCHMARKS/results" / f"{receipt.job_id}-pass07.json"
        try:
            benchmark.begin("identification")
            identity = identify_project(safe_root, entry_point=entry_point)
            benchmark.end("identification")
            benchmark.begin("static_discovery")
            project_spec = extract_project_argparse(safe_root, identity)
            benchmark.end("static_discovery")
            benchmark.begin("help_reconciliation")
            help_report = probe_project_help(safe_root, identity, project_spec) if allow_help_probe else None
            benchmark.end("help_reconciliation")
            model06, _gui06, facts, selected_rules = build_project_capability_model(receipt, identity, project_spec, help_report)
            model = upgrade_model_for_pass07(model06)
            model_validation = validate_project_model(model)
            self._retain_preliminary(receipt.job_id, identity, project_spec.to_dict(), facts, selected_rules, model, help_report)
            benchmark.begin("package_generation")
            builder = ProjectCustomerPackageBuilder(output_root)
            package_root, package_zip = builder.build(
                job_id=receipt.job_id,
                source_root=safe_root,
                source_name=receipt.source_name,
                source_tree_sha256=receipt.source_tree_sha256,
                model=model,
                gui_contract=model["gui"],
                facts=facts,
                rules=selected_rules,
                help_report=help_report,
                package_version=VERSION,
                pass_id=PASS_ID,
            )
            benchmark.end("package_generation")
            probe_report: dict[str, Any] | None = None
            if allow_autonomous_probe:
                benchmark.begin("autonomous_probes")
                probe_report = execute_autonomous_probes(
                    package_root,
                    require_target_success=require_autonomous_target_success,
                    timeout_seconds=5.0,
                    max_stream_bytes=131_072,
                )
                benchmark.end("autonomous_probes")
                write_json(self.project_root / "10_PROBING_ENGINE/probe_results" / f"{receipt.job_id}-pass07.json", probe_report)
                write_json(self.project_root / "11_ORACLE_AND_VERIFICATION_ENGINE/verification_reports" / f"{receipt.job_id}-pass07-autonomous.json", probe_report)
                if probe_report.get("status") != "PASS":
                    raise VerificationError("PASS 07 autonomous probe gate failed.", details={"summary": probe_report.get("summary", {})})
                model = apply_pass07_probe_evidence(model, probe_report)
                write_json(package_root / "application/capability_model/capability_model.json", model)
                write_json(package_root / "application/adaptive_gui_runtime/gui_contract.json", model["gui"])
                model_validation = validate_project_model(model)
            benchmark.begin("package_verification")
            package_verification = verify_project_package(package_root, verification_cases)
            benchmark.end("package_verification")
            benchmark_report = benchmark.report(
                source_file_count=receipt.source_file_count,
                operation_count=len(project_spec.operations),
                package_root=package_root,
                probe_report=probe_report,
            )
            write_benchmark(benchmark_path, benchmark_report)
            diagnostic_bundle = build_diagnostic_bundle(
                diagnostic_path,
                job_id=receipt.job_id,
                intake=receipt.to_dict(),
                identity=identity,
                discovery=project_spec.to_dict(),
                help_report=help_report,
                probe_report=probe_report,
                model_validation=model_validation,
                package_verification=package_verification,
                benchmark=benchmark_report,
            )
            probe_summary = (probe_report or {"status": "NOT_RUN", "summary": {}})
            write_json(package_root / "verification/autonomous_probe_summary.json", {
                "schema_version": 1,
                "pass_id": PASS_ID,
                "status": probe_summary.get("status", "NOT_RUN"),
                "summary": probe_summary.get("summary", {}),
                "privacy_boundary": "Probe values, target output, raw errors, internal paths, and counterexamples are omitted.",
            })
            write_json(package_root / "verification/diagnostic_summary.json", sanitized_diagnostic_summary(diagnostic_bundle))
            acceptance = {
                **package_verification,
                "pass_id": PASS_ID,
                "autonomous_probe_status": probe_summary.get("status", "NOT_RUN"),
                "autonomous_probe_summary": probe_summary.get("summary", {}),
                "customer_boundary": "original project copied read-only; internal probes, outputs, diagnostics, benchmarks, and Russian Doll evidence excluded",
                "verified_claim": (
                    "For this retained trusted Linux Python project only, PASS 07 identified and statically traced the bounded argparse surface, "
                    "reconciled authorized help, generated a shared-runtime GUI and adapter, supervised executions with live byte-limited streams and process-group cleanup, "
                    "classified bounded outputs without executing them, and ran capability-derived autonomous probes when authorized."
                ),
            }
            write_json(package_root / "verification/package_acceptance.json", acceptance)
            builder.finalize(package_root, package_zip)
            self._retain_final(receipt.job_id, model, model["gui"], benchmark_report, diagnostic_bundle)
            report = {
                "schema_version": 7,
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
                "autonomous_probes": probe_report or {"status": "NOT_RUN"},
                "package_verification": package_verification,
                "benchmark": benchmark_report,
                "diagnostic_bundle": str(diagnostic_path),
                "package_zip": str(package_zip),
                "verified_claim": acceptance["verified_claim"],
                "not_claimed": [
                    "General Python or argparse support", "Semantically successful autonomous values for every CLI", "Nested or plugin-loaded subcommands",
                    "Hostile or untrusted target safety", "Kernel sandbox or network isolation", "Retained visual desktop usability verification",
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
                verification_status="OPERATIONALLY_HARDENED_AUTONOMOUSLY_VERIFIED" if allow_autonomous_probe else "OPERATIONALLY_HARDENED_PROBES_NOT_RUN",
                mutation_status="PASS_05_ACCEPTED_ENGINE_RETAINED_NOT_RERUN_FOR_PROJECT",
            )
        except Exception as exc:
            details = exc.details if isinstance(exc, AISError) else {}
            write_json(evidence_path, {
                "schema_version": 7,
                "pass_id": PASS_ID,
                "status": "FAIL",
                "started_at_utc": started,
                "completed_at_utc": utc_now(),
                "job_id": receipt.job_id,
                "error_type": type(exc).__name__,
                "error": str(exc),
                "details": details,
                "truth": "Failure retained; no PASS 07 operational or autonomous-verification success claim is allowed for this job.",
            })
            raise

    def _retain_preliminary(
        self,
        job_id: str,
        identity: dict[str, Any],
        parser: dict[str, Any],
        facts: list[dict[str, Any]],
        rules: list[dict[str, Any]],
        model: dict[str, Any],
        help_report: dict[str, Any] | None,
    ) -> None:
        write_json(self.project_root / "04_PROGRAM_IDENTIFICATION/identification_reports" / f"{job_id}-pass07.json", identity)
        write_json(self.project_root / "05_DISCOVERY_ENGINE/discovery_reports" / f"{job_id}-pass07.json", parser)
        write_json(self.project_root / "06_FACT_SYSTEM/fact_store" / f"{job_id}-pass07.json", {"schema_version": 4, "facts": facts})
        write_json(self.project_root / "09_RULE_VALIDATION_AND_SELECTION/verified_rule_store" / f"{job_id}-pass07.json", {"schema_version": 5, "rules": rules})
        write_json(self.project_root / "12_CAPABILITY_MODEL/generated_models" / f"{job_id}-pass07.json", model)
        write_json(self.project_root / "15_ADAPTIVE_GUI_RUNTIME/generated_gui_contracts" / f"{job_id}-pass07.json", model["gui"])
        write_json(self.project_root / "14_EXECUTION_SUPERVISOR/runtime_policies" / f"{job_id}-pass07.json", model["runtime_policy"])
        write_json(self.project_root / "18_OUTPUT_INTERPRETATION/output_contracts" / f"{job_id}-pass07.json", model["output_interpretation"])
        if help_report is not None:
            write_json(self.project_root / "11_ORACLE_AND_VERIFICATION_ENGINE/verification_reports" / f"{job_id}-pass07-help.json", help_report)

    def _retain_final(self, job_id: str, model: dict[str, Any], gui: dict[str, Any], benchmark: dict[str, Any], diagnostics: dict[str, Any]) -> None:
        write_json(self.project_root / "12_CAPABILITY_MODEL/generated_models" / f"{job_id}-pass07.json", model)
        write_json(self.project_root / "15_ADAPTIVE_GUI_RUNTIME/generated_gui_contracts" / f"{job_id}-pass07.json", gui)
        write_json(self.project_root / "30_BENCHMARKS/results" / f"{job_id}-pass07.json", benchmark)
        write_json(self.project_root / "22_DIAGNOSTICS_AND_OBSERVABILITY/diagnostic_bundles" / f"{job_id}-pass07.json", diagnostics)
