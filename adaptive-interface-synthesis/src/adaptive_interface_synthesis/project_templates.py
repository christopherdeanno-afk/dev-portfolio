"""Reusable PASS 07 project-aware adapter and GUI templates."""

from __future__ import annotations

from textwrap import dedent


ENTRYPOINT_LAUNCHER_SOURCE = dedent(r'''
    #!/usr/bin/env python3
    """Invoke one preserved console-script callable without modifying the original project."""
    from __future__ import annotations
    import argparse
    import importlib
    import sys
    from pathlib import Path

    def main() -> int:
        parser = argparse.ArgumentParser(add_help=False)
        parser.add_argument("--project-root", type=Path, required=True)
        parser.add_argument("--pythonpath-root", required=True)
        parser.add_argument("--module", required=True)
        parser.add_argument("--callable", dest="callable_name", required=True)
        parser.add_argument("--display-command", required=True)
        known, remainder = parser.parse_known_args()
        if remainder and remainder[0] == "--":
            remainder = remainder[1:]
        source_root = (known.project_root / known.pythonpath_root).resolve()
        sys.path.insert(0, str(source_root))
        sys.argv = [known.display_command, *remainder]
        module = importlib.import_module(known.module)
        function = getattr(module, known.callable_name)
        result = function()
        return int(result or 0)

    if __name__ == "__main__":
        raise SystemExit(main())
''').lstrip()


PROJECT_ADAPTER_SOURCE = dedent(r'''
    #!/usr/bin/env python3
    """Deterministic PASS 07 adapter using the shared execution supervisor."""
    from __future__ import annotations
    import argparse
    import json
    import os
    import sys
    from pathlib import Path
    from typing import Any

    RUNTIME_ROOT = Path(__file__).resolve().parents[1] / "runtime"
    sys.path.insert(0, str(RUNTIME_ROOT))
    from execution_supervisor import ExecutionPolicy, append_execution_history, run_supervised
    from output_interpretation import interpret_execution

    class AdapterInputError(ValueError):
        pass

    def load_model(path: Path) -> dict[str, Any]:
        return json.loads(path.read_text(encoding="utf-8"))

    def _missing(value: Any) -> bool:
        return value is None or value == "" or value == []

    def _sequence(value: Any) -> list[Any]:
        if isinstance(value, list): return value
        if isinstance(value, tuple): return list(value)
        if isinstance(value, str): return [item.strip() for item in value.replace("\n", ",").split(",") if item.strip()]
        return [value]

    def _native(argument: dict[str, Any], value: Any) -> Any:
        kind = argument["value_type"]
        try:
            if kind == "integer": converted: Any = int(value)
            elif kind == "number": converted = float(value)
            elif kind in {"string", "path"}: converted = str(value)
            elif kind == "boolean": converted = bool(value)
            else: raise AdapterInputError(f"Unsupported value type: {kind}")
        except (TypeError, ValueError) as exc:
            raise AdapterInputError(f"Invalid {kind} value for {argument['name']}: {value!r}") from exc
        choices = argument.get("choices")
        if choices is not None and converted not in choices and str(converted) not in {str(item) for item in choices}:
            raise AdapterInputError(f"Value for {argument['name']} must be one of {choices!r}")
        return converted

    def _equal(argument: dict[str, Any], left: Any, right: Any) -> bool:
        if left is None or right is None: return left is right
        try:
            if argument.get("nargs") in {"*", "+"} or isinstance(argument.get("nargs"), int):
                return [_native(argument, item) for item in _sequence(left)] == [_native(argument, item) for item in _sequence(right)]
            return _native(argument, left) == _native(argument, right)
        except AdapterInputError:
            return False

    def _flag(argument: dict[str, Any]) -> str:
        return next((flag for flag in argument["flags"] if flag.startswith("--")), argument["flags"][0])

    def _active(argument: dict[str, Any], values: dict[str, Any]) -> bool:
        value = values.get(argument["name"], argument.get("default"))
        action = argument["action"]
        if action in {"store_true", "store_const"}: return bool(value)
        if action == "store_false": return value is False
        if action == "count": return int(value or 0) > 0
        if action == "append": return bool(_sequence(value)) and not _missing(value)
        if _missing(value): return False
        if not argument.get("required") and argument.get("default") is not None and _equal(argument, value, argument.get("default")): return False
        return True

    def operation(model: dict[str, Any], operation_id: str) -> dict[str, Any]:
        matches = [item for item in model["operations"] if item["operation_id"] == operation_id]
        if len(matches) != 1: raise AdapterInputError(f"Unknown operation: {operation_id}")
        return matches[0]

    def validate_relationships(operation_record: dict[str, Any], values: dict[str, Any]) -> None:
        arguments = {item["name"]: item for item in operation_record["arguments"]}
        for relationship in operation_record.get("relationships", []):
            active = [name for name in relationship["member_names"] if _active(arguments[name], values)]
            if len(active) > 1: raise AdapterInputError(f"Arguments are mutually exclusive: {', '.join(relationship['member_names'])}")
            if relationship.get("required") and len(active) != 1: raise AdapterInputError(f"Choose exactly one of: {', '.join(relationship['member_names'])}")

    def _validate_path(argument: dict[str, Any], value: str) -> None:
        semantics = argument.get("path_semantics")
        path = Path(value).expanduser()
        if semantics == "existing_file" and not path.is_file(): raise AdapterInputError(f"{argument['name']} must be an existing file: {path}")
        if semantics == "existing_directory" and not path.is_dir(): raise AdapterInputError(f"{argument['name']} must be an existing directory: {path}")
        if semantics in {"new_file", "new_directory"} and not path.parent.is_dir(): raise AdapterInputError(f"Parent directory does not exist for {argument['name']}: {path.parent}")

    def build_environment(model: dict[str, Any], project_root: Path) -> dict[str, str]:
        env = dict(os.environ)
        launch = model["program"]["launch"]
        source_root = str((project_root / launch["pythonpath_root"]).resolve())
        env["PYTHONPATH"] = source_root + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        return env

    def build_argv(model: dict[str, Any], operation_id: str, values: dict[str, Any], project_root: Path, entrypoint_launcher: Path) -> list[str]:
        if not isinstance(values, dict): raise AdapterInputError("Values must be a JSON object")
        op = operation(model, operation_id)
        validate_relationships(op, values)
        launch = model["program"]["launch"]
        if launch["kind"] == "console_script_callable":
            argv = [sys.executable, str(entrypoint_launcher), "--project-root", str(project_root), "--pythonpath-root", launch["pythonpath_root"], "--module", launch["module"], "--callable", launch["callable"], "--display-command", launch["display_command"], "--"]
        elif launch["kind"] == "python_module":
            argv = [sys.executable, "-m", launch["module"]]
        else:
            raise AdapterInputError(f"Unsupported launch kind: {launch['kind']}")
        argv.extend(op.get("command_path", []))
        for argument in op["arguments"]:
            name = argument["name"]
            provided = name in values
            value = values[name] if provided else argument.get("default")
            action = argument["action"]
            required = argument["required"]
            positional = argument["positional"]
            flag = _flag(argument)
            if required and not positional and (not provided or _missing(value)): raise AdapterInputError(f"Missing required argument: {name}")
            if action in {"store_true", "store_const"}:
                if bool(value): argv.append(flag)
                continue
            if action == "store_false":
                if value is False: argv.append(flag)
                continue
            if action == "count":
                count = int(value or 0)
                if count < 0 or count > 100: raise AdapterInputError(f"Count for {name} must be between 0 and 100")
                argv.extend([flag] * count); continue
            if action == "append":
                if _missing(value):
                    if required: raise AdapterInputError(f"Missing required argument: {name}")
                    continue
                for item in _sequence(value):
                    converted = str(_native(argument, item))
                    if argument.get("value_type") == "path": _validate_path(argument, converted)
                    argv.extend([flag, converted])
                continue
            if _missing(value):
                if required: raise AdapterInputError(f"Missing required argument: {name}")
                continue
            if not required and argument.get("default") is not None and _equal(argument, value, argument.get("default")): continue
            multiple = argument.get("nargs") in {"*", "+"} or isinstance(argument.get("nargs"), int)
            items = _sequence(value) if multiple else [value]
            if argument.get("nargs") == "+" and not items: raise AdapterInputError(f"Argument {name} requires at least one value")
            if isinstance(argument.get("nargs"), int) and len(items) != argument["nargs"]: raise AdapterInputError(f"Argument {name} requires exactly {argument['nargs']} values")
            converted_items = [str(_native(argument, item)) for item in items]
            if argument.get("value_type") == "path":
                for item in converted_items: _validate_path(argument, item)
            if positional: argv.extend(converted_items)
            else: argv.extend([flag, *converted_items])
        return argv

    def run_program(
        model: dict[str, Any], operation_id: str, values: dict[str, Any], project_root: Path,
        entrypoint_launcher: Path, working_directory: Path, timeout: float,
        max_stdout_bytes: int = 1_048_576, max_stderr_bytes: int = 1_048_576,
        history_path: Path | None = None,
    ) -> dict[str, Any]:
        argv = build_argv(model, operation_id, values, project_root, entrypoint_launcher)
        policy = ExecutionPolicy(timeout_seconds=timeout, max_stdout_bytes=max_stdout_bytes, max_stderr_bytes=max_stderr_bytes)
        result = run_supervised(argv, cwd=working_directory, env=build_environment(model, project_root), policy=policy, workspace_root=working_directory)
        result["operation_id"] = operation_id
        result["interpretation"] = interpret_execution(result, working_directory)
        if history_path is not None:
            history_record = {
                "operation_id": operation_id,
                "returncode": result["returncode"],
                "timed_out": result["timed_out"],
                "cancelled": result["cancelled"],
                "duration_seconds": result["duration_seconds"],
                "workspace_changes": result["workspace_changes"],
                "stream_limits": {
                    "stdout_truncated": result["streams"]["stdout"]["truncated"],
                    "stderr_truncated": result["streams"]["stderr"]["truncated"],
                },
            }
            append_execution_history(history_path, history_record, limit=100)
        return result

    def parser() -> argparse.ArgumentParser:
        parser = argparse.ArgumentParser(description="Execute a PASS 07 project wrapper operation.")
        parser.add_argument("--model", type=Path, required=True)
        parser.add_argument("--project-root", type=Path, required=True)
        parser.add_argument("--entrypoint-launcher", type=Path, required=True)
        parser.add_argument("--operation", required=True)
        parser.add_argument("--values-json", type=Path, required=True)
        parser.add_argument("--working-directory", type=Path, required=True)
        parser.add_argument("--timeout", type=float, default=300.0)
        parser.add_argument("--max-stdout-bytes", type=int, default=1_048_576)
        parser.add_argument("--max-stderr-bytes", type=int, default=1_048_576)
        parser.add_argument("--history", type=Path)
        parser.add_argument("--build-only", action="store_true")
        return parser

    def main() -> int:
        args = parser().parse_args()
        try:
            model = load_model(args.model); values = json.loads(args.values_json.read_text(encoding="utf-8"))
            if args.build_only:
                result = {"argv": build_argv(model, args.operation, values, args.project_root, args.entrypoint_launcher), "build_only": True}
            else:
                result = run_program(
                    model, args.operation, values, args.project_root, args.entrypoint_launcher,
                    args.working_directory, args.timeout, args.max_stdout_bytes, args.max_stderr_bytes, args.history,
                )
        except (OSError, json.JSONDecodeError, AdapterInputError, ValueError) as exc:
            print(json.dumps({"adapter_error": f"{type(exc).__name__}: {exc}"}, sort_keys=True)); return 2
        print(json.dumps(result, indent=2, sort_keys=True))
        if result.get("build_only"): return 0
        if result["timed_out"]: return 124
        return 0 if result["returncode"] == 0 else int(result["returncode"] or 1)

    if __name__ == "__main__": raise SystemExit(main())
''').lstrip()


PROJECT_GUI_SOURCE = dedent(r'''
    #!/usr/bin/env python3
    """Reusable schema-driven PASS 07 Tk interface with live supervised execution."""
    from __future__ import annotations
    import importlib.util
    import json
    import queue
    import shlex
    import sys
    import threading
    import tkinter as tk
    from pathlib import Path
    from tkinter import filedialog, messagebox, simpledialog, ttk
    from typing import Any, Callable

    ROOT = Path(__file__).resolve().parents[2]
    RUNTIME_ROOT = ROOT / "application/runtime"
    sys.path.insert(0, str(RUNTIME_ROOT))
    from execution_supervisor import ExecutionPolicy, ExecutionSession, append_execution_history
    from output_interpretation import interpret_execution

    def load_adapter(path: Path) -> Any:
        spec = importlib.util.spec_from_file_location("project_adapter", path)
        if spec is None or spec.loader is None: raise RuntimeError(f"Cannot load adapter: {path}")
        module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module); return module

    class Binding:
        def __init__(self, argument: dict[str, Any], getter: Callable[[], Any], setter: Callable[[Any], None], widget: tk.Widget | None = None) -> None:
            self.argument = argument; self.get = getter; self.set = setter; self.widget = widget

        def focus(self) -> None:
            if self.widget is not None:
                self.widget.focus_set()

    class ScrollableForm(ttk.Frame):
        def __init__(self, parent: tk.Widget) -> None:
            super().__init__(parent)
            self.canvas = tk.Canvas(self, highlightthickness=0, height=310)
            self.scroll = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
            self.inner = ttk.Frame(self.canvas)
            self.window = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
            self.canvas.configure(yscrollcommand=self.scroll.set)
            self.canvas.pack(side="left", fill="both", expand=True); self.scroll.pack(side="right", fill="y")
            self.inner.bind("<Configure>", lambda _e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
            self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(self.window, width=e.width))

    class ProjectApplication(tk.Tk):
        def __init__(self, root: Path) -> None:
            super().__init__(); self.root_path = root
            self.model = json.loads((root / "application/capability_model/capability_model.json").read_text(encoding="utf-8"))
            self.project_root = root / "application/original_program"
            self.workspace = root / "runtime_workspace"
            self.state_root = root / "runtime_state"; self.state_root.mkdir(parents=True, exist_ok=True)
            self.launcher = root / "application/generated_adapter/entrypoint_launcher.py"
            self.adapter = load_adapter(root / "application/generated_adapter/adapter.py")
            self.bindings: dict[str, Binding] = {}; self.field_labels: dict[str, ttk.Label] = {}; self.session: ExecutionSession | None = None
            self.events: queue.Queue[dict[str, Any]] = queue.Queue(); self.worker_thread: threading.Thread | None = None; self.running_operation_id: str | None = None
            self.live_stream_limits = {"stdout": 1_048_576, "stderr": 1_048_576}
            self.live_stream_captured = {"stdout": 0, "stderr": 0}
            self.title(self.model["program"]["display_name"]); self.minsize(980, 760); self.protocol("WM_DELETE_WINDOW", self.close)
            self.build(); self.after(80, self.poll)

        def build(self) -> None:
            outer = ttk.Frame(self, padding=10); outer.pack(fill="both", expand=True)
            top = ttk.Frame(outer); top.pack(fill="x")
            ttk.Label(top, text="Operation:").pack(side="left")
            self.operation_var = tk.StringVar(value=self.model["operations"][0]["operation_id"])
            choices = [item["operation_id"] for item in self.model["operations"]]
            selector = ttk.Combobox(top, textvariable=self.operation_var, values=choices, state="readonly", width=30)
            selector.pack(side="left", padx=8); selector.bind("<<ComboboxSelected>>", lambda _event: self.rebuild_form())
            self.operation_selector = selector
            operation_tree = self.model.get("gui", {}).get("operation_tree", [])
            if self.model.get("gui", {}).get("navigation_mode") == "hierarchical_operation_tree" and operation_tree:
                selector.pack_forget()
                navigation = ttk.LabelFrame(outer, text="Command hierarchy", padding=6); navigation.pack(fill="x", pady=(8, 2))
                self.navigation_tree = ttk.Treeview(navigation, show="tree", height=min(10, max(4, len(choices))))
                self.navigation_tree.pack(fill="x", expand=True)
                self._populate_operation_tree("", operation_tree)
                self.navigation_tree.bind("<<TreeviewSelect>>", self._select_tree_operation)
                first = self.operation_var.get()
                if self.navigation_tree.exists("operation:" + first):
                    self.navigation_tree.selection_set("operation:" + first)
                    self.navigation_tree.see("operation:" + first)
            self.load_preset_button = ttk.Button(top, text="Load preset", command=self.load_preset)
            self.load_preset_button.pack(side="right")
            self.save_preset_button = ttk.Button(top, text="Save preset", command=self.save_preset)
            self.save_preset_button.pack(side="right", padx=6)
            self.form = ScrollableForm(outer); self.form.pack(fill="x", pady=8)
            ttk.Label(outer, text="Command preview").pack(anchor="w")
            self.command = tk.Text(outer, height=3, state="disabled", wrap="word"); self.command.pack(fill="x")
            buttons = ttk.Frame(outer); buttons.pack(fill="x", pady=6)
            self.preview_button = ttk.Button(buttons, text="Preview", command=self.preview)
            self.preview_button.pack(side="left")
            self.run_button = ttk.Button(buttons, text="Run", command=self.run); self.run_button.pack(side="left", padx=6)
            self.cancel_button = ttk.Button(buttons, text="Cancel", command=self.cancel, state="disabled"); self.cancel_button.pack(side="left")
            self.status = tk.StringVar(value="Ready"); ttk.Label(buttons, textvariable=self.status).pack(side="right")
            notebook = ttk.Notebook(outer); notebook.pack(fill="both", expand=True); self.notebook = notebook
            self.stdout = tk.Text(notebook, wrap="word"); self.stderr = tk.Text(notebook, wrap="word")
            self.structured = tk.Text(notebook, wrap="word"); self.outputs = tk.Text(notebook, wrap="word"); self.history = tk.Text(notebook, wrap="word")
            notebook.add(self.stdout, text="Live stdout"); notebook.add(self.stderr, text="Live stderr")
            notebook.add(self.structured, text="Structured result"); notebook.add(self.outputs, text="Workspace changes / generated files"); notebook.add(self.history, text="History")
            self.rebuild_form(); self.refresh_history()
            self.bind("<Control-Return>", lambda _event: self.run())
            self.bind("<Control-p>", lambda _event: self.preview())
            self.bind("<Control-s>", lambda _event: self.save_preset())
            self.bind("<Escape>", lambda _event: self.cancel())
            self.after_idle(self.focus_first_input)

        def _populate_operation_tree(self, parent: str, nodes: list[dict[str, Any]]) -> None:
            for node in nodes:
                operation_id = node.get("operation_id")
                item_id = "operation:" + operation_id if operation_id else "group:" + node["node_id"]
                self.navigation_tree.insert(parent, "end", iid=item_id, text=node.get("label") or node["node_id"], open=True)
                self._populate_operation_tree(item_id, node.get("children", []))

        def _select_tree_operation(self, _event: object) -> None:
            selected = self.navigation_tree.selection()
            if not selected: return
            item_id = selected[0]
            if not item_id.startswith("operation:"): return
            self.operation_var.set(item_id.split(":", 1)[1]); self.rebuild_form()

        def current_operation(self) -> dict[str, Any]:
            return next(item for item in self.model["operations"] if item["operation_id"] == self.operation_var.get())

        def _entry_binding(self, parent: tk.Widget, argument: dict[str, Any], default: Any) -> Binding:
            variable = tk.StringVar(value=", ".join(str(item) for item in default) if isinstance(default, list) else ("" if default is None else str(default)))
            holder = ttk.Frame(parent); entry = ttk.Entry(holder, textvariable=variable, width=65); entry.pack(side="left", fill="x", expand=True)
            if argument.get("value_type") == "path":
                ttk.Button(holder, text="Browse", command=lambda: self.browse(argument, variable)).pack(side="left", padx=5)
            holder.grid(sticky="ew")
            def get() -> Any:
                value = variable.get()
                if argument.get("control") in {"repeatable_text", "repeatable_path"}: return [item.strip() for item in value.replace("\n", ",").split(",") if item.strip()]
                return value
            return Binding(argument, get, lambda value: variable.set(", ".join(map(str, value)) if isinstance(value, list) else value), entry)

        def _text_binding(self, parent: tk.Widget, argument: dict[str, Any], default: Any) -> Binding:
            widget = tk.Text(parent, height=4, wrap="word"); widget.insert("1.0", "\n".join(map(str, default or []))); widget.grid(sticky="ew")
            return Binding(argument, lambda: [line.strip() for line in widget.get("1.0", "end").replace(",", "\n").splitlines() if line.strip()], lambda value: (widget.delete("1.0", "end"), widget.insert("1.0", "\n".join(map(str, value or [])))), widget)

        def rebuild_form(self) -> None:
            for child in self.form.inner.winfo_children(): child.destroy()
            self.bindings.clear(); self.field_labels.clear(); operation = self.current_operation(); by_name = {item["name"]: item for item in operation["arguments"]}
            gui_operation = next(item for item in self.model["gui"]["operations"] if item["operation_id"] == operation["operation_id"])
            sections = gui_operation.get("sections") or [{"title": "Arguments", "argument_names": list(by_name)}]
            for section_row, section in enumerate(sections):
                frame = ttk.LabelFrame(self.form.inner, text=section.get("title") or "Arguments", padding=8); frame.grid(row=section_row, column=0, sticky="ew", pady=4); frame.columnconfigure(1, weight=1)
                if section.get("description"): ttk.Label(frame, text=section["description"], wraplength=780).grid(row=0, column=0, columnspan=2, sticky="w")
                offset = 1 if section.get("description") else 0
                for row, name in enumerate(section.get("argument_names", []), start=offset):
                    argument = by_name[name]; label = argument.get("metavar") or name.replace("_", " ").title()
                    if argument.get("required"): label += " *"
                    label_widget = ttk.Label(frame, text=label); label_widget.grid(row=row, column=0, sticky="nw", padx=(0, 8), pady=3); self.field_labels[name] = label_widget
                    cell = ttk.Frame(frame); cell.grid(row=row, column=1, sticky="ew", pady=3); cell.columnconfigure(0, weight=1)
                    control = argument["control"]; default = argument.get("default")
                    if control == "checkbox":
                        variable: tk.Variable = tk.BooleanVar(value=bool(default)); control_widget = ttk.Checkbutton(cell, variable=variable, takefocus=True); control_widget.grid(sticky="w")
                        binding = Binding(argument, variable.get, variable.set, control_widget)
                    elif control == "choice_select":
                        variable = tk.StringVar(value="" if default is None else str(default)); control_widget = ttk.Combobox(cell, textvariable=variable, values=[str(item) for item in argument["choices"]], state="readonly", takefocus=True); control_widget.grid(sticky="ew")
                        binding = Binding(argument, variable.get, variable.set, control_widget)
                    elif control == "integer_spinner":
                        variable = tk.IntVar(value=int(default or 0)); control_widget = ttk.Spinbox(cell, from_=0, to=100, textvariable=variable, takefocus=True); control_widget.grid(sticky="w")
                        binding = Binding(argument, variable.get, variable.set, control_widget)
                    elif control == "repeatable_text":
                        binding = self._text_binding(cell, argument, default)
                    else:
                        binding = self._entry_binding(cell, argument, default)
                    self.bindings[name] = binding
            self.form.inner.columnconfigure(0, weight=1)

        def browse(self, argument: dict[str, Any], variable: tk.Variable) -> None:
            semantics = argument.get("path_semantics"); repeatable = argument.get("control") == "repeatable_path"
            if repeatable and semantics == "existing_file": chosen: Any = filedialog.askopenfilenames()
            elif semantics == "existing_directory": chosen = filedialog.askdirectory()
            elif semantics == "new_directory": chosen = filedialog.askdirectory(mustexist=False)
            elif semantics == "new_file": chosen = filedialog.asksaveasfilename()
            else: chosen = filedialog.askopenfilename()
            if chosen: variable.set(", ".join(chosen) if isinstance(chosen, tuple) else chosen)

        def values(self) -> dict[str, Any]:
            return {name: binding.get() for name, binding in self.bindings.items()}

        @staticmethod
        def _missing(value: Any) -> bool:
            return value is None or value == "" or value == [] or value == ()

        def focus_first_input(self) -> None:
            for binding in self.bindings.values():
                if binding.widget is not None:
                    binding.focus(); return

        def validation_errors(self) -> list[dict[str, str]]:
            errors: list[dict[str, str]] = []
            current = self.values()
            for name, binding in self.bindings.items():
                if binding.argument.get("required") and self._missing(current.get(name)):
                    errors.append({"argument": name, "message": f"{name.replace('_', ' ').title()} is required."})
            return errors

        def prepare_argv(self, *, show_dialog: bool = True) -> list[str] | None:
            errors = self.validation_errors()
            if errors:
                first = errors[0]; self.status.set(first["message"]); self.bindings[first["argument"]].focus()
                if show_dialog: messagebox.showerror("Invalid input", first["message"])
                return None
            try:
                return self.adapter.build_argv(self.model, self.operation_var.get(), self.values(), self.project_root, self.launcher)
            except Exception as exc:
                self.status.set(str(exc))
                if show_dialog: messagebox.showerror("Invalid input", str(exc))
                return None

        def preview(self) -> None:
            argv = self.prepare_argv()
            if argv is None: return
            self.set_command(shlex.join(argv)); self.status.set("Preview ready")

        def run(self) -> None:
            if self.session is not None: return
            argv = self.prepare_argv()
            if argv is None: return
            self.set_command(shlex.join(argv))
            for widget in (self.stdout, self.stderr, self.structured, self.outputs): widget.delete("1.0", "end")
            policy_data = self.model.get("runtime_policy", {})
            policy = ExecutionPolicy(
                timeout_seconds=float(policy_data.get("timeout_seconds", 300)),
                max_stdout_bytes=int(policy_data.get("max_stdout_bytes", 1_048_576)),
                max_stderr_bytes=int(policy_data.get("max_stderr_bytes", 1_048_576)),
            )
            self.live_stream_limits = {"stdout": policy.max_stdout_bytes, "stderr": policy.max_stderr_bytes}
            self.live_stream_captured = {"stdout": 0, "stderr": 0}
            self.running_operation_id = self.operation_var.get()
            self.session = ExecutionSession(argv, cwd=self.workspace, env=self.adapter.build_environment(self.model, self.project_root), policy=policy, workspace_root=self.workspace).start()
            self.run_button.configure(state="disabled"); self.cancel_button.configure(state="normal"); self.status.set("Running")
            self.worker_thread = threading.Thread(target=self.worker, daemon=True); self.worker_thread.start()

        def worker(self) -> None:
            assert self.session is not None
            try:
                result = self.session.wait(on_event=self.events.put); result["operation_id"] = self.running_operation_id; result["interpretation"] = interpret_execution(result, self.workspace)
                self.events.put({"kind": "gui_complete", "result": result})
            except Exception as exc: self.events.put({"kind": "gui_error", "error": f"{type(exc).__name__}: {exc}"})

        def cancel(self) -> None:
            if self.session is not None: self.session.cancel()

        def _append_live_stream(self, stream_name: str, value: str) -> None:
            target = self.stdout if stream_name == "stdout" else self.stderr
            limit = int(self.live_stream_limits.get(stream_name, 0))
            captured = int(self.live_stream_captured.get(stream_name, 0))
            if limit <= captured or not value:
                return
            encoded = value.encode("utf-8", errors="replace")
            remaining = max(0, limit - captured)
            chunk = encoded[:remaining].decode("utf-8", errors="ignore")
            if chunk:
                target.insert("end", chunk); target.see("end")
                self.live_stream_captured[stream_name] = captured + len(chunk.encode("utf-8"))

        def poll(self) -> None:
            try:
                while True:
                    event = self.events.get_nowait(); kind = event.get("kind")
                    if kind == "stream":
                        self._append_live_stream(str(event.get("stream")), str(event.get("text", "")))
                    elif kind == "termination": self.status.set(f"Stopping ({event.get('reason')})")
                    elif kind == "gui_complete": self.complete(event["result"])
                    elif kind == "gui_error": self.stderr.insert("end", event["error"] + "\n"); self.finish_controls("Execution failed")
            except queue.Empty: pass
            self.after(80, self.poll)

        def complete(self, result: dict[str, Any]) -> None:
            interpretation = result["interpretation"]
            self.structured.insert("end", json.dumps(interpretation, indent=2, sort_keys=True, ensure_ascii=False))
            self.outputs.insert("end", json.dumps({"workspace_changes": result["workspace_changes"], "files": interpretation["files"]}, indent=2, sort_keys=True, ensure_ascii=False))
            streams = result.get("streams", {})
            stream_limits = {
                "stdout_truncated": bool(streams.get("stdout", {}).get("truncated")),
                "stderr_truncated": bool(streams.get("stderr", {}).get("truncated")),
            }
            warnings: list[str] = []
            for stream_name in ("stdout", "stderr"):
                summary = streams.get(stream_name, {})
                if summary.get("truncated"):
                    warnings.append(
                        f"{stream_name} output truncated: captured {summary.get('captured_bytes', 0)} "
                        f"of {summary.get('observed_bytes', 0)} observed bytes."
                    )
            if warnings:
                if self.stderr.index("end-1c") != "1.0": self.stderr.insert("end", "\n")
                self.stderr.insert("end", "\n".join(f"[output limit] {item}" for item in warnings) + "\n")
                self.stderr.see("end")
            append_execution_history(self.state_root / "execution_history.json", {
                "operation_id": result.get("operation_id"), "returncode": result["returncode"], "timed_out": result["timed_out"],
                "cancelled": result["cancelled"], "duration_seconds": result["duration_seconds"], "workspace_changes": result["workspace_changes"],
                "preferred_renderer": interpretation["preferred_renderer"], "stream_limits": stream_limits,
            }, limit=100)
            if result.get("timed_out"):
                status = f"Timed out after {result['duration_seconds']:.2f}s"
            elif result.get("cancelled"):
                status = "Cancelled by user"
            elif result.get("returncode") == 0:
                status = "Finished with exit code 0"
            else:
                status = f"Failed with exit code {result['returncode']}"
            if warnings:
                status += " (output truncated)"
            self.refresh_history(); self.finish_controls(status)

        def finish_controls(self, status: str) -> None:
            self.status.set(status); self.session = None; self.running_operation_id = None; self.run_button.configure(state="normal"); self.cancel_button.configure(state="disabled")

        def presets(self) -> dict[str, Any]:
            path = self.state_root / "presets.json"
            if not path.is_file(): return {}
            try:
                data = json.loads(path.read_text(encoding="utf-8")); return data if isinstance(data, dict) else {}
            except (OSError, json.JSONDecodeError): return {}

        def save_preset_named(self, name: str) -> None:
            cleaned = name.strip()
            if not cleaned: raise ValueError("Preset name cannot be empty.")
            presets = self.presets(); presets[cleaned] = {"operation_id": self.operation_var.get(), "values": self.values()}
            (self.state_root / "presets.json").write_text(json.dumps(presets, indent=2, sort_keys=True) + "\n", encoding="utf-8")

        def save_preset(self) -> None:
            name = simpledialog.askstring("Save preset", "Preset name:")
            if not name: return
            try: self.save_preset_named(name)
            except ValueError as exc: messagebox.showerror("Presets", str(exc))

        def load_preset_named(self, name: str) -> None:
            presets = self.presets()
            if name not in presets: raise KeyError(name)
            record = presets[name]; self.operation_var.set(record["operation_id"]); self.rebuild_form()
            for key, value in record.get("values", {}).items():
                if key in self.bindings: self.bindings[key].set(value)

        def load_preset(self) -> None:
            presets = self.presets()
            if not presets: messagebox.showinfo("Presets", "No presets have been saved."); return
            name = simpledialog.askstring("Load preset", "Preset name:\n" + "\n".join(sorted(presets)))
            if not name or name not in presets: return
            self.load_preset_named(name)

        def gui_snapshot(self) -> dict[str, Any]:
            return {
                "operation_id": self.operation_var.get(),
                "operation_count": len(self.model.get("operations", [])),
                "binding_names": sorted(self.bindings),
                "label_names": sorted(self.field_labels),
                "required_arguments": sorted(name for name, binding in self.bindings.items() if binding.argument.get("required")),
                "navigation_mode": self.model.get("gui", {}).get("navigation_mode"),
                "run_state": str(self.run_button.cget("state")),
                "cancel_state": str(self.cancel_button.cget("state")),
                "status": self.status.get(),
                "focus_widget": str(self.focus_get()) if self.focus_get() is not None else None,
            }

        def refresh_history(self) -> None:
            self.history.delete("1.0", "end"); path = self.state_root / "execution_history.json"
            if path.is_file(): self.history.insert("end", path.read_text(encoding="utf-8"))
            else: self.history.insert("end", "No executions retained yet.\n")

        def set_command(self, text: str) -> None:
            self.command.configure(state="normal"); self.command.delete("1.0", "end"); self.command.insert("end", text); self.command.configure(state="disabled")

        def close(self) -> None:
            if self.session is not None: self.session.cancel("user_cancelled")
            self.destroy()

    def main() -> None:
        ProjectApplication(ROOT).mainloop()
    if __name__ == "__main__": main()
''').lstrip()


PROJECT_LAUNCHER_SOURCE = dedent(r'''
    #!/usr/bin/env python3
    from __future__ import annotations
    import sys
    from pathlib import Path
    ROOT = Path(__file__).resolve().parents[2]
    sys.path.insert(0, str(ROOT / "application/adaptive_gui_runtime"))
    from gui import ProjectApplication
    ProjectApplication(ROOT).mainloop()
''').lstrip()

START_PROJECT_APPLICATION = dedent(r'''
    #!/bin/sh
    set -eu
    ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
    exec python3 "$ROOT/application/launchers/run_gui.py"
''').lstrip()
