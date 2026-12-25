#!/usr/bin/env python3
"""Verify source integrity, configs, database behavior, and a generated application."""

from __future__ import annotations

import tempfile
from pathlib import Path

from _shared import PROJECT_ROOT, add_src_to_path

add_src_to_path()

from rowfoundry.generic_app_engine.configuration import (  # noqa: E402
    ConfigurationError,
    load_application_definition,
)
from rowfoundry.generic_app_engine.import_export import (  # noqa: E402
    ImportExportError,
    import_mapping,
)
from rowfoundry.generic_app_engine.services import (
    GenericApplication,  # noqa: E402
)
from rowfoundry.template_builder.generator import (
    generate_application,  # noqa: E402
)

REQUIRED_PATHS = (
    "START_HERE.md",
    "BUYER_QUICKSTART.md",
    "GUMROAD_LISTING.md",
    "GUMROAD_PUBLISH_GUIDE.md",
    "CURRENT_STATE.md",
    "TODO.md",
    "CONTINUE_WORK.md",
    "PASS_01_IMPLEMENTATION_REPORT.md",
    "PASS_02_STABILIZATION_REPORT.md",
    "PASS_03_RELATIONSHIPS_REPORT.md",
    "PASS_03A_STABILIZATION_REPORT.md",
    "PASS_04_ATTACHMENTS_REPORT.md",
    "PASS_04A_HARDENING_REPORT.md",
    "pyproject.toml",
    "licenses/EULA.md",
    "licenses/REFUND_POLICY.md",
    "licenses/PRIVACY_NOTICE.md",
    "licenses/SUPPORT_AND_UPDATES.md",
    "marketing/README.md",
    "marketing/00-cover.png",
    "marketing/01-record-list.png",
    "marketing/02-record-form.png",
    "marketing/03-product-map.png",
    "src/rowfoundry/cli.py",
    "src/rowfoundry/generic_app_engine/database/__init__.py",
    "src/rowfoundry/generic_app_engine/repositories/__init__.py",
    "scripts/package_release.py",
    "scripts/audit_project_truth.py",
    "scripts/verify_isolated_install.py",
    "scripts/verify_release_archive.py",
    "tests/test_database_and_repository.py",
    "tests/test_relationships.py",
    "tests/test_attachments_v04.py",
    "tests/test_pass04a_hardening.py",
    "src/rowfoundry/generic_app_engine/import_export/__init__.py",
    "src/rowfoundry/generic_app_engine/web_ui/__init__.py",
)


def main() -> int:
    print("=" * 78)
    print("VERIFYING WORKING CORE AND HANDOFF INTEGRITY")
    print("=" * 78)
    failures: list[str] = []

    for relative in REQUIRED_PATHS:
        path = PROJECT_ROOT / relative
        if path.exists():
            print(f"[PASS] {relative}")
        else:
            print(f"[FAIL] {relative}")
            failures.append(relative)

    config_paths = [
        *sorted((PROJECT_ROOT / "examples").glob("*/app_config.json")),
        *sorted((PROJECT_ROOT / "customization_examples").glob("*/*.json")),
    ]
    for config_path in config_paths:
        try:
            load_application_definition(config_path)
        except ConfigurationError as exc:
            print(f"[FAIL] {config_path.relative_to(PROJECT_ROOT)}: {exc}")
            failures.append(str(config_path.relative_to(PROJECT_ROOT)))
        else:
            print(f"[PASS] {config_path.relative_to(PROJECT_ROOT)}")

    if not failures:
        with tempfile.TemporaryDirectory(prefix="rowfoundry-verify-") as temp_name:
            temp = Path(temp_name)
            config = PROJECT_ROOT / "examples" / "personal_records_manager" / "app_config.json"
            application = GenericApplication.from_config(config, temp / "verify.sqlite3")
            try:
                application.initialize()
                record = application.repository("record").create(
                    {"title": "Verification record", "status": "active"}
                )
                assert (
                    application.repository("record").get(record["_id"])["title"]
                    == "Verification record"
                )
                attachment_source = temp / "verification.txt"
                attachment_source.write_text("verified attachment", encoding="utf-8")
                attachment = application.attachments.add(
                    "record", record["_id"], attachment_source, field_name="document"
                )
                assert (
                    application.repository("record").get(record["_id"])["document"]
                    == attachment["_id"]
                )
                assert (
                    application.attachments.path_for(attachment["_id"]).read_text(encoding="utf-8")
                    == "verified attachment"
                )
                assert application.attachments.verify()["ok"] is True
                print("[PASS] SQLite CRUD and attachment metadata/storage smoke test")
                assert hasattr(application, "update_with_attachments")
                print("[PASS] hardened atomic attachment operation is present")
                relationship_config = (
                    PROJECT_ROOT / "examples" / "inventory_and_lending" / "app_config.json"
                )
                relationship_application = GenericApplication.from_config(
                    relationship_config, temp / "relationships.sqlite3"
                )
                relationship_application.initialize()
                item = relationship_application.repository("item").create(
                    {"name": "Verifier item", "serial_number": "VERIFY-1", "status": "available"}
                )
                borrower = relationship_application.repository("borrower").create(
                    {"name": "Verifier borrower", "email": "verify@example.com"}
                )
                relationship_application.repository("loan").create(
                    {
                        "item_id": item["_id"],
                        "borrower_id": borrower["_id"],
                        "due_date": "2026-08-30",
                    }
                )
                try:
                    relationship_application.repository("item").delete(item["_id"])
                except Exception as exc:  # relationship smoke test intentionally expects refusal
                    assert "RELATIONSHIP_DELETE_RESTRICTED" in str(exc)
                else:
                    raise AssertionError("relationship RESTRICT policy did not block deletion")
                assert relationship_application.database.foreign_key_check() == []
                print("[PASS] enforced relationship smoke test")

                try:
                    import_mapping(
                        relationship_application,
                        {
                            "item": [],
                            "borrower": [],
                            "loan": [
                                {
                                    "item_id": item["_id"],
                                    "borrower_id": borrower["_id"],
                                    "due_date": "2026-09-01",
                                }
                            ],
                        },
                    )
                except ImportExportError as exc:
                    assert "UNRESOLVED_RELATIONSHIP_IMPORT" in str(exc)
                    assert "--allow-existing-relationship-ids" in str(exc)
                else:
                    raise AssertionError(
                        "append import reused existing numeric relationship IDs without explicit permission"
                    )
                assert relationship_application.repository("loan").count() == 1
                print("[PASS] safe append-import relationship-ID policy smoke test")

                generated = temp / "generated"
                generate_application(config, generated)
                assert (generated / "run.py").is_file()
                assert "browser upload" in (generated / "README.md").read_text(encoding="utf-8")
                print("[PASS] standalone attachment-aware project generation smoke test")
            except Exception as exc:  # noqa: BLE001 - verifier must report every failure
                print(f"[FAIL] functional smoke test: {exc}")
                failures.append("functional smoke test")

    if failures:
        print("\nRESULT: FAIL")
        for failure in failures:
            print(f"  - {failure}")
        return 1

    print("\nRESULT: PASS FOR THE IMPLEMENTED WORKING CORE")
    print("PRODUCT STATUS: GUMROAD-READY SINGLE-DEVELOPER SOURCE RELEASE — READ CURRENT_STATE.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
