"""Service initialization for the test application."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from config.settings import ArchitectureConfig
from core.validation import require_true_result
from services import database_service, example_service


def validate() -> bool:
    require_true_result(
        example_service.validate(),
        component_id="example_service",
        operation="validate()",
    )
    require_true_result(
        database_service.validate(),
        component_id="database_service",
        operation="validate()",
    )
    return True


def initialize(config: ArchitectureConfig) -> dict[str, Any]:
    _record_side_effect_if_requested("service_manager.initialize")
    database_state = database_service.initialize(config)
    try:
        require_true_result(
            example_service.validate(),
            component_id="example_service",
            operation="validate()",
        )
        return {
            "database_service": database_state,
            "example_service": example_service.get_status(),
        }
    except Exception:
        if database_state is not None:
            require_true_result(
                database_service.shutdown(database_state),
                component_id="database_service",
                operation="shutdown()",
            )
        raise


def shutdown(state: dict[str, Any] | None = None) -> bool:
    if state is not None:
        if "database_service" not in state:
            raise RuntimeError("service state is missing database_service")
        database_state = state["database_service"]
        if database_state is not None:
            require_true_result(
                database_service.shutdown(database_state),
                component_id="database_service",
                operation="shutdown()",
            )
    return True


def _record_side_effect_if_requested(event: str) -> None:
    sentinel = os.environ.get("DEVPLAYBOOK_SIDE_EFFECT_SENTINEL")
    if sentinel:
        Path(sentinel).write_text(event, encoding="utf-8")
