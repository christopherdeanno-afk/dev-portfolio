from __future__ import annotations

import io
import json
import re
import sqlite3
import shutil
import threading
from contextlib import contextmanager
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import pytest

from python_application_starter_kit.generic_app_engine.backup_restore import (
    BackupError,
    create_backup,
    restore_backup,
)
from python_application_starter_kit.generic_app_engine.services import GenericApplication
from python_application_starter_kit.generic_app_engine.web_ui import (
    WebUIError,
    _parse_multipart_stream,
    create_server,
)

PNG = b"\x89PNG\r\n\x1a\n" + b"pass04a-image"


def write_config(tmp_path: Path, payload: dict, name: str = "app_config.json") -> Path:
    path = tmp_path / name
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return path


def attachment_config(
    *,
    package: str = "pass04a_test",
    image_preview: bool = True,
    field_preview: bool | None = None,
    second_entity: bool = False,
) -> dict:
    image_attachment: dict[str, object] = {
        "allowed_extensions": [".png"],
        "allowed_mime_types": ["image/png"],
    }
    if field_preview is not None:
        image_attachment["preview"] = field_preview
    entities = [
        {
            "name": "record",
            "label": "Record",
            "fields": [
                {"name": "title", "type": "text", "required": True},
                {
                    "name": "document",
                    "type": "file",
                    "attachment": {
                        "allowed_extensions": [".txt"],
                        "allowed_mime_types": ["text/plain"],
                    },
                },
                {
                    "name": "image",
                    "type": "image",
                    "attachment": image_attachment,
                },
            ],
        }
    ]
    if second_entity:
        entities = [
            {
                "name": "different",
                "label": "Different",
                "fields": [{"name": "name", "type": "text", "required": True}],
            }
        ]
    return {
        "schema_version": 1,
        "application": {
            "name": "Pass 04A Test",
            "package": package,
            "description": "test",
            "theme": "clean_light",
        },
        "entities": entities,
        "features": {
            "attachments": {
                "enabled": True,
                "general_record_attachments": True,
                "max_size_bytes": 2_000_000,
                "image_preview": image_preview,
            }
        },
    }


def make_app(tmp_path: Path, config: dict | None = None, name: str = "app.sqlite3") -> GenericApplication:
    config_path = write_config(tmp_path, config or attachment_config())
    app = GenericApplication.from_config(
        config_path,
        tmp_path / name,
        attachments_directory=tmp_path / f"{name}.attachments",
    )
    app.initialize()
    return app


def multipart(
    fields: dict[str, str],
    files: list[tuple[str, str, str, bytes]],
) -> tuple[bytes, str]:
    boundary = "----pass04a-boundary"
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


@contextmanager
def running_server(application: GenericApplication):
    server = create_server(application, port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address[:2]
    try:
        yield f"http://{host}:{port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
        assert not thread.is_alive()


def csrf_token(base: str, path: str = "/") -> str:
    with urlopen(base + path, timeout=5) as response:
        page = response.read().decode("utf-8")
    match = re.search(r'name="_csrf" value="([^"]+)"', page)
    assert match, "page did not expose a CSRF token"
    return match.group(1)


def post_multipart(
    url: str,
    fields: dict[str, str],
    files: list[tuple[str, str, str, bytes]],
    *,
    origin: str | None = None,
) -> bytes:
    body, content_type = multipart(fields, files)
    headers = {
        "Content-Type": content_type,
        "Content-Length": str(len(body)),
    }
    if origin:
        headers["Origin"] = origin
    request = Request(url, data=body, method="POST", headers=headers)
    with urlopen(request, timeout=5) as response:
        return response.read()


def test_browser_update_is_all_or_nothing_when_later_upload_fails(tmp_path: Path) -> None:
    app = make_app(tmp_path)
    record = app.repository("record").create({"title": "Before"})
    old_document = tmp_path / "old.txt"
    old_document.write_text("old document", encoding="utf-8")
    old_image = tmp_path / "old.png"
    old_image.write_bytes(PNG)
    document = app.attachments.add("record", record["_id"], old_document, field_name="document")
    image = app.attachments.add("record", record["_id"], old_image, field_name="image")

    with running_server(app) as base:
        token = csrf_token(base, f"/entity/record/{record['_id']}/edit")
        with pytest.raises(HTTPError) as exc:
            post_multipart(
                base + f"/entity/record/{record['_id']}/update",
                {"_csrf": token, "title": "Should not commit"},
                [
                    ("document", "new.txt", "text/plain", b"new document"),
                    ("image", "fake.png", "image/png", b"not-a-real-png"),
                ],
                origin=base,
            )
        assert exc.value.code == 400

    current = app.repository("record").get(record["_id"])
    assert current["title"] == "Before"
    assert app.attachments.get(document["_id"])["sha256"] == document["sha256"]
    assert app.attachments.get(image["_id"])["sha256"] == image["sha256"]
    assert app.attachments.path_for(document["_id"]).read_text(encoding="utf-8") == "old document"
    assert app.attachments.path_for(image["_id"]).read_bytes() == PNG
    assert app.attachments.verify()["ok"] is True


@pytest.mark.parametrize(
    "failure_stage",
    [
        "database_old_move",
        "attachments_old_move",
        "database_new_install",
        "attachments_new_install",
    ],
)
def test_restore_failure_rolls_back_database_and_attachments(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    failure_stage: str,
) -> None:
    source_dir = tmp_path / "source"
    source_dir.mkdir()
    source = make_app(source_dir)
    source_record = source.repository("record").create({"title": "Backup"})
    source_file = source_dir / "backup.txt"
    source_file.write_text("backup file", encoding="utf-8")
    source.attachments.add("record", source_record["_id"], source_file)
    backup = create_backup(source, tmp_path / "backup.zip")

    target_dir = tmp_path / "target"
    target_dir.mkdir()
    target = make_app(target_dir)
    live_record = target.repository("record").create({"title": "Live"})
    live_file = target_dir / "live.txt"
    live_file.write_text("live file", encoding="utf-8")
    live_attachment = target.attachments.add("record", live_record["_id"], live_file)

    real_replace = Path.replace
    failures = {"count": 0}

    def failing_replace(path: Path, target_path: Path):
        should_fail = (
            (
                failure_stage == "database_old_move"
                and path == target.database.path
                and ".restore-old-" in target_path.name
            )
            or (
                failure_stage == "attachments_old_move"
                and path == target.attachments_directory
                and ".restore-old-" in target_path.name
            )
            or (
                failure_stage == "database_new_install"
                and ".restore-new-" in path.name
                and target_path == target.database.path
            )
            or (
                failure_stage == "attachments_new_install"
                and ".restore-new-" in path.name
                and target_path == target.attachments_directory
            )
        )
        if should_fail:
            failures["count"] += 1
            raise OSError(f"simulated {failure_stage} failure")
        return real_replace(path, target_path)

    monkeypatch.setattr(Path, "replace", failing_replace)
    with pytest.raises(BackupError, match="restore failed"):
        restore_backup(target, backup)

    assert failures["count"] == 1
    assert target.repository("record").get(live_record["_id"])["title"] == "Live"
    assert (
        target.attachments.path_for(live_attachment["_id"]).read_text(
            encoding="utf-8"
        )
        == "live file"
    )
    assert target.attachments.verify()["ok"] is True
    assert not list(target.database.path.parent.glob("*.restore-old-*"))
    assert not list(target.database.path.parent.glob("*.restore-new-*"))
    assert not list(target.attachments_directory.parent.glob("*.restore-old-*"))
    assert not list(target.attachments_directory.parent.glob("*.restore-new-*"))


def test_restore_staging_failure_leaves_live_state_untouched(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    source_dir = tmp_path / "source-stage"
    source_dir.mkdir()
    source = make_app(source_dir)
    source.repository("record").create({"title": "Backup"})
    backup = create_backup(source, tmp_path / "staging-failure.zip")

    target_dir = tmp_path / "target-stage"
    target_dir.mkdir()
    target = make_app(target_dir)
    live = target.repository("record").create({"title": "Live"})

    real_copytree = shutil.copytree

    def failing_copytree(source_path: Path, destination_path: Path, *args, **kwargs):
        if ".restore-new-" in Path(destination_path).name:
            raise OSError("simulated staging copy failure")
        return real_copytree(source_path, destination_path, *args, **kwargs)

    monkeypatch.setattr(shutil, "copytree", failing_copytree)
    with pytest.raises(BackupError, match="live state was not changed"):
        restore_backup(target, backup)

    assert target.repository("record").get(live["_id"])["title"] == "Live"
    assert not list(target.database.path.parent.glob("*.restore-new-*"))
    assert not list(target.attachments_directory.parent.glob("*.restore-new-*"))


def test_application_startup_recovers_interrupted_restore(tmp_path: Path) -> None:
    app = make_app(tmp_path)
    record = app.repository("record").create({"title": "Original"})
    source = tmp_path / "original.txt"
    source.write_text("original file", encoding="utf-8")
    attachment = app.attachments.add("record", record["_id"], source)

    token = "testinterruptedrestore"
    database_old = app.database.path.with_name(
        app.database.path.name + f".restore-old-{token}"
    )
    attachments_old = app.attachments_directory.with_name(
        app.attachments_directory.name + f".restore-old-{token}"
    )
    app.database.path.replace(database_old)
    app.attachments_directory.replace(attachments_old)

    shutil.copy2(database_old, app.database.path)
    connection = sqlite3.connect(app.database.path)
    try:
        connection.execute("UPDATE record SET title='Interrupted replacement' WHERE _id=?", (record["_id"],))
        connection.commit()
    finally:
        connection.close()
    app.attachments_directory.mkdir(parents=True)

    marker = app.database.path.parent / (
        f".{app.definition.package}.restore-state.json"
    )
    marker.write_text(
        json.dumps(
            {
                "format": "python-application-starter-kit-restore-state-v1",
                "token": token,
                "phase": "new_installed",
                "database_existed": True,
                "attachments_existed": True,
            }
        ),
        encoding="utf-8",
    )

    actions = app.initialize()
    assert any("recovered an interrupted restore" in action for action in actions)
    assert app.repository("record").get(record["_id"])["title"] == "Original"
    assert (
        app.attachments.path_for(attachment["_id"]).read_text(encoding="utf-8")
        == "original file"
    )
    assert app.attachments.verify()["ok"] is True
    assert not marker.exists()
    assert not database_old.exists()
    assert not attachments_old.exists()


def test_restore_rejects_same_package_with_different_definition(tmp_path: Path) -> None:
    source_dir = tmp_path / "source"
    source_dir.mkdir()
    source = make_app(source_dir, attachment_config(package="same_package"))
    source.repository("record").create({"title": "Source"})
    backup = create_backup(source, tmp_path / "definition.zip")

    target_dir = tmp_path / "target"
    target_dir.mkdir()
    target = make_app(
        target_dir,
        attachment_config(package="same_package", second_entity=True),
    )
    target.repository("different").create({"name": "Keep"})

    with pytest.raises(BackupError, match="definition"):
        restore_backup(target, backup)
    assert target.repository("different").count() == 1


@pytest.mark.parametrize(
    ("global_preview", "field_preview", "expected"),
    [
        (False, None, False),
        (True, False, False),
        (False, True, True),
        (True, True, True),
    ],
)
def test_preview_policy_is_enforced_in_page_and_endpoint(
    tmp_path: Path,
    global_preview: bool,
    field_preview: bool | None,
    expected: bool,
) -> None:
    app = make_app(
        tmp_path,
        attachment_config(
            image_preview=global_preview,
            field_preview=field_preview,
        ),
    )
    record = app.repository("record").create({"title": "Preview"})
    image_path = tmp_path / "image.png"
    image_path.write_bytes(PNG)
    image = app.attachments.add("record", record["_id"], image_path, field_name="image")

    with running_server(app) as base:
        with urlopen(base + f"/entity/record/{record['_id']}/edit", timeout=5) as response:
            page = response.read().decode("utf-8")
        preview_path = f"/attachment/{image['_id']}/preview"
        assert (preview_path in page) is expected
        if expected:
            with urlopen(base + preview_path, timeout=5) as response:
                assert response.read() == PNG
        else:
            with pytest.raises(HTTPError) as exc:
                urlopen(base + preview_path, timeout=5)
            assert exc.value.code == 409


def test_download_streams_without_path_read_bytes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    app = make_app(tmp_path)
    record = app.repository("record").create({"title": "Download"})
    source = tmp_path / "streamed.txt"
    source.write_bytes(b"stream me")
    attachment = app.attachments.add("record", record["_id"], source)

    original = Path.read_bytes

    def guarded_read_bytes(path: Path) -> bytes:
        if path == app.attachments.path_for(attachment["_id"]):
            raise AssertionError("attachment download buffered the entire file")
        return original(path)

    monkeypatch.setattr(Path, "read_bytes", guarded_read_bytes)
    with running_server(app) as base:
        with urlopen(base + f"/attachment/{attachment['_id']}/download", timeout=5) as response:
            assert response.read() == b"stream me"


def test_post_requires_csrf_and_rejects_cross_origin(tmp_path: Path) -> None:
    app = make_app(tmp_path)
    with running_server(app) as base:
        fields = {"title": "Blocked"}
        body = urlencode(fields).encode()
        request = Request(
            base + "/entity/record/create",
            data=body,
            method="POST",
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        with pytest.raises(HTTPError) as exc:
            urlopen(request, timeout=5)
        assert exc.value.code == 403
        assert app.repository("record").count() == 0

        token = csrf_token(base, "/entity/record/new")
        request = Request(
            base + "/entity/record/create",
            data=urlencode({"_csrf": token, "title": "Still blocked"}).encode(),
            method="POST",
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Origin": "http://evil.example",
            },
        )
        with pytest.raises(HTTPError) as exc:
            urlopen(request, timeout=5)
        assert exc.value.code == 403
        assert app.repository("record").count() == 0


def test_non_loopback_binding_requires_explicit_override(tmp_path: Path) -> None:
    app = make_app(tmp_path)
    with pytest.raises(WebUIError, match="allow_remote"):
        create_server(app, host="0.0.0.0", port=0)


class GuardedStream(io.BytesIO):
    def read(self, size: int = -1) -> bytes:
        assert 0 <= size <= 64 * 1024, f"parser attempted a large read: {size}"
        return super().read(size)


def test_multipart_parser_streams_file_to_temporary_storage() -> None:
    payload = b"x" * (1024 * 1024 + 123)
    body, content_type = multipart(
        {"title": "Streaming"},
        [("document", "large.txt", "text/plain", payload)],
    )
    values, uploads = _parse_multipart_stream(
        GuardedStream(body),
        len(body),
        content_type,
        max_request_bytes=2 * 1024 * 1024,
        max_file_bytes=2 * 1024 * 1024,
        max_files=4,
    )
    try:
        assert values["title"] == ["Streaming"]
        stream, filename, mime = uploads["document"][0]
        assert filename == "large.txt"
        assert mime == "text/plain"
        assert stream.read() == payload
        assert not isinstance(stream, io.BytesIO)
    finally:
        for items in uploads.values():
            for stream, _, _ in items:
                stream.close()
