from __future__ import annotations

import json
from pathlib import Path

from rowfoundry.cli import main

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONFIG = PROJECT_ROOT / "examples" / "personal_records_manager" / "app_config.json"


def test_status_is_loud_about_done_partial_and_missing(capsys: object) -> None:
    result = main(["status"])
    captured = capsys.readouterr()  # type: ignore[attr-defined]
    assert result == 0
    assert "DONE AND WORKING" in captured.out
    assert "PARTIAL / LIMITED" in captured.out
    assert "NOT IMPLEMENTED" in captured.out
    assert "native desktop GUI" in captured.out


def test_validate_example_config(capsys: object) -> None:
    result = main(["validate-config", str(CONFIG)])
    captured = capsys.readouterr()  # type: ignore[attr-defined]
    assert result == 0
    assert "VALID APPLICATION CONFIGURATION" in captured.out
    assert "Personal Records Manager" in captured.out


def test_cli_crud_search_and_delete(tmp_path: Path, capsys: object) -> None:
    database = tmp_path / "records.sqlite3"
    runtime = ["--config", str(CONFIG), "--database", str(database)]

    assert main(["init-db", *runtime]) == 0
    capsys.readouterr()  # type: ignore[attr-defined]
    assert (
        main(
            [
                "create",
                "record",
                *runtime,
                "--data",
                '{"title":"Alpha","description":"first","status":"active"}',
            ]
        )
        == 0
    )
    created = json.loads(capsys.readouterr().out)  # type: ignore[attr-defined]
    record_id = created["_id"]

    assert main(["list", "record", *runtime, "--search", "Alpha"]) == 0
    listed = json.loads(capsys.readouterr().out)  # type: ignore[attr-defined]
    assert listed["returned"] == 1
    assert listed["records"][0]["title"] == "Alpha"

    assert (
        main(["update", "record", str(record_id), *runtime, "--data", '{"status":"archived"}']) == 0
    )
    updated = json.loads(capsys.readouterr().out)  # type: ignore[attr-defined]
    assert updated["status"] == "archived"

    assert main(["delete", "record", str(record_id), *runtime]) == 2
    assert "pass --yes" in capsys.readouterr().err  # type: ignore[attr-defined]
    assert main(["delete", "record", str(record_id), *runtime, "--yes"]) == 0


def test_cli_returns_clean_validation_error(tmp_path: Path, capsys: object) -> None:
    database = tmp_path / "records.sqlite3"
    result = main(
        [
            "create",
            "record",
            "--config",
            str(CONFIG),
            "--database",
            str(database),
            "--data",
            '{"status":"not-valid"}',
        ]
    )
    captured = capsys.readouterr()  # type: ignore[attr-defined]
    assert result == 1
    assert "REQUIRED_FIELD" in captured.err


def test_cli_count_and_clear_require_confirmation(tmp_path: Path, capsys: object) -> None:
    database = tmp_path / "count.sqlite3"
    runtime = ["--config", str(CONFIG), "--database", str(database)]
    assert main(["create", "record", *runtime, "--data", '{"title":"One"}']) == 0
    capsys.readouterr()  # type: ignore[attr-defined]
    assert main(["count", "record", *runtime]) == 0
    counted = json.loads(capsys.readouterr().out)  # type: ignore[attr-defined]
    assert counted["count"] == 1
    assert main(["clear", "record", *runtime]) == 2
    assert "pass --yes" in capsys.readouterr().err  # type: ignore[attr-defined]
    assert main(["clear", "record", *runtime, "--yes"]) == 0


def test_schema_reports_relationship_metadata(tmp_path: Path, capsys: object) -> None:
    config = PROJECT_ROOT / "examples" / "inventory_and_lending" / "app_config.json"
    database = tmp_path / "relationships.sqlite3"
    result = main(
        [
            "schema",
            "--config",
            str(config),
            "--database",
            str(database),
        ]
    )
    captured = capsys.readouterr()  # type: ignore[attr-defined]
    assert result == 0
    payload = json.loads(captured.out)
    loan = next(entity for entity in payload["entities"] if entity["name"] == "loan")
    item_field = next(field for field in loan["fields"] if field["name"] == "item_id")
    assert item_field["relationship"] == {
        "target_entity": "item",
        "target_field": "_id",
        "display_field": "name",
        "on_delete": "restrict",
    }


def test_cli_attachment_commands_and_schema_metadata(tmp_path: Path, capsys: object) -> None:
    database = tmp_path / "attachments.sqlite3"
    attachments = tmp_path / "attachment-files"
    runtime = [
        "--config",
        str(CONFIG),
        "--database",
        str(database),
        "--attachments",
        str(attachments),
    ]
    # --attachments is command-specific, so init/create use the default derived directory.
    base_runtime = ["--config", str(CONFIG), "--database", str(database)]
    assert (
        main(
            ["create", "record", *base_runtime, "--data", '{"title":"CLI file","status":"active"}']
        )
        == 0
    )
    record = json.loads(capsys.readouterr().out)  # type: ignore[attr-defined]
    source = tmp_path / "cli.txt"
    source.write_text("cli attachment", encoding="utf-8")

    assert (
        main(["attach", "record", str(record["_id"]), str(source), *runtime, "--field", "document"])
        == 0
    )
    attached = json.loads(capsys.readouterr().out)  # type: ignore[attr-defined]
    attachment_id = attached["_id"]
    assert attached["field_name"] == "document"

    assert main(["list-attachments", "record", str(record["_id"]), *runtime]) == 0
    listed = json.loads(capsys.readouterr().out)  # type: ignore[attr-defined]
    assert listed[0]["_id"] == attachment_id

    replacement = tmp_path / "replacement.txt"
    replacement.write_text("replacement", encoding="utf-8")
    assert main(["replace-attachment", str(attachment_id), str(replacement), *runtime]) == 0
    replaced = json.loads(capsys.readouterr().out)  # type: ignore[attr-defined]
    assert replaced["_id"] == attachment_id

    assert main(["verify-attachments", *runtime]) == 0
    verified = json.loads(capsys.readouterr().out)  # type: ignore[attr-defined]
    assert verified["ok"] is True

    assert main(["delete-attachment", str(attachment_id), *runtime]) == 2
    assert "pass --yes" in capsys.readouterr().err  # type: ignore[attr-defined]
    assert main(["delete-attachment", str(attachment_id), *runtime, "--yes"]) == 0
    capsys.readouterr()  # type: ignore[attr-defined]

    assert main(["schema", *base_runtime]) == 0
    schema = json.loads(capsys.readouterr().out)  # type: ignore[attr-defined]
    assert schema["attachments"]["enabled"] is True
    record_schema = next(item for item in schema["entities"] if item["name"] == "record")
    document = next(item for item in record_schema["fields"] if item["name"] == "document")
    assert document["type"] == "file"
    assert document["attachment"]["max_size_bytes"] == 5 * 1024 * 1024
