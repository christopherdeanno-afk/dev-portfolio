#!/usr/bin/env python3
"""Run the retained PASS 08 unchanged external-distribution campaign."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parents[1]
SRC = PROJECT / "src"
sys.path.insert(0, str(SRC))

from adaptive_interface_synthesis.errors import AISError  # noqa: E402
from adaptive_interface_synthesis.external_pipeline import ExternalProjectSynthesisPipeline  # noqa: E402
from adaptive_interface_synthesis.util import write_json  # noqa: E402

PASS_ID = "PASS_08_EXTERNAL_CORPUS_EXPANSION"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def payload_tree_hash(payload: Path) -> str:
    rows=[]
    for path in sorted(payload.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts and path.suffix not in {".pyc", ".pyo"}:
            rows.append((path.relative_to(payload).as_posix(), path.stat().st_size, sha256(path)))
    h=hashlib.sha256()
    for name,size,digest in sorted(rows, key=lambda item: item[0]):
        h.update(name.encode()); h.update(b"\0"); h.update(digest.encode()); h.update(b"\0"); h.update(str(size).encode()); h.update(b"\0")
    return h.hexdigest()


def run_adapter(package: Path, values: dict[str, Any], workspace: Path, *, build_only: bool=False, timeout: float=20.0) -> tuple[int, dict[str, Any]]:
    values_path = workspace / "values.json"
    values_path.write_text(json.dumps(values, sort_keys=True), encoding="utf-8")
    argv = [
        sys.executable,
        str(package / "application/generated_adapter/adapter.py"),
        "--model", str(package / "application/capability_model/capability_model.json"),
        "--project-root", str(package / "application/original_program"),
        "--entrypoint-launcher", str(package / "application/generated_adapter/entrypoint_launcher.py"),
        "--operation", "root",
        "--values-json", str(values_path),
        "--working-directory", str(workspace),
        "--timeout", str(timeout),
    ]
    if build_only:
        argv.append("--build-only")
    env=dict(os.environ); env["PYTHONDONTWRITEBYTECODE"]="1"
    completed=subprocess.run(argv, text=True, capture_output=True, env=env, timeout=timeout+10)
    try:
        payload=json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Adapter did not return JSON: rc={completed.returncode} stdout={completed.stdout!r} stderr={completed.stderr!r}") from exc
    return completed.returncode, payload


def prepare_and_execute(name: str, entry_point: str, package: Path, base: Path) -> dict[str, Any]:
    workspace = base / f"execution-{name}-{entry_point}"
    if workspace.exists(): shutil.rmtree(workspace)
    workspace.mkdir(parents=True)
    values: dict[str, Any]
    expected: str | None = None
    mode="target_execution"
    if name == "chardet":
        sample=workspace/"plain.txt"; sample.write_text("Adaptive Interface Synthesis\n",encoding="ascii")
        values={"input":[str(sample)],"minimal":True}; expected="ascii"
    elif name == "idna":
        values={"domain":["bücher.de"]}; expected="xn--bcher-kva.de"
    elif name == "Unidecode":
        values={"text":"Český Krumlov"}; expected="Cesky Krumlov"
    elif name == "url-normalize":
        values={"url":"example.com/a"}; expected="https://example.com/a"
    elif name == "Send2Trash":
        sample=workspace/"do-not-delete.txt"; sample.write_text("build only",encoding="utf-8")
        values={"files":[str(sample)],"verbose":True}; mode="build_only"
    elif name == "websockets":
        values={"version":True}; expected="websockets"
    elif name == "markdown-it-py":
        sample=workspace/"sample.md"; sample.write_text("# Hello\n",encoding="utf-8")
        values={"filenames":[str(sample)]}; expected="<h1>Hello</h1>"
    elif name == "mrcfile":
        sample=workspace/"sample.mrc"
        import mrcfile
        import numpy as np
        with mrcfile.new(sample, overwrite=True) as handle:
            handle.set_data(np.zeros((2,2,2),dtype=np.float32))
        values={"filename":[str(sample)]}
        expected="MRC header" if entry_point=="mrcfile-header" else None
    else:
        raise AssertionError(name)
    rc,result=run_adapter(package,values,workspace,build_only=(mode=="build_only"))
    stdout=str(result.get("stdout", "")) if not result.get("build_only") else ""
    if mode=="build_only":
        passed=rc==0 and result.get("build_only") is True and str(sample) in result.get("argv",[])
    elif name=="mrcfile" and entry_point=="mrcfile-validate":
        passed=rc==0 and result.get("returncode")==0
    else:
        passed=rc==0 and result.get("returncode")==0 and (expected is None or expected.lower() in stdout.lower())
    return {
        "status":"PASS" if passed else "FAIL",
        "mode":mode,
        "adapter_exit":rc,
        "target_returncode":result.get("returncode"),
        "expected_token":expected,
        "stdout_sha256":hashlib.sha256(stdout.encode()).hexdigest(),
        "stdout_preview":stdout[:240],
        "workspace_changes":result.get("workspace_changes",{}),
        "build_argv":result.get("argv") if mode=="build_only" else None,
    }


def main() -> int:
    parser=argparse.ArgumentParser()
    parser.add_argument("--manifest",type=Path,default=PROJECT/"29_DATASETS_AND_CORPORA/pass08_external_distributions/CORPUS_MANIFEST.json")
    parser.add_argument("--work",type=Path,default=PROJECT/".evidence-work/pass08_external_campaign")
    parser.add_argument("--report",type=Path,default=PROJECT/"23_EVIDENCE_AND_AUDIT/audit_reports/PASS_08_EXTERNAL_CORPUS_CAMPAIGN.json")
    args=parser.parse_args()
    manifest=json.loads(args.manifest.read_text(encoding="utf-8"))
    if args.work.exists(): shutil.rmtree(args.work)
    args.work.mkdir(parents=True)
    builds=args.work/"builds"; builds.mkdir()
    pipeline=ExternalProjectSynthesisPipeline(PROJECT)
    results=[]
    accepted=[]
    rejected=[]
    executions=[]
    for item in manifest["distributions"]:
        source=Path(item["path"])
        name=item["name"]
        receipt=json.loads((source.parent/"SOURCE_RECEIPT.json").read_text(encoding="utf-8"))
        before=payload_tree_hash(source)
        entry_points=[entry["name"] for entry in item["console_entry_points"]]
        attempts=[None] if len(entry_points)==1 else [None,*entry_points]
        for requested in attempts:
            label=requested or (entry_points[0] if len(entry_points)==1 else "UNSELECTED")
            row={"distribution":name,"version":item["version"],"entry_point":label,"explicit_selection":requested is not None}
            try:
                run_auto=False
                synthesis=pipeline.run(source,builds,entry_point=requested,allow_help_probe=(name != "websockets"),allow_autonomous_probe=run_auto,require_autonomous_target_success=False)
                package=Path(synthesis.package_directory)
                execution=prepare_and_execute(name,label,package,args.work)
                if execution["status"] != "PASS":
                    raise RuntimeError(f"retained useful execution failed: {execution}")
                zip_path=Path(synthesis.package_zip)
                retained_name=f"PASS_08_{name}_{label}-adaptive-wrapper.zip".replace("/","_")
                retained=PROJECT/"24_PACKAGING_AND_EXPORT/generated_packages"/retained_name
                shutil.copyfile(zip_path,retained)
                row.update({"status":"ACCEPTED","package_zip":str(retained.relative_to(PROJECT)),"package_sha256":sha256(retained),"execution":execution})
                accepted.append(row); executions.append(execution)
            except Exception as exc:
                details=exc.details if isinstance(exc,AISError) else {}
                row.update({"status":"REJECTED","error_type":type(exc).__name__,"error":str(exc),"details":details})
                rejected.append(row)
            after=payload_tree_hash(source)
            row["source_tree_before"]=before; row["source_tree_after"]=after; row["source_immutable"]=before==after==receipt["tree_sha256"]
            if not row["source_immutable"]:
                raise RuntimeError(f"foreign source changed: {name}")
            results.append(row)
    categories={}
    for row in rejected:
        key=row["error"]
        categories[key]=categories.get(key,0)+1
    report={
        "schema_version":1,
        "pass_id":PASS_ID,
        "status":"PASS" if all(r["source_immutable"] for r in results) and all(r["execution"]["status"]=="PASS" for r in accepted) else "FAIL",
        "external_distribution_count":manifest["distribution_count"],
        "entry_point_attempt_count":len(results),
        "accepted_wrapper_count":len(accepted),
        "rejected_attempt_count":len(rejected),
        "useful_execution_count":sum(1 for r in accepted if r["execution"]["mode"]=="target_execution"),
        "safe_build_only_count":sum(1 for r in accepted if r["execution"]["mode"]=="build_only"),
        "accepted":accepted,
        "rejected":rejected,
        "rejection_categories":categories,
        "results":results,
        "truth":"Every target payload remained byte-identical. Accepted wrappers used the shared generated runtime; rejected targets received bounded reasons. No target-specific adapter was authored.",
        "not_claimed":["General Python or argparse support","Automatic dependency installation","Nested subcommands","Custom parser subclasses","Arbitrary dynamic choices","Hostile-target safety","Visual GUI certification","Release readiness"],
    }
    canonical=json.dumps({k:v for k,v in report.items() if k!="campaign_digest"},sort_keys=True,separators=(",",":"))
    report["campaign_digest"]=hashlib.sha256(canonical.encode()).hexdigest()
    write_json(args.report,report)
    print(json.dumps({k:report[k] for k in ("status","external_distribution_count","entry_point_attempt_count","accepted_wrapper_count","rejected_attempt_count","useful_execution_count","safe_build_only_count","campaign_digest")},indent=2,sort_keys=True))
    return 0 if report["status"]=="PASS" else 1

if __name__=="__main__":
    raise SystemExit(main())
