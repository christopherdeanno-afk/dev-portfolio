from __future__ import annotations

import json
from pathlib import Path

import pytest

from python_application_starter_kit.generic_app_engine.backup_restore import (
    BackupError,
    create_backup,
    inspect_backup,
    restore_backup,
)
from python_application_starter_kit.generic_app_engine.import_export import (
    export_csv,
    export_json,
    import_csv,
    import_json,
)
from python_application_starter_kit.generic_app_engine.services import GenericApplication

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONFIG = PROJECT_ROOT / "examples" / "personal_records_manager" / "app_config.json"


def make_app(tmp_path: Path, name: str = "app.sqlite3") -> GenericApplication:
    app = GenericApplication.from_config(CONFIG, tmp_path / name)
    app.initialize()
    return app


def test_json_export_and_import_round_trip(tmp_path: Path) -> None:
    source = make_app(tmp_path, "source.sqlite3")
    source.repository("record").create(
        {"title": "Receipt", "description": "Fuel", "status": "active"}
    )
    export_path = export_json(source, tmp_path / "export.json")
    raw = json.loads(export_path.read_text(encoding="utf-8"))
    assert raw["format"] == "python-application-starter-kit-export-v1"

    destination = make_app(tmp_path, "destination.sqlite3")
    counts = import_json(destination, export_path)
    assert counts == {"record": 1}
    assert destination.repository("record").get(1)["title"] == "Receipt"


def test_csv_export_writes_manifest_and_entity_file(tmp_path: Path) -> None:
    app = make_app(tmp_path)
    app.repository("record").create({"title": "A", "status": "active"})
    directory = export_csv(app, tmp_path / "csv")
    assert (directory / "manifest.json").is_file()
    assert "title" in (directory / "record.csv").read_text(encoding="utf-8")


def test_backup_restore_and_attachment_round_trip(tmp_path: Path) -> None:
    app = make_app(tmp_path)
    record = app.repository("record").create({"title": "Important", "status": "active"})
    source_file = tmp_path / "note.txt"
    source_file.write_text("keep me", encoding="utf-8")
    attached = app.attachments.add("record", record["_id"], source_file)

    backup = create_backup(app, tmp_path / "backup.zip")
    manifest = inspect_backup(backup)
    assert manifest["package"] == "personal_records_manager"

    app.repository("record").delete(record["_id"])
    restore_backup(app, backup)
    assert app.repository("record").get(record["_id"])["title"] == "Important"
    restored = app.attachments.get(attached["_id"])
    assert restored["original_name"] == "note.txt"
    assert app.attachments.path_for(attached["_id"]).read_text(encoding="utf-8") == "keep me"


def test_tampered_backup_is_rejected(tmp_path: Path) -> None:
    fake = tmp_path / "fake.zip"
    fake.write_text("not a zip", encoding="utf-8")
    with pytest.raises(BackupError):
        inspect_backup(fake)


def test_csv_export_and_import_round_trip(tmp_path: Path) -> None:
    source = make_app(tmp_path, "csv-source.sqlite3")
    source.repository("record").create(
        {"title": "CSV record", "description": "round trip", "status": "active"}
    )
    directory = export_csv(source, tmp_path / "csv-round-trip")
    destination = make_app(tmp_path, "csv-destination.sqlite3")
    counts = import_csv(destination, directory)
    assert counts == {"record": 1}
    assert destination.repository("record").get(1)["title"] == "CSV record"


def test_json_import_rolls_back_everything_on_bad_record(tmp_path: Path) -> None:
    app = make_app(tmp_path, "atomic.sqlite3")
    app.repository("record").create({"title": "Existing", "status": "active"})
    source = tmp_path / "bad-import.json"
    source.write_text(
        json.dumps(
            {
                "format": "python-application-starter-kit-export-v1",
                "application": {"name": "test", "package": "test", "schema_version": 1},
                "entities": {
                    "record": [
                        {"title": "Would be inserted", "status": "active"},
                        {"title": "Bad", "status": "not-an-option"},
                    ]
                },
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(Exception):
        import_json(app, source, replace=True)
    records = app.repository("record").list()
    assert [record["title"] for record in records] == ["Existing"]


def test_json_export_pages_past_one_thousand_records(tmp_path: Path) -> None:
    app = make_app(tmp_path, "large.sqlite3")
    app.repository("record").create_many(
        [{"title": f"Record {index}", "status": "active"} for index in range(1005)]
    )
    export_path = export_json(app, tmp_path / "large-export.json")
    raw = json.loads(export_path.read_text(encoding="utf-8"))
    assert len(raw["entities"]["record"]) == 1005


def test_restore_rejects_backup_from_different_application(tmp_path: Path) -> None:
    source = make_app(tmp_path, "personal.sqlite3")
    source.repository("record").create({"title": "Personal", "status": "active"})
    backup = create_backup(source, tmp_path / "personal.zip")

    other_config = (
        PROJECT_ROOT / "examples" / "inventory_and_lending" / "app_config.json"
    )
    other = GenericApplication.from_config(other_config, tmp_path / "inventory.sqlite3")
    other.initialize()
    with pytest.raises(BackupError, match="different application package"):
        restore_backup(other, backup)
