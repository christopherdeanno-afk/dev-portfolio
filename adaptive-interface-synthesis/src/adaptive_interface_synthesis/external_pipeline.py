"""Current coherent unchanged external-distribution synthesis pipeline (PASS 09)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .autonomous_probes import execute_autonomous_probes
from .benchmarks import BenchmarkRecorder, write_benchmark
from .diagnostics import build_diagnostic_bundle, sanitized_diagnostic_summary
from .errors import AISError, VerificationError
from .models import SynthesisResult
from .project_capability import apply_pass07_probe_evidence, build_project_capability_model, upgrade_model_for_pass07, upgrade_model_for_pass08, upgrade_model_for_pass09, upgrade_model_for_pass10, upgrade_static_model_for_pass12
from .project_discovery import extract_project_argparse
from .project_identification import identify_project
from .project_intake import ProjectIntakeManager
from .project_packaging import ProjectCustomerPackageBuilder
from .project_validation import validate_project_model
from .project_verification import probe_project_help, verify_project_package
from .util import safe_slug, utc_now, write_json
from .contracts import CURRENT_EVIDENCE_SCHEMA, CURRENT_PASS_ID, CURRENT_VERSION
from .disagreement_bridge import record_disagreement
from .behavioral_discovery import BehavioralBudget, BehavioralDiscoveryProvider, reconcile_behavioral_with_static

PASS_ID = CURRENT_PASS_ID
VERSION = CURRENT_VERSION


class ExternalProjectSynthesisPipeline:
    """Build one current coherent wrapper from an unchanged source or wheel-layout project."""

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
        allow_behavioral_challenger: bool = False,
    ) -> SynthesisResult:
        started = utc_now()
        stage = "intake"
        benchmark = BenchmarkRecorder()
        benchmark.begin("intake")
        receipt = ProjectIntakeManager(self.project_root).accept(source)
        benchmark.end("intake")
        safe_root = Path(receipt.safe_copy)
        job_key = receipt.job_id + (f"-{safe_slug(entry_point)}" if entry_point else "")
        package_source_name = receipt.source_name + (f"-{entry_point}" if entry_point else "")
        evidence_path = self.project_root / "23_EVIDENCE_AND_AUDIT/evidence_store/verification_evidence" / f"{job_key}-pass10.json"
        diagnostic_path = self.project_root / "22_DIAGNOSTICS_AND_OBSERVABILITY/diagnostic_bundles" / f"{job_key}-pass10.json"
        benchmark_path = self.project_root / "30_BENCHMARKS/results" / f"{job_key}-pass10.json"
        behavioral_path = self.project_root / "05_DISCOVERY_ENGINE/dynamic_discovery/behavioral_reports" / f"{job_key}-pass10.json"
        behavioral_report: dict[str, Any] | None = None
        behavioral_reconciliation: dict[str, Any] | None = None
        try:
            stage = "identification"
            benchmark.begin("identification")
            identity = identify_project(safe_root, entry_point=entry_point)
            distribution = identity.get("distribution", {})
            distribution_name = str(distribution.get("name") or receipt.source_name)
            distribution_version = str(distribution.get("version") or "unknown")
            package_source_name = f"{distribution_name}-{distribution_version}" + (f"-{entry_point}" if entry_point else "")
            benchmark.end("identification")
            stage = "static_discovery"
            benchmark.begin("static_discovery")
            project_spec = extract_project_argparse(safe_root, identity)
            benchmark.end("static_discovery")
            stage = "help_reconciliation"
            benchmark.begin("help_reconciliation")
            help_report = probe_project_help(safe_root, identity, project_spec) if allow_help_probe else None
            benchmark.end("help_reconciliation")
            if allow_behavioral_challenger:
                stage = "behavioral_challenger"
                behavioral_report = BehavioralDiscoveryProvider(BehavioralBudget(max_probes=50, max_depth=3, timeout_seconds=8.0, allow_safe_examples=False)).discover(safe_root, entry_point=entry_point)
                behavioral_reconciliation = reconcile_behavioral_with_static(behavioral_report, project_spec.to_dict())
                write_json(behavioral_path, {"report": behavioral_report, "reconciliation": behavioral_reconciliation})
            model06, _gui06, facts, selected_rules = build_project_capability_model(receipt, identity, project_spec, help_report)
            model = upgrade_static_model_for_pass12(upgrade_model_for_pass10(upgrade_model_for_pass09(upgrade_model_for_pass08(upgrade_model_for_pass07(model06), identity))))
            if behavioral_report is not None:
                model["behavioral_challenger"] = {"status": behavioral_report.get("status"), "provider_id": behavioral_report.get("provider_id"), "reconciliation": behavioral_reconciliation, "promotion_allowed": False}
            model_validation = validate_project_model(model)
            self._retain_preliminary(job_key, identity, project_spec.to_dict(), facts, selected_rules, model, help_report)
            stage = "package_generation"
            benchmark.begin("package_generation")
            builder = ProjectCustomerPackageBuilder(output_root)
            package_root, package_zip = builder.build(
                job_id=job_key,
                source_root=safe_root,
                source_name=package_source_name,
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
                stage = "autonomous_probes"
                benchmark.begin("autonomous_probes")
                probe_report = execute_autonomous_probes(
                    package_root,
                    require_target_success=require_autonomous_target_success,
                    timeout_seconds=5.0,
                    max_stream_bytes=131_072,
                )
                benchmark.end("autonomous_probes")
                write_json(self.project_root / "10_PROBING_ENGINE/probe_results" / f"{job_key}-pass10.json", probe_report)
                write_json(self.project_root / "11_ORACLE_AND_VERIFICATION_ENGINE/verification_reports" / f"{job_key}-pass10-autonomous.json", probe_report)
                if probe_report.get("status") != "PASS":
                    raise VerificationError("PASS 10 autonomous probe gate failed.", details={"summary": probe_report.get("summary", {})})
                model = upgrade_static_model_for_pass12(upgrade_model_for_pass10(upgrade_model_for_pass09(upgrade_model_for_pass08(apply_pass07_probe_evidence(model, probe_report), identity))))
                write_json(package_root / "application/capability_model/capability_model.json", model)
                write_json(package_root / "application/adaptive_gui_runtime/gui_contract.json", model["gui"])
                model_validation = validate_project_model(model)
            stage = "package_verification"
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
                job_id=job_key,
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
                    "For this retained unchanged trusted Linux Python distribution only, PASS 10 identified its selected console entry point and statically traced the bounded argparse surface, "
                    "reconciled authorized help, generated a shared-runtime GUI and adapter, supervised executions with live byte-limited streams and process-group cleanup, "
                    "classified bounded outputs without executing them, and ran capability-derived autonomous probes when authorized."
                ),
            }
            write_json(package_root / "verification/package_acceptance.json", acceptance)
            builder.finalize(package_root, package_zip)
            self._retain_final(job_key, model, model["gui"], benchmark_report, diagnostic_bundle)
            report = {
                "schema_version": CURRENT_EVIDENCE_SCHEMA,
                "pass_id": PASS_ID,
                "status": "PASS",
                "started_at_utc": started,
                "completed_at_utc": utc_now(),
                "job_id": job_key,
                "boundary": receipt.boundary,
                "intake": receipt.to_dict(),
                "identity": identity,
                "project_parser": project_spec.to_dict(),
                "model_validation": model_validation,
                "help_probe": help_report or {"status": "NOT_RUN"},
                "autonomous_probes": probe_report or {"status": "NOT_RUN"},
                "behavioral_challenger": behavioral_report or {"status": "NOT_RUN"},
                "behavioral_reconciliation": behavioral_reconciliation or {"status": "NOT_RUN"},
                "package_verification": package_verification,
                "benchmark": benchmark_report,
                "diagnostic_bundle": str(diagnostic_path),
                "package_zip": str(package_zip),
                "verified_claim": acceptance["verified_claim"],
                "not_claimed": [
                    "General Python or argparse support", "Automatic dependency installation or vendoring", "Semantically successful autonomous values for every CLI", "Nested or plugin-loaded subcommands",
                    "Hostile or untrusted target safety", "Kernel sandbox or network isolation", "Retained visual desktop usability verification",
                    "Windows or macOS support", "Release readiness",
                ],
            }
            write_json(evidence_path, report)
            return SynthesisResult(
                job_id=job_key,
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
            if allow_behavioral_challenger and behavioral_report is None:
                try:
                    behavioral_report = BehavioralDiscoveryProvider(BehavioralBudget(max_probes=50, max_depth=3, timeout_seconds=8.0, allow_safe_examples=False)).discover(safe_root, entry_point=entry_point)
                    write_json(behavioral_path, {"report": behavioral_report, "static_failure": {"stage": stage, "error": str(exc), "error_type": type(exc).__name__}, "promotion_allowed": False})
                except Exception as challenger_exc:
                    write_json(behavioral_path, {"status": "CHALLENGER_FAILED", "static_failure": {"stage": stage, "error": str(exc)}, "challenger_error": f"{type(challenger_exc).__name__}: {challenger_exc}", "promotion_allowed": False})
            disagreement = record_disagreement(
                self.project_root,
                job_id=job_key,
                source_name=receipt.source_name,
                source_tree_sha256=receipt.source_tree_sha256,
                stage=stage,
                error=exc,
                details=details,
            )
            write_json(evidence_path, {
                "schema_version": CURRENT_EVIDENCE_SCHEMA,
                "pass_id": PASS_ID,
                "status": "FAIL",
                "started_at_utc": started,
                "completed_at_utc": utc_now(),
                "job_id": job_key,
                "error_type": type(exc).__name__,
                "error": str(exc),
                "details": details,
                "counterexample": disagreement,
                "behavioral_challenger": behavioral_report or {"status": "NOT_RUN"},
                "truth": "Failure retained; no PASS 10 static or behavioral support claim is promoted for this job.",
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
        write_json(self.project_root / "04_PROGRAM_IDENTIFICATION/identification_reports" / f"{job_id}-pass10.json", identity)
        write_json(self.project_root / "05_DISCOVERY_ENGINE/discovery_reports" / f"{job_id}-pass10.json", parser)
        write_json(self.project_root / "06_FACT_SYSTEM/fact_store" / f"{job_id}-pass10.json", {"schema_version": 6, "facts": facts})
        write_json(self.project_root / "09_RULE_VALIDATION_AND_SELECTION/verified_rule_store" / f"{job_id}-pass11.json", {"schema_version": 8, "rules": rules})
        write_json(self.project_root / "12_CAPABILITY_MODEL/generated_models" / f"{job_id}-pass10.json", model)
        write_json(self.project_root / "15_ADAPTIVE_GUI_RUNTIME/generated_gui_contracts" / f"{job_id}-pass10.json", model["gui"])
        write_json(self.project_root / "14_EXECUTION_SUPERVISOR/runtime_policies" / f"{job_id}-pass10.json", model["runtime_policy"])
        write_json(self.project_root / "18_OUTPUT_INTERPRETATION/output_contracts" / f"{job_id}-pass10.json", model["output_interpretation"])
        if help_report is not None:
            write_json(self.project_root / "11_ORACLE_AND_VERIFICATION_ENGINE/verification_reports" / f"{job_id}-pass10-help.json", help_report)

    def _retain_final(self, job_id: str, model: dict[str, Any], gui: dict[str, Any], benchmark: dict[str, Any], diagnostics: dict[str, Any]) -> None:
        write_json(self.project_root / "12_CAPABILITY_MODEL/generated_models" / f"{job_id}-pass10.json", model)
        write_json(self.project_root / "15_ADAPTIVE_GUI_RUNTIME/generated_gui_contracts" / f"{job_id}-pass10.json", gui)
        write_json(self.project_root / "30_BENCHMARKS/results" / f"{job_id}-pass10.json", benchmark)
        write_json(self.project_root / "22_DIAGNOSTICS_AND_OBSERVABILITY/diagnostic_bundles" / f"{job_id}-pass10.json", diagnostics)
