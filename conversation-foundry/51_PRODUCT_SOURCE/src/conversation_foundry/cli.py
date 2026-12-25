"""Developer-facing CLI for exercising bounded product capabilities."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from .assets import AssetManager
from .backup import LibraryBackupManager, restore_backup, verify_backup
from .canonical_import import import_canonical_archive
from .exporting import CanonicalExporter, verify_canonical_export
from .organization import LibraryOrganizer
from .pipeline import ImportPipeline
from .search import SearchIndexManager, SearchService
from .storage import LibraryStorage
from .storage_providers import StorageProviderRegistry
from .vault_projection import VaultProjector


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="conversation-foundry")
    subparsers = parser.add_subparsers(dest="command", required=True)

    import_parser = subparsers.add_parser(
        "import-chatgpt-synthetic-v1",
        help="import the bounded synthetic pass-01 ChatGPT-style fixture profile",
    )
    import_parser.add_argument("--source", type=Path, required=True)
    import_parser.add_argument("--library", type=Path, required=True)

    real_import_parser = subparsers.add_parser(
        "import-chatgpt-export",
        help="import the bounded ChatGPT conversations.json/ZIP profile verified from real-export evidence",
    )
    real_import_parser.add_argument("--source", type=Path, required=True)
    real_import_parser.add_argument("--library", type=Path, required=True)

    show_parser = subparsers.add_parser("show-conversation")
    show_parser.add_argument("--library", type=Path, required=True)
    show_parser.add_argument("--id", required=True)

    rebuild_parser = subparsers.add_parser("rebuild-search-index")
    rebuild_parser.add_argument("--library", type=Path, required=True)

    search_parser = subparsers.add_parser("search-messages")
    search_parser.add_argument("--library", type=Path, required=True)
    search_parser.add_argument("--query", required=True)
    search_parser.add_argument("--role")
    search_parser.add_argument("--tag-id")
    search_parser.add_argument("--folder-id")
    search_parser.add_argument("--favorites-only", action="store_true")
    search_parser.add_argument("--limit", type=int, default=50)

    title_parser = subparsers.add_parser("search-titles")
    title_parser.add_argument("--library", type=Path, required=True)
    title_parser.add_argument("--query", required=True)
    title_parser.add_argument("--tag-id")
    title_parser.add_argument("--folder-id")
    title_parser.add_argument("--favorites-only", action="store_true")
    title_parser.add_argument("--limit", type=int, default=50)

    summary_parser = subparsers.add_parser("library-summary")
    summary_parser.add_argument("--library", type=Path, required=True)

    imports_parser = subparsers.add_parser("list-imports")
    imports_parser.add_argument("--library", type=Path, required=True)

    conversations_parser = subparsers.add_parser("list-conversations")
    conversations_parser.add_argument("--library", type=Path, required=True)

    create_tag_parser = subparsers.add_parser("create-tag")
    create_tag_parser.add_argument("--library", type=Path, required=True)
    create_tag_parser.add_argument("--name", required=True)

    list_tags_parser = subparsers.add_parser("list-tags")
    list_tags_parser.add_argument("--library", type=Path, required=True)

    tag_parser = subparsers.add_parser("tag-conversation")
    tag_parser.add_argument("--library", type=Path, required=True)
    tag_parser.add_argument("--id", required=True)
    tag_parser.add_argument("--tag-id", required=True)

    create_folder_parser = subparsers.add_parser("create-folder")
    create_folder_parser.add_argument("--library", type=Path, required=True)
    create_folder_parser.add_argument("--name", required=True)
    create_folder_parser.add_argument("--parent-folder-id")

    list_folders_parser = subparsers.add_parser("list-folders")
    list_folders_parser.add_argument("--library", type=Path, required=True)

    assign_folder_parser = subparsers.add_parser("assign-folder")
    assign_folder_parser.add_argument("--library", type=Path, required=True)
    assign_folder_parser.add_argument("--id", required=True)
    assign_folder_parser.add_argument("--folder-id", required=True)

    favorite_parser = subparsers.add_parser("favorite-conversation")
    favorite_parser.add_argument("--library", type=Path, required=True)
    favorite_parser.add_argument("--id", required=True)

    list_favorites_parser = subparsers.add_parser("list-favorites")
    list_favorites_parser.add_argument("--library", type=Path, required=True)

    canonical_export_parser = subparsers.add_parser("export-canonical")
    canonical_export_parser.add_argument("--library", type=Path, required=True)
    canonical_export_parser.add_argument("--output", type=Path, required=True)

    verify_canonical_parser = subparsers.add_parser("verify-canonical-export")
    verify_canonical_parser.add_argument("--archive", type=Path, required=True)

    canonical_import_parser = subparsers.add_parser("import-canonical")
    canonical_import_parser.add_argument("--archive", type=Path, required=True)
    canonical_import_parser.add_argument("--library", type=Path, required=True)

    backup_parser = subparsers.add_parser("create-backup")
    backup_parser.add_argument("--library", type=Path, required=True)
    backup_parser.add_argument("--output", type=Path, required=True)

    verify_backup_parser = subparsers.add_parser("verify-backup")
    verify_backup_parser.add_argument("--archive", type=Path, required=True)

    restore_parser = subparsers.add_parser("restore-backup")
    restore_parser.add_argument("--archive", type=Path, required=True)
    restore_parser.add_argument("--library", type=Path, required=True)

    vault_parser = subparsers.add_parser("init-vault")
    vault_parser.add_argument("--library", type=Path, required=True)

    ingest_file_parser = subparsers.add_parser("ingest-file")
    ingest_file_parser.add_argument("--library", type=Path, required=True)
    ingest_file_parser.add_argument("--source", type=Path, required=True)
    ingest_file_parser.add_argument("--external-reference", action="store_true")
    ingest_file_parser.add_argument("--conversation-id")
    ingest_file_parser.add_argument("--message-id")

    list_assets_parser = subparsers.add_parser("list-assets")
    list_assets_parser.add_argument("--library", type=Path, required=True)

    show_asset_parser = subparsers.add_parser("show-asset")
    show_asset_parser.add_argument("--library", type=Path, required=True)
    show_asset_parser.add_argument("--id", required=True)

    search_assets_parser = subparsers.add_parser("search-assets")
    search_assets_parser.add_argument("--library", type=Path, required=True)
    search_assets_parser.add_argument("--query", required=True)
    search_assets_parser.add_argument("--limit", type=int, default=50)

    manifest_parser = subparsers.add_parser("write-vault-manifest")
    manifest_parser.add_argument("--library", type=Path, required=True)

    rebuild_vault_parser = subparsers.add_parser("rebuild-vault-views")
    rebuild_vault_parser.add_argument("--library", type=Path, required=True)

    subparsers.add_parser("storage-provider-capabilities")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    if args.command in {"import-chatgpt-synthetic-v1", "import-chatgpt-export"}:
        pipeline = ImportPipeline(args.library)
        if args.command == "import-chatgpt-export":
            result = pipeline.import_chatgpt_export(args.source)
        else:
            result = pipeline.import_chatgpt_synthetic_v1(args.source)
        print(
            json.dumps(
                {
                    "canonical_conversation_ids": list(result.canonical_conversation_ids),
                    "conversation_count": result.conversation_count,
                    "database_path": str(result.database_path),
                    "import_id": result.receipt.import_id,
                    "message_count": result.message_count,
                    "new_conversation_count": result.new_conversation_count,
                    "reused_conversation_count": result.reused_conversation_count,
                    "repeated_source_import_id": result.repeated_source_import_id,
                    "source_sha256": result.receipt.source_sha256,
                    "verified_provider": result.verified_provider,
                    "verified_format_profile": result.verified_format_profile,
                },
                indent=2,
                sort_keys=True,
            )
        )
        return 0

    if args.command == "show-conversation":
        stored = LibraryStorage(args.library).retrieve_conversation(args.id)
        print(json.dumps(asdict(stored), indent=2, sort_keys=True))
        return 0

    if args.command == "rebuild-search-index":
        status = SearchIndexManager(args.library).rebuild()
        print(json.dumps(asdict(status), indent=2, sort_keys=True))
        return 0

    if args.command == "search-messages":
        results = SearchService(args.library).search_messages(
            args.query,
            role=args.role,
            tag_id=args.tag_id,
            folder_id=args.folder_id,
            favorites_only=args.favorites_only,
            limit=args.limit,
        )
        print(json.dumps([asdict(result) for result in results], indent=2, sort_keys=True))
        return 0

    if args.command == "search-titles":
        results = SearchService(args.library).search_conversation_titles(
            args.query,
            tag_id=args.tag_id,
            folder_id=args.folder_id,
            favorites_only=args.favorites_only,
            limit=args.limit,
        )
        print(json.dumps([asdict(result) for result in results], indent=2, sort_keys=True))
        return 0

    if args.command == "library-summary":
        summary = LibraryStorage(args.library).library_summary()
        print(json.dumps(asdict(summary), indent=2, sort_keys=True))
        return 0

    if args.command == "list-imports":
        entries = LibraryStorage(args.library).list_imports()
        print(json.dumps([asdict(entry) for entry in entries], indent=2, sort_keys=True))
        return 0

    if args.command == "list-conversations":
        entries = LibraryStorage(args.library).list_conversations()
        print(json.dumps([asdict(entry) for entry in entries], indent=2, sort_keys=True))
        return 0

    if args.command == "create-tag":
        tag = LibraryOrganizer(args.library).create_tag(args.name)
        print(json.dumps(asdict(tag), indent=2, sort_keys=True))
        return 0

    if args.command == "list-tags":
        tags = LibraryOrganizer(args.library).list_tags()
        print(json.dumps([asdict(tag) for tag in tags], indent=2, sort_keys=True))
        return 0

    if args.command == "tag-conversation":
        LibraryOrganizer(args.library).assign_tag(args.id, args.tag_id)
        print(json.dumps({"canonical_conversation_id": args.id, "tag_id": args.tag_id}, indent=2, sort_keys=True))
        return 0

    if args.command == "create-folder":
        folder = LibraryOrganizer(args.library).create_folder(
            args.name, parent_folder_id=args.parent_folder_id
        )
        print(json.dumps(asdict(folder), indent=2, sort_keys=True))
        return 0

    if args.command == "list-folders":
        folders = LibraryOrganizer(args.library).list_folders()
        print(json.dumps([asdict(folder) for folder in folders], indent=2, sort_keys=True))
        return 0

    if args.command == "assign-folder":
        LibraryOrganizer(args.library).assign_folder(args.id, args.folder_id)
        print(json.dumps({"canonical_conversation_id": args.id, "folder_id": args.folder_id}, indent=2, sort_keys=True))
        return 0

    if args.command == "favorite-conversation":
        LibraryOrganizer(args.library).favorite(args.id)
        print(json.dumps({"canonical_conversation_id": args.id, "favorite": True}, indent=2, sort_keys=True))
        return 0

    if args.command == "list-favorites":
        favorites = LibraryOrganizer(args.library).list_favorites()
        print(json.dumps([asdict(item) for item in favorites], indent=2, sort_keys=True))
        return 0

    if args.command == "export-canonical":
        result = CanonicalExporter(args.library).export(args.output)
        print(json.dumps(asdict(result), indent=2, sort_keys=True))
        return 0

    if args.command == "verify-canonical-export":
        result = verify_canonical_export(args.archive)
        print(json.dumps(asdict(result), indent=2, sort_keys=True))
        return 0

    if args.command == "import-canonical":
        result = import_canonical_archive(args.archive, args.library)
        print(json.dumps(asdict(result), indent=2, sort_keys=True))
        return 0

    if args.command == "create-backup":
        result = LibraryBackupManager(args.library).create(args.output)
        print(json.dumps(asdict(result), indent=2, sort_keys=True))
        return 0

    if args.command == "verify-backup":
        result = verify_backup(args.archive)
        print(json.dumps(asdict(result), indent=2, sort_keys=True))
        return 0

    if args.command == "restore-backup":
        result = restore_backup(args.archive, args.library)
        print(json.dumps(asdict(result), indent=2, sort_keys=True))
        return 0

    if args.command == "init-vault":
        root = AssetManager(args.library).initialize_vault()
        print(json.dumps({"vault_path": str(root)}, indent=2, sort_keys=True))
        return 0

    if args.command == "ingest-file":
        result = AssetManager(args.library).ingest_file(
            args.source,
            managed_copy=not args.external_reference,
            conversation_id=args.conversation_id,
            message_id=args.message_id,
        )
        print(json.dumps(asdict(result), indent=2, sort_keys=True))
        return 0

    if args.command == "list-assets":
        result = AssetManager(args.library).list_assets()
        print(json.dumps([asdict(item) for item in result], indent=2, sort_keys=True))
        return 0

    if args.command == "show-asset":
        manager = AssetManager(args.library)
        result = {"asset": asdict(manager.get_asset(args.id)), "locations": [asdict(item) for item in manager.list_locations(args.id)]}
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0

    if args.command == "search-assets":
        result = AssetManager(args.library).search(args.query, limit=args.limit)
        print(json.dumps([asdict(item) for item in result], indent=2, sort_keys=True))
        return 0

    if args.command == "write-vault-manifest":
        path = AssetManager(args.library).write_human_manifest()
        print(json.dumps({"manifest_path": str(path)}, indent=2, sort_keys=True))
        return 0

    if args.command == "rebuild-vault-views":
        paths = VaultProjector(args.library).rebuild_all()
        print(json.dumps({"conversation_view_count": len(paths)}, indent=2, sort_keys=True))
        return 0

    if args.command == "storage-provider-capabilities":
        result = StorageProviderRegistry().capabilities()
        print(json.dumps([asdict(item) for item in result], indent=2, sort_keys=True))
        return 0

    raise AssertionError(f"unhandled command: {args.command}")
