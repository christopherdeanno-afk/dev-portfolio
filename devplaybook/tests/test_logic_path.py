from __future__ import annotations

from dataclasses import replace
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

from config.settings import ArchitectureConfig
import logic_path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def run_logic_path(*args: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "logic_path.py", *args],
        cwd=PROJECT_ROOT,
        text=True,
        capture_output=True,
        env=env,
        check=False,
    )


def test_architecture_validation_passes() -> None:
    assert logic_path.validate_architecture() is True


def test_cli_json_exports_same_graph() -> None:
    result = run_logic_path("--json")
    assert result.returncode == 0, result.stderr
    exported = json.loads(result.stdout)
    component_ids = {component["id"] for component in exported["components"]}
    assert "logic_path" in component_ids
    assert "atomic_code_editor" in component_ids
    assert {"source": "main", "target": "logic_path", "type": "INITIALIZES"} in exported["edges"]


def test_direct_cli_inspection_has_no_normal_runtime_side_effects(tmp_path: Path) -> None:
    sentinel = tmp_path / "side_effect.txt"
    env = os.environ.copy()
    env["DEVPLAYBOOK_SIDE_EFFECT_SENTINEL"] = str(sentinel)
    result = run_logic_path(env=env)
    assert result.returncode == 0, result.stderr
    assert "APPLICATION LOGIC PATH" in result.stdout
    assert not sentinel.exists()


def test_architecture_imports_do_not_start_network_process_thread_or_tk() -> None:
    probe = r'''
import runpy
import socket
import subprocess
import threading

def blocked(operation):
    def fail(*_args, **_kwargs):
        raise RuntimeError(f"inspection attempted forbidden operation: {operation}")
    return fail

socket.socket.connect = blocked("socket.connect")
subprocess.Popen = blocked("subprocess.Popen")
threading.Thread.start = blocked("threading.Thread.start")
try:
    import tkinter
except ImportError:
    tkinter = None
if tkinter is not None:
    tkinter.Tk = blocked("tkinter.Tk")
namespace = runpy.run_path("logic_path.py", run_name="logic_path_inspection_probe")
namespace["validate_architecture"]()
'''
    result = subprocess.run(
        [sys.executable, "-c", probe],
        cwd=PROJECT_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )

    assert result.returncode == 0, result.stdout + result.stderr


def test_main_enters_logic_path_before_normal_startup(monkeypatch: pytest.MonkeyPatch) -> None:
    import core.startup
    import logic_path as logic_path_module
    import main

    events: list[str] = []
    monkeypatch.setattr(logic_path_module, "bootstrap", lambda: events.append("logic_path"))
    monkeypatch.setattr(
        core.startup,
        "start_application",
        lambda: events.append("startup") or None,
    )

    assert main.main() == 0
    assert events == ["logic_path", "startup"]


def test_graph_queries_find_forward_reverse_and_paths() -> None:
    graph = logic_path.build_graph()
    path = graph.path_between("main", "expansion_b_database")
    assert path[:3] == ["main", "logic_path", "startup"]
    assert "expansion_b_database" in path
    assert "main" in graph.transitive_reverse("expansion_b_database")
    assert logic_path.render_path(graph, "example_service", "strainer_validation") == (
        "NO DECLARED PATH FOUND"
    )


def test_graph_queries_require_an_explicit_edge_scope() -> None:
    graph = logic_path.build_graph()

    assert graph.path_between("startup", "lifecycle_plan") == []
    assert graph.path_between(
        "startup",
        "lifecycle_plan",
        logic_path.GRAPH_SCOPES["dependency"],
    ) == ["startup", "lifecycle_plan"]


def test_multiple_process_roots_make_independent_runtime_visible() -> None:
    alternate_child = logic_path.Component(
        id="alternate_child",
        display_name="Alternate Child",
        role="service",
        status="ACTIVE",
        module_import="core.contracts",
        file_path="core/contracts.py",
        entry_points=("validate",),
    )
    alternate_root = logic_path.Component(
        id="alternate_root",
        display_name="Alternate Root",
        role="entrypoint",
        status="ACTIVE",
        module_import="main",
        file_path="main.py",
        entry_points=("main",),
        calls=("alternate_child",),
        process_root=True,
    )
    registry = logic_path.build_registry(
        (*logic_path.declared_components(), alternate_root, alternate_child)
    )

    assert logic_path.LogicPathValidator(registry).validate() is True
    graph = logic_path.ArchitectureGraph.from_registry(registry)
    assert graph.path_between("alternate_root", "alternate_child") == [
        "alternate_root",
        "alternate_child",
    ]


def test_active_orphan_without_process_root_still_fails() -> None:
    orphan = logic_path.Component(
        id="active_orphan",
        display_name="Active Orphan",
        role="entrypoint",
        status="ACTIVE",
        module_import="main",
        file_path="main.py",
        entry_points=("main",),
    )
    registry = logic_path.build_registry((*logic_path.declared_components(), orphan))

    with pytest.raises(logic_path.ArchitectureValidationError, match="active_orphan"):
        logic_path.LogicPathValidator(registry).validate()


def test_architecture_requires_at_least_one_process_root() -> None:
    components = tuple(
        replace(component, process_root=False)
        for component in logic_path.declared_components()
    )
    registry = logic_path.build_registry(components)

    with pytest.raises(logic_path.MetadataError, match="at least one process root"):
        logic_path.LogicPathValidator(registry).validate()


def test_resolution_and_guard_edges_are_separate_from_business_calls() -> None:
    graph = logic_path.build_graph()
    edges = {tuple(edge.as_dict().values()) for edge in graph.edges}

    assert (
        "expansion_runtime",
        "expansion_b_database",
        "RESOLVES",
    ) in edges
    assert ("strainer", "expansion_b_database", "GUARDS") in edges
    assert "RESOLVES" in logic_path.GRAPH_SCOPES["resolution"]
    assert "GUARDS" in logic_path.GRAPH_SCOPES["resolution"]


def test_shutdown_graph_ends_at_debugger_without_fictitious_main_edge() -> None:
    graph = logic_path.build_graph()

    assert logic_path.SHUTDOWN_SEQUENCE[-1] == "debugger"
    assert not any(
        edge.source == "debugger"
        and edge.target == "main"
        and edge.edge_type == "SHUTS_DOWN"
        for edge in graph.edges
    )


def test_configuration_derives_effective_gui_and_database_statuses() -> None:
    config = ArchitectureConfig(
        active_gui="gui_reserve_a",
        disabled_guis=("gui_primary",),
        strained_modules=("legacy_database",),
        active_expansions=("expansion_b_database",),
        active_database_provider="expansion_b_database",
    )
    registry = logic_path.build_registry(config=config)

    assert logic_path.LogicPathValidator(registry).validate() is True
    assert registry.effective_status("gui_reserve_a") == "ACTIVE"
    assert registry.effective_status("gui_primary") == "DISABLED"
    assert registry.effective_status("expansion_b_database") == "ACTIVE"
    assert registry.effective_status("legacy_database") == "STRAINED"


def test_application_owned_database_mode_has_no_provider_route() -> None:
    config = ArchitectureConfig(
        active_gui="gui_primary",
        disabled_guis=(),
        strained_modules=("legacy_database",),
        active_expansions=(),
        active_database_provider=None,
    )
    registry = logic_path.build_registry(config=config)

    assert logic_path.LogicPathValidator(registry).validate() is True
    graph = logic_path.ArchitectureGraph.from_registry(registry)
    assert not any(
        edge.source == "database_service" and edge.edge_type == "ROUTES_TO"
        for edge in graph.edges
    )


def test_strained_components_are_statically_validated_without_import(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    imported: list[str] = []
    real_import = logic_path.importlib.import_module

    def guarded_import(module_name: str):
        imported.append(module_name)
        if module_name == "services.legacy_database":
            raise AssertionError("strained module import was attempted")
        return real_import(module_name)

    monkeypatch.setattr(logic_path.importlib, "import_module", guarded_import)

    assert logic_path.validate_architecture() is True
    assert "services.legacy_database" not in imported


def test_missing_entry_point_fails_contract_validation() -> None:
    components = tuple(
        replace(component, entry_points=("missing_entry_point",))
        if component.id == "gui_primary"
        else component
        for component in logic_path.declared_components()
    )
    registry = logic_path.build_registry(components)
    with pytest.raises(logic_path.ContractViolationError):
        logic_path.LogicPathValidator(registry).validate()


def test_unknown_contract_name_fails_validation() -> None:
    components = tuple(
        replace(component, contract="not_a_contract")
        if component.id == "gui_primary"
        else component
        for component in logic_path.declared_components()
    )
    registry = logic_path.build_registry(components)
    with pytest.raises(logic_path.ContractViolationError):
        logic_path.LogicPathValidator(registry).validate()


def test_contract_required_entry_point_must_be_declared() -> None:
    components = tuple(
        replace(component, entry_points=("validate", "initialize", "start"))
        if component.id == "gui_primary"
        else component
        for component in logic_path.declared_components()
    )
    registry = logic_path.build_registry(components)
    with pytest.raises(logic_path.ContractViolationError):
        logic_path.LogicPathValidator(registry).validate()


def test_module_import_must_match_declared_file_path() -> None:
    components = tuple(
        replace(component, file_path="logic_path.py")
        if component.id == "main"
        else component
        for component in logic_path.declared_components()
    )
    registry = logic_path.build_registry(components)
    with pytest.raises(logic_path.MetadataError):
        logic_path.LogicPathValidator(registry).validate()


def test_dependency_cycle_fails_validation() -> None:
    components = tuple(
        replace(component, depends_on=("config",))
        if component.id == "config_validation"
        else component
        for component in logic_path.declared_components()
    )
    registry = logic_path.build_registry(components)
    with pytest.raises(logic_path.DependencyCycleError):
        logic_path.LogicPathValidator(registry).validate()


def test_strained_active_component_fails_validation() -> None:
    components = tuple(
        replace(component, status="ACTIVE")
        if component.id == "legacy_database"
        else component
        for component in logic_path.declared_components()
    )
    registry = logic_path.build_registry(components)
    with pytest.raises(logic_path.StrainerConflictError):
        logic_path.LogicPathValidator(registry).validate()


def test_unknown_strained_config_component_fails_validation() -> None:
    config = ArchitectureConfig(
        active_gui="gui_primary",
        disabled_guis=(),
        strained_modules=("legacy_database", "missing_component"),
        active_expansions=("expansion_b_database",),
        active_database_provider="expansion_b_database",
    )
    registry = logic_path.build_registry(config=config)
    with pytest.raises(logic_path.MissingComponentError):
        logic_path.LogicPathValidator(registry).validate()


def test_config_output_is_secret_safe(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DEVPLAYBOOK_DATABASE_URL", "postgres://user:password@example/db")
    graph = logic_path.build_graph()
    output = logic_path.render_config(graph)
    assert "postgres://user:password@example/db" not in output
    assert "DEVPLAYBOOK_DATABASE_URL: CONFIGURED" in output
