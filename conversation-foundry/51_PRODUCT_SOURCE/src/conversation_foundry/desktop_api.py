"""Allowlisted desktop operation dispatcher for the Python sidecar."""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any, Callable

from .assets import AssetManager
from .backup import LibraryBackupManager, restore_backup, verify_backup
from .canonical_import import import_canonical_archive
from .desktop_contracts import DesktopPathSelection, detect_desktop_platform
from .exporting import CanonicalExporter, verify_canonical_export
from .organization import LibraryOrganizer
from .search import SearchService
from .storage import LibraryStorage
from .storage_providers import StorageProviderRegistry
from .vault_projection import VaultProjector


class DesktopAPIError(ValueError):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


def _required_string(params: dict[str, Any], name: str) -> str:
    value = params.get(name)
    if not isinstance(value, str) or not value:
        raise DesktopAPIError("invalid_params", f"{name} is required")
    return value


def _absolute_path(params: dict[str, Any], name: str, *, must_exist: bool, origin_default: str = "desktop_test_harness") -> Path:
    path_value = _required_string(params, name)
    origin = params.get(f"{name}_selection_origin", params.get("selection_origin", origin_default))
    if not isinstance(origin, str):
        raise DesktopAPIError("invalid_params", "selection_origin must be a string")
    try:
        selection = DesktopPathSelection(path=path_value, origin=origin)  # type: ignore[arg-type]
        return selection.as_path(must_exist=must_exist)
    except (ValueError, FileNotFoundError) as exc:
        raise DesktopAPIError("invalid_path_selection", str(exc)) from exc


def _limit(params: dict[str, Any]) -> int:
    value = params.get("limit", 50)
    if isinstance(value, bool) or not isinstance(value, int):
        raise DesktopAPIError("invalid_params", "limit must be an integer")
    return max(1, min(value, 500))


class DesktopOperationDispatcher:
    """No reflection: every desktop operation is explicitly registered here."""

    def __init__(self) -> None:
        self._operations: dict[str, Callable[[dict[str, Any]], Any]] = {
            "system.health": self._health,
            "system.capabilities": self._capabilities,
            "library.summary": self._library_summary,
            "library.list_conversations": self._list_conversations,
            "search.messages": self._search_messages,
            "search.titles": self._search_titles,
            "asset.ingest_selected_file": self._ingest_asset,
            "asset.list": self._list_assets,
            "asset.search": self._search_assets,
            "vault.initialize": self._initialize_vault,
            "vault.rebuild_views": self._rebuild_vault_views,
            "vault.write_manifest": self._write_vault_manifest,
            "storage.capabilities": self._storage_capabilities,
            "ownership.export": self._export_canonical,
            "ownership.verify_export": self._verify_canonical,
            "ownership.import_fresh": self._import_canonical,
            "recovery.create_backup": self._create_backup,
            "recovery.verify_backup": self._verify_backup,
            "recovery.restore_fresh": self._restore_backup,
        }

    @property
    def operation_names(self) -> tuple[str, ...]:
        return tuple(sorted(self._operations))

    def dispatch(self, operation: str, params: dict[str, Any]) -> Any:
        handler = self._operations.get(operation)
        if handler is None:
            raise DesktopAPIError("unsupported_operation", f"unsupported desktop operation: {operation}")
        return handler(params)

    def _health(self, params: dict[str, Any]) -> dict[str, Any]:
        if params:
            raise DesktopAPIError("invalid_params", "system.health accepts no parameters")
        platform = detect_desktop_platform()
        return {
            "engine": "conversation_foundry",
            "desktop_contract_version": 1,
            "sidecar_protocol_version": 1,
            "platform": asdict(platform),
            "transport": "stdio_jsonl",
            "network_listener": False,
        }

    def _capabilities(self, params: dict[str, Any]) -> dict[str, Any]:
        if params:
            raise DesktopAPIError("invalid_params", "system.capabilities accepts no parameters")
        return {
            "operations": list(self.operation_names),
            "native_shell_responsibilities": [
                "open_file_dialog",
                "open_multiple_files_dialog",
                "open_directory_dialog",
                "save_file_dialog",
                "drag_drop",
                "open_path_with_system_default",
                "reveal_path_in_system_file_manager",
                "sidecar_process_lifecycle",
            ],
            "python_engine_does_not_own": [
                "native_dialogs",
                "arbitrary_frontend_filesystem_access",
                "operating_system_file_manager_launch",
                "cloud_authentication",
            ],
        }

    def _library(self, params: dict[str, Any], *, create_allowed: bool = False) -> Path:
        return _absolute_path(params, "library", must_exist=not create_allowed)

    def _library_summary(self, params: dict[str, Any]) -> dict[str, Any]:
        return asdict(LibraryStorage(self._library(params)).library_summary())

    def _list_conversations(self, params: dict[str, Any]) -> list[dict[str, Any]]:
        return [asdict(item) for item in LibraryStorage(self._library(params)).list_conversations()]

    def _search_messages(self, params: dict[str, Any]) -> list[dict[str, Any]]:
        library = self._library(params)
        query = _required_string(params, "query")
        role = params.get("role")
        if role is not None and not isinstance(role, str):
            raise DesktopAPIError("invalid_params", "role must be a string")
        return [asdict(item) for item in SearchService(library).search_messages(query, role=role, limit=_limit(params))]

    def _search_titles(self, params: dict[str, Any]) -> list[dict[str, Any]]:
        library = self._library(params)
        query = _required_string(params, "query")
        return [asdict(item) for item in SearchService(library).search_conversation_titles(query, limit=_limit(params))]

    def _ingest_asset(self, params: dict[str, Any]) -> dict[str, Any]:
        library = self._library(params)
        source = _absolute_path(params, "source", must_exist=True)
        managed_copy = params.get("managed_copy", True)
        if not isinstance(managed_copy, bool):
            raise DesktopAPIError("invalid_params", "managed_copy must be boolean")
        conversation_id = params.get("conversation_id")
        message_id = params.get("message_id")
        if conversation_id is not None and not isinstance(conversation_id, str):
            raise DesktopAPIError("invalid_params", "conversation_id must be a string")
        if message_id is not None and not isinstance(message_id, str):
            raise DesktopAPIError("invalid_params", "message_id must be a string")
        return asdict(
            AssetManager(library).ingest_file(
                source,
                managed_copy=managed_copy,
                conversation_id=conversation_id,
                message_id=message_id,
            )
        )

    def _list_assets(self, params: dict[str, Any]) -> list[dict[str, Any]]:
        return [asdict(item) for item in AssetManager(self._library(params)).list_assets()]

    def _search_assets(self, params: dict[str, Any]) -> list[dict[str, Any]]:
        library = self._library(params)
        query = _required_string(params, "query")
        return [asdict(item) for item in AssetManager(library).search(query, limit=_limit(params))]

    def _initialize_vault(self, params: dict[str, Any]) -> dict[str, Any]:
        library = _absolute_path(params, "library", must_exist=False)
        return {"vault_path": str(AssetManager(library).initialize_vault())}

    def _rebuild_vault_views(self, params: dict[str, Any]) -> dict[str, Any]:
        paths = VaultProjector(self._library(params)).rebuild_all()
        return {"conversation_view_count": len(paths)}

    def _write_vault_manifest(self, params: dict[str, Any]) -> dict[str, Any]:
        path = AssetManager(self._library(params)).write_human_manifest()
        return {"manifest_path": str(path)}

    def _storage_capabilities(self, params: dict[str, Any]) -> list[dict[str, Any]]:
        if params:
            raise DesktopAPIError("invalid_params", "storage.capabilities accepts no parameters")
        return [asdict(item) for item in StorageProviderRegistry().capabilities()]

    def _export_canonical(self, params: dict[str, Any]) -> dict[str, Any]:
        library = self._library(params)
        output = _absolute_path(params, "output", must_exist=False)
        return asdict(CanonicalExporter(library).export(output))

    def _verify_canonical(self, params: dict[str, Any]) -> dict[str, Any]:
        archive = _absolute_path(params, "archive", must_exist=True)
        return asdict(verify_canonical_export(archive))

    def _import_canonical(self, params: dict[str, Any]) -> dict[str, Any]:
        archive = _absolute_path(params, "archive", must_exist=True)
        library = _absolute_path(params, "library", must_exist=False)
        return asdict(import_canonical_archive(archive, library))

    def _create_backup(self, params: dict[str, Any]) -> dict[str, Any]:
        library = self._library(params)
        output = _absolute_path(params, "output", must_exist=False)
        return asdict(LibraryBackupManager(library).create(output))

    def _verify_backup(self, params: dict[str, Any]) -> dict[str, Any]:
        archive = _absolute_path(params, "archive", must_exist=True)
        return asdict(verify_backup(archive))

    def _restore_backup(self, params: dict[str, Any]) -> dict[str, Any]:
        archive = _absolute_path(params, "archive", must_exist=True)
        library = _absolute_path(params, "library", must_exist=False)
        return asdict(restore_backup(archive, library))
