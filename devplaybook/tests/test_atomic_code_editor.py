from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from core.file_lock import FileLock
from developer_tools.atomic_code_editor import (
    AtomicFileWriter,
    EditableScript,
    ExternalChangeError,
    LogicPathAdapter,
    RegistryValidationError,
    SaveRejectedError,
    SaveFailedError,
    SourceLoadError,
    SourceLoader,
    StaticContractViolationError,
)


class FakeLogicPath:
    def __init__(self, project_root: Path, components: list[dict[str, Any]]) -> None:
        self.project_root = project_root
        self.components = {component["component_id"]: component for component in components}

    def get_project_root(self) -> str:
        return str(self.project_root)

    def get_editable_scripts(self) -> list[dict[str, Any]]:
        return list(self.components.values())

    def get_component(self, component_id: str) -> dict[str, Any]:
        return self.components[component_id]


def make_component(path: Path, *, component_id: str = "target") -> dict[str, Any]:
    return {
        "component_id": component_id,
        "display_name": component_id,
        "canonical_path": str(path),
        "role": "service",
        "status": "ACTIVE",
        "editable": True,
        "strained": False,
        "contract": "service",
        "entry_points": ["validate"],
    }


def make_adapter(root: Path, component: dict[str, Any]) -> LogicPathAdapter:
    return LogicPathAdapter(FakeLogicPath(root, [component]), project_root=root)


def test_real_logic_path_returns_editable_scripts() -> None:
    adapter = LogicPathAdapter()
    scripts = adapter.get_editable_scripts()
    ids = {script.component_id for script in scripts}
    assert {
        "logic_path",
        "atomic_code_editor",
        "expansion_b_database",
        "legacy_database",
    }.issubset(ids)
    available_ids = {
        bay["component_id"] for bay in adapter.get_available_expansion_bays()
    }
    assert ids.isdisjoint(available_ids)
    assert all(isinstance(script, EditableScript) for script in scripts)


def test_real_logic_path_exposes_unassigned_bays_separately() -> None:
    adapter = LogicPathAdapter()
    bays = adapter.get_available_expansion_bays()

    assert bays
    assert all(bay["status"] == "UNASSIGNED" for bay in bays)
    assert len({bay["slot_id"] for bay in bays}) == len(bays)


def test_valid_save_uses_atomic_replacement(tmp_path: Path) -> None:
    target = tmp_path / "target.py"
    target.write_text("def validate():\n    return True\n", encoding="utf-8")
    adapter = make_adapter(tmp_path, make_component(target))
    document = SourceLoader(adapter).load("target")
    proposed = "def validate():\n    return False\n"

    result = AtomicFileWriter(adapter).save(document, proposed)

    assert result.status == "SAVE SUCCESSFUL"
    assert target.read_text(encoding="utf-8") == proposed
    assert document.original_text == proposed
    assert document.dirty is False


def test_syntax_error_rejects_save_and_keeps_original(tmp_path: Path) -> None:
    original = "def validate():\n    return True\n"
    target = tmp_path / "target.py"
    target.write_text(original, encoding="utf-8")
    adapter = make_adapter(tmp_path, make_component(target))
    document = SourceLoader(adapter).load("target")

    with pytest.raises(SaveRejectedError):
        AtomicFileWriter(adapter).save(document, "def validate(:\n    return False\n")

    assert target.read_text(encoding="utf-8") == original


def test_external_change_rejects_save_and_keeps_external_file(tmp_path: Path) -> None:
    target = tmp_path / "target.py"
    target.write_text("def validate():\n    return True\n", encoding="utf-8")
    adapter = make_adapter(tmp_path, make_component(target))
    document = SourceLoader(adapter).load("target")
    external = "def validate():\n    return 'external'\n"
    target.write_text(external, encoding="utf-8")

    with pytest.raises(ExternalChangeError):
        AtomicFileWriter(adapter).save(document, "def validate():\n    return False\n")

    assert target.read_text(encoding="utf-8") == external


def test_contract_violation_rejects_save_and_keeps_original(tmp_path: Path) -> None:
    original = "def validate():\n    return True\n"
    target = tmp_path / "target.py"
    target.write_text(original, encoding="utf-8")
    adapter = make_adapter(tmp_path, make_component(target))
    document = SourceLoader(adapter).load("target")

    with pytest.raises(StaticContractViolationError):
        AtomicFileWriter(adapter).save(document, "def other():\n    return True\n")

    assert target.read_text(encoding="utf-8") == original


def test_contract_signature_violation_is_rejected_before_write(tmp_path: Path) -> None:
    original = "def validate():\n    return True\n"
    target = tmp_path / "target.py"
    target.write_text(original, encoding="utf-8")
    adapter = make_adapter(tmp_path, make_component(target))
    document = SourceLoader(adapter).load("target")

    with pytest.raises(StaticContractViolationError, match="signature violation"):
        AtomicFileWriter(adapter).save(
            document,
            "def validate(required_value):\n    return bool(required_value)\n",
        )

    assert target.read_text(encoding="utf-8") == original


def test_path_outside_project_root_is_rejected(tmp_path: Path) -> None:
    root = tmp_path / "project"
    outside = tmp_path / "outside"
    root.mkdir()
    outside.mkdir()
    target = outside / "target.py"
    target.write_text("def validate():\n    return True\n", encoding="utf-8")
    adapter = LogicPathAdapter(FakeLogicPath(root, [make_component(target)]), project_root=root)

    with pytest.raises(RegistryValidationError):
        adapter.get_editable_scripts()


def test_symlinked_source_is_rejected(tmp_path: Path) -> None:
    target = tmp_path / "target.py"
    target.write_text("def validate():\n    return True\n", encoding="utf-8")
    link = tmp_path / "linked.py"
    try:
        link.symlink_to(target)
    except OSError as exc:
        pytest.skip(f"symlinks are unavailable: {exc}")
    adapter = make_adapter(tmp_path, make_component(link))

    with pytest.raises(RegistryValidationError, match="must not be a symlink"):
        adapter.get_editable_scripts()


def test_replaced_file_identity_is_treated_as_external_change(tmp_path: Path) -> None:
    target = tmp_path / "target.py"
    source = "def validate():\n    return True\n"
    target.write_text(source, encoding="utf-8")
    adapter = make_adapter(tmp_path, make_component(target))
    document = SourceLoader(adapter).load("target")
    replacement = tmp_path / "replacement.py"
    replacement.write_text(source, encoding="utf-8")
    replacement.replace(target)

    with pytest.raises(ExternalChangeError, match="identity changed"):
        AtomicFileWriter(adapter).save(document, "def validate():\n    return False\n")


def test_post_replace_verification_failure_restores_original(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import developer_tools.atomic_code_editor as editor_module

    target = tmp_path / "target.py"
    original = "def validate():\n    return True\n"
    target.write_text(original, encoding="utf-8")
    adapter = make_adapter(tmp_path, make_component(target))
    document = SourceLoader(adapter).load("target")
    real_read = editor_module._read_regular_file
    target_reads = 0

    def fail_first_post_replace_read(path: Path):
        nonlocal target_reads
        if path == target:
            target_reads += 1
            if target_reads == 3:
                raise SourceLoadError("injected post-replace verification failure")
        return real_read(path)

    monkeypatch.setattr(editor_module, "_read_regular_file", fail_first_post_replace_read)

    with pytest.raises(SaveFailedError, match="original file was restored"):
        AtomicFileWriter(adapter).save(
            document,
            "def validate():\n    return False\n",
        )

    assert target.read_text(encoding="utf-8") == original


def test_save_rejects_when_lock_is_already_held(tmp_path: Path) -> None:
    target = tmp_path / "target.py"
    target.write_text("def validate():\n    return True\n", encoding="utf-8")
    adapter = make_adapter(tmp_path, make_component(target))
    document = SourceLoader(adapter).load("target")
    lock_path = tmp_path / ".target.py.atomic_lock"

    with FileLock(lock_path):
        with pytest.raises(SaveRejectedError):
            AtomicFileWriter(adapter).save(document, "def validate():\n    return False\n")

    assert target.read_text(encoding="utf-8") == "def validate():\n    return True\n"
