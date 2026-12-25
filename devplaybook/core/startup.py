"""Transactional application startup and complete reverse-order shutdown."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
import traceback
from typing import Any

from config import load_architecture_config
from config.settings import ArchitectureConfig
from config.validation import validate as validate_config
from core.lifecycle import Application
from core.lifecycle_plan import INITIALIZATION_SEQUENCE, SHUTDOWN_SEQUENCE
from core.validation import require_true_result, run_startup_validation
from debugger import initialize as initialize_debugger
from debugger import record_event
from debugger import shutdown as shutdown_debugger
from expansion import initialize as initialize_expansion
from expansion import shutdown as shutdown_expansion
from gui.router import initialize as initialize_gui_router
from gui.router import shutdown as shutdown_gui
from gui.router import start_active_gui
from services.service_manager import initialize as initialize_services
from services.service_manager import shutdown as shutdown_services
from strainer import StrainerState
from strainer import initialize as initialize_strainer


@dataclass(frozen=True)
class ApplicationRuntime:
    config: ArchitectureConfig
    strainer_state: StrainerState
    expansion_state: dict[str, str]
    service_state: dict[str, Any]
    gui_state: object


@dataclass(frozen=True)
class CleanupFailure:
    component_id: str
    exception_type: str
    message: str
    traceback_text: str


class LifecycleCleanupError(RuntimeError):
    """Raised after every cleanup was attempted and at least one failed."""

    def __init__(self, phase: str, failures: tuple[CleanupFailure, ...]) -> None:
        self.phase = phase
        self.failures = failures
        summary = "; ".join(
            f"{item.component_id}: {item.exception_type}: {item.message}"
            for item in failures
        )
        super().__init__(f"{phase} cleanup failed: {summary}")


class StartupRollbackError(LifecycleCleanupError):
    """Raised when startup failed and one or more rollback operations also failed."""


class ApplicationLifecycleError(LifecycleCleanupError):
    """Raised when application execution and subsequent shutdown both failed."""


def validate() -> bool:
    run_startup_validation()
    return True


def initialize_application() -> ApplicationRuntime:
    record_event("startup.initialize_application.begin", {"component_id": "startup"})
    cleanups: list[tuple[str, Callable[[], object]]] = []
    observed: list[str] = []
    try:
        initialize_debugger()
        cleanups.append(("debugger", shutdown_debugger))
        _record_initialized("debugger", observed)

        config = load_architecture_config()
        _record_initialized("config", observed)
        validate_config(config)
        _record_initialized("config_validation", observed)

        strainer_state = initialize_strainer(config)
        _record_initialized("strainer", observed)
        run_startup_validation()
        _record_initialized("startup_validation", observed)

        expansion_state = initialize_expansion(config)
        cleanups.append(("expansion", shutdown_expansion))
        _record_initialized("expansion", observed)

        service_state = initialize_services(config)
        cleanups.append(
            ("service_manager", lambda: shutdown_services(service_state))
        )
        _record_initialized("service_manager", observed)

        gui_state = initialize_gui_router(config)
        cleanups.append(("gui_router", lambda: shutdown_gui(gui_state)))
        _record_initialized("gui_router", observed)

        _validate_observed_initialization(observed)
    except BaseException as exc:
        failures = _run_cleanups(reversed(cleanups), "startup.rollback_component")
        if failures:
            raise StartupRollbackError("startup rollback", failures) from exc
        raise

    record_event("startup.initialize_application.complete", {"component_id": "startup"})
    return ApplicationRuntime(
        config=config,
        strainer_state=strainer_state,
        expansion_state=expansion_state,
        service_state=service_state,
        gui_state=gui_state,
    )


def start_application() -> str:
    runtime = initialize_application()
    try:
        record_event(
            "startup.component_started",
            {"component_id": runtime.config.active_gui},
        )
        gui_result = start_active_gui(runtime.gui_state, runtime.service_state)
        application = Application(
            service_state=runtime.service_state,
            gui_result=gui_result,
        )
        record_event("startup.component_started", {"component_id": "application"})
        result = application.run()
    except BaseException as primary:
        try:
            shutdown_application(runtime)
        except LifecycleCleanupError as shutdown_error:
            raise ApplicationLifecycleError(
                "application failure shutdown",
                shutdown_error.failures,
            ) from primary
        raise
    shutdown_application(runtime)
    return result


def shutdown_application(runtime: ApplicationRuntime) -> bool:
    operations: dict[str, Callable[[], object]] = {
        "gui_router": lambda: shutdown_gui(runtime.gui_state),
        "service_manager": lambda: shutdown_services(runtime.service_state),
        "expansion": shutdown_expansion,
        "debugger": shutdown_debugger,
    }
    missing = [component_id for component_id in SHUTDOWN_SEQUENCE if component_id not in operations]
    if missing:
        raise RuntimeError(
            "shutdown sequence has no operation for: " + ", ".join(missing)
        )
    failures = _run_cleanups(
        ((component_id, operations[component_id]) for component_id in SHUTDOWN_SEQUENCE),
        "startup.shutdown_component",
    )
    if failures:
        raise LifecycleCleanupError("application shutdown", failures)
    return True


def _record_initialized(component_id: str, observed: list[str]) -> None:
    observed.append(component_id)
    record_event(
        "startup.component_initialized",
        {"component_id": component_id},
    )


def _validate_observed_initialization(observed: list[str]) -> None:
    expected = list(INITIALIZATION_SEQUENCE)
    if observed != expected:
        raise RuntimeError(
            f"observed startup order does not match lifecycle plan: "
            f"expected={expected}, observed={observed}"
        )


def _run_cleanups(
    operations: Iterable[tuple[str, Callable[[], object]]],
    event_type: str,
) -> tuple[CleanupFailure, ...]:
    failures: list[CleanupFailure] = []
    for component_id, operation in operations:
        try:
            require_true_result(
                operation(),
                component_id=component_id,
                operation="cleanup",
            )
            record_event(event_type, {"component_id": component_id, "status": "PASS"})
        except BaseException as exc:
            failures.append(
                CleanupFailure(
                    component_id=component_id,
                    exception_type=type(exc).__name__,
                    message=str(exc),
                    traceback_text="".join(
                        traceback.format_exception(type(exc), exc, exc.__traceback__)
                    ),
                )
            )
            record_event(event_type, {"component_id": component_id, "status": "FAILED"})
    return tuple(failures)
