"""Strict application activation profile loading and validation."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import re
from typing import Any


PROFILE_PATH = Path(__file__).resolve().with_name("application_profile.json")
PROFILE_ID_PATTERN = re.compile(r"^[a-z][a-z0-9_-]*$")
ARGUMENT_MODES = frozenset({"none", "argv"})
BUILTIN_GUI_COMPONENTS = frozenset(
    {"gui_primary", "gui_reserve_a", "gui_reserve_b", "gui_reserve_c"}
)
PROFILE_FIELDS = frozenset(
    {
        "schema_version",
        "profile_id",
        "application_name",
        "configured",
        "entry_component",
        "entry_point",
        "argument_mode",
        "smoke_test_entry_point",
        "active_gui",
        "disabled_guis",
        "strained_modules",
        "active_expansions",
        "active_database_provider",
    }
)


class ApplicationProfileError(RuntimeError):
    """Raised when the application activation profile is invalid."""


@dataclass(frozen=True)
class ApplicationProfile:
    profile_id: str
    application_name: str
    configured: bool
    entry_component: str | None
    entry_point: str | None
    argument_mode: str
    smoke_test_entry_point: str | None
    active_gui: str
    disabled_guis: tuple[str, ...]
    strained_modules: tuple[str, ...]
    active_expansions: tuple[str, ...]
    active_database_provider: str | None

    def as_document(self) -> dict[str, Any]:
        return {
            "schema_version": 1,
            "profile_id": self.profile_id,
            "application_name": self.application_name,
            "configured": self.configured,
            "entry_component": self.entry_component,
            "entry_point": self.entry_point,
            "argument_mode": self.argument_mode,
            "smoke_test_entry_point": self.smoke_test_entry_point,
            "active_gui": self.active_gui,
            "disabled_guis": list(self.disabled_guis),
            "strained_modules": list(self.strained_modules),
            "active_expansions": list(self.active_expansions),
            "active_database_provider": self.active_database_provider,
        }


def load_application_profile(path: Path = PROFILE_PATH) -> ApplicationProfile:
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ApplicationProfileError(f"cannot load application profile: {path}") from exc
    if not isinstance(document, dict):
        raise ApplicationProfileError("application profile must be a JSON object")
    return application_profile_from_document(document)


def application_profile_from_document(
    document: dict[str, Any],
) -> ApplicationProfile:
    unknown = sorted(set(document).difference(PROFILE_FIELDS))
    missing = sorted(PROFILE_FIELDS.difference(document))
    if unknown:
        raise ApplicationProfileError(
            "application profile has unknown field(s): " + ", ".join(unknown)
        )
    if missing:
        raise ApplicationProfileError(
            "application profile is missing field(s): " + ", ".join(missing)
        )
    if document.get("schema_version") != 1:
        raise ApplicationProfileError("application profile requires schema_version 1")
    profile = ApplicationProfile(
        profile_id=_required_string(document, "profile_id"),
        application_name=_required_string(document, "application_name"),
        configured=_required_bool(document, "configured"),
        entry_component=_optional_string(document, "entry_component"),
        entry_point=_optional_string(document, "entry_point"),
        argument_mode=_required_string(document, "argument_mode"),
        smoke_test_entry_point=_optional_string(document, "smoke_test_entry_point"),
        active_gui=_required_string(document, "active_gui"),
        disabled_guis=_string_tuple(document, "disabled_guis"),
        strained_modules=_string_tuple(document, "strained_modules"),
        active_expansions=_string_tuple(document, "active_expansions"),
        active_database_provider=_optional_string(
            document,
            "active_database_provider",
        ),
    )
    validate(profile)
    return profile


def validate(profile: ApplicationProfile | None = None) -> bool:
    current = profile or load_application_profile()
    if not PROFILE_ID_PATTERN.fullmatch(current.profile_id):
        raise ApplicationProfileError(
            f'invalid profile_id "{current.profile_id}"; use lowercase letters, '
            "digits, underscores, or hyphens"
        )
    if current.argument_mode not in ARGUMENT_MODES:
        raise ApplicationProfileError(
            f'unknown argument_mode "{current.argument_mode}"; expected none or argv'
        )
    if current.active_gui in current.disabled_guis:
        raise ApplicationProfileError(
            f'active_gui "{current.active_gui}" is also disabled'
        )
    if (
        current.active_database_provider is not None
        and current.active_database_provider not in current.active_expansions
    ):
        raise ApplicationProfileError(
            f'active database provider "{current.active_database_provider}" must '
            "also appear in active_expansions"
        )
    if (
        current.active_gui not in BUILTIN_GUI_COMPONENTS
        and current.active_gui not in current.active_expansions
    ):
        raise ApplicationProfileError(
            f'assigned active GUI "{current.active_gui}" must also appear in '
            "active_expansions"
        )
    strained_active = sorted(
        set(current.strained_modules).intersection(current.active_expansions)
    )
    if strained_active:
        raise ApplicationProfileError(
            "strained components cannot be active expansions: "
            + ", ".join(strained_active)
        )
    if current.configured:
        if current.entry_component is None:
            raise ApplicationProfileError(
                "configured application profile requires entry_component"
            )
        if current.entry_point is None:
            raise ApplicationProfileError(
                "configured application profile requires entry_point"
            )
        if current.smoke_test_entry_point is None:
            raise ApplicationProfileError(
                "configured application profile requires smoke_test_entry_point"
            )
        if current.entry_component not in current.active_expansions:
            raise ApplicationProfileError(
                f'entry component "{current.entry_component}" must be active'
            )
    elif any(
        value is not None
        for value in (
            current.entry_component,
            current.entry_point,
            current.smoke_test_entry_point,
        )
    ):
        raise ApplicationProfileError(
            "unconfigured application profile must not declare entry component or entry points"
        )
    return True


def _required_string(document: dict[str, Any], field: str) -> str:
    value = document.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ApplicationProfileError(f'profile field "{field}" must be a non-empty string')
    return value.strip()


def _optional_string(document: dict[str, Any], field: str) -> str | None:
    value = document.get(field)
    if value is None:
        return None
    if not isinstance(value, str) or not value.strip():
        raise ApplicationProfileError(
            f'profile field "{field}" must be null or a non-empty string'
        )
    return value.strip()


def _required_bool(document: dict[str, Any], field: str) -> bool:
    value = document.get(field)
    if not isinstance(value, bool):
        raise ApplicationProfileError(f'profile field "{field}" must be boolean')
    return value


def _string_tuple(document: dict[str, Any], field: str) -> tuple[str, ...]:
    value = document.get(field)
    if not isinstance(value, list) or any(
        not isinstance(item, str) or not item.strip()
        for item in value
    ):
        raise ApplicationProfileError(
            f'profile field "{field}" must be an array of non-empty strings'
        )
    normalized = tuple(item.strip() for item in value)
    if len(set(normalized)) != len(normalized):
        raise ApplicationProfileError(f'profile field "{field}" contains duplicates')
    return normalized
