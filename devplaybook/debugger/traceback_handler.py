"""Full-traceback terminal reporting."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import sys
import traceback
from collections.abc import Mapping
from typing import Any, TextIO

from debugger.context import RuntimeContext, collect_runtime_context
from debugger.diagnostics import ComponentDiagnostic, inspect_component


@dataclass(frozen=True)
class FatalExceptionReport:
    header: str
    exception_type: str
    exception_message: str
    runtime_context: RuntimeContext
    component_diagnostic: ComponentDiagnostic
    extra_context: dict[str, object]
    traceback_text: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "header": self.header,
            "exception_type": self.exception_type,
            "exception_message": self.exception_message,
            "runtime_context": self.runtime_context.as_dict(),
            "component_diagnostic": self.component_diagnostic.as_dict(),
            "extra_context": dict(self.extra_context),
            "traceback_text": self.traceback_text,
        }


def validate() -> bool:
    if not callable(print_fatal_exception):
        raise RuntimeError("print_fatal_exception must be callable")
    if not callable(build_fatal_exception_report):
        raise RuntimeError("build_fatal_exception_report must be callable")
    return True


def build_fatal_exception_report(
    header: str,
    exc: BaseException,
    *,
    component_id: str | None = None,
    operation: str | None = None,
    context: Mapping[str, object] | None = None,
) -> FatalExceptionReport:
    extra_context = dict(context or {})
    if component_id is None:
        raw_component = extra_context.get("component") or extra_context.get("component_id")
        component_id = str(raw_component) if raw_component else None
    if operation is None:
        raw_operation = extra_context.get("operation")
        operation = str(raw_operation) if raw_operation else None
    return FatalExceptionReport(
        header=header,
        exception_type=type(exc).__name__,
        exception_message=str(exc),
        runtime_context=collect_runtime_context(
            component_id=component_id,
            operation=operation,
            include_environment=True,
        ),
        component_diagnostic=inspect_component(component_id),
        extra_context=extra_context,
        traceback_text="".join(traceback.format_exception(type(exc), exc, exc.__traceback__)),
    )


def format_fatal_exception_report(report: FatalExceptionReport) -> str:
    lines = [
        "=" * 60,
        report.header,
        "=" * 60,
        f"Exception: {report.exception_type}: {report.exception_message}",
        "Runtime:",
        f"  component_id: {report.runtime_context.component_id or 'unknown'}",
        f"  operation: {report.runtime_context.operation or 'unknown'}",
        f"  cwd: {report.runtime_context.cwd}",
        f"  argv: {list(report.runtime_context.argv)}",
        f"  python: {report.runtime_context.python_executable} {report.runtime_context.python_version}",
        f"  process_id: {report.runtime_context.process_id}",
        f"  platform: {report.runtime_context.platform}",
    ]
    if report.runtime_context.environment:
        lines.append("  environment:")
        for key, value in report.runtime_context.environment.items():
            lines.append(f"    {key}: {value}")
    if report.extra_context:
        lines.append("Context:")
        for key, value in report.extra_context.items():
            lines.append(f"  {key}: {value}")
    lines.extend(_format_component_diagnostic(report.component_diagnostic))
    lines.append("Traceback:")
    lines.append(report.traceback_text.rstrip())
    return "\n".join(lines)


def print_fatal_exception(
    header: str,
    exc: BaseException,
    *,
    context: Mapping[str, object] | None = None,
    component_id: str | None = None,
    operation: str | None = None,
    stream: TextIO | None = None,
) -> None:
    output = stream or sys.stderr
    report = build_fatal_exception_report(
        header,
        exc,
        component_id=component_id,
        operation=operation,
        context=context,
    )
    print(format_fatal_exception_report(report), file=output)


def _format_component_diagnostic(diagnostic: ComponentDiagnostic) -> list[str]:
    if diagnostic.lookup_status == "NOT_REQUESTED":
        return ["Architecture:", "  component lookup: NOT_REQUESTED"]
    lines = [
        "Architecture:",
        f"  component_id: {diagnostic.component_id}",
        f"  lookup: {diagnostic.lookup_status}",
    ]
    if diagnostic.lookup_status == "PASS":
        lines.extend(
            [
                f"  role: {diagnostic.role}",
                f"  status: {diagnostic.status}",
                f"  file: {diagnostic.file_path}",
                f"  inspect: {diagnostic.component_command}",
                f"  impact: {diagnostic.impact_command}",
            ]
        )
    else:
        lines.append(f"  error: {diagnostic.error}")
        if diagnostic.traceback_text:
            lines.append("  lookup_traceback:")
            lines.extend(f"    {line}" for line in diagnostic.traceback_text.rstrip().splitlines())
    return lines
