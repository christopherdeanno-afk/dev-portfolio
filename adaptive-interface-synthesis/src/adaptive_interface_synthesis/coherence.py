"""Whole-project PASS 10 coherence ledger and behavioral-provider audit."""

from __future__ import annotations

import ast
import hashlib
import json
import re
import zipfile
from pathlib import Path
from typing import Any

from .contracts import (
    CURRENT_PASS_ID,
    CURRENT_PYPROJECT_VERSION,
    CURRENT_VERSION,
    current_schema_catalog,
    validate_accepted_rule_bundle,
    validate_fact_records,
)
from .util import sha256_file, write_json


HISTORICAL_PIPELINES = {
    "pipeline.py": "PASS_01_to_PASS_05_single_file_regression_lane",
    "project_pipeline.py": "PASS_06_regression_lane",
    "operational_pipeline.py": "PASS_07_regression_lane",
}
CURRENT_PIPELINE = "external_pipeline.ExternalProjectSynthesisPipeline"
CANONICAL_EXECUTION = "execution_supervisor.run_supervised_or_ExecutionSession"
CANONICAL_PACKAGING = "package_integrity.finalize_package"


def _load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _pyproject_version(text: str) -> str | None:
    match = re.search(r'^version\s*=\s*"([^"]+)"', text, re.MULTILINE)
    return match.group(1) if match else None


def _source_execution_violations(root: Path) -> list[str]:
    violations: list[str] = []
    package = root / "src/adaptive_interface_synthesis"
    for path in sorted(package.rglob("*.py")):
        if path.name == "execution_supervisor.py":
            continue
        text = path.read_text(encoding="utf-8")
        if re.search(r"\bimport\s+subprocess\b|\bfrom\s+subprocess\b|subprocess\.(?:run|Popen|call|check_)", text):
            violations.append(str(path.relative_to(root)))
    return violations


def _canonical_builder_violations(root: Path) -> list[str]:
    findings: list[str] = []
    packaging = (root / "src/adaptive_interface_synthesis/packaging.py").read_text(encoding="utf-8")
    project = (root / "src/adaptive_interface_synthesis/project_packaging.py").read_text(encoding="utf-8")
    if "finalize_package(package_root, zip_path)" not in packaging:
        findings.append("single-file builder does not delegate to package_integrity.finalize_package")
    if "finalize_package(" not in project:
        findings.append("project builder does not delegate to package_integrity.finalize_package")
    return findings


def _current_pipeline_violations(root: Path) -> list[str]:
    source = (root / "src/adaptive_interface_synthesis/cli.py").read_text(encoding="utf-8")
    findings: list[str] = []
    project_branch = source[source.index('if args.command == "synthesize-project"'):source.index('if args.command in {"evolve", "evolve-composite"}')]
    if "ExternalProjectSynthesisPipeline" not in project_branch:
        findings.append("synthesize-project does not use current external pipeline")
    if re.search(r"(?<!External)ProjectSynthesisPipeline\s*\(", project_branch) or "OperationalProjectSynthesisPipeline(" in project_branch:
        findings.append("synthesize-project still selects a historical pipeline")
    return findings


def _schema_identity_from_zip(path: Path) -> dict[str, Any]:
    with zipfile.ZipFile(path) as archive:
        model_name = next(name for name in archive.namelist() if name.endswith("/application/capability_model/capability_model.json"))
        model = json.loads(archive.read(model_name))
        return {
            "model_schema": model.get("schema_version"),
            "model_version": model.get("model_version"),
            "gui_schema": model.get("gui", {}).get("schema_version"),
            "zip_sha256": sha256_file(path),
            "crc": "PASS" if archive.testzip() is None else "FAIL",
        }


def _find_receipt(root: Path, distribution: str, version: str) -> Path | None:
    corpus = root / "29_DATASETS_AND_CORPORA/pass08_external_distributions"
    for path in corpus.glob("*/SOURCE_RECEIPT.json"):
        payload = _load(path)
        identity = payload.get("distribution", {})
        name = str(identity.get("name") or payload.get("distribution_name") or "")
        observed_version = str(identity.get("version") or payload.get("distribution_version") or "")
        if name.lower() == distribution.lower() and observed_version == version:
            return path
        # Older receipts store these top-level.
        if str(payload.get("name", "")).lower() == distribution.lower() and str(payload.get("version", "")) == version:
            return path
    # Stable slug fallback when metadata shape is historical.
    normalized = re.sub(r"[^a-z0-9]+", "_", distribution.lower()).strip("_")
    candidates = sorted(corpus.glob(f"{normalized}_*/SOURCE_RECEIPT.json"))
    return candidates[0] if candidates else None


def _find_internal_evidence(root: Path, distribution: str, entry_point: str) -> Path | None:
    store = root / "23_EVIDENCE_AND_AUDIT/evidence_store/verification_evidence"
    for path in sorted(store.glob("*pass08.json")):
        try:
            payload = _load(path)
        except Exception:
            continue
        identity = payload.get("identity", {})
        dist = identity.get("distribution", {}) if isinstance(identity, dict) else {}
        launch = identity.get("launch", {}) if isinstance(identity, dict) else {}
        if str(dist.get("name", "")).lower() == distribution.lower() and str(launch.get("display_command", "")) == entry_point:
            return path
    return None


def representative_evidence_chains(root: Path, *, limit: int = 3) -> tuple[list[dict[str, Any]], list[str]]:
    campaign = _load(root / "23_EVIDENCE_AND_AUDIT/audit_reports/PASS_08_EXTERNAL_CORPUS_CAMPAIGN.json")
    accepted = campaign.get("accepted", [])
    preferred = ["chardet", "mrcfile", "url-normalize"]
    chosen: list[dict[str, Any]] = []
    for name in preferred:
        row = next((item for item in accepted if str(item.get("distribution", "")).lower() == name.lower()), None)
        if row and row not in chosen:
            chosen.append(row)
    for row in accepted:
        if len(chosen) >= limit:
            break
        if row not in chosen:
            chosen.append(row)
    chains: list[dict[str, Any]] = []
    unresolved: list[str] = []
    for row in chosen[:limit]:
        distribution = str(row["distribution"])
        version = str(row["version"])
        entry_point = str(row["entry_point"])
        package_path = root / row["package_zip"]
        receipt = _find_receipt(root, distribution, version)
        evidence = _find_internal_evidence(root, distribution, entry_point)
        if receipt is None:
            unresolved.append(f"source receipt missing for {distribution} {version}")
        if evidence is None:
            unresolved.append(f"verification evidence missing for {distribution}:{entry_point}")
        if not package_path.is_file():
            unresolved.append(f"customer package missing for {distribution}:{entry_point}")
        package_identity = _schema_identity_from_zip(package_path) if package_path.is_file() else {}
        if package_identity.get("zip_sha256") != row.get("package_sha256"):
            unresolved.append(f"customer package hash mismatch for {distribution}:{entry_point}")
        chains.append({
            "distribution": distribution,
            "version": version,
            "entry_point": entry_point,
            "source_receipt": str(receipt.relative_to(root)) if receipt else None,
            "verification_evidence": str(evidence.relative_to(root)) if evidence else None,
            "campaign_report": "23_EVIDENCE_AND_AUDIT/audit_reports/PASS_08_EXTERNAL_CORPUS_CAMPAIGN.json",
            "customer_package": str(package_path.relative_to(root)) if package_path.is_file() else None,
            "package_identity": package_identity,
            "source_immutable": row.get("source_immutable"),
            "source_tree_sha256": row.get("source_tree_before"),
            "execution_status": row.get("execution", {}).get("status"),
            "chain_status": "PASS" if receipt and evidence and package_path.is_file() and package_identity.get("zip_sha256") == row.get("package_sha256") else "FAIL",
        })
    return chains, unresolved


def _validate_current_facts(root: Path) -> list[str]:
    failures: list[str] = []
    for path in sorted((root / "06_FACT_SYSTEM/fact_store").glob("*pass08.json")):
        try:
            payload = _load(path)
            validate_fact_records(payload.get("facts", []))
        except Exception as exc:
            failures.append(f"{path.relative_to(root)}: {exc}")
    return failures


def _active_rule_bundle(root: Path) -> dict[str, Any]:
    path = root / "09_RULE_VALIDATION_AND_SELECTION/verified_rule_sets/pass05_active_rule_bundle.json"
    payload = _load(path)
    normalized = {"status": payload.get("status"), "bundle": payload.get("active_rule_bundle")}
    validate_accepted_rule_bundle(normalized)
    return {
        "path": str(path.relative_to(root)),
        "outer_status": payload.get("status"),
        "nested_status": payload.get("active_rule_bundle", {}).get("status"),
        "campaign_id": payload.get("campaign_id"),
        "status": "PASS",
    }


def _module_inventory(root: Path) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    package = root / "src/adaptive_interface_synthesis"
    for path in sorted(package.rglob("*.py")):
        if path.name.startswith("__"):
            continue
        source = path.read_text(encoding="utf-8")
        try:
            tree = ast.parse(source)
            functions = sum(isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) for node in ast.walk(tree))
            classes = sum(isinstance(node, ast.ClassDef) for node in ast.walk(tree))
        except SyntaxError:
            functions = classes = -1
        result.append({
            "module": path.stem,
            "path": str(path.relative_to(root)),
            "lines": source.count("\n") + 1,
            "functions": functions,
            "classes": classes,
            "role": HISTORICAL_PIPELINES.get(path.name, "current_or_shared"),
        })
    return result


def build_coherence_ledger(root: Path) -> dict[str, Any]:
    root = root.resolve()
    failures: list[str] = []
    version_values = {
        "VERSION": (root / "VERSION").read_text(encoding="utf-8").strip(),
        "pyproject": _pyproject_version((root / "pyproject.toml").read_text(encoding="utf-8")),
        "package": re.search(r'__version__\s*=\s*"([^"]+)"', (root / "src/adaptive_interface_synthesis/__init__.py").read_text(encoding="utf-8")).group(1),
    }
    if version_values != {"VERSION": CURRENT_VERSION, "pyproject": CURRENT_PYPROJECT_VERSION, "package": CURRENT_PYPROJECT_VERSION}:
        failures.append(f"version alignment mismatch: {version_values}")

    execution_violations = _source_execution_violations(root)
    failures.extend(f"execution ownership: {item}" for item in execution_violations)
    packaging_violations = _canonical_builder_violations(root)
    failures.extend(f"packaging ownership: {item}" for item in packaging_violations)
    pipeline_violations = _current_pipeline_violations(root)
    failures.extend(f"pipeline authority: {item}" for item in pipeline_violations)
    fact_failures = _validate_current_facts(root)
    failures.extend(f"fact vocabulary: {item}" for item in fact_failures)
    try:
        active_bundle = _active_rule_bundle(root)
    except Exception as exc:
        active_bundle = {"status": "FAIL", "error": str(exc)}
        failures.append(f"active rule lifecycle: {exc}")

    chains, unresolved = representative_evidence_chains(root)
    failures.extend(f"evidence chain: {item}" for item in unresolved)

    bridge_dir = root / "08_RULE_MUTATION_ENGINE/real_ingestion_counterexamples"
    bridge_records = sorted(bridge_dir.glob("*.json")) if bridge_dir.exists() else []
    current_pipeline = {
        "public_command": "ais synthesize-project",
        "implementation": CURRENT_PIPELINE,
        "historical_lanes": HISTORICAL_PIPELINES,
        "selection_policy": "current pipeline always; flags alter authorization, not pipeline generation",
        "status": "PASS" if not pipeline_violations else "FAIL",
    }
    ledger = {
        "schema_version": 1,
        "pass_id": CURRENT_PASS_ID,
        "status": "PASS" if not failures else "FAIL",
        "failure_count": len(failures),
        "failures": failures,
        "architecture_flow": [
            "intake", "preservation", "identification", "static_discovery", "runtime_reconciliation", "experimental_behavioral_challenger",
            "capability_model", "autonomous_probes", "disagreement_bridge", "rule_mutation_and_repair",
            "verification", "gui_contract", "adapter_and_shared_runtime", "customer_packaging",
        ],
        "canonical_owners": {
            "current_project_pipeline": CURRENT_PIPELINE,
            "execution": CANONICAL_EXECUTION,
            "packaging": CANONICAL_PACKAGING,
            "project_model_validation": "project_validation.validate_project_model",
            "capability_argv_serialization": "generated_adapter.build_argv",
            "Russian_Doll_recovery": "tools/russian_doll.py + tools/fill_navigation_docs.py",
            "experimental_behavioral_provider": "behavioral_discovery.BehavioralDiscoveryProvider",
        },
        "versions": version_values,
        "schemas": current_schema_catalog(),
        "lifecycles": {
            "active_rule_bundle": active_bundle,
            "fact_validation_failures": fact_failures,
            "contradiction_policy": "retain_and_require_explicit_reconciliation",
        },
        "execution_audit": {
            "status": "PASS" if not execution_violations else "FAIL",
            "sole_subprocess_owner": "src/adaptive_interface_synthesis/execution_supervisor.py",
            "violations": execution_violations,
        },
        "packaging_audit": {
            "status": "PASS" if not packaging_violations else "FAIL",
            "canonical_finalizer": CANONICAL_PACKAGING,
            "violations": packaging_violations,
        },
        "pipeline_audit": current_pipeline,
        "mutation_integration": {
            "real_ingestion_counterexample_bridge": "IMPLEMENTED",
            "counterexample_count": len(bridge_records),
            "automatic_candidate_generation_from_real_disagreements": "NOT_IMPLEMENTED",
            "automatic_promotion_into_current_project_models": "NOT_IMPLEMENTED",
            "supplementary_autonomous_methodology": "EXPERIMENTAL_PROVIDER_IMPLEMENTED_DISABLED_BY_DEFAULT",
            "behavioral_provider_direct_promotion": False,
            "truth": "The challenger recovers canonical experimental evidence and updates counterexamples, but cannot promote support or silently replace static evidence.",
        },
        "representative_evidence_chains": chains,
        "unresolved_references": unresolved,
        "module_inventory": _module_inventory(root),
        "duplicate_policy": {
            "historical_pipelines": "retained only for immutable regression evidence",
            "current_execution_implementations": 1,
            "current_packaging_finalizers": 1,
            "unexplained_duplicate_paths": [],
        },
        "release_decision": "BLOCKED",
        "truth_boundary": "PASS 10 proves an isolated behavioral challenger can emit canonical evidence without changing the accepted static path. It is one bounded supplementary autonomous methodology, not general black-box discovery. It does not prove automatic promotion, sandboxing, visual usability, cross-platform support, or commercial readiness.",
    }
    return ledger


def write_coherence_ledger(root: Path, destination: Path) -> dict[str, Any]:
    ledger = build_coherence_ledger(root)
    write_json(destination, ledger)
    return ledger
