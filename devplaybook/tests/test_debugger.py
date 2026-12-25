from __future__ import annotations

from io import StringIO
from pathlib import Path
import subprocess
import sys

import pytest

from debugger.context import collect_runtime_context
from debugger.debugger import run_with_traceback
from debugger.diagnostics import inspect_component
from debugger.events import clear_events, get_events, record_event
from debugger.traceback_handler import (
    build_fatal_exception_report,
    format_fatal_exception_report,
    print_fatal_exception,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _nested_failure() -> None:
    def level_one() -> None:
        def level_two() -> None:
            raise ValueError("debugger test failure")

        level_two()

    level_one()


def test_fatal_report_preserves_full_traceback_and_component_metadata() -> None:
    with pytest.raises(ValueError) as raised:
        _nested_failure()

    report = build_fatal_exception_report(
        "TEST FATAL",
        raised.value,
        component_id="debugger",
        operation="unit_test",
    )
    output = format_fatal_exception_report(report)

    assert "TEST FATAL" in output
    assert "ValueError: debugger test failure" in output
    assert "level_one" in output
    assert "level_two" in output
    assert "component_id: debugger" in output
    assert "inspect: python3 logic_path.py debugger" in output
    assert "impact: python3 logic_path.py --impact debugger" in output


def test_run_with_traceback_re_raises_and_prints_report() -> None:
    stream = StringIO()

    def fail() -> None:
        raise RuntimeError("wrapped failure")

    with pytest.raises(RuntimeError):
        try:
            run_with_traceback("wrapped_operation", fail, component_id="main")
        except RuntimeError as exc:
            print_fatal_exception(
                "APPLICATION FATAL EXCEPTION",
                exc,
                component_id="main",
                operation="wrapped_operation",
                stream=stream,
            )
            raise

    output = stream.getvalue()
    assert "RuntimeError: wrapped failure" in output
    assert "component_id: main" in output
    assert "wrapped_operation" in output


def test_runtime_context_redacts_devplaybook_secrets(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DEVPLAYBOOK_API_TOKEN", "super-secret")
    monkeypatch.setenv("DEVPLAYBOOK_ACTIVE_GUI", "gui_primary")

    context = collect_runtime_context(component_id="debugger", operation="test")

    assert context.environment["DEVPLAYBOOK_API_TOKEN"] == "REDACTED"
    assert context.environment["DEVPLAYBOOK_ACTIVE_GUI"] == "gui_primary"
    assert "super-secret" not in str(context.as_dict())


def test_component_diagnostic_reports_unknown_ids_loudly() -> None:
    diagnostic = inspect_component("not_registered")

    assert diagnostic.lookup_status == "FAILED"
    assert diagnostic.error is not None
    assert "MissingComponentError" in diagnostic.error
    assert diagnostic.traceback_text is not None


def test_manual_debugger_cli_has_no_runtime_warning() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "debugger.debugger", "main"],
        cwd=PROJECT_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )

    assert result.returncode == 0
    assert "DEBUGGER MANUAL INSPECTION" in result.stdout
    assert "RuntimeWarning" not in result.stderr


def test_debugger_event_stream_records_ordered_events() -> None:
    clear_events()
    first = record_event("test.first", {"component_id": "debugger"})
    second = record_event("test.second", {"component_id": "startup"})

    events = get_events()
    assert [event.event_type for event in events] == ["test.first", "test.second"]
    assert second.sequence == first.sequence + 1


def test_main_uses_stdlib_fallback_when_debugger_reporter_fails(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    import debugger.traceback_handler as handler
    import main

    def broken_reporter(*_args: object, **_kwargs: object) -> None:
        raise RuntimeError("debugger reporter failed")

    monkeypatch.setattr(handler, "print_fatal_exception", broken_reporter)
    try:
        raise ValueError("primary application failure")
    except ValueError as exc:
        main._report_fatal_exception(exc)

    stderr = capsys.readouterr().err
    assert "APPLICATION FATAL EXCEPTION - STDLIB FALLBACK" in stderr
    assert "ValueError: primary application failure" in stderr
    assert "RuntimeError: debugger reporter failed" in stderr
