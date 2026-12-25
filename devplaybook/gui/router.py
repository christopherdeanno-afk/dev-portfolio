"""Configuration-driven GUI router."""

from __future__ import annotations

from dataclasses import dataclass
from importlib import import_module
from types import ModuleType
from typing import Any

from config.application_profile import BUILTIN_GUI_COMPONENTS
from config.settings import ArchitectureConfig
from core.validation import require_true_result
from expansion.registry import ExpansionRegistryError, get_bay_by_component_id
from expansion.runtime import load_active_component


GUI_ROUTES = tuple(sorted(BUILTIN_GUI_COMPONENTS))
GUI_CONTRACT = ("validate", "initialize", "start", "shutdown")


@dataclass(frozen=True)
class GuiRouterState:
    active_gui: str
    module: ModuleType


def validate() -> bool:
    for route in GUI_ROUTES:
        module = import_module(f"gui.{route}")
        _validate_gui_module(route, module)
    return True


def initialize(config: ArchitectureConfig) -> GuiRouterState:
    validate()
    module = _load_selected_gui(config)
    try:
        module.initialize()
    except Exception:
        require_true_result(
            module.shutdown(),
            component_id=config.active_gui,
            operation="shutdown() after failed initialize()",
        )
        raise
    return GuiRouterState(active_gui=config.active_gui, module=module)


def start_active_gui(state: GuiRouterState, service_state: dict[str, Any]) -> str:
    return state.module.start(service_state)


def shutdown(state: GuiRouterState | None = None) -> bool:
    if state is None:
        return True
    return require_true_result(
        state.module.shutdown(),
        component_id=state.active_gui,
        operation="shutdown()",
    )


def _validate_gui_module(route: str, module: ModuleType) -> None:
    for name in GUI_CONTRACT:
        candidate = getattr(module, name, None)
        if not callable(candidate):
            raise RuntimeError(f"GUI route {route} does not expose callable {name}()")
    require_true_result(
        module.validate(),
        component_id=route,
        operation="validate()",
    )


def _load_selected_gui(config: ArchitectureConfig) -> ModuleType:
    if config.active_gui in BUILTIN_GUI_COMPONENTS:
        module = import_module(f"gui.{config.active_gui}")
        if getattr(module, "ROUTE_READY", False) is not True:
            raise RuntimeError(
                f'GUI route "{config.active_gui}" is structurally valid but not '
                "assigned as a runnable implementation"
            )
        _validate_gui_module(config.active_gui, module)
        return module

    try:
        bay = get_bay_by_component_id(config.active_gui)
    except ExpansionRegistryError as exc:
        raise RuntimeError(
            f'active GUI "{config.active_gui}" is neither a built-in route nor '
            "an assigned expansion component"
        ) from exc
    if bay.role != "gui" or bay.contract != "gui":
        raise RuntimeError(
            f'assigned active GUI "{config.active_gui}" must have role and contract "gui"'
        )
    module = load_active_component(config.active_gui, config)
    for name in GUI_CONTRACT:
        if not callable(getattr(module, name, None)):
            raise RuntimeError(
                f'assigned active GUI {config.active_gui} does not expose callable {name}()'
            )
    return module
