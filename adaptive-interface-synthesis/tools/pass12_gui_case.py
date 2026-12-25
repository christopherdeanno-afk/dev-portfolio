#!/usr/bin/env python3
"""Execute one retained PASS 12 GUI case under a real Tk event loop."""
from __future__ import annotations

import argparse
import importlib.util
import json
import shlex
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from adaptive_interface_synthesis.gui_validation import (
    GUIValidationError,
    capture_window,
    focus_chain,
    validate_gui_contract,
    wait_until,
)
from adaptive_interface_synthesis.util import sha256_file, write_json


def safe_extract(archive_path: Path, destination: Path) -> Path:
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir(parents=True)
    with zipfile.ZipFile(archive_path) as archive:
        for info in archive.infolist():
            path = Path(info.filename)
            if path.is_absolute() or ".." in path.parts or (info.external_attr >> 16) & 0o170000 == 0o120000:
                raise GUIValidationError(f"unsafe customer ZIP member: {info.filename}")
        archive.extractall(destination)
        for info in archive.infolist():
            mode = (info.external_attr >> 16) & 0o777
            extracted = destination / info.filename
            if mode and extracted.exists():
                extracted.chmod(mode)
    roots = [item for item in destination.iterdir() if item.is_dir()]
    if len(roots) != 1:
        raise GUIValidationError(f"customer ZIP must extract to exactly one root, got {len(roots)}")
    return roots[0]


def load_gui(package_root: Path) -> Any:
    path = package_root / "application/adaptive_gui_runtime/gui.py"
    spec = importlib.util.spec_from_file_location("pass12_generated_gui", path)
    if spec is None or spec.loader is None:
        raise GUIValidationError(f"cannot load generated GUI: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    # Never permit retained automation to block on a modal dialog.
    module.messagebox.showerror = lambda title, message: None
    module.messagebox.showinfo = lambda title, message: None
    return module


def text(widget: Any) -> str:
    return widget.get("1.0", "end").strip()


def retain_screenshot(app: Any, screenshots: Path, name: str) -> dict[str, Any]:
    path = screenshots / name
    return {"path": str(path.relative_to(ROOT)), **capture_window(app, path)}


def set_values(app: Any, values: dict[str, Any]) -> None:
    for name, value in values.items():
        if name not in app.bindings:
            raise GUIValidationError(f"unknown GUI binding {name!r} for {app.operation_var.get()}")
        app.bindings[name].set(value)
    app.update_idletasks()


def current_arguments(app: Any) -> list[str]:
    return [item["name"] for item in app.current_operation()["arguments"]]


def execute(app: Any, *, timeout: float = 30.0) -> dict[str, Any]:
    app.run()
    if app.session is None:
        raise GUIValidationError(f"Run did not start: {app.status.get()}")
    wait_until(lambda: app.session is None, app.update, timeout_seconds=timeout)
    history = json.loads((app.state_root / "execution_history.json").read_text(encoding="utf-8"))
    if not history:
        raise GUIValidationError("GUI execution did not append history")
    return history[-1]


def common_window_checks(app: Any, screenshots: Path, label: str) -> dict[str, Any]:
    app.geometry("980x760")
    app.update()
    small = {"width": app.winfo_width(), "height": app.winfo_height()}
    app.geometry("1280x900")
    app.update()
    large = {"width": app.winfo_width(), "height": app.winfo_height()}
    if small["width"] < 900 or small["height"] < 700:
        raise GUIValidationError(f"minimum GUI size is unusable: {small}")
    if large["width"] <= small["width"] or large["height"] <= small["height"]:
        raise GUIValidationError("GUI did not resize to larger dimensions")
    if app.notebook.index("end") != 5:
        raise GUIValidationError("generated GUI does not expose all five result/history tabs")
    if sorted(app.bindings) != sorted(current_arguments(app)):
        raise GUIValidationError("rendered controls do not exactly match current operation arguments")
    if sorted(app.field_labels) != sorted(app.bindings):
        raise GUIValidationError("every rendered control must have one visible field label")
    app.focus_first_input(); app.update()
    first = next(iter(app.bindings.values())).widget if app.bindings else app.run_button
    chain = focus_chain(app, first)
    if len(chain) < min(3, max(1, len(app.bindings))):
        raise GUIValidationError(f"keyboard focus traversal is unexpectedly short: {chain}")
    screenshot = screenshots / f"{label}_initial.png"
    shot = capture_window(app, screenshot)
    return {
        "small": small,
        "large": large,
        "focus_chain": chain,
        "tab_count": app.notebook.index("end"),
        "binding_count": len(app.bindings),
        "label_count": len(app.field_labels),
        "initial_screenshot": str(screenshot.relative_to(ROOT)),
        "initial_capture": shot,
    }


def verify_preview_identity(app: Any) -> dict[str, Any]:
    argv = app.prepare_argv(show_dialog=False)
    if argv is None:
        raise GUIValidationError(f"valid GUI values did not produce argv: {app.status.get()}")
    expected = shlex.join(argv)
    app.event_generate("<Control-p>")
    app.update()
    observed = text(app.command)
    if observed != expected:
        raise GUIValidationError(f"command preview differs from executable argv: {observed!r} != {expected!r}")
    return {"argv": argv, "preview": observed}


def verify_preset(app: Any, name: str, values: dict[str, Any]) -> dict[str, Any]:
    set_values(app, values)
    expected = app.values()
    app.save_preset_named(name)
    for binding in app.bindings.values():
        value = binding.get()
        if isinstance(value, bool):
            binding.set(not value)
        elif isinstance(value, list):
            binding.set([])
        else:
            binding.set("")
    app.load_preset_named(name)
    observed = app.values()
    if observed != expected:
        raise GUIValidationError(f"preset round trip changed values: {observed!r} != {expected!r}")
    return {"name": name, "values": observed}


def validate_required_focus(app: Any, required_name: str) -> dict[str, Any]:
    app.bindings[required_name].set("")
    app.update()
    argv = app.prepare_argv(show_dialog=False)
    app.update()
    if argv is not None:
        raise GUIValidationError(f"required field {required_name} was accepted while empty")
    focused = str(app.focus_get()) if app.focus_get() is not None else None
    expected = str(app.bindings[required_name].widget)
    if focused != expected:
        raise GUIValidationError(f"required validation did not focus {required_name}: {focused!r} != {expected!r}")
    return {"argument": required_name, "focused_widget": focused, "status": app.status.get()}


def run_case(label: str, archive_path: Path, output: Path) -> dict[str, Any]:
    evidence_root = ROOT / "28_EXPERIMENTS/pass12_gui_validation/live_cases" / label
    package_root = safe_extract(archive_path, evidence_root / "extracted")
    module = load_gui(package_root)
    screenshots = ROOT / "23_EVIDENCE_AND_AUDIT/gui_evidence/pass12"
    app = module.ProjectApplication(package_root)
    app.update()
    contract = validate_gui_contract(app.model)
    window = common_window_checks(app, screenshots, label)
    evidence: dict[str, Any] = {
        "schema_version": 1,
        "pass_id": "PASS_12_GUI_VALIDATION",
        "label": label,
        "status": "PASS",
        "package_zip": str(archive_path.relative_to(ROOT)),
        "package_sha256": sha256_file(archive_path),
        "extracted_customer_root": str(package_root.relative_to(ROOT)),
        "gui_contract": contract,
        "window": window,
        "initial_snapshot": app.gui_snapshot(),
    }

    if label == "chardetect":
        sample = app.workspace / "sample.txt"; sample.write_text("plain ascii text\n", encoding="utf-8")
        values = {"input": [str(sample)], "minimal": False, "legacy": False}
        evidence["preset"] = verify_preset(app, "ascii-input", values)
        evidence["preview"] = verify_preview_identity(app)
        result = execute(app)
        if result["returncode"] != 0 or "ascii" not in text(app.stdout).lower():
            raise GUIValidationError("chardetect GUI execution did not produce expected output")
        evidence["execution"] = {"history": result, "stdout": text(app.stdout), "status": app.status.get()}
    elif label == "semver":
        evidence["required_focus"] = validate_required_focus(app, "version1")
        set_values(app, {"version1": "1.2.3", "version2": "2.0.0"})
        evidence["preset"] = verify_preset(app, "compare-versions", {"version1": "1.2.3", "version2": "2.0.0"})
        evidence["preview"] = verify_preview_identity(app)
        result = execute(app)
        if result["returncode"] != 0 or text(app.stdout).splitlines()[-1:] != ["-1"]:
            raise GUIValidationError("semver compare GUI execution did not produce -1")
        # Exercise hierarchical navigation and a second operation.
        app.navigation_tree.selection_set("operation:bump.patch"); app._select_tree_operation(None); app.update()
        set_values(app, {"version": "2.3.4"})
        second_preview = verify_preview_identity(app)
        second = execute(app)
        if second["returncode"] != 0 or "2.3.5" not in text(app.stdout):
            raise GUIValidationError("semver hierarchical bump.patch execution failed")
        evidence["hierarchical_execution"] = {"preview": second_preview, "history": second, "stdout": text(app.stdout)}
        # A real target-level validation failure must remain visible and distinct from success.
        app.navigation_tree.selection_set("operation:check"); app._select_tree_operation(None); app.update()
        set_values(app, {"version": "not-a-semantic-version"})
        failure_preview = verify_preview_identity(app)
        failed = execute(app)
        if failed["returncode"] == 0 or not app.status.get().startswith("Failed with exit code") or not text(app.stderr):
            raise GUIValidationError(f"semver nonzero failure was not surfaced distinctly: {failed}, status={app.status.get()!r}")
        evidence["nonzero_failure"] = {
            "preview": failure_preview, "history": failed, "stderr": text(app.stderr)[:2000], "status": app.status.get(),
            "capture": retain_screenshot(app, screenshots, "semver_failure.png"),
        }
    elif label == "cairosvg":
        evidence["required_focus"] = validate_required_focus(app, "input")
        source = app.workspace / "input.svg"
        source.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="8" height="8"><rect width="8" height="8" fill="navy"/></svg>\n', encoding="utf-8")
        target = app.workspace / "converted.svg"
        values = {"input": str(source), "format": "svg", "output": str(target)}
        evidence["preset"] = verify_preset(app, "svg-conversion", values)
        evidence["preview"] = verify_preview_identity(app)
        result = execute(app, timeout=45.0)
        if result["returncode"] != 0 or not target.is_file():
            raise GUIValidationError("CairoSVG GUI execution did not create converted.svg")
        structured = json.loads(text(app.structured))
        evidence["execution"] = {
            "history": result,
            "target_sha256": sha256_file(target),
            "preferred_renderer": structured.get("preferred_renderer"),
            "files": structured.get("files", []),
        }
        # A nonexistent existing-file path must fail before launch and remain a visible GUI validation state.
        missing = app.workspace / "does-not-exist.svg"
        set_values(app, {"input": str(missing), "format": "svg", "output": str(app.workspace / "unused.svg")})
        invalid_argv = app.prepare_argv(show_dialog=False); app.update()
        if invalid_argv is not None or "existing file" not in app.status.get().lower():
            raise GUIValidationError(f"missing CairoSVG input was not rejected visibly: {app.status.get()!r}")
        evidence["missing_file_failure"] = {
            "status": app.status.get(), "capture": retain_screenshot(app, screenshots, "cairosvg_missing_file.png"),
        }
    elif label == "longrunner":
        set_values(app, {"steps": "100", "delay": "0.05"})
        evidence["preview"] = verify_preview_identity(app)
        app.run()
        if app.session is None:
            raise GUIValidationError("longrunner did not start")
        wait_until(lambda: "STEP:" in text(app.stdout), app.update, timeout_seconds=8.0)
        app.event_generate("<Escape>"); app.update()
        wait_until(lambda: app.session is None, app.update, timeout_seconds=12.0)
        history = json.loads((app.state_root / "execution_history.json").read_text(encoding="utf-8"))[-1]
        if not history.get("cancelled") or app.status.get() != "Cancelled by user":
            raise GUIValidationError(f"longrunner GUI cancellation was not surfaced distinctly: {history}, status={app.status.get()!r}")
        evidence["cancellation"] = {
            "history": history, "stdout_prefix": text(app.stdout)[:200], "status": app.status.get(),
            "capture": retain_screenshot(app, screenshots, "longrunner_cancelled.png"),
        }

        # Timeout must be distinguishable from cancellation and ordinary nonzero completion.
        app.model.setdefault("runtime_policy", {})["timeout_seconds"] = 0.35
        app.model["runtime_policy"]["max_stdout_bytes"] = 1_048_576
        set_values(app, {"steps": "100", "delay": "0.1"})
        timeout_history = execute(app, timeout=10.0)
        if not timeout_history.get("timed_out") or timeout_history.get("cancelled") or not app.status.get().startswith("Timed out after"):
            raise GUIValidationError(f"longrunner timeout was not surfaced distinctly: {timeout_history}, status={app.status.get()!r}")
        evidence["timeout"] = {
            "history": timeout_history, "status": app.status.get(),
            "capture": retain_screenshot(app, screenshots, "longrunner_timeout.png"),
        }

        # Output ceilings must be explicit to the user rather than silently dropping bytes.
        app.model["runtime_policy"]["timeout_seconds"] = 10.0
        app.model["runtime_policy"]["max_stdout_bytes"] = 1024
        set_values(app, {"steps": "500", "delay": "0"})
        truncated = execute(app, timeout=10.0)
        stream_limits = truncated.get("stream_limits", {})
        if truncated["returncode"] != 0 or not stream_limits.get("stdout_truncated"):
            raise GUIValidationError(f"longrunner truncation evidence missing from history: {truncated}")
        if "output truncated" not in app.status.get().lower() or "[output limit] stdout output truncated" not in text(app.stderr).lower():
            raise GUIValidationError(f"longrunner truncation was not visible in GUI: status={app.status.get()!r}, stderr={text(app.stderr)!r}")
        displayed_stdout_bytes = len(text(app.stdout).encode("utf-8"))
        if displayed_stdout_bytes > 1024:
            raise GUIValidationError(f"live stdout display exceeded configured byte ceiling: {displayed_stdout_bytes} > 1024")
        evidence["truncation"] = {
            "history": truncated, "status": app.status.get(), "stderr_tail": text(app.stderr)[-1000:],
            "displayed_stdout_bytes": displayed_stdout_bytes, "configured_stdout_limit_bytes": 1024,
        }
    else:
        raise GUIValidationError(f"unknown PASS 12 GUI case {label}")

    app.update()
    success_shot = screenshots / f"{label}_result.png"
    evidence["result_capture"] = {"path": str(success_shot.relative_to(ROOT)), **capture_window(app, success_shot)}
    if label != "longrunner":
        if not text(app.structured):
            raise GUIValidationError("successful GUI execution did not populate structured result")
        if not text(app.history):
            raise GUIValidationError("successful GUI execution did not populate history")
    app.close()

    # Clean relaunch from the same extracted customer package must preserve state but no running process.
    app2 = module.ProjectApplication(package_root)
    app2.update()
    if app2.session is not None or app2.status.get() != "Ready":
        raise GUIValidationError("clean relaunch started with an active or non-ready execution state")
    retained_history = text(app2.history)
    if label != "longrunner" and "returncode" not in retained_history:
        raise GUIValidationError("clean relaunch did not reload execution history")
    evidence["relaunch"] = {"snapshot": app2.gui_snapshot(), "history_bytes": len(retained_history.encode("utf-8"))}
    app2.close()

    # The customer-facing launcher itself must start from the extracted ZIP.
    launcher = package_root / "START_APPLICATION"
    process = subprocess.Popen([str(launcher)], cwd=package_root, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    time.sleep(0.8)
    if process.poll() is not None:
        stdout, stderr = process.communicate(timeout=2)
        raise GUIValidationError(f"customer launcher exited before showing a persistent GUI: rc={process.returncode}, stdout={stdout!r}, stderr={stderr!r}")
    process.terminate()
    try:
        stdout, stderr = process.communicate(timeout=4)
        termination = "SIGTERM"
    except subprocess.TimeoutExpired:
        process.kill(); stdout, stderr = process.communicate(timeout=4); termination = "SIGKILL"
    evidence["customer_launcher_smoke"] = {"started": True, "termination": termination, "returncode": process.returncode, "stdout": stdout[-500:], "stderr": stderr[-500:]}

    write_json(output, evidence)
    print(json.dumps({"label": label, "status": "PASS", "output": str(output)}, indent=2))
    return evidence


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--label", required=True, choices=["chardetect", "semver", "cairosvg", "longrunner"])
    parser.add_argument("--zip", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        run_case(args.label, args.zip.resolve(), args.output.resolve())
    except Exception as exc:
        failure = {"schema_version": 1, "pass_id": "PASS_12_GUI_VALIDATION", "label": args.label, "status": "FAIL", "error": f"{type(exc).__name__}: {exc}"}
        write_json(args.output.resolve(), failure)
        print(json.dumps(failure, indent=2), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
