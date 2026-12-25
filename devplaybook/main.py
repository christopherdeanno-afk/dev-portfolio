"""Process entry point for the DevPlaybook scaffold."""

from __future__ import annotations

import sys
import traceback


def main() -> int:
    """Enter logic-path first, then hand off to normal startup."""
    try:
        import logic_path

        logic_path.bootstrap()
        from core.startup import start_application

        result = start_application()
        if result is not None:
            print(result)
        return 0
    except Exception as exc:
        _report_fatal_exception(exc)
        return 1


def _report_fatal_exception(exc: BaseException) -> None:
    try:
        from debugger.traceback_handler import print_fatal_exception

        print_fatal_exception(
            "APPLICATION FATAL EXCEPTION",
            exc,
            component_id="main",
            operation="main",
            context={"entrypoint": "main.py"},
        )
    except BaseException as reporter_error:
        print("=" * 60, file=sys.stderr)
        print("APPLICATION FATAL EXCEPTION - STDLIB FALLBACK", file=sys.stderr)
        print("=" * 60, file=sys.stderr)
        print("Primary exception:", file=sys.stderr)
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
