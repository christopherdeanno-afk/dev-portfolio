"""Component-aware debugger diagnostics."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import traceback
from typing import Any


@dataclass(frozen=True)
class ComponentDiagnostic:
    component_id: str | None
    lookup_status: str
    role: str | None = None
    status: str | None = None
    file_path: str | None = None
    impact_command: str | None = None
    component_command: str | None = None
    error: str | None = None
    traceback_text: str | None = None

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


def validate() -> bool:
    inspect_component("debugger")
    return True


def inspect_component(component_id: str | None) -> ComponentDiagnostic:
    if not component_id:
        return ComponentDiagnostic(component_id=None, lookup_status="NOT_REQUESTED")
    try:
        import logic_path

        component = logic_path.get_component(component_id)
        return ComponentDiagnostic(
            component_id=component_id,
            lookup_status="PASS",
            role=str(component.get("role")),
            status=str(component.get("status")),
            file_path=str(component.get("file_path")),
            component_command=f"python3 logic_path.py {component_id}",
            impact_command=f"python3 logic_path.py --impact {component_id}",
        )
    except Exception as exc:
        return ComponentDiagnostic(
            component_id=component_id,
            lookup_status="FAILED",
            error=f"{type(exc).__name__}: {exc}",
            traceback_text="".join(
                traceback.format_exception(type(exc), exc, exc.__traceback__)
            ),
        )

