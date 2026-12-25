"""Standard fail-fast launcher for a configured application component."""

from __future__ import annotations

import sys
import traceback
from typing import Sequence

from config.application_profile import load_application_profile, validate as validate_profile
from config.settings import load_architecture_config
from core.validation import require_true_result
from expansion.runtime import resolve_active_entry_point


class ApplicationNotConfiguredError(RuntimeError):
    """Raised when the scaffold has no real application entry component."""


def validate() -> bool:
    return validate_profile(load_application_profile())


def run(argv: Sequence[str] | None = None) -> int:
    import logic_path

    logic_path.bootstrap()
    config = load_architecture_config()
    component_id, entry_point = _configured_entry(config)
    target = resolve_active_entry_point(component_id, entry_point, config)
    if config.application_argument_mode == "argv":
        result = target(argv)
    elif config.application_argument_mode == "none":
        if argv:
            raise RuntimeError(
                "configured application argument_mode is none, but arguments were supplied"
            )
        result = target()
    else:
        raise RuntimeError(
            f'unknown application argument mode "{config.application_argument_mode}"'
        )
    return 0 if result is None else int(result)


def smoke_test() -> bool:
    import logic_path

    logic_path.bootstrap()
    config = load_architecture_config()
    component_id, _entry_point = _configured_entry(config)
    smoke_entry_point = config.application_smoke_test_entry_point
    if smoke_entry_point is None:
        raise ApplicationNotConfiguredError(
            "configured application has no smoke test entry point"
        )
    target = resolve_active_entry_point(component_id, smoke_entry_point, config)
    return require_true_result(
        target(),
        component_id=component_id,
        operation=f"{smoke_entry_point}()",
    )


def main(argv: Sequence[str] | None = None) -> int:
    arguments = list(sys.argv[1:] if argv is None else argv)
    try:
        if arguments == ["--smoke-test"]:
            smoke_test()
            print("APPLICATION SMOKE TEST: PASS")
            return 0
        return run(arguments)
    except SystemExit:
        raise
    except Exception as exc:
        _report_fatal_exception(exc)
        return 1


def _configured_entry(config: object) -> tuple[str, str]:
    if not getattr(config, "application_configured", False):
        raise ApplicationNotConfiguredError(
            "application profile is not configured; use the profile manager first"
        )
    component_id = getattr(config, "application_entry_component", None)
    entry_point = getattr(config, "application_entry_point", None)
    if not component_id or not entry_point:
        raise ApplicationNotConfiguredError(
            "application profile has no complete entry component declaration"
        )
    return str(component_id), str(entry_point)


def _report_fatal_exception(exc: BaseException) -> None:
    try:
        from debugger.traceback_handler import print_fatal_exception

        print_fatal_exception(
            "APPLICATION LAUNCHER FATAL EXCEPTION",
            exc,
            component_id="application_launcher",
            operation="application_launcher.main",
            context={"entrypoint": "application_launcher.py"},
        )
    except BaseException as reporter_error:
        print("=" * 60, file=sys.stderr)
        print("APPLICATION LAUNCHER FATAL EXCEPTION - STDLIB FALLBACK", file=sys.stderr)
        print("=" * 60, file=sys.stderr)
        traceback.print_exception(type(exc), exc, exc.__traceback__, file=sys.stderr)
        print("Debugger reporter failure:", file=sys.stderr)
        traceback.print_exception(
            type(reporter_error),
            reporter_error,
            reporter_error.__traceback__,
            file=sys.stderr,
        )


if __name__ == "__main__":
    raise SystemExit(main())
