"""Validation for architecture switchboard configuration."""

from __future__ import annotations

from config.settings import ArchitectureConfig


class ConfigValidationError(RuntimeError):
    """Raised when architecture configuration contradicts itself."""


def validate(config: ArchitectureConfig) -> bool:
    if not config.active_gui:
        raise ConfigValidationError("active_gui is required")
    if config.active_gui in config.disabled_guis:
        raise ConfigValidationError(
            f'active_gui "{config.active_gui}" is also listed as disabled'
        )
    if (
        config.active_database_provider is not None
        and config.active_database_provider in config.strained_modules
    ):
        raise ConfigValidationError(
            f'active_database_provider "{config.active_database_provider}" is strained'
        )
    if config.application_argument_mode not in {"none", "argv"}:
        raise ConfigValidationError(
            f'unknown application_argument_mode "{config.application_argument_mode}"'
        )
    if config.application_configured:
        if not config.application_entry_component:
            raise ConfigValidationError(
                "configured application requires application_entry_component"
            )
        if not config.application_entry_point:
            raise ConfigValidationError(
                "configured application requires application_entry_point"
            )
        if not config.application_smoke_test_entry_point:
            raise ConfigValidationError(
                "configured application requires application_smoke_test_entry_point"
            )
        if config.application_entry_component not in config.active_expansions:
            raise ConfigValidationError(
                f'application entry component "{config.application_entry_component}" '
                "must be active"
            )
    return True
