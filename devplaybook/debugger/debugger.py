"""Permanent debugging entry points."""

from __future__ import annotations

from collections.abc import Callable
import argparse
import pdb
import sys
from typing import Any, TypeVar

from debugger.context import collect_runtime_context
from debugger.diagnostics import inspect_component
from debugger.events import clear_events, get_events, record_event
from debugger.traceback_handler import (
    build_fatal_exception_report,
    format_fatal_exception_report,
    print_fatal_exception,
)


T = TypeVar("T")


def validate() -> bool:
    inspect_runtime("debugger")
    return True


def initialize() -> dict[str, str]:
    record_event("debugger.initialize", {"component_id": "debugger"})
    return {"component": "debugger", "state": "initialized"}


def shutdown() -> bool:
    record_event("debugger.shutdown", {"component_id": "debugger"})
    return True


def inspect_runtime(component_id: str | None = None) -> dict[str, Any]:
    runtime = collect_runtime_context(
        component_id=component_id,
        operation="manual_inspection",
        include_environment=True,
    )
    diagnostic = inspect_component(component_id)
    return {
        "runtime": runtime.as_dict(),
        "component": diagnostic.as_dict(),
        "events": [event.as_dict() for event in get_events()],
    }


def enter_manual_debugger(component_id: str | None = None) -> None:
    print("MANUAL DEBUGGER ENTRY")
    if component_id:
        print(f"component_id: {component_id}")
        print(inspect_runtime(component_id))
    pdb.set_trace()


def run_with_traceback(
    operation: str,
    func: Callable[..., T],
    *args: object,
    component_id: str | None = None,
    context: dict[str, object] | None = None,
    **kwargs: object,
) -> T:
    try:
        return func(*args, **kwargs)
    except Exception as exc:
        print_fatal_exception(
            "APPLICATION FATAL EXCEPTION",
            exc,
            component_id=component_id,
            operation=operation,
            context=context,
        )
        raise


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Inspect debugger runtime context.")
    parser.add_argument("component_id", nargs="?", help="registered component ID to inspect")
    parser.add_argument("--breakpoint", action="store_true", help="enter pdb after diagnostics")
    args = parser.parse_args(argv)

    if args.breakpoint:
        enter_manual_debugger(args.component_id)
        return 0

    try:
        raise RuntimeError("debugger diagnostic sample")
    except RuntimeError as exc:
        report = build_fatal_exception_report(
            "DEBUGGER MANUAL INSPECTION",
            exc,
            component_id=args.component_id or "debugger",
            operation="manual_inspection",
            context={"mode": "manual"},
        )
        print(format_fatal_exception_report(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
