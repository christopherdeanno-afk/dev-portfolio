"""Typed contracts shared by the desktop shell and Python sidecar.

This module deliberately does not open native dialogs or invoke desktop programs.
Those are native-shell responsibilities.  The Python engine only receives explicit,
versioned requests after the shell has collected a user-selected path or drop event.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Literal

DESKTOP_CONTRACT_VERSION = 1
SIDECAR_PROTOCOL_NAME = "conversation_foundry.desktop_ipc"
SIDECAR_PROTOCOL_VERSION = 1

SelectionOrigin = Literal[
    "native_open_dialog",
    "native_save_dialog",
    "native_folder_dialog",
    "drag_drop",
    "open_with",
    "vault_inbox",
    "desktop_test_harness",
]

_SUPPORTED_SELECTION_ORIGINS: frozenset[str] = frozenset(
    {
        "native_open_dialog",
        "native_save_dialog",
        "native_folder_dialog",
        "drag_drop",
        "open_with",
        "vault_inbox",
        "desktop_test_harness",
    }
)


@dataclass(frozen=True)
class DesktopPlatformInfo:
    platform_id: str
    file_manager_label: str
    reveal_action_label: str
    default_open_action_label: str


@dataclass(frozen=True)
class DesktopPathSelection:
    """An explicit path handed to the engine by the trusted desktop shell.

    This record is audit metadata, not a cryptographic capability.  The Tauri/native
    shell remains responsible for ensuring the path came from an allowed workflow.
    """

    path: str
    origin: SelectionOrigin

    def as_path(self, *, must_exist: bool = False) -> Path:
        if self.origin not in _SUPPORTED_SELECTION_ORIGINS:
            raise ValueError(f"unsupported selection origin: {self.origin!r}")
        if "\x00" in self.path:
            raise ValueError("desktop path must not contain NUL")
        candidate = Path(self.path).expanduser()
        if not candidate.is_absolute():
            raise ValueError("desktop paths must be absolute to avoid working-directory ambiguity")
        if must_exist and not candidate.exists():
            raise FileNotFoundError(candidate)
        return candidate


def detect_desktop_platform(platform_value: str | None = None) -> DesktopPlatformInfo:
    value = sys.platform if platform_value is None else platform_value
    if value.startswith("linux"):
        return DesktopPlatformInfo(
            platform_id="linux",
            file_manager_label="File Manager",
            reveal_action_label="Show in File Manager",
            default_open_action_label="Open with Default Application",
        )
    if value.startswith("win") or value == "cygwin":
        return DesktopPlatformInfo(
            platform_id="windows",
            file_manager_label="File Explorer",
            reveal_action_label="Show in File Explorer",
            default_open_action_label="Open",
        )
    if value == "darwin":
        return DesktopPlatformInfo(
            platform_id="macos",
            file_manager_label="Finder",
            reveal_action_label="Reveal in Finder",
            default_open_action_label="Open",
        )
    return DesktopPlatformInfo(
        platform_id="unknown",
        file_manager_label="File Manager",
        reveal_action_label="Reveal File",
        default_open_action_label="Open",
    )
