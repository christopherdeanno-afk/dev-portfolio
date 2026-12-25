"""Human-navigable Foundry Vault presentation over authoritative library state."""

from __future__ import annotations

import json
from pathlib import Path

VAULT_DIRNAME = "Foundry_Vault"
VAULT_LAYOUT = (
    "Inbox/Drop_Files_Here",
    "Inbox/Pending_Imports",
    "Conversations/ChatGPT",
    "Conversations/ChatGPT/Library",
    "Conversations/Claude",
    "Conversations/Claude/Library",
    "Conversations/Gemini",
    "Conversations/Gemini/Library",
    "Conversations/Other",
    "Conversations/Other/Library",
    "Conversations/Collections",
    "Files/Documents",
    "Files/Markdown",
    "Files/Text",
    "Files/PDFs",
    "Files/EPUBs",
    "Files/Spreadsheets",
    "Files/Source_Code",
    "Files/Images",
    "Files/Audio",
    "Files/Video",
    "Files/Archives",
    "Files/Data",
    "Files/Unknown",
    "Extracted_Content/Documents",
    "Extracted_Content/PDFs",
    "Extracted_Content/EPUBs",
    "Extracted_Content/Code",
    "Extracted_Content/Metadata",
    "Projects",
    "Tags",
    "Exports/Conversations",
    "Exports/Collections",
    "Exports/Documents",
    "Exports/Canonical_Archives",
    "Backups/Full",
    "Backups/Incremental",
    "Backups/Recovery",
    "External_Locations/Local_Drives",
    "External_Locations/Removable_Drives",
    "External_Locations/Network_Storage",
    "External_Locations/Cloud_References",
    "System/Manifests",
    "System/Integrity",
    "System/Recovery",
)

_CATEGORY_DIR = {
    "document": "Files/Documents", "markdown": "Files/Markdown", "text": "Files/Text",
    "pdf": "Files/PDFs", "epub": "Files/EPUBs", "spreadsheet": "Files/Spreadsheets",
    "source_code": "Files/Source_Code", "image": "Files/Images", "audio": "Files/Audio",
    "video": "Files/Video", "archive": "Files/Archives", "data": "Files/Data",
    "unknown": "Files/Unknown",
}


class FoundryVault:
    def __init__(self, library_root: Path):
        self.library_root = Path(library_root)
        self.root = self.library_root / VAULT_DIRNAME

    def ensure(self) -> Path:
        self.root.mkdir(parents=True, exist_ok=True)
        for relative in VAULT_LAYOUT:
            (self.root / relative).mkdir(parents=True, exist_ok=True)
        readme = self.root / "README_FIRST.md"
        if not readme.exists():
            readme.write_text(
                "# Conversation Foundry Vault\n\n"
                "This is the human-navigable presentation of your local library.\n"
                "The authoritative relationships and identities live in the Conversation Foundry database; "
                "do not assume folder names are database keys. Conversation provider Library/ folders are "
                "regenerable Markdown views. Files stored under Files/ are managed copies. "
                "External_Locations records may point to bytes stored elsewhere.\n",
                encoding="utf-8",
            )
        info = self.root / "VAULT_INFO.json"
        payload = {
            "format": "conversation_foundry_vault",
            "version": 1,
            "authoritative_database_relative_to_vault": "../library.sqlite3",
            "human_navigation_is_not_database_identity": True,
        }
        info.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        (self.root / "LIBRARY_VERSION").write_text("1\n", encoding="utf-8")
        return self.root

    def category_directory(self, category: str) -> Path:
        self.ensure()
        return self.root / _CATEGORY_DIR.get(category, "Files/Unknown")
