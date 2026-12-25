#!/usr/bin/env python3
"""PASS 12 real GUI validation and usability-hardening advancement gate."""
from __future__ import annotations
import hashlib, importlib.util, json, py_compile, stat, sys, tempfile, zipfile
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports"
BUILD = AUDIT / "PASS_12_WRAPPER_BUILD.json"
CAMPAIGN = AUDIT / "PASS_12_GUI_VALIDATION_CAMPAIGN.json"
HOST = AUDIT / "PASS_12_HOST_DESKTOP_REQUIREMENT.json"
TEST_MATRIX = AUDIT / "PASS_12_TEST_MATRIX.json"
PACKAGE_ACCEPTANCE = AUDIT / "PASS_12_PACKAGE_ACCEPTANCE.json"
EXPECTED_TESTS = 258
CURRENT_VERSION = "0.12.0-dev12"
CURRENT_PYPROJECT_VERSION = "0.12.0.dev12"
PASS_ID = "PASS_12_GUI_VALIDATION"
CURRENT_SCHEMAS = {
    "project_capability_model": 9,
    "gui_contract": 8,
    "verified_rule_store": 9,
    "verification_evidence": 12,
    "project_gate": 12,
    "release_manifest": 9,
    "source_evidence_summary": 7,
}
RECOVERY_DOCS = {"START_HERE.md","BREADCRUMB.md","TODO_FINISH_ME.md","README.md","WORKFLOW.md","CHECKLIST.md","EVIDENCE_LOG.md","CHANGELOG.md","HANDOFF.md","REQUIREMENTS.md","IMPLEMENTATION_PLAN.md","QA_TEST_PLAN.md","RELEASE_GATE.md","INCIDENT_AND_ESCALATION.md","DESIGN_TO_DOC_ALIGNMENT.md","MASTER_INDEX.md","STATUS_DASHBOARD.md","FILE_TREE.md","FILE_TREE.txt","PROPAGATION_MANIFEST.md"}


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def check(condition: bool, message: str, failures: list[str]) -> None:
    if not condition:
        failures.append(message)

def load_tool(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def one_suffix(names: list[str], suffix: str) -> str:
    hits = [name for name in names if name.endswith(suffix)]
    if len(hits) != 1:
        raise ValueError(f"expected one {suffix}, got {hits}")
    return hits[0]

def zip_json(archive: zipfile.ZipFile, suffix: str) -> Any:
    return json.loads(archive.read(one_suffix(archive.namelist(), suffix)))

def inspect_package(path: Path, failures: list[str], expected_support: str) -> dict[str, Any]:
    row: dict[str, Any] = {"path": str(path.relative_to(ROOT)), "sha256": None, "file_count": 0}
    check(path.is_file(), f"missing package: {path}", failures)
    if not path.is_file():
        return row
    row["sha256"] = sha256(path)
    try:
        with zipfile.ZipFile(path) as archive:
            names = archive.namelist()
            files = [name for name in names if not name.endswith("/")]
            row["file_count"] = len(files)
            check(archive.testzip() is None, f"CRC failure: {path.name}", failures)
            check(all(not name.startswith("/") and ".." not in Path(name).parts for name in names), f"unsafe ZIP path: {path.name}", failures)
            model = zip_json(archive, "/application/capability_model/capability_model.json")
            manifest = zip_json(archive, "/verification/release_manifest.json")
            support = model.get("support_source", {}).get("kind")
            check((model.get("schema_version"), model.get("model_version"), model.get("gui", {}).get("schema_version")) == (9, CURRENT_VERSION, 8), f"model contract mismatch: {path.name}", failures)
            check(support == expected_support, f"support source mismatch: {path.name}: {support}", failures)
            check(manifest.get("schema_version") == 9 and manifest.get("pass_id") == PASS_ID and manifest.get("package_version") == CURRENT_VERSION, f"manifest mismatch: {path.name}", failures)
            check(manifest.get("reproducible_zip") is True and manifest.get("canonical_packaging_owner") == "package_integrity.finalize_package", f"packaging contract mismatch: {path.name}", failures)
            start = one_suffix(names, "/START_APPLICATION")
            info = archive.getinfo(start)
            check(bool((info.external_attr >> 16) & stat.S_IXUSR), f"launcher not executable in ZIP metadata: {path.name}", failures)
            forbidden = ["russian_doll", "project_gate", "pass12_test", "pass12_gui_cases", "__pycache__", ".pyc", "PROPAGATION_MANIFEST", "factory_state", "gui_evidence"]
            for name in files:
                check(not any(token.lower() in name.lower() for token in forbidden), f"internal material in {path.name}: {name}", failures)
            if expected_support == "RESTRICTED_BEHAVIORAL_SUPPORT":
                receipt = zip_json(archive, "/verification/BEHAVIORAL_SUPPORT_RECEIPT.json")
                check(receipt.get("status") == "ACCEPTED" and receipt.get("provider_direct_promotion_authority") is False, f"behavioral receipt mismatch: {path.name}", failures)
                check(model.get("behavioral_support", {}).get("status") == "ACCEPTED", f"accepted behavioral support absent: {path.name}", failures)
            row.update({"model_schema": model.get("schema_version"), "gui_schema": model.get("gui", {}).get("schema_version"), "support_source": support, "manifest_schema": manifest.get("schema_version")})
    except Exception as exc:
        failures.append(f"package unreadable {path.name}: {exc}")
    return row

def verify_source_receipt(label: str, failures: list[str]) -> dict[str, Any]:
    base = ROOT / "29_DATASETS_AND_CORPORA/pass08_external_distributions" / label
    receipt = load(base / "SOURCE_RECEIPT.json")
    payload = base / "payload"
    changed: list[str] = []
    writable: list[str] = []
    injected: list[str] = []
    for item in receipt.get("files", []):
        path = payload / item["path"]
        if not path.is_file() or sha256(path) != item["sha256"]:
            changed.append(item["path"])
        elif stat.S_IMODE(path.stat().st_mode) & 0o222:
            writable.append(item["path"])
    for path in payload.rglob("*"):
        if path.is_file() and path.name in RECOVERY_DOCS:
            injected.append(str(path.relative_to(ROOT)))
    check(not changed, f"foreign source changed {label}: {changed[:10]}", failures)
    check(not writable, f"foreign source writable {label}: {writable[:10]}", failures)
    check(not injected, f"Russian Doll entered foreign source {label}: {injected[:10]}", failures)
    return {"label": label, "file_count": len(receipt.get("files", [])), "tree_sha256": receipt.get("tree_sha256"), "changed": changed, "writable": writable, "injected_recovery": injected}

def historical_package_inventory(failures: list[str]) -> dict[str, dict[str, Any]]:
    rows: dict[str, dict[str, Any]] = {}
    coherence = load(ROOT / "00_PROJECT_CONTROL/coherence_ledger.json")
    for index, chain in enumerate(coherence.get("representative_evidence_chains", []), start=1):
        rel = chain.get("customer_package")
        expected = chain.get("package_identity", {}).get("zip_sha256")
        if not isinstance(rel, str) or not isinstance(expected, str):
            continue
        path = ROOT / rel
        actual = sha256(path) if path.is_file() else None
        check(actual == expected, f"historical PASS 08 package changed: {rel}", failures)
        rows[f"pass08_{index}"] = {"path": rel, "sha256": expected, "pass_id": "PASS_08_EXTERNAL_CORPUS_EXPANSION"}
    pass09 = load(AUDIT / "PASS_09_CLEAN_REBUILD.json")
    rel = pass09.get("retained_package")
    expected = pass09.get("retained_package_sha256")
    if isinstance(rel, str) and isinstance(expected, str):
        path = ROOT / rel
        actual = sha256(path) if path.is_file() else None
        check(actual == expected, f"historical PASS 09 package changed: {rel}", failures)
        rows["pass09_coherent_chardetect"] = {"path": rel, "sha256": expected, "pass_id": "PASS_09_WHOLE_PROJECT_COHERENCE"}
    return rows


def main() -> int:
    failures: list[str] = []

    source_files = sorted((ROOT / "src/adaptive_interface_synthesis").rglob("*.py"))
    tool_files = sorted((ROOT / "tools").glob("pass12_*.py")) + [ROOT / "tools/project_gate.py"]
    compile_errors: list[str] = []
    with tempfile.TemporaryDirectory(prefix="ais-pass12-compile-") as tmp:
        for index, path in enumerate(source_files + tool_files):
            try:
                py_compile.compile(str(path), cfile=str(Path(tmp) / f"{index}.pyc"), doraise=True)
            except Exception as exc:
                compile_errors.append(f"{path.relative_to(ROOT)}: {exc}")
    check(not compile_errors, "source compilation errors: " + "; ".join(compile_errors[:10]), failures)

    ignored_parts = {"pass08_external_distributions", "project_immutable_originals", "project_safe_copies", "factory_state", "generated_packages", "generated_previews", "live_cases"}
    json_files: list[Path] = []
    json_errors: list[str] = []
    for path in ROOT.rglob("*.json"):
        if any(part in ignored_parts for part in path.relative_to(ROOT).parts):
            continue
        json_files.append(path)
        try:
            load(path)
        except Exception as exc:
            json_errors.append(f"{path.relative_to(ROOT)}: {exc}")
    check(not json_errors, "JSON errors: " + "; ".join(json_errors[:10]), failures)

    check((ROOT / "VERSION").read_text().strip() == CURRENT_VERSION, "VERSION mismatch", failures)
    check(f'version = "{CURRENT_PYPROJECT_VERSION}"' in (ROOT / "pyproject.toml").read_text(), "pyproject version mismatch", failures)
    check(f'__version__ = "{CURRENT_PYPROJECT_VERSION}"' in (ROOT / "src/adaptive_interface_synthesis/__init__.py").read_text(), "package version mismatch", failures)
    catalog = load(ROOT / "12_CAPABILITY_MODEL/schema_catalog.json")
    check(catalog.get("pass_id") == PASS_ID and catalog.get("version") == CURRENT_VERSION and catalog.get("current") == CURRENT_SCHEMAS, "schema catalog mismatch", failures)
    check({"schema_version": 8, "model_version": "0.11.0-dev11", "gui_schema_version": 7} in catalog.get("historical_project_models", []), "PASS 11 historical schema missing", failures)

    build = load(BUILD)
    check(build.get("status") == "PASS" and build.get("wrapper_count") == 4 and build.get("representative_wrapper_count") == 3 and build.get("cancellation_fixture_count") == 1, "wrapper build inventory mismatch", failures)
    for row in build.get("wrappers", []):
        check(row.get("model_schema") == 9 and row.get("gui_schema") == 8 and row.get("gui_contract", {}).get("status") == "PASS", f"wrapper build contract mismatch: {row.get('label')}", failures)

    campaign = load(CAMPAIGN)
    summary = campaign.get("summary", {})
    expected_summary = {
        "customer_zip_gui_cases": 4, "portfolio_representative_cases": 3, "customer_launcher_smokes": 4,
        "live_target_executions": 8, "successful_target_executions": 5, "nonzero_failure_executions": 1,
        "timeout_executions": 1, "cancellation_executions": 1, "truncation_executions": 1,
        "gui_failure_states_exercised": 7, "cancellation_fixture_cases": 1, "preset_round_trips": 3,
        "screenshots": 12, "hierarchical_wrappers": 1, "dependency_bearing_wrappers": 1,
        "static_wrappers": 2, "restricted_behavioral_wrappers": 2,
    }
    check(campaign.get("status") == "PASS" and campaign.get("failure_count") == 0 and campaign.get("failures") == [], "GUI campaign not PASS", failures)
    for key, value in expected_summary.items():
        check(summary.get(key) == value, f"GUI campaign summary mismatch {key}: {summary.get(key)} != {value}", failures)
    check(len(campaign.get("cases", [])) == 4 and all(case.get("status") == "PASS" for case in campaign.get("cases", [])), "GUI case status mismatch", failures)
    for case in campaign.get("cases", []):
        check(case.get("gui_contract", {}).get("status") == "PASS", f"GUI contract failed: {case.get('label')}", failures)
        smoke = case.get("customer_launcher_smoke", {})
        check(smoke.get("started") is True and smoke.get("termination") == "SIGTERM", f"launcher smoke mismatch: {case.get('label')}", failures)
        check(case.get("relaunch", {}).get("snapshot", {}).get("status") == "Ready", f"relaunch mismatch: {case.get('label')}", failures)
        preview = case.get("preview", {})
        check(isinstance(preview.get("argv"), list) and preview.get("argv"), f"preview argv missing: {case.get('label')}", failures)
    screenshot_rows = campaign.get("screenshots", [])
    check(len(screenshot_rows) == 12, "screenshot count mismatch", failures)
    for row in screenshot_rows:
        path = ROOT / row["path"]
        check(path.is_file() and sha256(path) == row.get("sha256"), f"screenshot hash mismatch: {row.get('path')}", failures)
        check(row.get("width") == 1280 and row.get("height") == 900 and row.get("bytes", 0) > 10000, f"screenshot dimensions/size mismatch: {row.get('path')}", failures)

    host = load(HOST)
    check(host.get("automated_virtual_display_status") == "PASS", "virtual display host report mismatch", failures)
    check(host.get("real_gnome_visual_inspection") == "NOT_RUN" and host.get("formal_accessibility_audit") == "NOT_RUN" and host.get("customer_usability_study") == "NOT_RUN", "host truth boundary overstated", failures)

    tests = load(TEST_MATRIX)
    check(tests.get("status") == "PASS" and tests.get("observed_total") == EXPECTED_TESTS and tests.get("expected_total") == EXPECTED_TESTS and len(tests.get("batches", [])) == 13, "test matrix not 258/258 across 13 receipts", failures)
    tracked_inputs = tests.get("tracked_input_sha256", {})
    for path in ("tools/russian_doll.py", "tools/fill_navigation_docs.py", "russian_doll_config.json"):
        check(path in tracked_inputs, f"navigation input is absent from the immutable test ledger: {path}", failures)

    acceptance = load(PACKAGE_ACCEPTANCE)
    check(acceptance.get("status") == "PASS" and acceptance.get("wrapper_count") == 4 and acceptance.get("customer_zip_gui_cases") == 4, "package acceptance mismatch", failures)

    package_rows: dict[str, dict[str, Any]] = {}
    for row in build.get("wrappers", []):
        package_rows[row["label"]] = inspect_package(ROOT / row["package_zip"], failures, row["support_source"])
        check(package_rows[row["label"]].get("sha256") == row.get("package_sha256"), f"package hash mismatch: {row['label']}", failures)

    source_receipts = [verify_source_receipt("semver_3_0_4", failures), verify_source_receipt("cairosvg_2_8_2", failures), verify_source_receipt("chardet_5_2_0", failures)]

    template_source = (ROOT / "src/adaptive_interface_synthesis/project_templates.py").read_text(encoding="utf-8")
    check("running_operation_id" in template_source and "self.operation_var.get()" in template_source, "main-thread operation capture contract absent", failures)
    check("save_preset_named" in template_source and "load_preset_named" in template_source and "prepare_argv" in template_source, "PASS 12 reusable GUI hooks absent", failures)
    check("threading.Thread" in template_source, "GUI worker execution absent", failures)
    check("live_stream_limits" in template_source and "stream_limits" in template_source, "bounded live-stream presentation contract absent", failures)
    check("Timed out after" in template_source and "Cancelled by user" in template_source and "Failed with exit code" in template_source, "distinct GUI completion-state contract absent", failures)
    package_source = (ROOT / "src/adaptive_interface_synthesis/package_integrity.py").read_text(encoding="utf-8")
    check("remove_python_caches" in package_source, "cache hygiene helper absent", failures)

    root_breadcrumb = (ROOT / "BREADCRUMB.md").read_text(encoding="utf-8")
    gui_breadcrumb = (ROOT / "15_ADAPTIVE_GUI_RUNTIME/BREADCRUMB.md").read_text(encoding="utf-8")
    check("PASS 12" in root_breadcrumb and "Contemporaneous" in root_breadcrumb, "root PASS 12 breadcrumb missing", failures)
    check("PASS 12" in gui_breadcrumb and "Tk" in gui_breadcrumb, "GUI PASS 12 breadcrumb missing", failures)

    truth_files = ["PROJECT_TRUTH.md","CURRENT_STATUS.md","STATUS_DASHBOARD.md","REQUIREMENTS.md","SYSTEM_BOUNDARIES.md","DESIGN_TO_DOC_ALIGNMENT.md","README.md","HANDOFF.md","RELEASE_GATE.md"]
    for name in truth_files:
        text = (ROOT / name).read_text(encoding="utf-8")
        check("PASS 12" in text or "PASS_12" in text, f"current document stale: {name}", failures)
        check("BLOCKED" in text, f"release block absent: {name}", failures)
    check(load(ROOT / "00_PROJECT_CONTROL/current_pass.json").get("pass_id") == PASS_ID, "current pass mismatch", failures)
    check(load(ROOT / "00_PROJECT_CONTROL/project_state.json").get("release_decision") == "BLOCKED", "release state mismatch", failures)
    check("visual_gui_correctness" not in load(ROOT / "00_PROJECT_CONTROL/truth_register/verified_claims.json").get("claims", []), "overbroad GUI claim verified", failures)

    rd = load_tool("pass12_gate_rd", ROOT / "tools/russian_doll.py")
    nav = load_tool("pass12_gate_nav", ROOT / "tools/fill_navigation_docs.py")
    config = rd.load_config(ROOT)
    root_navigation = next(entry for entry in config.get("managed_folders", []) if entry.get("path") == ".")
    check("PASS 12" in root_navigation.get("purpose", "") and "Tk" in root_navigation.get("purpose", ""), "root Russian Doll purpose is stale", failures)
    unmanaged, missing, stale, auto = rd.report(ROOT, config)
    russian = {"managed_folders": len(config.get("managed_folders", [])), "unmanaged": unmanaged, "missing": missing, "stale": stale, "auto_purpose": auto}
    check(not unmanaged and not missing and not stale and not auto, "Russian Doll verification failed", failures)
    nav_rc = nav.check(ROOT)
    check(nav_rc == 0, "semantic navigation failed", failures)
    ignored = set(config.get("tree", {}).get("ignore_names", []))
    for name in ("pass08_external_distributions","project_immutable_originals","project_safe_copies","factory_state","generated_packages","generated_previews","pass12_gui_fixtures"):
        check(name in ignored, f"preservation ignore missing: {name}", failures)

    caches = [str(path.relative_to(ROOT)) for path in ROOT.rglob("*") if path.name == "__pycache__" or path.suffix in {".pyc", ".pyo"}]
    check(not caches, "workspace Python caches: " + ", ".join(caches[:20]), failures)

    historical_packages = historical_package_inventory(failures)

    report = {
        "schema_version": 12,
        "phase": "PASS_12_GUI_VALIDATION_GATE",
        "status": "PASS" if not failures else "FAIL",
        "failure_count": len(failures),
        "failures": failures,
        "version": CURRENT_VERSION,
        "release_decision": "BLOCKED",
        "source_compilation": {"status": "PASS" if not compile_errors else "FAIL", "source_file_count": len(source_files), "pass12_tool_count": len(tool_files)},
        "json_contracts": {"status": "PASS" if not json_errors else "FAIL", "file_count": len(json_files)},
        "test_matrix": {"status": tests.get("status"), "observed_total": tests.get("observed_total"), "batch_count": len(tests.get("batches", [])), "tracked_input_digest": tests.get("tracked_input_digest")},
        "wrapper_build": {"status": build.get("status"), "wrapper_count": build.get("wrapper_count")},
        "gui_campaign": {"status": campaign.get("status"), **summary, "screenshot_count": len(screenshot_rows)},
        "host_desktop_boundary": host,
        "packages": package_rows,
        "historical_packages": historical_packages,
        "external_source_preservation": source_receipts,
        "russian_doll": russian,
        "semantic_navigation": {"returncode": nav_rc},
        "truth_boundary": "This gate proves bounded operational Tk behavior for four retained customer packages under isolated Xvfb Linux displays. It does not prove real GNOME visual fidelity, formal accessibility compliance, broad customer usability, dependency portability, hostile-target safety, cross-platform support, or commercial release readiness.",
    }
    (ROOT / "00_PROJECT_CONTROL/project_gate_latest.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"PASS 12 GUI VALIDATION GATE: {report['status']}")
    print(f"Failures: {len(failures)}")
    print(f"Source modules: {len(source_files)}")
    print(f"JSON contracts: {len(json_files)}")
    print(f"Tests: {tests.get('observed_total')}/{EXPECTED_TESTS}")
    print(f"GUI cases: {summary.get('customer_zip_gui_cases')}/4")
    print(f"Managed folders: {russian['managed_folders']}")
    for failure in failures:
        print("-", failure)
    return 0 if not failures else 1

if __name__ == "__main__":
    raise SystemExit(main())
