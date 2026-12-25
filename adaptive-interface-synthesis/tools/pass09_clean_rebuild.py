#!/usr/bin/env python3
"""Rebuild a representative unchanged external project twice from empty factory roots."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "29_DATASETS_AND_CORPORA/pass08_external_distributions/chardet_5_2_0/payload"
REPORT = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/PASS_09_CLEAN_REBUILD.json"
RETAINED = ROOT / "24_PACKAGING_AND_EXPORT/generated_packages/PASS_09_coherent_chardetect-adaptive-wrapper.zip"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def run_cli(factory: Path, output: Path) -> tuple[dict[str, Any], subprocess.CompletedProcess[str]]:
    env = os.environ.copy()
    env.update({"PYTHONPATH": str(ROOT / "src"), "PYTHONDONTWRITEBYTECODE": "1"})
    command = [
        sys.executable, "-m", "adaptive_interface_synthesis", "synthesize-project", str(SOURCE),
        "--project-root", str(factory), "--output", str(output), "--probe-help",
    ]
    completed = subprocess.run(command, cwd=ROOT, env=env, text=True, capture_output=True, check=False, timeout=300)
    if completed.returncode != 0:
        raise RuntimeError(f"clean rebuild failed: {completed.stderr}\n{completed.stdout}")
    return json.loads(completed.stdout), completed


def load_module(path: Path):
    spec = importlib.util.spec_from_file_location("pass09_generated_adapter", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot import generated adapter: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def inspect_build(result: dict[str, Any], sample_file: Path) -> dict[str, Any]:
    package_root = Path(result["package_directory"])
    package_zip = Path(result["package_zip"])
    model_path = package_root / "application/capability_model/capability_model.json"
    adapter_path = package_root / "application/generated_adapter/adapter.py"
    launcher_path = package_root / "application/generated_adapter/entrypoint_launcher.py"
    project_root = package_root / "application/original_program"
    model = json.loads(model_path.read_text(encoding="utf-8"))
    adapter = load_module(adapter_path)
    values = {"input": [str(sample_file)], "minimal": False, "legacy": False}
    direct = adapter.build_argv(model, "root", values, project_root, launcher_path)
    values_path = package_root / "runtime_state/pass09_values.json"
    values_path.write_text(json.dumps(values, sort_keys=True), encoding="utf-8")
    command = [
        sys.executable, str(adapter_path), "--model", str(model_path), "--project-root", str(project_root),
        "--entrypoint-launcher", str(launcher_path), "--operation", "root", "--values-json", str(values_path),
        "--working-directory", str(package_root / "runtime_workspace"), "--build-only",
    ]
    env = os.environ.copy(); env["PYTHONDONTWRITEBYTECODE"] = "1"
    completed = subprocess.run(command, cwd=package_root, env=env, text=True, capture_output=True, check=False, timeout=60)
    if completed.returncode != 0:
        raise RuntimeError(f"build-only adapter failed: {completed.stderr}\n{completed.stdout}")
    emitted = json.loads(completed.stdout)["argv"]
    values_path.unlink(missing_ok=True)
    if direct != emitted:
        raise RuntimeError("preview/build-only argv diverges from direct adapter build_argv")
    with zipfile.ZipFile(package_zip) as archive:
        crc = archive.testzip()
        model_member = next(name for name in archive.namelist() if name.endswith("/application/capability_model/capability_model.json"))
        zipped_model = json.loads(archive.read(model_member))
    return {
        "package_root": str(package_root),
        "package_zip": str(package_zip),
        "zip_sha256": sha256(package_zip),
        "zip_size": package_zip.stat().st_size,
        "crc": "PASS" if crc is None else f"FAIL:{crc}",
        "model_schema": model["schema_version"],
        "model_version": model["model_version"],
        "gui_schema": model["gui"]["schema_version"],
        "coherence_contract": model.get("coherence_contract"),
        "preview_execution_argv_match": direct == emitted,
        "zipped_model_matches_workspace": zipped_model == model,
    }


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="ais-pass09-clean-rebuild-") as temp:
        base = Path(temp)
        sample = base / "sample.txt"
        sample.write_text("plain ascii sample\n", encoding="utf-8")
        first_result, first_cli = run_cli(base / "factory-one", base / "output-one")
        second_result, second_cli = run_cli(base / "factory-two", base / "output-two")
        first = inspect_build(first_result, sample)
        second = inspect_build(second_result, sample)
        first_zip = Path(first["package_zip"])
        second_zip = Path(second["package_zip"])
        byte_identical = first_zip.read_bytes() == second_zip.read_bytes()
        if not byte_identical:
            raise RuntimeError("clean rebuild customer ZIPs are not byte-for-byte identical")
        RETAINED.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(first_zip, RETAINED)
        report = {
            "schema_version": 1,
            "pass_id": "PASS_09_WHOLE_PROJECT_COHERENCE",
            "status": "PASS",
            "source": str(SOURCE.relative_to(ROOT)),
            "source_mutated": False,
            "factory_roots_started_empty": True,
            "documented_cli": "python -m adaptive_interface_synthesis synthesize-project SOURCE --project-root FACTORY --output OUTPUT --probe-help",
            "first": {key: value for key, value in first.items() if key not in {"package_root", "package_zip"}},
            "second": {key: value for key, value in second.items() if key not in {"package_root", "package_zip"}},
            "byte_for_byte_identical": byte_identical,
            "retained_package": str(RETAINED.relative_to(ROOT)),
            "retained_package_sha256": sha256(RETAINED),
            "cli_returncodes": [first_cli.returncode, second_cli.returncode],
            "truth_boundary": "This proves a clean deterministic rebuild for one retained unchanged chardet distribution using the current PASS 09 lane; it is not general reproducibility or portability.",
        }
        REPORT.parent.mkdir(parents=True, exist_ok=True)
        REPORT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
