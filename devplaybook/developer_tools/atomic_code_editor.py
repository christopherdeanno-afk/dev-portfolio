"""Standalone atomic source editor backed by logic_path.py."""

from __future__ import annotations

from dataclasses import dataclass
import ast
import hashlib
import os
from pathlib import Path
import stat
import sys
import tempfile
import traceback
import tokenize
from types import ModuleType
from typing import Any, Protocol

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from core.file_lock import FileLock, FileLockUnavailable
from core.contracts import (
    ContractSignatureError,
    get_contract_methods,
    get_contract_names,
    validate_static_contract_entry,
)
from config.application_profile import BUILTIN_GUI_COMPONENTS, load_application_profile
from developer_tools.component_manager import (
    ApplicationProfileRequest,
    AssignmentUpdateRequest,
    BatchIntegrationRequest,
    ComponentManager,
    IntegrationRequest,
)


PERMITTED_SUFFIXES = {".py"}


class AtomicEditorError(RuntimeError):
    """Base error for atomic editor failures."""


class RegistryValidationError(AtomicEditorError):
    """Raised when logic-path returns an invalid editable inventory."""


class SourceLoadError(AtomicEditorError):
    """Raised when a registered source file cannot be loaded."""


class SaveRejectedError(AtomicEditorError):
    """Raised when a save is rejected before touching the original."""


class SaveFailedError(AtomicEditorError):
    """Raised when the filesystem save transaction fails."""


class SaveRecoveryFailedError(SaveFailedError):
    """Raised when replacement verification and restoration both fail."""


class ExternalChangeError(SaveRejectedError):
    """Raised when the target changed after it was loaded."""


class StaticContractViolationError(SaveRejectedError):
    """Raised when proposed source violates declared static contract."""


@dataclass(frozen=True)
class EditableScript:
    component_id: str
    display_name: str
    path: Path
    role: str
    status: str
    editable: bool
    strained: bool
    contract: str | None
    entry_points: tuple[str, ...]
    expansion_slot: str | None = None
    depends_on: tuple[str, ...] = ()
    calls: tuple[str, ...] = ()
    resolves: tuple[str, ...] = ()
    replaces: str | None = None
    config_keys: tuple[str, ...] = ()
    notes: str = ""


@dataclass
class SourceDocument:
    component: EditableScript
    original_text: str
    original_hash: str
    encoding: str
    loaded_mtime_ns: int
    loaded_size: int
    loaded_device: int
    loaded_inode: int
    mode_bits: int
    dirty: bool = False

    @property
    def path(self) -> Path:
        return self.component.path


@dataclass(frozen=True)
class SaveResult:
    status: str
    component_id: str
    path: Path
    sha256: str
    message: str


class LogicPathModule(Protocol):
    def get_project_root(self) -> str:
        ...

    def get_editable_scripts(self) -> list[dict[str, Any]]:
        ...

    def get_component(self, component_id: str) -> dict[str, Any]:
        ...

    def get_available_expansion_bays(self) -> list[dict[str, Any]]:
        ...


class LogicPathAdapter:
    """Inspection-safe adapter to the authoritative logic-path API."""

    def __init__(
        self,
        logic_path_module: LogicPathModule | None = None,
        *,
        project_root: Path | None = None,
    ) -> None:
        self._logic_path = logic_path_module or self._import_logic_path()
        self.project_root = (project_root or Path(self._logic_path.get_project_root())).resolve()

    def get_editable_scripts(self) -> list[EditableScript]:
        raw_scripts = self._logic_path.get_editable_scripts()
        scripts = [_script_from_mapping(item, self.project_root) for item in raw_scripts]
        self._validate_inventory(scripts)
        return sorted(scripts, key=lambda item: item.component_id)

    def get_component(self, component_id: str) -> EditableScript:
        raw = self._logic_path.get_component(component_id)
        script = _script_from_mapping(raw, self.project_root)
        self._validate_inventory([script])
        return script

    def get_available_expansion_bays(self) -> list[dict[str, Any]]:
        bays = self._logic_path.get_available_expansion_bays()
        if not isinstance(bays, list):
            raise RegistryValidationError("logic-path bay inventory must be a list")
        seen: set[str] = set()
        for bay in bays:
            slot_id = bay.get("slot_id")
            if not isinstance(slot_id, str) or not slot_id:
                raise RegistryValidationError("available bay is missing slot_id")
            if slot_id in seen:
                raise RegistryValidationError(f'duplicate available bay "{slot_id}"')
            if bay.get("status") != "UNASSIGNED":
                raise RegistryValidationError(
                    f'available bay "{slot_id}" is not UNASSIGNED'
                )
            seen.add(slot_id)
        return bays

    def _import_logic_path(self) -> ModuleType:
        if str(PROJECT_ROOT) not in sys.path:
            sys.path.insert(0, str(PROJECT_ROOT))
        import logic_path

        return logic_path

    def _validate_inventory(self, scripts: list[EditableScript]) -> None:
        seen_ids: set[str] = set()
        seen_paths: set[Path] = set()
        for script in scripts:
            if not script.component_id:
                raise RegistryValidationError("editable script has empty component_id")
            if script.component_id in seen_ids:
                raise RegistryValidationError(
                    f'duplicate editable component "{script.component_id}"'
                )
            seen_ids.add(script.component_id)
            if not script.editable:
                raise RegistryValidationError(
                    f'logic-path returned non-editable component "{script.component_id}"'
                )
            _authorize_source_path(script.path, self.project_root)
            if script.path in seen_paths:
                raise RegistryValidationError(
                    f'duplicate editable source path "{script.path}"'
                )
            seen_paths.add(script.path)


class SourceLoader:
    def __init__(self, adapter: LogicPathAdapter) -> None:
        self.adapter = adapter

    def load(self, component_id: str) -> SourceDocument:
        component = self.adapter.get_component(component_id)
        path = component.path
        try:
            _authorize_source_path(path, self.adapter.project_root)
            raw, snapshot = _read_regular_file(path)
            encoding = _detect_python_encoding(raw)
            text = raw.decode(encoding)
        except Exception as exc:
            raise SourceLoadError(f'failed to load "{component_id}" from {path}') from exc
        return SourceDocument(
            component=component,
            original_text=text,
            original_hash=_sha256(raw),
            encoding=encoding,
            loaded_mtime_ns=snapshot.st_mtime_ns,
            loaded_size=snapshot.st_size,
            loaded_device=snapshot.st_dev,
            loaded_inode=snapshot.st_ino,
            mode_bits=stat.S_IMODE(snapshot.st_mode),
            dirty=False,
        )


class SourceValidator:
    def validate_source(self, document: SourceDocument, proposed_text: str) -> bytes:
        try:
            proposed_bytes = proposed_text.encode(document.encoding)
        except UnicodeEncodeError as exc:
            raise SaveRejectedError(
                f'proposed text is not encodable as {document.encoding}'
            ) from exc

        self._validate_python_syntax(proposed_text, document.path)
        self._validate_static_contract(document.component, proposed_text)
        return proposed_bytes

    def _validate_python_syntax(self, proposed_text: str, path: Path) -> None:
        try:
            compile(proposed_text, str(path), "exec")
        except SyntaxError as exc:
            raise SaveRejectedError(
                f"Python syntax validation failed at line {exc.lineno}: {exc.msg}"
            ) from exc

    def _validate_static_contract(self, component: EditableScript, proposed_text: str) -> None:
        if not component.entry_points:
            return
        try:
            tree = ast.parse(proposed_text, filename=str(component.path))
        except SyntaxError as exc:
            raise SaveRejectedError(
                f"Python syntax validation failed at line {exc.lineno}: {exc.msg}"
            ) from exc
        top_level = {
            node.name: node
            for node in tree.body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
        }
        missing = [
            entry_point
            for entry_point in component.entry_points
            if "." not in entry_point and entry_point not in top_level
        ]
        if missing:
            raise StaticContractViolationError(
                f"proposed source is missing required entry point(s): {', '.join(missing)}"
            )
        if component.contract is None:
            return
        declared = set(component.entry_points)
        try:
            methods = get_contract_methods(component.contract)
        except Exception as exc:
            raise StaticContractViolationError(
                f'cannot load declared contract "{component.contract}"'
            ) from exc
        for method in methods:
            if method.name not in declared:
                raise StaticContractViolationError(
                    f'contract "{component.contract}" requires undeclared entry point '
                    f'"{method.name}"'
                )
            node = top_level.get(method.name)
            if node is None:
                raise StaticContractViolationError(
                    f'contract "{component.contract}" entry "{method.name}" is missing'
                )
            try:
                validate_static_contract_entry(method, node)
            except ContractSignatureError as exc:
                raise StaticContractViolationError(
                    f'contract "{component.contract}" signature violation: {exc}'
                ) from exc


class AtomicFileWriter:
    """Write, verify, and atomically replace one source file."""

    def __init__(
        self,
        adapter: LogicPathAdapter,
        validator: SourceValidator | None = None,
    ) -> None:
        self.adapter = adapter
        self.validator = validator or SourceValidator()

    def save(self, document: SourceDocument, proposed_text: str) -> SaveResult:
        with _exclusive_source_lock(document.path):
            return self._save_locked(document, proposed_text)

    def _save_locked(self, document: SourceDocument, proposed_text: str) -> SaveResult:
        component = self.adapter.get_component(document.component.component_id)
        if not component.editable:
            raise SaveRejectedError(f'component "{component.component_id}" is no longer editable')
        if component.path != document.path:
            raise SaveRejectedError(
                f'component path changed from "{document.path}" to "{component.path}"'
            )
        _authorize_source_path(document.path, self.adapter.project_root)
        current_bytes, current_snapshot = _read_regular_file(document.path)
        current_hash = _sha256(current_bytes)
        if (
            current_snapshot.st_dev != document.loaded_device
            or current_snapshot.st_ino != document.loaded_inode
        ):
            raise ExternalChangeError(
                "target file identity changed after load. "
                f"expected device/inode {document.loaded_device}/{document.loaded_inode}, "
                f"current {current_snapshot.st_dev}/{current_snapshot.st_ino}"
            )
        if current_hash != document.original_hash:
            raise ExternalChangeError(
                "target file changed after load. "
                f"expected SHA-256 {document.original_hash}, current SHA-256 {current_hash}"
            )

        proposed_bytes = self.validator.validate_source(document, proposed_text)
        proposed_hash = _sha256(proposed_bytes)
        temp_path: Path | None = None
        recovery_path: Path | None = None
        try:
            temp_path = self._write_temp_file(document.path, proposed_bytes, document.mode_bits)
            temp_bytes, _ = _read_regular_file(temp_path)
            if _sha256(temp_bytes) != proposed_hash:
                raise SaveFailedError("temporary file contents do not match proposed source")
            compile(temp_bytes.decode(document.encoding), str(temp_path), "exec")

            recovery_path = self._write_temp_file(
                document.path,
                current_bytes,
                document.mode_bits,
                suffix=".recovery",
            )
            latest_bytes, latest_snapshot = _read_regular_file(document.path)
            if (
                _sha256(latest_bytes) != document.original_hash
                or latest_snapshot.st_dev != document.loaded_device
                or latest_snapshot.st_ino != document.loaded_inode
            ):
                raise ExternalChangeError("target changed while the save was being prepared")

            os.replace(temp_path, document.path)
            temp_path = None
            try:
                _fsync_directory(document.path.parent)
                final_bytes, snapshot = _read_regular_file(document.path)
                if _sha256(final_bytes) != proposed_hash:
                    raise SaveFailedError("final file contents do not match proposed source")
            except BaseException as verification_error:
                try:
                    os.replace(recovery_path, document.path)
                    recovery_path = None
                    _fsync_directory(document.path.parent)
                    restored_bytes, _ = _read_regular_file(document.path)
                    if _sha256(restored_bytes) != document.original_hash:
                        raise SaveRecoveryFailedError(
                            "restored file does not match the pre-save source"
                        )
                except BaseException as recovery_error:
                    raise SaveRecoveryFailedError(
                        f'post-replace verification failed and automatic restoration '
                        f'also failed for "{document.path}"'
                    ) from recovery_error
                raise SaveFailedError(
                    f'post-replace verification failed; the original file was restored: '
                    f'"{document.path}"'
                ) from verification_error

            document.component = component
            document.original_text = proposed_text
            document.original_hash = proposed_hash
            document.loaded_mtime_ns = snapshot.st_mtime_ns
            document.loaded_size = snapshot.st_size
            document.loaded_device = snapshot.st_dev
            document.loaded_inode = snapshot.st_ino
            document.mode_bits = stat.S_IMODE(snapshot.st_mode)
            document.dirty = False
            return SaveResult(
                status="SAVE SUCCESSFUL",
                component_id=component.component_id,
                path=document.path,
                sha256=proposed_hash,
                message="File saved successfully. Running application restart may be required.",
            )
        except AtomicEditorError:
            raise
        except Exception as exc:
            raise SaveFailedError(f'atomic save failed for "{document.path}"') from exc
        finally:
            for disposable in (temp_path, recovery_path):
                if disposable is not None and disposable.exists():
                    disposable.unlink()

    def _write_temp_file(
        self,
        target_path: Path,
        proposed_bytes: bytes,
        mode_bits: int,
        *,
        suffix: str = ".py",
    ) -> Path:
        fd, raw_name = tempfile.mkstemp(
            prefix=f".{target_path.name}.atomic_tmp_",
            suffix=suffix,
            dir=target_path.parent,
        )
        temp_path = Path(raw_name)
        descriptor_owned_by_handle = False
        try:
            os.chmod(temp_path, mode_bits)
            handle = os.fdopen(fd, "wb")
            descriptor_owned_by_handle = True
            with handle:
                handle.write(proposed_bytes)
                handle.flush()
                os.fsync(handle.fileno())
        except Exception as write_error:
            if descriptor_owned_by_handle:
                raise
            try:
                os.close(fd)
            except OSError as close_error:
                raise SaveFailedError(
                    "temporary source write failed and descriptor cleanup also failed: "
                    f"{type(close_error).__name__}: {close_error}"
                ) from write_error
            raise
        return temp_path


class AtomicCodeEditorApp:
    """Small Tkinter GUI wrapper for the editor core."""

    def __init__(self) -> None:
        self.adapter = LogicPathAdapter()
        self.loader = SourceLoader(self.adapter)
        self.writer = AtomicFileWriter(self.adapter)
        self.component_manager = ComponentManager()
        self.scripts = self.adapter.get_editable_scripts()
        if not self.scripts:
            raise RegistryValidationError("logic-path returned no editable scripts")

        import tkinter as tk
        from tkinter import filedialog, messagebox, ttk

        self.tk = tk
        self.filedialog = filedialog
        self.messagebox = messagebox
        self.ttk = ttk
        self.root = tk.Tk()
        self.root.title("Atomic Code Editor")
        self.root.geometry("980x720")
        self.current_document: SourceDocument | None = None
        self.labels = {
            f"{script.component_id} [{script.status}]": script.component_id
            for script in self.scripts
        }
        self.selected_label = tk.StringVar(value=next(iter(self.labels)))
        self.intake_label = tk.StringVar(value="")
        self.bay_label = tk.StringVar(value="")
        self.path_text = tk.StringVar(value="")
        self.info_text = tk.StringVar(value="")
        self.status_text = tk.StringVar(value="READY")
        self._build_layout()
        self._refresh_integration_inventory()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self._load_selected()

    def run(self) -> None:
        self.root.mainloop()

    def _build_layout(self) -> None:
        frame = self.ttk.Frame(self.root, padding=8)
        frame.pack(fill="both", expand=True)

        self.ttk.Label(frame, text="ATOMIC CODE EDITOR").pack(anchor="w")
        top = self.ttk.Frame(frame)
        top.pack(fill="x", pady=(8, 4))

        self.ttk.Label(top, text="Script:").pack(side="left")
        self.selector = self.ttk.Combobox(
            top,
            textvariable=self.selected_label,
            values=list(self.labels),
            state="readonly",
            width=48,
        )
        self.selector.pack(side="left", padx=(6, 12))
        self.selector.bind("<<ComboboxSelected>>", self._on_select)

        self.ttk.Button(top, text="RELOAD", command=self._reload).pack(side="left")
        self.ttk.Button(top, text="SAVE", command=self._save).pack(side="right")
        self.ttk.Button(
            top,
            text="UPDATE METADATA...",
            command=self._open_metadata_dialog,
        ).pack(side="right", padx=(0, 8))

        integration = self.ttk.Frame(frame)
        integration.pack(fill="x", pady=(4, 4))
        self.ttk.Label(integration, text="Intake source:").pack(side="left")
        self.intake_selector = self.ttk.Combobox(
            integration,
            textvariable=self.intake_label,
            state="readonly",
            width=28,
        )
        self.intake_selector.pack(side="left", padx=(6, 8))
        self.ttk.Button(
            integration,
            text="ADD SOURCE...",
            command=self._stage_source,
        ).pack(side="left", padx=(0, 12))
        self.ttk.Label(integration, text="Available bay:").pack(side="left")
        self.bay_selector = self.ttk.Combobox(
            integration,
            textvariable=self.bay_label,
            state="readonly",
            width=18,
        )
        self.bay_selector.pack(side="left", padx=(6, 8))
        self.ttk.Button(
            integration,
            text="INTEGRATE...",
            command=self._open_integration_dialog,
        ).pack(side="left")

        workflow = self.ttk.Frame(frame)
        workflow.pack(fill="x", pady=(0, 4))
        self.ttk.Button(
            workflow,
            text="INTEGRATE BATCH...",
            command=self._integrate_batch,
        ).pack(side="left")
        self.ttk.Button(
            workflow,
            text="APPLICATION PROFILE...",
            command=self._open_application_profile_dialog,
        ).pack(side="left", padx=(8, 0))

        self.ttk.Label(frame, textvariable=self.path_text).pack(anchor="w")
        self.ttk.Label(frame, textvariable=self.info_text).pack(anchor="w")

        self.text = self.tk.Text(frame, wrap="none", undo=True)
        self.text.pack(fill="both", expand=True, pady=8)
        self.text.bind("<KeyRelease>", self._on_text_change)
        self.root.bind("<Control-s>", lambda _event: self._save())

        bottom = self.ttk.Frame(frame)
        bottom.pack(fill="x")
        self.ttk.Label(bottom, textvariable=self.status_text).pack(side="left")

    def _selected_component_id(self) -> str:
        return self.labels[self.selected_label.get()]

    def _refresh_integration_inventory(self) -> None:
        intake = self.component_manager.intake_sources()
        self.intake_paths = {path.name: path for path in intake}
        intake_values = list(self.intake_paths)
        self.intake_selector.configure(values=intake_values)
        self.intake_label.set(intake_values[0] if intake_values else "")

        bays = self.adapter.get_available_expansion_bays()
        self.bay_ids = {
            f'{bay["slot_id"]} [{str(bay["label"]).upper()}]': str(bay["slot_id"])
            for bay in bays
        }
        bay_values = list(self.bay_ids)
        self.bay_selector.configure(values=bay_values)
        self.bay_label.set(bay_values[0] if bay_values else "")

    def _refresh_script_inventory(self, component_id: str) -> None:
        self.scripts = self.adapter.get_editable_scripts()
        self.labels = {
            f"{script.component_id} [{script.status}]": script.component_id
            for script in self.scripts
        }
        self.selector.configure(values=list(self.labels))
        for label, registered_id in self.labels.items():
            if registered_id == component_id:
                self.selected_label.set(label)
                self._load_selected()
                return
        raise RegistryValidationError(
            f'integrated component "{component_id}" is absent from editable inventory'
        )

    def _stage_source(self) -> None:
        selected = self.filedialog.askopenfilename(
            title="Add Python source to intake",
            filetypes=(("Python source", "*.py"),),
        )
        if not selected:
            return
        try:
            staged = self.component_manager.stage_source(Path(selected))
            self._refresh_integration_inventory()
            self.intake_label.set(staged.name)
            self.status_text.set(f"STAGED - {staged.name}")
        except Exception as exc:
            _report_exception(exc, operation="stage_source", target=Path(selected))
            self.status_text.set(f"STAGING FAILED: {exc}")

    def _open_integration_dialog(self) -> None:
        source = self.intake_paths.get(self.intake_label.get())
        slot_id = self.bay_ids.get(self.bay_label.get())
        if source is None or slot_id is None:
            self.status_text.set("INTEGRATION REJECTED: select an intake source and bay")
            return
        try:
            inferred_entry_points = self.component_manager.inspect_source_entry_points(source)
        except Exception as exc:
            _report_exception(exc, operation="inspect_intake_source", target=source)
            self.status_text.set(f"SOURCE INSPECTION FAILED: {exc}")
            return

        dialog = self.tk.Toplevel(self.root)
        dialog.title(f"Integrate {source.name} into {slot_id}")
        dialog.transient(self.root)
        dialog.grab_set()
        body = self.ttk.Frame(dialog, padding=10)
        body.pack(fill="both", expand=True)

        fields: dict[str, object] = {
            "component_id": self.tk.StringVar(value=source.stem),
            "display_name": self.tk.StringVar(value=source.stem.replace("_", " ").title()),
            "role": self.tk.StringVar(value="service"),
            "contract": self.tk.StringVar(value="service"),
            "entry_points": self.tk.StringVar(value=", ".join(inferred_entry_points)),
            "depends_on": self.tk.StringVar(value=""),
            "calls": self.tk.StringVar(value=""),
            "resolves": self.tk.StringVar(value=""),
            "replaces": self.tk.StringVar(value=""),
            "config_keys": self.tk.StringVar(value=""),
            "notes": self.tk.StringVar(value=""),
        }
        role_values = (
            "service",
            "application",
            "workflow",
            "integration",
            "engine",
            "provider",
            "database",
            "api",
            "cli",
            "expansion",
        )
        contract_values = ("none", *get_contract_names())
        for row, (name, variable) in enumerate(fields.items()):
            self.ttk.Label(body, text=name.replace("_", " ").title() + ":").grid(
                row=row,
                column=0,
                sticky="w",
                padx=(0, 8),
                pady=3,
            )
            if name == "role":
                control = self.ttk.Combobox(
                    body,
                    textvariable=variable,
                    values=role_values,
                    state="normal",
                    width=48,
                )
            elif name == "contract":
                control = self.ttk.Combobox(
                    body,
                    textvariable=variable,
                    values=contract_values,
                    state="readonly",
                    width=48,
                )
            else:
                control = self.ttk.Entry(body, textvariable=variable, width=51)
            control.grid(row=row, column=1, sticky="ew", pady=3)
        body.columnconfigure(1, weight=1)

        buttons = self.ttk.Frame(body)
        buttons.grid(row=len(fields), column=0, columnspan=2, sticky="e", pady=(10, 0))
        self.ttk.Button(buttons, text="CANCEL", command=dialog.destroy).pack(
            side="right"
        )
        self.ttk.Button(
            buttons,
            text="INTEGRATE",
            command=lambda: self._integrate_from_dialog(
                dialog,
                source,
                slot_id,
                fields,
            ),
        ).pack(side="right", padx=(0, 8))

    def _integrate_batch(self) -> None:
        if self._confirm_dirty_action() is False:
            return
        selected = self.filedialog.askopenfilename(
            title="Select atomic batch integration plan",
            filetypes=(("JSON plan", "*.json"),),
        )
        if not selected:
            return
        plan_path = Path(selected)
        try:
            result = self.component_manager.integrate_batch(
                BatchIntegrationRequest(plan_path=plan_path, run_tests=True)
            )
            self._refresh_integration_inventory()
            self._refresh_script_inventory(result.component_ids[-1])
            self.status_text.set(
                "BATCH INTEGRATED - " + ", ".join(result.component_ids)
            )
        except Exception as exc:
            _report_exception(exc, operation="integrate_batch", target=plan_path)
            self.status_text.set(f"BATCH INTEGRATION FAILED: {exc}")

    def _open_application_profile_dialog(self) -> None:
        if self._confirm_dirty_action() is False:
            return
        try:
            profile = load_application_profile()
        except Exception as exc:
            _report_exception(exc, operation="load_application_profile")
            self.status_text.set(f"PROFILE LOAD FAILED: {exc}")
            return

        dialog = self.tk.Toplevel(self.root)
        dialog.title("Configure application profile")
        dialog.transient(self.root)
        dialog.grab_set()
        body = self.ttk.Frame(dialog, padding=10)
        body.pack(fill="both", expand=True)
        fields: dict[str, object] = {
            "profile_id": self.tk.StringVar(value=profile.profile_id),
            "application_name": self.tk.StringVar(value=profile.application_name),
            "entry_component": self.tk.StringVar(value=profile.entry_component or ""),
            "entry_point": self.tk.StringVar(value=profile.entry_point or ""),
            "argument_mode": self.tk.StringVar(value=profile.argument_mode),
            "smoke_test_entry_point": self.tk.StringVar(
                value=profile.smoke_test_entry_point or ""
            ),
            "active_gui": self.tk.StringVar(value=profile.active_gui),
            "disabled_guis": self.tk.StringVar(value=", ".join(profile.disabled_guis)),
            "strained_modules": self.tk.StringVar(
                value=", ".join(profile.strained_modules)
            ),
            "active_expansions": self.tk.StringVar(
                value=", ".join(profile.active_expansions)
            ),
            "active_database_provider": self.tk.StringVar(
                value=profile.active_database_provider or ""
            ),
        }
        gui_components = tuple(
            sorted(
                BUILTIN_GUI_COMPONENTS.union(
                    script.component_id
                    for script in self.scripts
                    if script.role == "gui"
                    and script.contract == "gui"
                    and script.expansion_slot is not None
                )
            )
        )
        database_components = (
            "",
            *sorted(
                script.component_id
                for script in self.scripts
                if script.role == "database"
                and script.contract == "database"
                and script.expansion_slot is not None
            ),
        )
        for row, (name, variable) in enumerate(fields.items()):
            self.ttk.Label(body, text=name.replace("_", " ").title() + ":").grid(
                row=row,
                column=0,
                sticky="w",
                padx=(0, 8),
                pady=3,
            )
            if name == "argument_mode":
                control = self.ttk.Combobox(
                    body,
                    textvariable=variable,
                    values=("none", "argv"),
                    state="readonly",
                    width=48,
                )
            elif name == "active_gui":
                control = self.ttk.Combobox(
                    body,
                    textvariable=variable,
                    values=gui_components,
                    state="readonly",
                    width=48,
                )
            elif name == "active_database_provider":
                control = self.ttk.Combobox(
                    body,
                    textvariable=variable,
                    values=database_components,
                    state="readonly",
                    width=48,
                )
            else:
                control = self.ttk.Entry(body, textvariable=variable, width=51)
            control.grid(row=row, column=1, sticky="ew", pady=3)
        body.columnconfigure(1, weight=1)
        buttons = self.ttk.Frame(body)
        buttons.grid(row=len(fields), column=0, columnspan=2, sticky="e", pady=(10, 0))
        self.ttk.Button(buttons, text="CANCEL", command=dialog.destroy).pack(
            side="right"
        )
        self.ttk.Button(
            buttons,
            text="CONFIGURE",
            command=lambda: self._configure_application_profile(dialog, fields),
        ).pack(side="right", padx=(0, 8))

    def _configure_application_profile(
        self,
        dialog: object,
        fields: dict[str, object],
    ) -> None:
        values = {
            name: str(variable.get()).strip()  # type: ignore[attr-defined]
            for name, variable in fields.items()
        }
        try:
            result = self.component_manager.configure_application_profile(
                ApplicationProfileRequest(
                    profile_id=values["profile_id"],
                    application_name=values["application_name"],
                    entry_component=values["entry_component"],
                    entry_point=values["entry_point"],
                    argument_mode=values["argument_mode"],
                    smoke_test_entry_point=values["smoke_test_entry_point"],
                    active_gui=values["active_gui"],
                    disabled_guis=_split_csv(values["disabled_guis"]),
                    strained_modules=_split_csv(values["strained_modules"]),
                    active_expansions=_split_csv(values["active_expansions"]),
                    active_database_provider=(
                        values["active_database_provider"] or None
                    ),
                    run_tests=True,
                )
            )
            dialog.destroy()  # type: ignore[attr-defined]
            current_component = (
                self.current_document.component.component_id
                if self.current_document is not None
                else result.profile.entry_component
            )
            if current_component is not None:
                self._refresh_script_inventory(current_component)
            self.status_text.set(
                f"APPLICATION PROFILE CONFIGURED - {result.profile.profile_id}"
            )
        except Exception as exc:
            _report_exception(exc, operation="configure_application_profile")
            self.status_text.set(f"PROFILE UPDATE FAILED: {exc}")

    def _integrate_from_dialog(
        self,
        dialog: object,
        source: Path,
        slot_id: str,
        fields: dict[str, object],
    ) -> None:
        values = {
            name: str(variable.get()).strip()  # type: ignore[attr-defined]
            for name, variable in fields.items()
        }
        try:
            request = IntegrationRequest(
                slot_id=slot_id,
                source_path=source,
                component_id=values["component_id"],
                display_name=values["display_name"],
                role=values["role"],
                contract=None if values["contract"] == "none" else values["contract"],
                entry_points=_split_csv(values["entry_points"]),
                depends_on=_split_csv(values["depends_on"]),
                calls=_split_csv(values["calls"]),
                resolves=_split_csv(values["resolves"]),
                replaces=values["replaces"] or None,
                config_keys=_split_csv(values["config_keys"]),
                notes=values["notes"],
                run_tests=True,
            )
            result = self.component_manager.integrate(request)
            dialog.destroy()  # type: ignore[attr-defined]
            self._refresh_integration_inventory()
            self._refresh_script_inventory(result.component_id)
            self.status_text.set(
                f"INTEGRATED - {result.slot_id} -> {result.component_id}"
            )
        except Exception as exc:
            _report_exception(
                exc,
                operation="integrate_component",
                component_id=values.get("component_id") or None,
                target=source,
            )
            self.status_text.set(f"INTEGRATION FAILED: {exc}")

    def _open_metadata_dialog(self) -> None:
        if self.current_document is None:
            self.status_text.set("METADATA UPDATE REJECTED: no document loaded")
            return
        if self._confirm_dirty_action() is False:
            return
        component = self.current_document.component
        if component.expansion_slot is None:
            self.status_text.set(
                "METADATA UPDATE REJECTED: selected component is not assigned to a bay"
            )
            return

        dialog = self.tk.Toplevel(self.root)
        dialog.title(f"Update metadata for {component.component_id}")
        dialog.transient(self.root)
        dialog.grab_set()
        body = self.ttk.Frame(dialog, padding=10)
        body.pack(fill="both", expand=True)

        fields: dict[str, object] = {
            "display_name": self.tk.StringVar(value=component.display_name),
            "role": self.tk.StringVar(value=component.role),
            "contract": self.tk.StringVar(value=component.contract or "none"),
            "entry_points": self.tk.StringVar(value=", ".join(component.entry_points)),
            "depends_on": self.tk.StringVar(value=", ".join(component.depends_on)),
            "calls": self.tk.StringVar(value=", ".join(component.calls)),
            "resolves": self.tk.StringVar(value=", ".join(component.resolves)),
            "replaces": self.tk.StringVar(value=component.replaces or ""),
            "config_keys": self.tk.StringVar(value=", ".join(component.config_keys)),
            "notes": self.tk.StringVar(value=component.notes),
        }
        role_values = tuple(
            dict.fromkeys(
                (
                    component.role,
                    "service",
                    "application",
                    "workflow",
                    "integration",
                    "engine",
                    "provider",
                    "database",
                    "api",
                    "cli",
                    "expansion",
                )
            )
        )
        contract_values = ("none", *get_contract_names())
        for row, (name, variable) in enumerate(fields.items()):
            self.ttk.Label(body, text=name.replace("_", " ").title() + ":").grid(
                row=row,
                column=0,
                sticky="w",
                padx=(0, 8),
                pady=3,
            )
            if name == "role":
                control = self.ttk.Combobox(
                    body,
                    textvariable=variable,
                    values=role_values,
                    state="normal",
                    width=48,
                )
            elif name == "contract":
                control = self.ttk.Combobox(
                    body,
                    textvariable=variable,
                    values=contract_values,
                    state="readonly",
                    width=48,
                )
            else:
                control = self.ttk.Entry(body, textvariable=variable, width=51)
            control.grid(row=row, column=1, sticky="ew", pady=3)
        body.columnconfigure(1, weight=1)

        buttons = self.ttk.Frame(body)
        buttons.grid(row=len(fields), column=0, columnspan=2, sticky="e", pady=(10, 0))
        self.ttk.Button(buttons, text="CANCEL", command=dialog.destroy).pack(
            side="right"
        )
        self.ttk.Button(
            buttons,
            text="UPDATE",
            command=lambda: self._update_metadata_from_dialog(
                dialog,
                component.component_id,
                fields,
            ),
        ).pack(side="right", padx=(0, 8))

    def _update_metadata_from_dialog(
        self,
        dialog: object,
        component_id: str,
        fields: dict[str, object],
    ) -> None:
        values = {
            name: str(variable.get()).strip()  # type: ignore[attr-defined]
            for name, variable in fields.items()
        }
        try:
            request = AssignmentUpdateRequest(
                component_id=component_id,
                display_name=values["display_name"],
                role=values["role"],
                contract=None if values["contract"] == "none" else values["contract"],
                entry_points=_split_csv(values["entry_points"]),
                depends_on=_split_csv(values["depends_on"]),
                calls=_split_csv(values["calls"]),
                resolves=_split_csv(values["resolves"]),
                replaces=values["replaces"] or None,
                config_keys=_split_csv(values["config_keys"]),
                notes=values["notes"],
                run_tests=True,
            )
            result = self.component_manager.update_assignment(request)
            dialog.destroy()  # type: ignore[attr-defined]
            self._refresh_integration_inventory()
            self._refresh_script_inventory(result.component_id)
            self.status_text.set(f"METADATA UPDATED - {result.component_id}")
        except Exception as exc:
            _report_exception(
                exc,
                operation="update_assignment_metadata",
                component_id=component_id,
            )
            self.status_text.set(f"METADATA UPDATE FAILED: {exc}")

    def _on_select(self, _event: object) -> None:
        if self._confirm_dirty_action() is False:
            if self.current_document is not None:
                previous = self.current_document.component.component_id
                for label, component_id in self.labels.items():
                    if component_id == previous:
                        self.selected_label.set(label)
                        break
            return
        self._load_selected()

    def _load_selected(self) -> None:
        try:
            document = self.loader.load(self._selected_component_id())
            self.current_document = document
            self.text.delete("1.0", "end")
            self.text.insert("1.0", document.original_text)
            self.path_text.set(f"File: {document.path}")
            self.info_text.set(
                f"Component: {document.component.component_id} | "
                f"Role: {document.component.role} | Status: {document.component.status}"
            )
            self.status_text.set("CLEAN")
        except Exception as exc:
            _report_exception(
                exc,
                operation="load",
                component_id=self._selected_component_id(),
            )
            self.status_text.set(f"LOAD FAILED: {exc}")

    def _reload(self) -> None:
        if self._confirm_dirty_action() is False:
            return
        self._load_selected()

    def _save(self) -> None:
        if self.current_document is None:
            self.status_text.set("SAVE REJECTED: no document loaded")
            return
        try:
            proposed_text = self.text.get("1.0", "end-1c")
            result = self.writer.save(self.current_document, proposed_text)
            self.status_text.set(f"SAVED - {result.component_id}")
        except Exception as exc:
            _report_exception(
                exc,
                operation="atomic_save",
                component_id=self.current_document.component.component_id,
                target=self.current_document.path,
            )
            self.status_text.set(f"SAVE FAILED: {exc}")

    def _on_text_change(self, _event: object) -> None:
        if self.current_document is None:
            return
        current = self.text.get("1.0", "end-1c")
        self.current_document.dirty = current != self.current_document.original_text
        self.status_text.set("MODIFIED" if self.current_document.dirty else "CLEAN")

    def _confirm_dirty_action(self) -> bool:
        if self.current_document is None or not self.current_document.dirty:
            return True
        answer = self.messagebox.askyesnocancel(
            "Unsaved changes",
            "Save current changes before continuing?",
        )
        if answer is None:
            return False
        if answer is True:
            self._save()
            return self.current_document is not None and not self.current_document.dirty
        return True

    def _on_close(self) -> None:
        if self._confirm_dirty_action():
            self.root.destroy()


def main() -> int:
    try:
        AtomicCodeEditorApp().run()
        return 0
    except Exception as exc:
        _report_exception(exc, operation="startup")
        return 1


def _script_from_mapping(data: dict[str, Any], project_root: Path) -> EditableScript:
    component_id = data.get("component_id") or data.get("id")
    if not isinstance(component_id, str):
        raise RegistryValidationError("editable script entry missing component ID")
    raw_path = data.get("canonical_path") or data.get("path") or data.get("module_path")
    if not isinstance(raw_path, str):
        raise RegistryValidationError(f'component "{component_id}" missing canonical path')
    path = Path(raw_path).expanduser()
    if not path.is_absolute():
        path = project_root / path
    return EditableScript(
        component_id=component_id,
        display_name=str(data.get("display_name") or component_id),
        path=path,
        role=str(data.get("role") or "unknown"),
        status=str(data.get("status") or "UNKNOWN"),
        editable=bool(data.get("editable")),
        strained=bool(data.get("strained")),
        contract=data.get("contract") if isinstance(data.get("contract"), str) else None,
        entry_points=tuple(data.get("entry_points") or ()),
        expansion_slot=(
            data.get("expansion_slot")
            if isinstance(data.get("expansion_slot"), str)
            else None
        ),
        depends_on=tuple(data.get("depends_on") or ()),
        calls=tuple(data.get("calls") or ()),
        resolves=tuple(data.get("resolves") or ()),
        replaces=data.get("replaces") if isinstance(data.get("replaces"), str) else None,
        config_keys=tuple(data.get("config_keys") or ()),
        notes=str(data.get("notes") or ""),
    )


def _authorize_source_path(path: Path, project_root: Path) -> None:
    resolved_root = project_root.resolve()
    if path.is_symlink():
        raise RegistryValidationError(f'editable source must not be a symlink: {path}')
    resolved_path = path.resolve()
    try:
        resolved_path.relative_to(resolved_root)
    except ValueError as exc:
        raise RegistryValidationError(
            f'editable source "{resolved_path}" is outside project root "{resolved_root}"'
        ) from exc
    if not resolved_path.exists():
        raise RegistryValidationError(f'editable source does not exist: {resolved_path}')
    if not resolved_path.is_file():
        raise RegistryValidationError(f'editable source is not a regular file: {resolved_path}')
    if resolved_path.suffix not in PERMITTED_SUFFIXES:
        raise RegistryValidationError(f'editable source has disallowed suffix: {resolved_path}')


def _read_regular_file(path: Path) -> tuple[bytes, os.stat_result]:
    flags = os.O_RDONLY
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    try:
        fd = os.open(path, flags)
    except OSError as exc:
        raise SourceLoadError(f"failed to open regular source file without symlinks: {path}") from exc
    try:
        snapshot = os.fstat(fd)
        if not stat.S_ISREG(snapshot.st_mode):
            raise SourceLoadError(f"source is not a regular file: {path}")
        with os.fdopen(fd, "rb") as handle:
            fd = -1
            raw = handle.read()
    finally:
        if fd >= 0:
            os.close(fd)
    return raw, snapshot


def _detect_python_encoding(raw: bytes) -> str:
    readline = iter(raw.splitlines(keepends=True)).__next__
    try:
        encoding, _ = tokenize.detect_encoding(readline)
    except StopIteration:
        return "utf-8"
    except SyntaxError as exc:
        raise SourceLoadError("failed to detect Python source encoding") from exc
    return encoding


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _split_csv(value: str) -> tuple[str, ...]:
    return tuple(item.strip() for item in value.split(",") if item.strip())


def _fsync_directory(directory: Path) -> None:
    if not hasattr(os, "O_DIRECTORY"):
        return
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


class _exclusive_source_lock:
    def __init__(self, target_path: Path) -> None:
        self.lock_path = target_path.with_name(f".{target_path.name}.atomic_lock")
        self.lock: FileLock | None = None

    def __enter__(self) -> None:
        self.lock = FileLock(self.lock_path, blocking=False)
        try:
            self.lock.__enter__()
        except FileLockUnavailable as exc:
            self.lock = None
            raise SaveRejectedError(
                f"save lock is already held for {self.lock_path}"
            ) from exc

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        if self.lock is None:
            return
        self.lock.__exit__(exc_type, exc, tb)
        self.lock = None


def _report_exception(
    exc: BaseException,
    *,
    operation: str,
    component_id: str | None = None,
    target: Path | None = None,
) -> None:
    print("=" * 60, file=sys.stderr)
    print("ATOMIC CODE EDITOR FATAL EXCEPTION", file=sys.stderr)
    print("=" * 60, file=sys.stderr)
    print("Component: atomic_code_editor", file=sys.stderr)
    if component_id:
        print(f"Selected module: {component_id}", file=sys.stderr)
    if target:
        print(f"Target: {target}", file=sys.stderr)
    print(f"Operation: {operation}", file=sys.stderr)
    print(f"{type(exc).__name__}: {exc}", file=sys.stderr)
    print("Traceback:", file=sys.stderr)
    traceback.print_exception(type(exc), exc, exc.__traceback__, file=sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
