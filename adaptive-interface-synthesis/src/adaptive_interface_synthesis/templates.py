"""Source templates emitted into generated customer wrappers."""

from __future__ import annotations

from textwrap import dedent


ADAPTER_SOURCE = dedent(r'''
    #!/usr/bin/env python3
    """Generated deterministic adapter. It validates relationships and never invokes a shell."""

    from __future__ import annotations

    import argparse
    import json
    import sys
    from pathlib import Path
    from typing import Any

    RUNTIME_ROOT = Path(__file__).resolve().parents[1] / "runtime"
    sys.path.insert(0, str(RUNTIME_ROOT))
    from execution_supervisor import ExecutionPolicy, run_supervised


    class AdapterInputError(ValueError):
        pass


    def load_model(path: Path) -> dict[str, Any]:
        return json.loads(path.read_text(encoding="utf-8"))


    def _missing(value: Any) -> bool:
        return value is None or value == "" or value == []


    def _as_sequence(value: Any) -> list[Any]:
        if isinstance(value, list):
            return value
        if isinstance(value, tuple):
            return list(value)
        if isinstance(value, str):
            return [item.strip() for item in value.replace("\n", ",").split(",") if item.strip()]
        return [value]


    def _coerce_native(argument: dict[str, Any], value: Any) -> Any:
        kind = argument["value_type"]
        name = argument["name"]
        try:
            if kind == "integer":
                converted: Any = int(value)
            elif kind == "number":
                converted = float(value)
            elif kind in {"string", "path"}:
                converted = str(value)
            elif kind == "boolean":
                converted = bool(value)
            else:
                raise AdapterInputError(f"Unsupported scalar type for {name}: {kind}")
        except (TypeError, ValueError) as exc:
            raise AdapterInputError(f"Invalid {kind} value for {name}: {value!r}") from exc
        choices = argument.get("choices")
        if choices is not None and converted not in choices and str(converted) not in {str(item) for item in choices}:
            raise AdapterInputError(f"Value for {name} must be one of {choices!r}")
        return converted


    def _coerce_scalar(argument: dict[str, Any], value: Any) -> str:
        return str(_coerce_native(argument, value))


    def _normalized_equal(argument: dict[str, Any], left: Any, right: Any) -> bool:
        if left is None or right is None:
            return left is right
        try:
            if argument.get("nargs") in {"*", "+"} or isinstance(argument.get("nargs"), int):
                left_values = [_coerce_native(argument, item) for item in _as_sequence(left)]
                right_values = [_coerce_native(argument, item) for item in _as_sequence(right)]
                return left_values == right_values
            return _coerce_native(argument, left) == _coerce_native(argument, right)
        except AdapterInputError:
            return False


    def _emission_flag(argument: dict[str, Any]) -> str:
        long_flags = [flag for flag in argument["flags"] if flag.startswith("--")]
        return long_flags[0] if long_flags else argument["flags"][0]


    def _is_active(argument: dict[str, Any], values: dict[str, Any]) -> bool:
        name = argument["name"]
        supplied = values[name] if name in values else argument.get("default")
        action = argument["action"]
        if action == "store_true":
            return bool(supplied)
        if action == "store_false":
            return supplied is False
        if action == "count":
            try:
                return int(supplied or 0) > 0
            except (TypeError, ValueError) as exc:
                raise AdapterInputError(f"Invalid count for {name}: {supplied!r}") from exc
        if action == "append":
            return bool(_as_sequence(supplied)) and not _missing(supplied)
        if _missing(supplied):
            return False
        default = argument.get("default")
        if not argument.get("required") and default is not None and _normalized_equal(argument, supplied, default):
            return False
        return True


    def validate_verified_rule_bundle(model: dict[str, Any]) -> None:
        bundle = model.get("verified_rule_bundle")
        if bundle is None:
            return
        if not isinstance(bundle, dict) or bundle.get("status") != "ACCEPTED":
            raise AdapterInputError("Embedded verified rule bundle must have ACCEPTED status")
        policy = bundle.get("policy")
        required = {
            "optional_flag_policy": "preserve",
            "boolean_policy": "preserve",
            "choice_policy": "preserve",
            "fixed_nargs_policy": "preserve",
            "mutex_policy": "enforce",
            "ordering_policy": "preserve",
            "append_policy": "repeat_flag",
            "path_policy": "preserve",
            "invalid_probe_guard": "required",
            "metamorphic_guard": "required",
            "promotion_guard": "training_challenge_holdout_regression_transaction_v2",
        }
        if not isinstance(policy, dict):
            raise AdapterInputError("Embedded verified rule bundle policy must be an object")
        mismatches = {key: {"expected": value, "observed": policy.get(key)} for key, value in required.items() if policy.get(key) != value}
        if mismatches:
            raise AdapterInputError(f"Embedded verified rule bundle violates runtime policy: {mismatches}")


    def validate_relationships(model: dict[str, Any], values: dict[str, Any]) -> None:
        operation = model["operations"][0]
        arguments = {argument["name"]: argument for argument in operation["arguments"]}
        for relationship in operation.get("relationships", []):
            if relationship.get("kind") != "mutually_exclusive":
                raise AdapterInputError(f"Unsupported relationship kind: {relationship.get('kind')!r}")
            active = [name for name in relationship["member_names"] if _is_active(arguments[name], values)]
            if len(active) > 1:
                raise AdapterInputError(
                    f"Arguments are mutually exclusive: {', '.join(relationship['member_names'])}; active: {', '.join(active)}"
                )
            if relationship.get("required") and len(active) != 1:
                raise AdapterInputError(f"Choose exactly one of: {', '.join(relationship['member_names'])}")


    def build_argv(model: dict[str, Any], values: dict[str, Any], program: Path) -> list[str]:
        if not isinstance(values, dict):
            raise AdapterInputError("Values must be a JSON object")
        operation = model["operations"][0]
        validate_verified_rule_bundle(model)
        validate_relationships(model, values)
        argv = [sys.executable, str(program)]
        for argument in operation["arguments"]:
            name = argument["name"]
            provided = name in values
            supplied = values[name] if provided else argument.get("default")
            action = argument["action"]
            positional = argument["positional"]
            required = argument["required"]
            nargs = argument.get("nargs")
            flag = _emission_flag(argument)

            if required and not positional and (not provided or _missing(supplied)):
                raise AdapterInputError(f"Missing required argument: {name}")

            if action == "store_true":
                if bool(supplied):
                    argv.append(flag)
                continue
            if action == "store_false":
                if supplied is False:
                    argv.append(flag)
                continue
            if action == "count":
                try:
                    count = 0 if _missing(supplied) else int(supplied)
                except (TypeError, ValueError) as exc:
                    raise AdapterInputError(f"Invalid count for {name}: {supplied!r}") from exc
                if count < 0 or count > 100:
                    raise AdapterInputError(f"Count for {name} must be between 0 and 100")
                argv.extend([flag] * count)
                continue
            if action == "append":
                if _missing(supplied):
                    if required:
                        raise AdapterInputError(f"Missing required argument: {name}")
                    continue
                items = [_coerce_scalar(argument, item) for item in _as_sequence(supplied)]
                if not items and required:
                    raise AdapterInputError(f"Missing required argument: {name}")
                for item in items:
                    argv.extend([flag, item])
                continue

            if _missing(supplied):
                if required:
                    raise AdapterInputError(f"Missing required argument: {name}")
                continue

            default = argument.get("default")
            if not required and default is not None and _normalized_equal(argument, supplied, default):
                continue

            multiple = nargs in {"*", "+"} or isinstance(nargs, int)
            raw_items = _as_sequence(supplied) if multiple else [supplied]
            if nargs == "+" and not raw_items:
                raise AdapterInputError(f"Argument {name} requires at least one value")
            if isinstance(nargs, int) and len(raw_items) != nargs:
                raise AdapterInputError(f"Argument {name} requires exactly {nargs} values")
            items = [_coerce_scalar(argument, item) for item in raw_items]
            if positional:
                argv.extend(items)
            else:
                argv.append(flag)
                argv.extend(items)
        return argv


    def run_program(model: dict[str, Any], values: dict[str, Any], program: Path, timeout: float) -> dict[str, Any]:
        argv = build_argv(model, values, program)
        # The shared supervisor is the sole execution owner and enforces shell=False.
        return run_supervised(
            argv,
            cwd=program.parent,
            env=dict(__import__("os").environ),
            policy=ExecutionPolicy(
                timeout_seconds=timeout,
                max_stdout_bytes=1_048_576,
                max_stderr_bytes=1_048_576,
            ),
            workspace_root=program.parent,
        )


    def build_parser() -> argparse.ArgumentParser:
        parser = argparse.ArgumentParser(description="Execute a generated adapter from JSON values.")
        parser.add_argument("--model", type=Path, required=True)
        parser.add_argument("--program", type=Path, required=True)
        parser.add_argument("--values-json", type=Path, required=True)
        parser.add_argument("--timeout", type=float, default=300.0)
        parser.add_argument("--build-only", action="store_true", help="Validate values and print argv without executing the target")
        return parser


    def main() -> int:
        args = build_parser().parse_args()
        try:
            model = load_model(args.model)
            values = json.loads(args.values_json.read_text(encoding="utf-8"))
            if args.build_only:
                result = {"argv": build_argv(model, values, args.program), "build_only": True}
            else:
                result = run_program(model, values, args.program, args.timeout)
        except (OSError, json.JSONDecodeError, AdapterInputError) as exc:
            print(json.dumps({"adapter_error": f"{type(exc).__name__}: {exc}"}, sort_keys=True))
            return 2
        print(json.dumps(result, indent=2, sort_keys=True))
        if result.get("build_only"):
            return 0
        if result["timed_out"]:
            return 124
        return 0 if result["returncode"] == 0 else int(result["returncode"] or 1)


    if __name__ == "__main__":
        raise SystemExit(main())
''').lstrip()


GUI_SOURCE = dedent(r'''
    #!/usr/bin/env python3
    """Generated tkinter interface driven only by the capability and GUI contracts."""

    from __future__ import annotations

    import importlib.util
    import json
    import os
    import queue
    import shlex
    import sys
    import threading
    import tkinter as tk
    from pathlib import Path
    from tkinter import filedialog, messagebox, ttk
    from typing import Any

    RUNTIME_ROOT = Path(__file__).resolve().parents[1] / "runtime"
    sys.path.insert(0, str(RUNTIME_ROOT))
    from execution_supervisor import ExecutionPolicy, ExecutionSession


    def _load_adapter(path: Path) -> Any:
        spec = importlib.util.spec_from_file_location("generated_adapter", path)
        if spec is None or spec.loader is None:
            raise RuntimeError(f"Unable to load generated adapter: {path}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module


    class GeneratedApplication(tk.Tk):
        def __init__(self, model_path: Path, program_path: Path, adapter_path: Path) -> None:
            super().__init__()
            self.model = json.loads(model_path.read_text(encoding="utf-8"))
            self.program_path = program_path
            self.adapter = _load_adapter(adapter_path)
            self.variables: dict[str, tk.Variable] = {}
            self.widgets: dict[str, tk.Widget] = {}
            self.events: queue.Queue[tuple[str, Any]] = queue.Queue()
            self.session: ExecutionSession | None = None
            self.title(self.model["program"]["display_name"])
            self.minsize(820, 680)
            self.protocol("WM_DELETE_WINDOW", self._close)
            self._build()
            self.after(100, self._poll_events)

        def _build(self) -> None:
            outer = ttk.Frame(self, padding=12)
            outer.pack(fill="both", expand=True)
            operation = self.model["operations"][0]
            ttk.Label(outer, text=operation["display_name"], font=("TkDefaultFont", 16, "bold")).pack(anchor="w")
            ttk.Label(outer, text=operation.get("description", ""), wraplength=780).pack(anchor="w", pady=(2, 12))

            form_container = ttk.Frame(outer)
            form_container.pack(fill="both", expand=True)
            canvas = tk.Canvas(form_container, highlightthickness=0)
            scrollbar = ttk.Scrollbar(form_container, orient="vertical", command=canvas.yview)
            form = ttk.Frame(canvas)
            form.bind("<Configure>", lambda _event: canvas.configure(scrollregion=canvas.bbox("all")))
            canvas.create_window((0, 0), window=form, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")

            arguments = {argument["name"]: argument for argument in operation["arguments"]}
            relationships_by_section: dict[str, list[dict[str, Any]]] = {}
            for relationship in operation.get("relationships", []):
                relationships_by_section.setdefault(relationship["section_id"], []).append(relationship)

            for section_index, section in enumerate(self.model["gui"]["sections"]):
                frame = ttk.LabelFrame(form, text=section["title"], padding=10)
                frame.grid(row=section_index, column=0, sticky="ew", pady=(0, 10))
                form.columnconfigure(0, weight=1)
                if section.get("description"):
                    ttk.Label(frame, text=section["description"], wraplength=700).grid(row=0, column=0, columnspan=2, sticky="w")
                    row_offset = 1
                else:
                    row_offset = 0
                for relation_index, relationship in enumerate(relationships_by_section.get(section["section_id"], [])):
                    ttk.Label(frame, text=relationship["user_message"], wraplength=700).grid(
                        row=row_offset + relation_index, column=0, columnspan=2, sticky="w", pady=(0, 4)
                    )
                row_offset += len(relationships_by_section.get(section["section_id"], []))
                for local_row, name in enumerate(section["argument_names"]):
                    self._add_control(frame, row_offset + local_row * 2, arguments[name])

            controls = ttk.Frame(outer)
            controls.pack(fill="x", pady=(12, 6))
            self.run_button = ttk.Button(controls, text="Run", command=self._run)
            self.run_button.pack(side="left")
            self.cancel_button = ttk.Button(controls, text="Cancel", command=self._cancel, state="disabled")
            self.cancel_button.pack(side="left", padx=6)
            ttk.Button(controls, text="Preview command", command=self._preview).pack(side="left")
            self.status = tk.StringVar(value="Ready")
            ttk.Label(controls, textvariable=self.status).pack(side="right")

            ttk.Label(outer, text="Command preview").pack(anchor="w")
            self.command_text = tk.Text(outer, height=3, wrap="word")
            self.command_text.pack(fill="x")
            self.command_text.configure(state="disabled")

            notebook = ttk.Notebook(outer)
            notebook.pack(fill="both", expand=True, pady=(8, 0))
            self.stdout_text = tk.Text(notebook, wrap="word")
            self.stderr_text = tk.Text(notebook, wrap="word")
            notebook.add(self.stdout_text, text="Standard output")
            notebook.add(self.stderr_text, text="Standard error")

        def _add_control(self, parent: ttk.Frame, row: int, argument: dict[str, Any]) -> None:
            name = argument["name"]
            label = argument.get("metavar") or name.replace("_", " ").title()
            if argument.get("required") or self._relationship_required(name):
                label += " *"
            ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", padx=(0, 10), pady=(4, 0))
            control = argument["control"]
            default = argument.get("default")
            if control == "checkbox":
                variable: tk.Variable = tk.BooleanVar(value=bool(default))
                widget: tk.Widget = ttk.Checkbutton(parent, variable=variable)
            elif control == "choice_select":
                variable = tk.StringVar(value="" if default is None else str(default))
                widget = ttk.Combobox(parent, textvariable=variable, values=[str(item) for item in argument["choices"]], state="readonly")
            elif control == "integer_spinner":
                variable = tk.IntVar(value=int(default or 0))
                widget = ttk.Spinbox(parent, from_=0, to=100, textvariable=variable)
            else:
                if isinstance(default, list):
                    default_text = ", ".join(str(item) for item in default)
                else:
                    default_text = "" if default is None else str(default)
                variable = tk.StringVar(value=default_text)
                holder = ttk.Frame(parent)
                entry = ttk.Entry(holder, textvariable=variable, width=60)
                entry.pack(side="left", fill="x", expand=True)
                if control == "file_path":
                    ttk.Button(holder, text="Browse", command=lambda v=variable: self._browse(v)).pack(side="left", padx=(6, 0))
                widget = holder
            widget.grid(row=row, column=1, sticky="ew", pady=(4, 0))
            parent.columnconfigure(1, weight=1)
            help_text = argument.get("help") or ""
            if help_text:
                ttk.Label(parent, text=help_text, wraplength=620).grid(row=row + 1, column=1, sticky="w", pady=(0, 4))
            self.variables[name] = variable
            self.widgets[name] = widget

        def _relationship_required(self, name: str) -> bool:
            for relationship in self.model["operations"][0].get("relationships", []):
                if relationship.get("required") and name in relationship.get("member_names", []):
                    return True
            return False

        def _browse(self, variable: tk.Variable) -> None:
            chosen = filedialog.askopenfilename()
            if chosen:
                variable.set(chosen)

        def _values(self) -> dict[str, Any]:
            operation = self.model["operations"][0]
            values: dict[str, Any] = {}
            by_name = {argument["name"]: argument for argument in operation["arguments"]}
            for name, variable in self.variables.items():
                value = variable.get()
                argument = by_name[name]
                if argument["control"] == "repeatable_text":
                    value = [item.strip() for item in str(value).replace("\n", ",").split(",") if item.strip()]
                values[name] = value
            return values

        def _preview(self) -> None:
            try:
                argv = self.adapter.build_argv(self.model, self._values(), self.program_path)
            except Exception as exc:
                messagebox.showerror("Invalid input", str(exc))
                return
            self._set_command(shlex.join(argv))

        def _run(self) -> None:
            if self.session is not None:
                return
            try:
                argv = self.adapter.build_argv(self.model, self._values(), self.program_path)
            except Exception as exc:
                messagebox.showerror("Invalid input", str(exc))
                return
            self._set_command(shlex.join(argv))
            self.stdout_text.delete("1.0", "end")
            self.stderr_text.delete("1.0", "end")
            self.run_button.configure(state="disabled")
            self.cancel_button.configure(state="normal")
            self.status.set("Running")
            threading.Thread(target=self._worker, args=(argv,), daemon=True).start()

        def _worker(self, argv: list[str]) -> None:
            try:
                policy = ExecutionPolicy(timeout_seconds=300.0, max_stdout_bytes=1_048_576, max_stderr_bytes=1_048_576)
                self.session = ExecutionSession(
                    argv,
                    cwd=self.program_path.parent,
                    env=dict(os.environ),
                    policy=policy,
                    workspace_root=self.program_path.parent,
                ).start()
                def forward(event: dict[str, Any]) -> None:
                    if event.get("kind") == "stream":
                        self.events.put(("stream", event))
                result = self.session.wait(on_event=forward)
                self.events.put(("complete", result))
            except Exception as exc:
                self.events.put(("error", exc))

        def _cancel(self) -> None:
            if self.session is None:
                return
            self.status.set("Cancelling")
            self.session.cancel("user_cancelled")

        def _poll_events(self) -> None:
            try:
                while True:
                    kind, payload = self.events.get_nowait()
                    if kind == "stream":
                        target = self.stdout_text if payload.get("stream") == "stdout" else self.stderr_text
                        target.insert("end", payload.get("text", ""))
                        target.see("end")
                        continue
                    if kind == "complete":
                        self.status.set(f"Finished with exit code {payload['returncode']}")
                    else:
                        self.stderr_text.insert("end", f"{type(payload).__name__}: {payload}\n")
                        self.status.set("Execution failed")
                    self.session = None
                    self.run_button.configure(state="normal")
                    self.cancel_button.configure(state="disabled")
            except queue.Empty:
                pass
            self.after(100, self._poll_events)

        def _set_command(self, text: str) -> None:
            self.command_text.configure(state="normal")
            self.command_text.delete("1.0", "end")
            self.command_text.insert("end", text)
            self.command_text.configure(state="disabled")

        def _close(self) -> None:
            if self.session is not None:
                self.session.cancel("user_cancelled")
            self.destroy()


    def run_gui(model_path: Path, program_path: Path, adapter_path: Path) -> None:
        application = GeneratedApplication(model_path, program_path, adapter_path)
        application.mainloop()
''').lstrip()


LAUNCHER_SOURCE = dedent(r'''
    #!/usr/bin/env python3
    """Launch the generated adaptive interface."""

    from __future__ import annotations

    import sys
    from pathlib import Path


    ROOT = Path(__file__).resolve().parents[2]
    GUI_DIR = ROOT / "application" / "adaptive_gui_runtime"
    sys.path.insert(0, str(GUI_DIR))

    from gui import run_gui


    def main() -> None:
        program_files = sorted((ROOT / "application" / "original_program").glob("*.py"))
        if len(program_files) != 1:
            raise SystemExit("Customer package is invalid: expected exactly one original Python program.")
        run_gui(
            ROOT / "application" / "capability_model" / "capability_model.json",
            program_files[0],
            ROOT / "application" / "generated_adapter" / "adapter.py",
        )


    if __name__ == "__main__":
        main()
''').lstrip()


START_APPLICATION = dedent(r'''
    #!/bin/sh
    set -eu
    ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
    exec python3 "$ROOT/application/launchers/run_gui.py"
''').lstrip()
