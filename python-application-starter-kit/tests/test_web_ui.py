from __future__ import annotations

import re
import threading
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from python_application_starter_kit.generic_app_engine.services import GenericApplication
from python_application_starter_kit.generic_app_engine.web_ui import create_server

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONFIG = PROJECT_ROOT / "examples" / "personal_records_manager" / "app_config.json"


def _csrf(base: str, path: str) -> str:
    with urlopen(base + path, timeout=5) as response:
        page = response.read().decode("utf-8")
    match = re.search(r'name="_csrf" value="([^"]+)"', page)
    assert match
    return match.group(1)


def _post(url: str, values: dict[str, str], *, token: str, origin: str) -> str:
    payload = {"_csrf": token, **values}
    request = Request(
        url,
        data=urlencode(payload).encode("utf-8"),
        method="POST",
        headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "Origin": origin,
        },
    )
    with urlopen(request, timeout=5) as response:
        return response.read().decode("utf-8")


def test_browser_ui_crud_and_validation(tmp_path: Path) -> None:
    application = GenericApplication.from_config(CONFIG, tmp_path / "web.sqlite3")
    server = create_server(application, port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address[:2]
    base = f"http://{host}:{port}"
    try:
        with urlopen(base + "/", timeout=5) as response:
            home = response.read().decode("utf-8")
        assert "Personal Records Manager" in home
        assert "Record" in home
        token = _csrf(base, "/entity/record/new")

        page = _post(
            base + "/entity/record/create",
            {
                "title": "Created in browser",
                "description": "UI test",
                "status": "active",
                "created_at": "",
            },
            token=token,
            origin=base,
        )
        assert "Created in browser" in page
        records = application.repository("record").list()
        assert len(records) == 1
        record_id = records[0]["_id"]

        with urlopen(base + f"/entity/record/{record_id}/edit", timeout=5) as response:
            edit_page = response.read().decode("utf-8")
        assert "Edit Record" in edit_page
        assert "Created in browser" in edit_page

        updated_page = _post(
            base + f"/entity/record/{record_id}/update",
            {
                "title": "Updated in browser",
                "description": "UI test",
                "status": "archived",
                "created_at": "",
            },
            token=token,
            origin=base,
        )
        assert "Updated in browser" in updated_page
        assert application.repository("record").get(record_id)["status"] == "archived"

        try:
            _post(
                base + "/entity/record/create",
                {"title": "", "description": "bad", "status": "active"},
                token=token,
                origin=base,
            )
        except HTTPError as exc:
            assert exc.code == 400
            error_body = exc.read().decode("utf-8")
            assert "REQUIRED_FIELD" in error_body
        else:
            raise AssertionError("invalid browser form unexpectedly succeeded")

        deleted_page = _post(
            base + f"/entity/record/{record_id}/delete",
            {},
            token=token,
            origin=base,
        )
        assert "No records found" in deleted_page
        assert application.repository("record").count() == 0
    finally:
        shutdown_thread = threading.Thread(target=server.shutdown, daemon=True)
        shutdown_thread.start()
        shutdown_thread.join(timeout=5)
        server.server_close()
        thread.join(timeout=5)
        assert not shutdown_thread.is_alive(), "HTTP server shutdown stalled"
        assert not thread.is_alive(), "HTTP server thread did not stop"
