"""Transactional intake and assignment manager for A-ZZ expansion bays."""

from __future__ import annotations

import argparse
import ast
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import traceback
from typing import Any

SCRIPT_PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(SCRIPT_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(SCRIPT_PROJECT_ROOT))

from config.settings import PROJECT_ROOT
from config.application_profile import (
    ApplicationProfile,
    BUILTIN_GUI_COMPONENTS,
    PROFILE_PATH,
    application_profile_from_document,
    load_application_profile,
    validate as validate_application_profile,
)
from core.contracts import get_contract, get_contract_names
from core.file_lock import FileLock
from expansion.registry import (
    ASSIGNMENTS_PATH,
    BAY_ROOT,
    BayDefinition,
    audit_bays,
    available_bays,
    get_bay,
    get_bay_by_component_id,
    load_assignments,
    normalize_slot_id,
    slot_ids,
)


INTAKE_ROOT = PROJECT_ROOT / "intake"
REGISTRY_LOCK_PATH = PROJECT_ROOT / "expansion" / ".assignments.lock"
PROFILE_LOCK_PATH = PROJECT_ROOT / "config" / ".application_profile.lock"
COMPONENT_ID_PATTERN = re.compile(r"^[a-z][a-z0-9_]*$")


class ComponentManagerError(RuntimeError):
    """Raised when staging or integration cannot complete safely."""


class IntegrationValidationError(ComponentManagerError):
    """Raised before project files are changed."""


class IntegrationRollbackError(ComponentManagerError):
    """Raised when integration fails and restoration also fails."""


@dataclass(frozen=True)
class IntegrationRequest:
    slot_id: str
    source_path: Path
    component_id: str
    display_name: str
    role: str
    contract: str | None
    entry_points: tuple[str, ...]
    depends_on: tuple[str, ...] = ()
    calls: tuple[str, ...] = ()
    resolves: tuple[str, ...] = ()
    replaces: str | None = None
    config_keys: tuple[str, ...] = ()
    notes: str = ""
    run_tests: bool = True


@dataclass(frozen=True)
class AssignmentUpdateRequest:
    component_id: str
    display_name: str
    role: str
    contract: str | None
    entry_points: tuple[str, ...]
    depends_on: tuple[str, ...]
    calls: tuple[str, ...]
    replaces: str | None
    config_keys: tuple[str, ...]
    notes: str
    resolves: tuple[str, ...] = ()
    run_tests: bool = True


@dataclass(frozen=True)
class IntegrationResult:
    status: str
    slot_id: str
    component_id: str
    target_path: Path
    validation_commands: tuple[tuple[str, ...], ...]


@dataclass(frozen=True)
class ApplicationProfileRequest:
    profile_id: str
    application_name: str
    entry_component: str
    entry_point: str
    argument_mode: str
    smoke_test_entry_point: str
    active_gui: str
    disabled_guis: tuple[str, ...]
    strained_modules: tuple[str, ...]
    active_expansions: tuple[str, ...]
    active_database_provider: str | None
    run_tests: bool = True


@dataclass(frozen=True)
class ApplicationProfileResult:
    status: str
    profile: ApplicationProfile
    target_path: Path
    validation_commands: tuple[tuple[str, ...], ...]


@dataclass(frozen=True)
class BatchIntegrationRequest:
    plan_path: Path
    run_tests: bool = True


@dataclass(frozen=True)
class BatchIntegrationResult:
    status: str
    component_ids: tuple[str, ...]
    target_paths: tuple[Path, ...]
    profile: ApplicationProfile | None
    validation_commands: tuple[tuple[str, ...], ...]


class ComponentManager:
    """One API used by both the CLI and atomic editor."""

    def available_bays(self) -> tuple[BayDefinition, ...]:
        audit_bays()
        return available_bays()

    def initialize_missing_bays(self) -> tuple[Path, ...]:
        assignments = load_assignments()
        created: list[Path] = []
        BAY_ROOT.mkdir(parents=True, exist_ok=True)
        for slot_id in slot_ids():
            path = BAY_ROOT / f"{slot_id}.py"
            if path.exists():
                continue
            if slot_id in assignments:
                raise ComponentManagerError(
                    f'assigned bay source is missing and cannot be regenerated: "{slot_id}"'
                )
            raw = _unassigned_bay_source(slot_id).encode("utf-8")
            _atomic_write(path, raw, mode=0o644)
            created.append(path)
        return tuple(created)

    def intake_sources(self) -> tuple[Path, ...]:
        INTAKE_ROOT.mkdir(parents=True, exist_ok=True)
        return tuple(
            sorted(
                path
                for path in INTAKE_ROOT.iterdir()
                if path.is_file() and not path.is_symlink() and path.suffix == ".py"
            )
        )

    def inspect_source_entry_points(self, source_path: Path) -> tuple[str, ...]:
        _source_bytes, definitions = _inspect_source(source_path.expanduser().resolve())
        return tuple(sorted(definitions))

    def stage_source(self, source_path: Path) -> Path:
        source = source_path.expanduser().resolve()
        _validate_source_file(source)
        INTAKE_ROOT.mkdir(parents=True, exist_ok=True)
        target = INTAKE_ROOT / source.name
        if target.exists():
            raise ComponentManagerError(f"intake source already exists: {target}")
        _atomic_write(target, source.read_bytes(), mode=0o644)
        return target

    def integrate(self, request: IntegrationRequest) -> IntegrationResult:
        normalized_slot = normalize_slot_id(request.slot_id)
        source = request.source_path.expanduser().resolve()
        source_bytes, definitions = _inspect_source(source)
        _validate_request(request, definitions)

        commands: list[tuple[str, ...]] = [
            (sys.executable, "logic_path.py", "--validate"),
        ]
        if request.run_tests:
            commands.append(
                (sys.executable, "-m", "pytest", "-p", "no:cacheprovider")
            )

        with FileLock(REGISTRY_LOCK_PATH):
            audit_bays()
            bay = get_bay(normalized_slot)
            if bay.assigned:
                raise ComponentManagerError(
                    f'expansion bay "{normalized_slot}" is already assigned to '
                    f'"{bay.component_id}"'
                )
            assignments_bytes = ASSIGNMENTS_PATH.read_bytes()
            target_bytes = bay.path.read_bytes()
            target_mode = bay.path.stat().st_mode & 0o777
            assignments = load_assignments()
            assignments[normalized_slot] = _assignment_from_request(request)
            _synchronize_assigned_replacement(
                assignments,
                replacement_id=request.component_id,
                previous_target=None,
                next_target=request.replaces,
            )
            next_document = {
                "schema_version": 1,
                "assignments": {
                    key: assignments[key]
                    for key in sorted(assignments)
                },
            }
            next_assignments_bytes = (
                json.dumps(next_document, indent=2, sort_keys=False) + "\n"
            ).encode("utf-8")

            try:
                _atomic_write(bay.path, source_bytes, mode=target_mode)
                _atomic_write(ASSIGNMENTS_PATH, next_assignments_bytes, mode=0o644)
                audit_bays()
                for command in commands:
                    _run_required_command(command)
            except BaseException as integration_error:
                try:
                    _atomic_write(bay.path, target_bytes, mode=target_mode)
                    _atomic_write(ASSIGNMENTS_PATH, assignments_bytes, mode=0o644)
                    audit_bays()
                except BaseException as rollback_error:
                    raise IntegrationRollbackError(
                        f'integration failed and rollback also failed for "{normalized_slot}"'
                    ) from rollback_error
                raise ComponentManagerError(
                    f'integration failed; "{normalized_slot}" was restored to UNASSIGNED'
                ) from integration_error

        return IntegrationResult(
            status="INTEGRATION SUCCESSFUL",
            slot_id=normalized_slot,
            component_id=request.component_id,
            target_path=bay.path,
            validation_commands=tuple(commands),
        )

    def update_assignment(
        self,
        request: AssignmentUpdateRequest,
    ) -> IntegrationResult:
        commands = _required_validation_commands(request.run_tests)

        with FileLock(REGISTRY_LOCK_PATH):
            audit_bays()
            bay = get_bay_by_component_id(request.component_id)
            if not bay.assigned:
                raise ComponentManagerError(
                    f'component "{request.component_id}" is not assigned to a bay'
                )
            source_lock_path = bay.path.with_name(f".{bay.path.name}.atomic_lock")
            with FileLock(source_lock_path):
                _source_bytes, definitions = _inspect_source(bay.path)
                _validate_request(request, definitions)
                assignments_bytes = ASSIGNMENTS_PATH.read_bytes()
                assignments = load_assignments()
                current = assignments[bay.slot_id]
                updated = _assignment_from_request(request)
                updated["status"] = current["status"]
                updated["replaced_by"] = current.get("replaced_by")
                updated["editable"] = current.get("editable", True)
                assignments[bay.slot_id] = updated
                _synchronize_assigned_replacement(
                    assignments,
                    replacement_id=request.component_id,
                    previous_target=current.get("replaces"),
                    next_target=request.replaces,
                )
                next_document = {
                    "schema_version": 1,
                    "assignments": {
                        key: assignments[key]
                        for key in sorted(assignments)
                    },
                }
                next_assignments_bytes = (
                    json.dumps(next_document, indent=2, sort_keys=False) + "\n"
                ).encode("utf-8")

                try:
                    _atomic_write(ASSIGNMENTS_PATH, next_assignments_bytes, mode=0o644)
                    audit_bays()
                    for command in commands:
                        _run_required_command(command)
                except BaseException as update_error:
                    try:
                        _atomic_write(ASSIGNMENTS_PATH, assignments_bytes, mode=0o644)
                        audit_bays()
                    except BaseException as rollback_error:
                        raise IntegrationRollbackError(
                            f'assignment update failed and rollback also failed for '
                            f'"{request.component_id}"'
                        ) from rollback_error
                    raise ComponentManagerError(
                        f'assignment update failed; "{request.component_id}" metadata was restored'
                    ) from update_error

        return IntegrationResult(
            status="ASSIGNMENT UPDATE SUCCESSFUL",
            slot_id=bay.slot_id,
            component_id=request.component_id,
            target_path=bay.path,
            validation_commands=commands,
        )

    def configure_application_profile(
        self,
        request: ApplicationProfileRequest,
    ) -> ApplicationProfileResult:
        profile = ApplicationProfile(
            profile_id=request.profile_id,
            application_name=request.application_name,
            configured=True,
            entry_component=request.entry_component,
            entry_point=request.entry_point,
            argument_mode=request.argument_mode,
            smoke_test_entry_point=request.smoke_test_entry_point,
            active_gui=request.active_gui,
            disabled_guis=request.disabled_guis,
            strained_modules=request.strained_modules,
            active_expansions=request.active_expansions,
            active_database_provider=request.active_database_provider,
        )
        validate_application_profile(profile)
        commands = _required_validation_commands(
            request.run_tests,
            run_application_smoke=True,
        )
        next_profile_bytes = (
            json.dumps(profile.as_document(), indent=2, sort_keys=False) + "\n"
        ).encode("utf-8")

        with FileLock(REGISTRY_LOCK_PATH), FileLock(PROFILE_LOCK_PATH):
            audit_bays()
            _validate_profile_assignment(profile)
            profile_bytes = PROFILE_PATH.read_bytes()
            profile_mode = PROFILE_PATH.stat().st_mode & 0o777
            try:
                _atomic_write(PROFILE_PATH, next_profile_bytes, mode=profile_mode)
                for command in commands:
                    _run_required_command(command)
            except BaseException as profile_error:
                try:
                    _atomic_write(PROFILE_PATH, profile_bytes, mode=profile_mode)
                    load_application_profile()
                except BaseException as rollback_error:
                    raise IntegrationRollbackError(
                        "application profile update failed and rollback also failed"
                    ) from rollback_error
                raise ComponentManagerError(
                    "application profile update failed; previous profile was restored"
                ) from profile_error

        return ApplicationProfileResult(
            status="APPLICATION PROFILE UPDATE SUCCESSFUL",
            profile=profile,
            target_path=PROFILE_PATH,
            validation_commands=commands,
        )

    def integrate_batch(
        self,
        request: BatchIntegrationRequest,
    ) -> BatchIntegrationResult:
        integrations, profile = _load_batch_plan(request.plan_path)
        commands = _required_validation_commands(
            request.run_tests,
            run_application_smoke=profile is not None,
        )
        inspected: list[tuple[IntegrationRequest, bytes]] = []
        for integration in integrations:
            source = integration.source_path.expanduser().resolve()
            source_bytes, definitions = _inspect_source(source)
            _validate_request(integration, definitions)
            inspected.append((integration, source_bytes))
        _validate_batch_identity(integrations)

        with FileLock(REGISTRY_LOCK_PATH), FileLock(PROFILE_LOCK_PATH):
            audit_bays()
            assignments_bytes = ASSIGNMENTS_PATH.read_bytes()
            profile_bytes = PROFILE_PATH.read_bytes()
            profile_mode = PROFILE_PATH.stat().st_mode & 0o777
            assignments = load_assignments()
            original_bays: dict[Path, tuple[bytes, int]] = {}
            target_paths: list[Path] = []
            for integration, _source_bytes in inspected:
                bay = get_bay(integration.slot_id)
                if bay.assigned:
                    raise ComponentManagerError(
                        f'expansion bay "{bay.slot_id}" is already assigned to '
                        f'"{bay.component_id}"'
                    )
                original_bays[bay.path] = (
                    bay.path.read_bytes(),
                    bay.path.stat().st_mode & 0o777,
                )
                target_paths.append(bay.path)
                assignments[bay.slot_id] = _assignment_from_request(integration)

            for integration, _source_bytes in inspected:
                _synchronize_assigned_replacement(
                    assignments,
                    replacement_id=integration.component_id,
                    previous_target=None,
                    next_target=integration.replaces,
                )
            if profile is not None:
                _validate_profile_against_assignments(profile, assignments)
            next_document = {
                "schema_version": 1,
                "assignments": {
                    key: assignments[key]
                    for key in sorted(assignments)
                },
            }
            next_assignments_bytes = (
                json.dumps(next_document, indent=2, sort_keys=False) + "\n"
            ).encode("utf-8")
            next_profile_bytes = (
                None
                if profile is None
                else (
                    json.dumps(profile.as_document(), indent=2, sort_keys=False) + "\n"
                ).encode("utf-8")
            )

            try:
                for (integration, source_bytes), target_path in zip(
                    inspected,
                    target_paths,
                ):
                    _original_bytes, target_mode = original_bays[target_path]
                    _atomic_write(target_path, source_bytes, mode=target_mode)
                _atomic_write(ASSIGNMENTS_PATH, next_assignments_bytes, mode=0o644)
                if next_profile_bytes is not None:
                    _atomic_write(PROFILE_PATH, next_profile_bytes, mode=profile_mode)
                audit_bays()
                for command in commands:
                    _run_required_command(command)
            except BaseException as batch_error:
                try:
                    for target_path, (target_bytes, target_mode) in original_bays.items():
                        _atomic_write(target_path, target_bytes, mode=target_mode)
                    _atomic_write(ASSIGNMENTS_PATH, assignments_bytes, mode=0o644)
                    _atomic_write(PROFILE_PATH, profile_bytes, mode=profile_mode)
                    audit_bays()
                    load_application_profile()
                except BaseException as rollback_error:
                    raise IntegrationRollbackError(
                        "batch integration failed and batch rollback also failed"
                    ) from rollback_error
                slots = ", ".join(
                    integration.slot_id for integration in integrations
                )
                raise ComponentManagerError(
                    f"batch integration failed; bays {slots}, assignment manifest, "
                    "and application profile were restored"
                ) from batch_error

        return BatchIntegrationResult(
            status="BATCH INTEGRATION SUCCESSFUL",
            component_ids=tuple(
                integration.component_id for integration in integrations
            ),
            target_paths=tuple(target_paths),
            profile=profile,
            validation_commands=commands,
        )

    def audit(self) -> bool:
        audit_bays()
        registered = {bay.path.resolve() for bay in _all_bays()}
        source_files = {
            path.resolve()
            for path in BAY_ROOT.glob("module_*.py")
            if path.is_file()
        }
        if source_files != registered:
            raise ComponentManagerError("physical expansion bay inventory does not match registry")
        return True


def validate() -> bool:
    return ComponentManager().audit()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Manage A-ZZ expansion bays.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("audit", help="audit physical bays and assignments")
    list_command = subparsers.add_parser("list", help="list available and assigned bays")
    list_command.add_argument(
        "--all",
        action="store_true",
        help="print every available bay ID instead of a compact range summary",
    )
    subparsers.add_parser(
        "initialize-bays",
        help="explicitly create missing unassigned A-ZZ bay files",
    )

    stage = subparsers.add_parser("stage", help="copy a Python source file into intake")
    stage.add_argument("source")

    integrate = subparsers.add_parser("integrate", help="assign real source to a bay")
    integrate.add_argument("slot")
    integrate.add_argument("source")
    integrate.add_argument("--id", required=True, dest="component_id")
    integrate.add_argument("--display-name")
    integrate.add_argument("--role", required=True)
    integrate.add_argument(
        "--contract",
        choices=("none", *get_contract_names()),
        default="none",
    )
    integrate.add_argument("--entry-points", required=True)
    integrate.add_argument("--depends-on", default="")
    integrate.add_argument("--calls", default="")
    integrate.add_argument("--resolves", default="")
    integrate.add_argument("--replaces")
    integrate.add_argument("--config-keys", default="")
    integrate.add_argument("--notes", default="")
    integrate.add_argument("--no-tests", action="store_true")

    integrate_batch = subparsers.add_parser(
        "integrate-batch",
        help="atomically integrate a JSON plan of components and optional profile",
    )
    integrate_batch.add_argument("plan")
    integrate_batch.add_argument("--no-tests", action="store_true")

    update = subparsers.add_parser(
        "update",
        help="transactionally update metadata for an assigned component",
    )
    update.add_argument("component_id")
    update.add_argument("--display-name")
    update.add_argument("--role")
    update.add_argument(
        "--contract",
        choices=("none", *get_contract_names()),
        default=None,
    )
    update.add_argument("--entry-points")
    update.add_argument("--depends-on")
    update.add_argument("--calls")
    update.add_argument("--resolves")
    update.add_argument(
        "--replaces",
        help='component ID, or "none" to clear the replacement',
    )
    update.add_argument("--config-keys")
    update.add_argument("--notes")
    update.add_argument("--no-tests", action="store_true")

    profile = subparsers.add_parser(
        "profile",
        help="inspect or transactionally configure the application profile",
    )
    profile_subparsers = profile.add_subparsers(
        dest="profile_command",
        required=True,
    )
    profile_subparsers.add_parser("show", help="print the current application profile")
    configure_profile = profile_subparsers.add_parser(
        "configure",
        help="configure the real application entry component and activation set",
    )
    configure_profile.add_argument("--profile-id", required=True)
    configure_profile.add_argument("--application-name", required=True)
    configure_profile.add_argument("--entry-component", required=True)
    configure_profile.add_argument("--entry-point", required=True)
    configure_profile.add_argument(
        "--argument-mode",
        required=True,
        choices=("none", "argv"),
    )
    configure_profile.add_argument("--smoke-test-entry-point", required=True)
    configure_profile.add_argument("--active-gui", required=True)
    configure_profile.add_argument("--disabled-guis", default="")
    configure_profile.add_argument("--strained-modules", default="")
    configure_profile.add_argument("--active-expansions", required=True)
    configure_profile.add_argument(
        "--database-provider",
        required=True,
        help='assigned database component ID, or "none" for application-owned storage',
    )
    configure_profile.add_argument("--no-tests", action="store_true")

    args = parser.parse_args(argv)
    manager = ComponentManager()
    try:
        if args.command == "audit":
            manager.audit()
            print("COMPONENT MANAGER AUDIT: PASS")
        elif args.command == "list":
            bays = _all_bays()
            assigned = [bay for bay in bays if bay.assigned]
            available = [bay for bay in bays if not bay.assigned]
            print(f"EXPANSION BAYS: {len(bays)}")
            print(f"ASSIGNED: {len(assigned)}")
            for bay in assigned:
                print(f"  {bay.slot_id}: {bay.component_id} [{bay.status}]")
            print(f"AVAILABLE: {len(available)}")
            if args.all:
                print("  " + ", ".join(bay.slot_id for bay in available))
            elif available:
                preview = ", ".join(bay.slot_id for bay in available[:8])
                print(f"  {preview}, ... , {available[-1].slot_id}")
                print("  Use `list --all` for every available bay ID.")
        elif args.command == "initialize-bays":
            created = manager.initialize_missing_bays()
            print(f"EXPANSION BAYS CREATED: {len(created)}")
        elif args.command == "stage":
            target = manager.stage_source(Path(args.source))
            print(f"SOURCE STAGED: {target}")
        elif args.command == "integrate":
            request = IntegrationRequest(
                slot_id=args.slot,
                source_path=Path(args.source),
                component_id=args.component_id,
                display_name=args.display_name or args.component_id,
                role=args.role,
                contract=None if args.contract == "none" else args.contract,
                entry_points=_split_csv(args.entry_points),
                depends_on=_split_csv(args.depends_on),
                calls=_split_csv(args.calls),
                resolves=_split_csv(args.resolves),
                replaces=args.replaces,
                config_keys=_split_csv(args.config_keys),
                notes=args.notes,
                run_tests=not args.no_tests,
            )
            result = manager.integrate(request)
            print(f"{result.status}: {result.slot_id} -> {result.component_id}")
            print(f"TARGET: {result.target_path}")
        elif args.command == "integrate-batch":
            batch_result = manager.integrate_batch(
                BatchIntegrationRequest(
                    plan_path=Path(args.plan),
                    run_tests=not args.no_tests,
                )
            )
            print(
                f"{batch_result.status}: "
                + ", ".join(batch_result.component_ids)
            )
            for target_path in batch_result.target_paths:
                print(f"TARGET: {target_path}")
            if batch_result.profile is not None:
                print(f"PROFILE: {batch_result.profile.profile_id}")
        elif args.command == "update":
            current = get_bay_by_component_id(args.component_id)
            request = AssignmentUpdateRequest(
                component_id=current.component_id,
                display_name=args.display_name or current.display_name,
                role=args.role or current.role,
                contract=(
                    current.contract
                    if args.contract is None
                    else None
                    if args.contract == "none"
                    else args.contract
                ),
                entry_points=(
                    current.entry_points
                    if args.entry_points is None
                    else _split_csv(args.entry_points)
                ),
                depends_on=(
                    current.depends_on
                    if args.depends_on is None
                    else _split_csv(args.depends_on)
                ),
                calls=(
                    current.calls
                    if args.calls is None
                    else _split_csv(args.calls)
                ),
                resolves=(
                    current.resolves
                    if args.resolves is None
                    else _split_csv(args.resolves)
                ),
                replaces=(
                    current.replaces
                    if args.replaces is None
                    else None
                    if args.replaces.lower() == "none"
                    else args.replaces
                ),
                config_keys=(
                    current.config_keys
                    if args.config_keys is None
                    else _split_csv(args.config_keys)
                ),
                notes=current.notes if args.notes is None else args.notes,
                run_tests=not args.no_tests,
            )
            result = manager.update_assignment(request)
            print(f"{result.status}: {result.slot_id} -> {result.component_id}")
        elif args.command == "profile":
            if args.profile_command == "show":
                print(
                    json.dumps(
                        load_application_profile().as_document(),
                        indent=2,
                        sort_keys=False,
                    )
                )
            elif args.profile_command == "configure":
                request = ApplicationProfileRequest(
                    profile_id=args.profile_id,
                    application_name=args.application_name,
                    entry_component=args.entry_component,
                    entry_point=args.entry_point,
                    argument_mode=args.argument_mode,
                    smoke_test_entry_point=args.smoke_test_entry_point,
                    active_gui=args.active_gui,
                    disabled_guis=_split_csv(args.disabled_guis),
                    strained_modules=_split_csv(args.strained_modules),
                    active_expansions=_split_csv(args.active_expansions),
                    active_database_provider=(
                        None
                        if args.database_provider.strip().lower() == "none"
                        else args.database_provider.strip()
                    ),
                    run_tests=not args.no_tests,
                )
                profile_result = manager.configure_application_profile(request)
                print(f"{profile_result.status}: {profile_result.profile.profile_id}")
                print(f"TARGET: {profile_result.target_path}")
            else:  # pragma: no cover - argparse enforces a profile command
                raise ComponentManagerError(
                    f"unknown profile command: {args.profile_command}"
                )
        else:  # pragma: no cover - argparse enforces a command
            raise ComponentManagerError(f"unknown command: {args.command}")
        return 0
    except BaseException as exc:
        print("=" * 60, file=sys.stderr)
        print("COMPONENT MANAGER FATAL EXCEPTION", file=sys.stderr)
        print("=" * 60, file=sys.stderr)
        traceback.print_exception(type(exc), exc, exc.__traceback__, file=sys.stderr)
        return 1


def _all_bays() -> tuple[BayDefinition, ...]:
    from expansion.registry import get_bays

    return get_bays()


def _inspect_source(path: Path) -> tuple[bytes, set[str]]:
    _validate_source_file(path)
    try:
        source_bytes = path.read_bytes()
        source_text = source_bytes.decode("utf-8")
        tree = ast.parse(source_text, filename=str(path))
        compile(source_text, str(path), "exec")
    except (OSError, UnicodeError, SyntaxError) as exc:
        raise IntegrationValidationError(f"source validation failed: {path}") from exc
    _validate_inspection_safe_module(tree, path)
    definitions = {
        node.name
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
    }
    return source_bytes, definitions


def _validate_inspection_safe_module(tree: ast.Module, path: Path) -> None:
    for node in tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.AsyncFunctionDef)):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for expression in (*node.decorator_list, *node.args.defaults, *node.args.kw_defaults):
                    if expression is not None and not _is_safe_definition_expression(expression):
                        raise IntegrationValidationError(
                            f"inspection-unsafe function decorator/default in {path} at line "
                            f"{getattr(expression, 'lineno', node.lineno)}"
                        )
            continue
        if isinstance(node, ast.ClassDef):
            expressions = (*node.decorator_list, *node.bases, *node.keywords)
            for expression in expressions:
                candidate = expression.value if isinstance(expression, ast.keyword) else expression
                if not _is_safe_definition_expression(candidate, allow_dataclass=True):
                    raise IntegrationValidationError(
                        f"inspection-unsafe class declaration in {path} at line {node.lineno}"
                    )
            continue
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
            if isinstance(node.value.value, str):
                continue
        if isinstance(node, ast.Assign) and _is_safe_definition_expression(node.value):
            continue
        if isinstance(node, ast.AnnAssign):
            if node.value is None or _is_safe_definition_expression(node.value):
                continue
        raise IntegrationValidationError(
            f"inspection-unsafe top-level statement in {path} at line "
            f"{getattr(node, 'lineno', 'unknown')}: {type(node).__name__}"
        )


def _is_safe_definition_expression(
    node: ast.AST,
    *,
    allow_dataclass: bool = False,
) -> bool:
    if isinstance(node, (ast.Constant, ast.Name, ast.Attribute)):
        return True
    if isinstance(node, (ast.Tuple, ast.List, ast.Set)):
        return all(_is_safe_definition_expression(item) for item in node.elts)
    if isinstance(node, ast.Dict):
        return all(
            (key is None or _is_safe_definition_expression(key))
            and _is_safe_definition_expression(value)
            for key, value in zip(node.keys, node.values)
        )
    if isinstance(node, ast.UnaryOp):
        return _is_safe_definition_expression(node.operand)
    if isinstance(node, ast.BinOp):
        return _is_safe_definition_expression(node.left) and _is_safe_definition_expression(node.right)
    if isinstance(node, ast.Subscript):
        return _is_safe_definition_expression(node.value) and _is_safe_definition_expression(node.slice)
    if isinstance(node, ast.Call):
        if isinstance(node.func, ast.Name) and node.func.id == "object" and not node.args and not node.keywords:
            return True
        if allow_dataclass:
            function_name = (
                node.func.id
                if isinstance(node.func, ast.Name)
                else node.func.attr
                if isinstance(node.func, ast.Attribute)
                else ""
            )
            return function_name == "dataclass" and all(
                _is_safe_definition_expression(keyword.value)
                for keyword in node.keywords
            )
    return False


def _validate_source_file(path: Path) -> None:
    if path.is_symlink():
        raise IntegrationValidationError(f"source must not be a symlink: {path}")
    if not path.is_file():
        raise IntegrationValidationError(f"source is not a regular file: {path}")
    if path.suffix != ".py":
        raise IntegrationValidationError(f"source must be a Python file: {path}")


def _validate_request(
    request: IntegrationRequest | AssignmentUpdateRequest,
    definitions: set[str],
) -> None:
    if not COMPONENT_ID_PATTERN.fullmatch(request.component_id):
        raise IntegrationValidationError(
            f'invalid component ID "{request.component_id}"; use lowercase snake_case'
        )
    if not request.display_name.strip():
        raise IntegrationValidationError("display_name is required")
    if not request.role.strip():
        raise IntegrationValidationError("role is required")
    if request.replaces == request.component_id:
        raise IntegrationValidationError("a component cannot replace itself")
    if "validate" not in request.entry_points:
        raise IntegrationValidationError("every integrated component must declare validate")
    missing = sorted(set(request.entry_points).difference(definitions))
    if missing:
        raise IntegrationValidationError(
            "source is missing declared entry points: " + ", ".join(missing)
        )
    if request.contract is not None:
        try:
            required = set(get_contract(request.contract))
        except KeyError as exc:
            raise IntegrationValidationError(
                f'unknown contract "{request.contract}"'
            ) from exc
        undeclared = sorted(required.difference(request.entry_points))
        if undeclared:
            raise IntegrationValidationError(
                f'contract "{request.contract}" requires undeclared entry points: '
                + ", ".join(undeclared)
            )


def _assignment_from_request(
    request: IntegrationRequest | AssignmentUpdateRequest,
) -> dict[str, Any]:
    return {
        "component_id": request.component_id,
        "display_name": request.display_name,
        "role": request.role,
        "status": "AVAILABLE",
        "entry_points": list(request.entry_points),
        "depends_on": list(request.depends_on),
        "calls": list(request.calls),
        "resolves": list(request.resolves),
        "replaces": request.replaces,
        "replaced_by": None,
        "config_keys": list(request.config_keys),
        "contract": request.contract,
        "notes": request.notes,
        "editable": True,
    }


def _validate_profile_assignment(profile: ApplicationProfile) -> None:
    _validate_profile_against_assignments(profile, load_assignments())


def _load_batch_plan(
    plan_path: Path,
) -> tuple[tuple[IntegrationRequest, ...], ApplicationProfile | None]:
    path = plan_path.expanduser().resolve()
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise IntegrationValidationError(f"cannot load batch plan: {path}") from exc
    if not isinstance(document, dict):
        raise IntegrationValidationError("batch plan must be a JSON object")
    expected_fields = {"schema_version", "components", "application_profile"}
    unknown = sorted(set(document).difference(expected_fields))
    missing = sorted(expected_fields.difference(document))
    if unknown or missing:
        details = []
        if unknown:
            details.append("unknown fields: " + ", ".join(unknown))
        if missing:
            details.append("missing fields: " + ", ".join(missing))
        raise IntegrationValidationError("invalid batch plan; " + "; ".join(details))
    if document.get("schema_version") != 1:
        raise IntegrationValidationError("batch plan requires schema_version 1")
    components = document.get("components")
    if not isinstance(components, list) or not components:
        raise IntegrationValidationError(
            "batch plan components must be a non-empty array"
        )
    component_fields = {
        "slot_id",
        "source",
        "component_id",
        "display_name",
        "role",
        "contract",
        "entry_points",
        "depends_on",
        "calls",
        "resolves",
        "replaces",
        "config_keys",
        "notes",
    }
    integrations: list[IntegrationRequest] = []
    for index, raw in enumerate(components):
        if not isinstance(raw, dict):
            raise IntegrationValidationError(
                f"batch component {index} must be an object"
            )
        unknown_component_fields = sorted(set(raw).difference(component_fields))
        missing_component_fields = sorted(component_fields.difference(raw))
        if unknown_component_fields or missing_component_fields:
            raise IntegrationValidationError(
                f"batch component {index} fields do not match schema; unknown="
                f"{unknown_component_fields}, missing={missing_component_fields}"
            )
        source_value = _batch_required_string(raw, "source", index)
        source_path = Path(source_value).expanduser()
        if not source_path.is_absolute():
            source_path = path.parent / source_path
        contract = raw.get("contract")
        if contract is not None and not isinstance(contract, str):
            raise IntegrationValidationError(
                f'batch component {index} field "contract" must be null or string'
            )
        replaces = raw.get("replaces")
        if replaces is not None and not isinstance(replaces, str):
            raise IntegrationValidationError(
                f'batch component {index} field "replaces" must be null or string'
            )
        integrations.append(
            IntegrationRequest(
                slot_id=_batch_required_string(raw, "slot_id", index),
                source_path=source_path,
                component_id=_batch_required_string(raw, "component_id", index),
                display_name=_batch_required_string(raw, "display_name", index),
                role=_batch_required_string(raw, "role", index),
                contract=contract,
                entry_points=_batch_string_tuple(raw, "entry_points", index),
                depends_on=_batch_string_tuple(raw, "depends_on", index),
                calls=_batch_string_tuple(raw, "calls", index),
                resolves=_batch_string_tuple(raw, "resolves", index),
                replaces=replaces,
                config_keys=_batch_string_tuple(raw, "config_keys", index),
                notes=_batch_string(raw, "notes", index),
                run_tests=False,
            )
        )
    raw_profile = document.get("application_profile")
    if raw_profile is None:
        profile = None
    elif isinstance(raw_profile, dict):
        try:
            profile = application_profile_from_document(raw_profile)
        except Exception as exc:
            raise IntegrationValidationError(
                "batch application_profile is invalid"
            ) from exc
        if not profile.configured:
            raise IntegrationValidationError(
                "batch application_profile must configure a real application"
            )
    else:
        raise IntegrationValidationError(
            "batch application_profile must be null or an object"
        )
    return tuple(integrations), profile


def _validate_batch_identity(
    integrations: tuple[IntegrationRequest, ...],
) -> None:
    slots = [normalize_slot_id(item.slot_id) for item in integrations]
    component_ids = [item.component_id for item in integrations]
    if len(set(slots)) != len(slots):
        raise IntegrationValidationError("batch plan contains duplicate expansion bays")
    if len(set(component_ids)) != len(component_ids):
        raise IntegrationValidationError("batch plan contains duplicate component IDs")


def _validate_profile_against_assignments(
    profile: ApplicationProfile,
    assignments: dict[str, dict[str, Any]],
) -> None:
    by_component = {
        str(assignment.get("component_id")): assignment
        for assignment in assignments.values()
    }
    entry = by_component.get(profile.entry_component or "")
    if entry is None:
        raise IntegrationValidationError(
            f'application entry component "{profile.entry_component}" is not assigned'
        )
    for entry_point in (profile.entry_point, profile.smoke_test_entry_point):
        if entry_point not in entry.get("entry_points", []):
            raise IntegrationValidationError(
                f'application entry component "{profile.entry_component}" does not '
                f'declare entry point "{entry_point}"'
            )
    for component_id in profile.active_expansions:
        assignment = by_component.get(component_id)
        if assignment is None:
            raise IntegrationValidationError(
                f'active expansion "{component_id}" is not assigned'
            )
        if assignment.get("status") not in {"ACTIVE", "AVAILABLE"}:
            raise IntegrationValidationError(
                f'active expansion "{component_id}" has non-selectable status '
                f'"{assignment.get("status")}"'
            )
    if profile.active_gui not in BUILTIN_GUI_COMPONENTS:
        gui_assignment = by_component.get(profile.active_gui)
        if gui_assignment is None:
            raise IntegrationValidationError(
                f'assigned active GUI "{profile.active_gui}" is not assigned'
            )
        if (
            gui_assignment.get("role") != "gui"
            or gui_assignment.get("contract") != "gui"
        ):
            raise IntegrationValidationError(
                f'assigned active GUI "{profile.active_gui}" must have role and '
                'contract "gui"'
            )
    if profile.active_database_provider is not None:
        database_assignment = by_component.get(profile.active_database_provider)
        if database_assignment is None:
            raise IntegrationValidationError(
                f'active database provider "{profile.active_database_provider}" '
                "is not assigned"
            )
        if (
            database_assignment.get("role") != "database"
            or database_assignment.get("contract") != "database"
        ):
            raise IntegrationValidationError(
                f'active database provider "{profile.active_database_provider}" '
                'must have role and contract "database"'
            )


def _batch_required_string(
    document: dict[str, Any],
    field: str,
    index: int,
) -> str:
    value = document.get(field)
    if not isinstance(value, str) or not value.strip():
        raise IntegrationValidationError(
            f'batch component {index} field "{field}" must be a non-empty string'
        )
    return value.strip()


def _batch_string(document: dict[str, Any], field: str, index: int) -> str:
    value = document.get(field)
    if not isinstance(value, str):
        raise IntegrationValidationError(
            f'batch component {index} field "{field}" must be a string'
        )
    return value


def _batch_string_tuple(
    document: dict[str, Any],
    field: str,
    index: int,
) -> tuple[str, ...]:
    value = document.get(field)
    if not isinstance(value, list) or any(
        not isinstance(item, str) or not item.strip()
        for item in value
    ):
        raise IntegrationValidationError(
            f'batch component {index} field "{field}" must be an array of non-empty strings'
        )
    result = tuple(item.strip() for item in value)
    if len(set(result)) != len(result):
        raise IntegrationValidationError(
            f'batch component {index} field "{field}" contains duplicates'
        )
    return result


def _synchronize_assigned_replacement(
    assignments: dict[str, dict[str, Any]],
    *,
    replacement_id: str,
    previous_target: str | None,
    next_target: str | None,
) -> None:
    if previous_target == next_target:
        return
    by_component_id = {
        str(assignment.get("component_id")): assignment
        for assignment in assignments.values()
    }
    if previous_target in by_component_id:
        old_target = by_component_id[previous_target]
        if old_target.get("replaced_by") == replacement_id:
            old_target["replaced_by"] = None
            if old_target.get("status") == "REPLACED":
                old_target["status"] = "AVAILABLE"
    if next_target in by_component_id:
        new_target = by_component_id[next_target]
        existing_replacement = new_target.get("replaced_by")
        if existing_replacement not in (None, replacement_id):
            raise IntegrationValidationError(
                f'component "{next_target}" is already replaced by '
                f'"{existing_replacement}"'
            )
        new_target["replaced_by"] = replacement_id
        new_target["status"] = "REPLACED"


def _run_required_command(command: tuple[str, ...]) -> None:
    result = subprocess.run(
        command,
        cwd=PROJECT_ROOT,
        text=True,
        capture_output=True,
        check=False,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )
    if result.returncode != 0:
        raise ComponentManagerError(
            "required integration command failed: "
            + " ".join(command)
            + f"\nSTDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}"
        )


def _required_validation_commands(
    run_tests: bool,
    *,
    run_application_smoke: bool = False,
) -> tuple[tuple[str, ...], ...]:
    commands: list[tuple[str, ...]] = [
        (sys.executable, "logic_path.py", "--validate"),
    ]
    if run_application_smoke:
        commands.append(
            (sys.executable, "application_launcher.py", "--smoke-test")
        )
    if run_tests:
        commands.append(
            (sys.executable, "-m", "pytest", "-p", "no:cacheprovider")
        )
    return tuple(commands)


def _atomic_write(path: Path, raw: bytes, *, mode: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, raw_name = tempfile.mkstemp(
        prefix=f".{path.name}.component_tmp_",
        dir=path.parent,
    )
    temp_path = Path(raw_name)
    try:
        os.chmod(temp_path, mode)
        with os.fdopen(fd, "wb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_path, path)
        _fsync_directory(path.parent)
    finally:
        if temp_path.exists():
            temp_path.unlink()


def _fsync_directory(directory: Path) -> None:
    if not hasattr(os, "O_DIRECTORY"):
        return
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _split_csv(value: str) -> tuple[str, ...]:
    return tuple(item.strip() for item in value.split(",") if item.strip())


def _unassigned_bay_source(slot_id: str) -> str:
    return (
        f'"""Structurally valid unassigned expansion bay {slot_id}."""\n\n'
        f'SLOT_ID = "{slot_id}"\n\n\n'
        "def validate() -> bool:\n"
        "    return True\n"
    )


if __name__ == "__main__":
    raise SystemExit(main())
