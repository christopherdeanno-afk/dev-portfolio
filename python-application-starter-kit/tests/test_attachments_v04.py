from __future__ import annotations

import io
import json
import re
import threading
import uuid
import zipfile
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import pytest

from python_application_starter_kit.generic_app_engine.attachments import (
    AttachmentIntegrityError,
    AttachmentNotFoundError,
    AttachmentPolicyError,
)
from python_application_starter_kit.generic_app_engine.backup_restore import (
    BackupError,
    create_backup,
    inspect_backup,
    restore_backup,
)
from python_application_starter_kit.generic_app_engine.import_export import (
    export_json,
    import_json,
)
from python_application_starter_kit.generic_app_engine.repositories import RepositoryError
from python_application_starter_kit.generic_app_engine.services import GenericApplication
from python_application_starter_kit.generic_app_engine.web_ui import create_server

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PERSONAL_CONFIG = PROJECT_ROOT / "examples" / "personal_records_manager" / "app_config.json"
PNG = b"\x89PNG\r\n\x1a\n" + b"attachment-test-image"


def make_app(tmp_path: Path, name: str = "app.sqlite3") -> GenericApplication:
    app = GenericApplication.from_config(PERSONAL_CONFIG, tmp_path / name)
    app.initialize()
    return app


def write_config(tmp_path: Path, payload: dict, name: str = "app_config.json") -> Path:
    path = tmp_path / name
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return path


def required_attachment_config() -> dict:
    return {
        "schema_version": 1,
        "application": {
            "name": "Required Attachment Test",
            "package": "required_attachment_test",
            "description": "test",
            "theme": "clean_light",
        },
        "entities": [
            {
                "name": "record",
                "label": "Record",
                "fields": [
                    {"name": "title", "type": "text", "required": True},
                    {
                        "name": "document",
                        "type": "file",
                        "required": True,
                        "attachment": {
                            "allowed_extensions": [".txt"],
                            "allowed_mime_types": ["text/plain"],
                        },
                    },
                ],
            }
        ],
        "features": {"attachments": True},
    }


def cascade_attachment_config() -> dict:
    return {
        "schema_version": 1,
        "application": {
            "name": "Cascade Attachment Test",
            "package": "cascade_attachment_test",
            "description": "test",
            "theme": "clean_light",
        },
        "entities": [
            {
                "name": "parent",
                "label": "Parent",
                "fields": [{"name": "name", "type": "text", "required": True}],
            },
            {
                "name": "child",
                "label": "Child",
                "fields": [
                    {"name": "name", "type": "text", "required": True},
                    {
                        "name": "parent_id",
                        "type": "relationship",
                        "required": True,
                        "relationship": {
                            "target_entity": "parent",
                            "target_field": "_id",
                            "display_field": "name",
                            "on_delete": "cascade",
                        },
                    },
                ],
            },
        ],
        "features": {"attachments": True},
    }


def multipart(fields: dict[str, str], files: list[tuple[str, str, str, bytes]]) -> tuple[bytes, str]:
    boundary = "----starterkit" + uuid.uuid4().hex
    chunks: list[bytes] = []
    for name, value in fields.items():
        chunks.extend(
            [
                f"--{boundary}\r\n".encode(),
                f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode(),
                value.encode(),
                b"\r\n",
            ]
        )
    for name, filename, content_type, data in files:
        chunks.extend(
            [
                f"--{boundary}\r\n".encode(),
                f'Content-Disposition: form-data; name="{name}"; filename="{filename}"\r\n'.encode(),
                f"Content-Type: {content_type}\r\n\r\n".encode(),
                data,
                b"\r\n",
            ]
        )
    chunks.append(f"--{boundary}--\r\n".encode())
    return b"".join(chunks), f"multipart/form-data; boundary={boundary}"


def csrf_token(base: str, path: str) -> str:
    with urlopen(base + path, timeout=5) as response:
        page = response.read().decode("utf-8")
    match = re.search(r'name="_csrf" value="([^"]+)"', page)
    assert match
    return match.group(1)


def post_multipart(
    url: str,
    fields: dict[str, str],
    files: list[tuple[str, str, str, bytes]],
    *,
    token: str,
    origin: str,
) -> bytes:
    body, content_type = multipart({"_csrf": token, **fields}, files)
    request = Request(
        url,
        data=body,
        method="POST",
        headers={
            "Content-Type": content_type,
            "Content-Length": str(len(body)),
            "Origin": origin,
        },
    )
    with urlopen(request, timeout=5) as response:
        return response.read()


def test_field_and_general_attachment_lifecycle(tmp_path: Path) -> None:
    app = make_app(tmp_path)
    record = app.repository("record").create({"title": "Files", "status": "active"})
    document = tmp_path / "proof.txt"
    document.write_text("original", encoding="utf-8")
    linked = app.attachments.add(
        "record", record["_id"], document, field_name="document"
    )
    general = app.attachments.add("record", record["_id"], document)

    refreshed = app.repository("record").get(record["_id"])
    assert refreshed["document"] == linked["_id"]
    assert {item["_id"] for item in app.attachments.list("record", record["_id"])} == {
        linked["_id"],
        general["_id"],
    }
    with pytest.raises(RepositoryError, match="ATTACHMENT_DIRECT_WRITE_REJECTED"):
        app.repository("record").update(record["_id"], {"document": linked["_id"]})

    replacement = tmp_path / "replacement.txt"
    replacement.write_text("replacement", encoding="utf-8")
    replaced = app.attachments.replace(linked["_id"], replacement)
    assert replaced["_id"] == linked["_id"]
    assert app.attachments.path_for(linked["_id"]).read_text(encoding="utf-8") == "replacement"

    app.attachments.delete(linked["_id"])
    assert app.repository("record").get(record["_id"])["document"] is None
    with pytest.raises(AttachmentNotFoundError):
        app.attachments.get(linked["_id"])

    general_path = app.attachments.path_for(general["_id"])
    app.repository("record").delete(record["_id"])
    assert not general_path.exists()
    assert app.attachments.verify()["ok"] is True


def test_required_attachment_creation_and_delete_rejection(tmp_path: Path) -> None:
    config = write_config(tmp_path, required_attachment_config())
    app = GenericApplication.from_config(config, tmp_path / "required.sqlite3")
    app.initialize()
    with pytest.raises(AttachmentPolicyError, match="REQUIRED_UPLOAD_MISSING"):
        app.create_with_attachments("record", {"title": "Missing"})

    record = app.create_with_attachments(
        "record",
        {"title": "Complete"},
        field_uploads={
            "document": (io.BytesIO(b"required"), "required.txt", "text/plain")
        },
    )
    attachment_id = record["document"]
    assert attachment_id
    with pytest.raises(AttachmentPolicyError, match="REQUIRED_FIELD_DELETE_REJECTED"):
        app.attachments.delete(attachment_id)


def test_attachment_policy_rejects_size_extension_and_fake_image(tmp_path: Path) -> None:
    app = make_app(tmp_path)
    record = app.repository("record").create({"title": "Policy", "status": "active"})
    bad = tmp_path / "program.exe"
    bad.write_bytes(b"not allowed")
    with pytest.raises(AttachmentPolicyError, match="EXTENSION_REJECTED"):
        app.attachments.add("record", record["_id"], bad, field_name="document")

    fake_image = tmp_path / "fake.png"
    fake_image.write_bytes(b"not actually an image")
    with pytest.raises(AttachmentPolicyError, match="IMAGE_SIGNATURE_REJECTED"):
        app.attachments.add("record", record["_id"], fake_image, field_name="photo")

    huge_config = json.loads(PERSONAL_CONFIG.read_text(encoding="utf-8"))
    huge_config["features"]["attachments"]["max_size_bytes"] = 4
    huge_config["entities"][0]["fields"] = [
        field
        for field in huge_config["entities"][0]["fields"]
        if field["name"] not in {"document", "photo"}
    ]
    config = write_config(tmp_path, huge_config, "tiny.json")
    tiny = GenericApplication.from_config(config, tmp_path / "tiny.sqlite3")
    tiny.initialize()
    tiny_record = tiny.repository("record").create({"title": "Tiny", "status": "active"})
    with pytest.raises(AttachmentPolicyError, match="TOO_LARGE"):
        tiny.attachments.add_stream(
            "record",
            tiny_record["_id"],
            io.BytesIO(b"12345"),
            original_name="large.bin",
            mime_type="application/octet-stream",
        )


def test_attachment_health_detects_missing_tampered_and_orphan_files(tmp_path: Path) -> None:
    app = make_app(tmp_path)
    record = app.repository("record").create({"title": "Health", "status": "active"})
    source = tmp_path / "health.txt"
    source.write_text("healthy", encoding="utf-8")
    attachment = app.attachments.add("record", record["_id"], source)
    path = app.attachments.path_for(attachment["_id"])

    path.write_text("tampered", encoding="utf-8")
    check = app.attachments.verify()
    assert check["tampered_attachment_ids"] == [attachment["_id"]]
    with pytest.raises(AttachmentIntegrityError, match="TAMPERED"):
        app.attachments.path_for(attachment["_id"])

    path.unlink()
    check = app.attachments.verify()
    assert check["missing_attachment_ids"] == [attachment["_id"]]

    orphan = app.attachments.objects / "aa" / "aa-orphan.bin"
    orphan.parent.mkdir(parents=True, exist_ok=True)
    orphan.write_bytes(b"orphan")
    check = app.attachments.verify()
    assert "aa-orphan.bin" in check["orphan_stored_names"]


def test_relationship_cascade_removes_child_attachments(tmp_path: Path) -> None:
    config = write_config(tmp_path, cascade_attachment_config())
    app = GenericApplication.from_config(config, tmp_path / "cascade.sqlite3")
    app.initialize()
    parent = app.repository("parent").create({"name": "Parent"})
    child = app.repository("child").create({"name": "Child", "parent_id": parent["_id"]})
    source = tmp_path / "child.txt"
    source.write_text("child", encoding="utf-8")
    attachment = app.attachments.add("child", child["_id"], source)
    path = app.attachments.path_for(attachment["_id"])

    app.repository("parent").delete(parent["_id"])
    assert app.repository("child").count() == 0
    assert not path.exists()
    with pytest.raises(AttachmentNotFoundError):
        app.attachments.get(attachment["_id"])


def test_json_export_is_metadata_only_and_import_drops_binary_links(tmp_path: Path) -> None:
    source = make_app(tmp_path, "source.sqlite3")
    record = source.repository("record").create({"title": "Portable", "status": "active"})
    file_path = tmp_path / "portable.txt"
    file_path.write_text("binary not embedded", encoding="utf-8")
    attached = source.attachments.add(
        "record", record["_id"], file_path, field_name="document"
    )
    exported = export_json(source, tmp_path / "records.json")
    payload = json.loads(exported.read_text(encoding="utf-8"))
    assert payload["attachment_transfer"].startswith("metadata_only")
    assert payload["attachment_metadata"][0]["_id"] == attached["_id"]
    assert payload["entities"]["record"][0]["document"] is None

    destination = make_app(tmp_path, "destination.sqlite3")
    assert import_json(destination, exported) == {"record": 1}
    assert destination.repository("record").get(1)["document"] is None
    assert destination.attachments.list("record", 1) == []


def test_backup_v3_round_trip_and_binary_tamper_rejection(tmp_path: Path) -> None:
    app = make_app(tmp_path)
    record = app.repository("record").create({"title": "Backup", "status": "active"})
    source = tmp_path / "backup.txt"
    source.write_text("back me up", encoding="utf-8")
    attachment = app.attachments.add("record", record["_id"], source)
    backup = create_backup(app, tmp_path / "backup.zip")
    manifest = inspect_backup(backup)
    assert manifest["format"] == "python-application-starter-kit-backup-v3"
    assert manifest["attachments"][0]["id"] == attachment["_id"]

    app.repository("record").delete(record["_id"])
    restore_backup(app, backup)
    assert app.attachments.path_for(attachment["_id"]).read_text(encoding="utf-8") == "back me up"

    tampered = tmp_path / "tampered.zip"
    with zipfile.ZipFile(backup) as source_zip, zipfile.ZipFile(tampered, "w") as target_zip:
        attachment_name = manifest["attachments"][0]["archive_name"]
        for item in source_zip.infolist():
            data = source_zip.read(item.filename)
            target_zip.writestr(item, b"changed" if item.filename == attachment_name else data)
    with pytest.raises(BackupError, match="checksum mismatch"):
        inspect_backup(tampered)


def test_browser_upload_download_preview_replace_and_delete(tmp_path: Path) -> None:
    application = make_app(tmp_path, "web-attachments.sqlite3")
    server = create_server(application, port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address[:2]
    base = f"http://{host}:{port}"
    try:
        token = csrf_token(base, "/entity/record/new")
        response = post_multipart(
            base + "/entity/record/create",
            {"title": "Browser files", "description": "", "status": "active", "created_at": ""},
            [
                ("document", "proof.txt", "text/plain", b"first document"),
                ("photo", "photo.png", "image/png", PNG),
                ("_general_attachments", "extra.txt", "text/plain", b"extra"),
            ],
            token=token,
            origin=base,
        ).decode("utf-8")
        assert "Browser files" in response
        record = application.repository("record").list()[0]
        attachments = application.attachments.list("record", record["_id"])
        assert len(attachments) == 3
        document_id = record["document"]
        photo_id = record["photo"]
        general_id = next(item["_id"] for item in attachments if item["field_name"] is None)

        with urlopen(base + f"/attachment/{document_id}/download", timeout=5) as download:
            assert download.read() == b"first document"
            assert download.headers["Content-Disposition"].startswith("attachment")
        with urlopen(base + f"/attachment/{photo_id}/preview", timeout=5) as preview:
            assert preview.read() == PNG
            assert preview.headers["Content-Type"] == "image/png"

        post_multipart(
            base + f"/entity/record/{record['_id']}/update",
            {"title": "Browser files", "description": "updated", "status": "active", "created_at": ""},
            [("document", "replacement.txt", "text/plain", b"replacement")],
            token=token,
            origin=base,
        )
        assert application.repository("record").get(record["_id"])["document"] == document_id
        assert application.attachments.path_for(document_id).read_bytes() == b"replacement"

        request = Request(
            base + f"/entity/record/{record['_id']}/attachment/{general_id}/delete",
            data=urlencode({"_csrf": token}).encode("utf-8"),
            method="POST",
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Origin": base,
            },
        )
        with urlopen(request, timeout=5):
            pass
        with pytest.raises(AttachmentNotFoundError):
            application.attachments.get(general_id)
    finally:
        shutdown_thread = threading.Thread(target=server.shutdown, daemon=True)
        shutdown_thread.start()
        shutdown_thread.join(timeout=5)
        server.server_close()
        thread.join(timeout=5)
        assert not shutdown_thread.is_alive(), "HTTP server shutdown stalled"
        assert not thread.is_alive(), "HTTP server thread did not stop"


def test_attachment_filename_rejects_header_control_characters(tmp_path: Path) -> None:
    app = make_app(tmp_path)
    record = app.repository("record").create({"title": "Header safety", "status": "active"})
    with pytest.raises(AttachmentPolicyError, match="INVALID_FILENAME"):
        app.attachments.add_stream(
            "record",
            record["_id"],
            io.BytesIO(b"unsafe"),
            original_name="unsafe\r\nX-Injected.txt",
            mime_type="text/plain",
        )


def test_missing_file_remains_visible_in_cleanup_queue(tmp_path: Path) -> None:
    app = make_app(tmp_path)
    record = app.repository("record").create({"title": "Cleanup", "status": "active"})
    source = tmp_path / "cleanup.txt"
    source.write_text("cleanup", encoding="utf-8")
    attachment = app.attachments.add("record", record["_id"], source)
    stored_name = attachment["stored_name"]
    app.attachments.path_for(attachment["_id"]).unlink()

    app.repository("record").delete(record["_id"])
    verification = app.attachments.verify()
    assert verification["ok"] is False
    assert verification["cleanup_queue"] == [stored_name]
    initialized = app.initialize()
    assert any("WARNING" in action for action in initialized)
