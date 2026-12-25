"""Runtime database-provider boundary selected by architectural configuration."""

from __future__ import annotations

from dataclasses import dataclass
from importlib import import_module
from types import ModuleType
from typing import Any

from config.settings import ArchitectureConfig, load_architecture_config
from core.validation import require_true_result
from expansion.runtime import load_active_component
from strainer import StrainerState, require_not_strained


PROVIDER_MODULES = {
    "legacy_database": "services.legacy_database",
}
_MISSING = object()


@dataclass(frozen=True)
class DatabaseServiceState:
    provider_id: str
    provider: ModuleType
    connection: object


def validate(config: ArchitectureConfig | None = None) -> bool:
    current = config or load_architecture_config()
    if current.active_database_provider is None:
        return True
    _load_provider(current)
    return True


def initialize(config: ArchitectureConfig) -> DatabaseServiceState | None:
    if config.active_database_provider is None:
        return None
    provider = _load_provider(config)
    connection = provider.connect()
    return DatabaseServiceState(
        provider_id=config.active_database_provider,
        provider=provider,
        connection=connection,
    )


def execute(state: DatabaseServiceState | None, key: str, value: Any = _MISSING) -> Any:
    if state is None:
        raise RuntimeError(
            "scaffold database execution is unavailable in application-owned database mode"
        )
    if value is _MISSING:
        return state.provider.execute(state.connection, key)
    return state.provider.execute(state.connection, key, value)


def shutdown(state: DatabaseServiceState) -> bool:
    return require_true_result(
        state.provider.disconnect(state.connection),
        component_id=state.provider_id,
        operation="disconnect()",
    )


def _load_provider(config: ArchitectureConfig) -> ModuleType:
    provider_id = config.active_database_provider
    if provider_id is None:
        raise RuntimeError(
            "database provider resolution was requested in application-owned database mode"
        )
    module_name = PROVIDER_MODULES.get(provider_id)
    if module_name is None:
        provider = load_active_component(provider_id, config)
    else:
        require_not_strained(
            provider_id,
            StrainerState(frozenset(config.strained_modules)),
        )
        provider = import_module(module_name)
    for entry_point in ("validate", "connect", "execute", "disconnect"):
        if not callable(getattr(provider, entry_point, None)):
            raise RuntimeError(
                f'database provider "{provider_id}" is missing callable {entry_point}()'
            )
    if module_name is not None:
        require_true_result(
            provider.validate(),
            component_id=provider_id,
            operation="validate()",
        )
    return provider
