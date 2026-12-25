from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from python_application_starter_kit.generic_app_engine.repositories import (
    RecordNotFoundError,
)
from python_application_starter_kit.generic_app_engine.services import GenericApplication
from python_application_starter_kit.generic_app_engine.validation import ValidationError

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONFIG = PROJECT_ROOT / "examples" / "inventory_and_lending" / "app_config.json"


def application(tmp_path: Path) -> GenericApplication:
    app = GenericApplication.from_config(CONFIG, tmp_path / "app.sqlite3")
    app.initialize()
    return app


def test_initialization_creates_all_entity_tables(tmp_path: Path) -> None:
    app = application(tmp_path)
    with sqlite3.connect(app.database.path) as connection:
        names = {
            row[0]
            for row in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")
        }
    assert {"item", "borrower", "_starter_kit_meta"} <= names
    assert app.database.integrity_check() == "ok"
    assert app.database.metadata()["application_name"] == "Inventory and Lending"


def test_create_get_update_delete_and_types(tmp_path: Path) -> None:
    app = application(tmp_path)
    repository = app.repository("item")
    created = repository.create(
        {"name": "Laptop", "serial_number": "ABC-1", "status": "available"}
    )
    assert created["_id"] == 1
    assert repository.get(1)["name"] == "Laptop"
    updated = repository.update(1, {"status": "checked_out"})
    assert updated["status"] == "checked_out"
    repository.delete(1)
    with pytest.raises(RecordNotFoundError):
        repository.get(1)


def test_search_filter_sort_and_pagination(tmp_path: Path) -> None:
    app = application(tmp_path)
    repository = app.repository("item")
    repository.create({"name": "Beta Tool", "status": "maintenance"})
    repository.create({"name": "Alpha Tool", "status": "available"})
    repository.create({"name": "Gamma", "status": "available"})

    searched = repository.list(search="tool", sort="name")
    assert [record["name"] for record in searched] == ["Alpha Tool", "Beta Tool"]
    filtered = repository.list(filters={"status": "available"}, sort="name", limit=1)
    assert [record["name"] for record in filtered] == ["Alpha Tool"]
    second = repository.list(sort="name", limit=1, offset=1)
    assert second[0]["name"] == "Beta Tool"


def test_validation_rejects_missing_required_unknown_and_bad_choice(tmp_path: Path) -> None:
    repository = application(tmp_path).repository("item")
    with pytest.raises(ValidationError, match="REQUIRED_FIELD"):
        repository.create({"status": "available"})
    with pytest.raises(ValidationError, match="UNKNOWN_FIELDS"):
        repository.create({"name": "Thing", "mystery": 1})
    with pytest.raises(ValidationError, match="INVALID_CHOICE"):
        repository.create({"name": "Thing", "status": "lost"})
