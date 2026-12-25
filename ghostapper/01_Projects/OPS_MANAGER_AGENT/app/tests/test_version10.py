from pathlib import Path

from app.core import ROOT, MEMORY
from app.schemas.enums import ToolResultStatus
from app.service_catalog import dropbox_service_files, external_state_map, service_catalog
from app.tools.external_state import read_external_state
from app.tools.life_ops_intake import ingest_life_ops_note


def test_version10_service_catalog_defaults_visible():
    rows = service_catalog()
    assert any(r.get("key") == "runpod" for r in rows)
    assert "runpod_state_reader" in external_state_map()
    assert "openai.txt" in dropbox_service_files()


def test_version10_external_state_reads_from_catalog_mapping():
    catalog_path = ROOT / "config" / "service_catalog.yaml"
    state_path = MEMORY / "CUSTOM_LIFE_STATE.md"
    old_catalog = catalog_path.read_text(encoding="utf-8") if catalog_path.exists() else ""
    old_state = state_path.read_text(encoding="utf-8") if state_path.exists() else ""
    catalog_path.write_text(
        """services:
- key: custom_life
  label: Custom Life
  state_reader_tool: custom_life_state_reader
  state_file: CUSTOM_LIFE_STATE.md
  dropbox_file: custom_life.txt
""",
        encoding="utf-8",
    )
    state_path.write_text("# CUSTOM_LIFE_STATE\n\nhello\n", encoding="utf-8")
    try:
        res = read_external_state("custom_life_state_reader")
        assert res.status == ToolResultStatus.SUCCESS
        assert res.data.get("file") == "CUSTOM_LIFE_STATE.md"
    finally:
        catalog_path.write_text(old_catalog, encoding="utf-8")
        state_path.write_text(old_state, encoding="utf-8")


def test_version10_life_ops_intake_updates_catalog_and_state_file():
    life_ops = MEMORY / "LIFE_OPS_CONTROL_PLANE.md"
    catalog = ROOT / "config" / "service_catalog.yaml"
    new_state = MEMORY / "HOTSPOT_DEMO_STATE.md"
    new_playbook = ROOT / "playbooks" / "hotspot_demo_recover.md"

    old_life_ops = life_ops.read_text(encoding="utf-8") if life_ops.exists() else ""
    old_catalog = catalog.read_text(encoding="utf-8") if catalog.exists() else ""
    had_state = new_state.exists()
    old_state = new_state.read_text(encoding="utf-8") if had_state else ""
    had_playbook = new_playbook.exists()
    old_playbook = new_playbook.read_text(encoding="utf-8") if had_playbook else ""

    note = """Service: Hotspot Demo
Login URL: https://example.invalid/demo
Secret location: human_secrets_dropbox/hotspot_demo.txt
State file: HOTSPOT_DEMO_STATE.md
Recovery playbook: playbooks/hotspot_demo_recover.md
Verified: 2026-05-02
"""

    try:
        res = ingest_life_ops_note(note)
        assert res.status == ToolResultStatus.SUCCESS
        assert "memory/LIFE_OPS_CONTROL_PLANE.md" in res.succeeded
        assert "config/service_catalog.yaml" in res.succeeded
        assert new_state.exists()
        assert new_playbook.exists()

        life_text = life_ops.read_text(encoding="utf-8")
        catalog_text = catalog.read_text(encoding="utf-8")
        assert "Hotspot Demo" in life_text
        assert "hotspot_demo" in catalog_text
    finally:
        life_ops.write_text(old_life_ops, encoding="utf-8")
        catalog.write_text(old_catalog, encoding="utf-8")
        if had_state:
            new_state.write_text(old_state, encoding="utf-8")
        elif new_state.exists():
            new_state.unlink()
        if had_playbook:
            new_playbook.write_text(old_playbook, encoding="utf-8")
        elif new_playbook.exists():
            new_playbook.unlink()
