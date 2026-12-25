"""Storage-provider contracts and verified local implementations.

Remote/cloud providers are intentionally hooks only in Pass 07.  The core asset
model must not depend on any cloud SDK or network client.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
import shutil


@dataclass(frozen=True)
class ProviderCapability:
    provider_id: str
    kind: str
    readable: bool
    writable: bool
    network_required: bool
    implemented: bool


class StorageProvider(ABC):
    provider_id: str

    @abstractmethod
    def availability(self, locator: str) -> str: ...

    @abstractmethod
    def materialize(self, locator: str, destination: Path) -> Path: ...


class LocalExternalStorageProvider(StorageProvider):
    provider_id = "local_external"

    def availability(self, locator: str) -> str:
        path = Path(locator)
        if not path.exists():
            return "missing"
        if not path.is_file():
            return "corrupt"
        return "available_local"

    def materialize(self, locator: str, destination: Path) -> Path:
        source = Path(locator)
        if self.availability(locator) != "available_local":
            raise FileNotFoundError(locator)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
        return destination


class StorageProviderRegistry:
    """Registry with local implementations and explicit future remote hooks."""

    FUTURE_HOOKS = (
        ProviderCapability("google_drive", "cloud", True, True, True, False),
        ProviderCapability("onedrive", "cloud", True, True, True, False),
        ProviderCapability("dropbox", "cloud", True, True, True, False),
        ProviderCapability("icloud_drive", "cloud", True, True, True, False),
        ProviderCapability("box", "cloud", True, True, True, False),
        ProviderCapability("webdav", "remote", True, True, True, False),
        ProviderCapability("s3_compatible", "object_storage", True, True, True, False),
        ProviderCapability("backblaze_b2", "object_storage", True, True, True, False),
        ProviderCapability("network_share", "mounted_storage", True, True, False, False),
        ProviderCapability("removable_storage", "mounted_storage", True, True, False, False),
    )

    def __init__(self) -> None:
        self._providers: dict[str, StorageProvider] = {
            LocalExternalStorageProvider.provider_id: LocalExternalStorageProvider(),
        }

    def get(self, provider_id: str) -> StorageProvider:
        return self._providers[provider_id]

    def capabilities(self) -> tuple[ProviderCapability, ...]:
        return (
            ProviderCapability("local_managed", "local", True, True, False, True),
            ProviderCapability("local_external", "local", True, False, False, True),
            *self.FUTURE_HOOKS,
        )
