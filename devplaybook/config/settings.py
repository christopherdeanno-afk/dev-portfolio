"""Inspection-safe architectural configuration."""

from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path

from config.application_profile import ApplicationProfile, load_application_profile


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SECRET_KEYS = ("DEVPLAYBOOK_DATABASE_URL", "DEVPLAYBOOK_API_TOKEN")


@dataclass(frozen=True)
class ArchitectureConfig:
    active_gui: str
    disabled_guis: tuple[str, ...]
    strained_modules: tuple[str, ...]
    active_expansions: tuple[str, ...]
    active_database_provider: str | None
    application_profile_id: str = "scaffold"
    application_name: str = "DevPlaybook"
    application_configured: bool = False
    application_entry_component: str | None = None
    application_entry_point: str | None = None
    application_argument_mode: str = "none"
    application_smoke_test_entry_point: str | None = None
    secret_keys: tuple[str, ...] = SECRET_KEYS


def load_architecture_config(
    profile: ApplicationProfile | None = None,
) -> ArchitectureConfig:
    """Load only architecture-switchboard configuration."""
    current_profile = profile or load_application_profile()
    entry_component = _optional_env(
        "DEVPLAYBOOK_APPLICATION_COMPONENT",
        current_profile.entry_component,
    )
    entry_point = _optional_env(
        "DEVPLAYBOOK_APPLICATION_ENTRY_POINT",
        current_profile.entry_point,
    )
    smoke_test_entry_point = _optional_env(
        "DEVPLAYBOOK_APPLICATION_SMOKE_TEST",
        current_profile.smoke_test_entry_point,
    )
    configured = current_profile.configured or any(
        value is not None
        for value in (entry_component, entry_point, smoke_test_entry_point)
    )
    if configured and any(
        value is None
        for value in (entry_component, entry_point, smoke_test_entry_point)
    ):
        raise RuntimeError(
            "application configuration requires component, entry point, and smoke test"
        )
    return ArchitectureConfig(
        active_gui=os.environ.get(
            "DEVPLAYBOOK_ACTIVE_GUI",
            current_profile.active_gui,
        ),
        disabled_guis=_split_env(
            "DEVPLAYBOOK_DISABLED_GUIS",
            current_profile.disabled_guis,
        ),
        strained_modules=_split_env(
            "DEVPLAYBOOK_STRAINED_MODULES",
            current_profile.strained_modules,
        ),
        active_expansions=_split_env(
            "DEVPLAYBOOK_ACTIVE_EXPANSIONS",
            current_profile.active_expansions,
        ),
        active_database_provider=_optional_env(
            "DEVPLAYBOOK_ACTIVE_DATABASE_PROVIDER",
            current_profile.active_database_provider,
        ),
        application_profile_id=current_profile.profile_id,
        application_name=os.environ.get(
            "DEVPLAYBOOK_APPLICATION_NAME",
            current_profile.application_name,
        ),
        application_configured=configured,
        application_entry_component=entry_component,
        application_entry_point=entry_point,
        application_argument_mode=os.environ.get(
            "DEVPLAYBOOK_APPLICATION_ARGUMENT_MODE",
            current_profile.argument_mode,
        ),
        application_smoke_test_entry_point=smoke_test_entry_point,
    )


def inspect_architecture_config(config: ArchitectureConfig | None = None) -> dict[str, object]:
    """Return architecture configuration without dumping secret values."""
    current = config or load_architecture_config()
    return {
        "PROJECT_ROOT": str(PROJECT_ROOT),
        "ACTIVE_GUI": current.active_gui,
        "DISABLED_GUIS": list(current.disabled_guis),
        "STRAINED_MODULES": list(current.strained_modules),
        "ACTIVE_EXPANSIONS": list(current.active_expansions),
        "ACTIVE_DATABASE_PROVIDER": (
            current.active_database_provider or "APPLICATION_OWNED"
        ),
        "APPLICATION_PROFILE_ID": current.application_profile_id,
        "APPLICATION_NAME": current.application_name,
        "APPLICATION_CONFIGURED": current.application_configured,
        "APPLICATION_ENTRY_COMPONENT": current.application_entry_component or "NOT_CONFIGURED",
        "APPLICATION_ENTRY_POINT": current.application_entry_point or "NOT_CONFIGURED",
        "APPLICATION_ARGUMENT_MODE": current.application_argument_mode,
        "APPLICATION_SMOKE_TEST": (
            current.application_smoke_test_entry_point or "NOT_CONFIGURED"
        ),
        "SECRETS": {
            key: "CONFIGURED" if os.environ.get(key) else "MISSING"
            for key in current.secret_keys
        },
    }


def _split_env(name: str, default: tuple[str, ...]) -> tuple[str, ...]:
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    return tuple(part.strip() for part in raw.split(",") if part.strip())


def _optional_env(name: str, default: str | None) -> str | None:
    raw = os.environ.get(name)
    if raw is None:
        return default
    normalized = raw.strip()
    return normalized or None
