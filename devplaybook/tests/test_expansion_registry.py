from __future__ import annotations

from types import SimpleNamespace

import pytest

from expansion.registry import audit_bays, available_bays, get_bay, get_bays, slot_ids


def test_a_through_zz_bay_inventory_is_physical_and_valid() -> None:
    bays = get_bays()

    assert len(slot_ids()) == 702
    assert len(bays) == 702
    assert bays[0].slot_id == "module_a"
    assert bays[-1].slot_id == "module_zz"
    assert all(bay.path.is_file() for bay in bays)
    assert audit_bays() is True


def test_database_is_assigned_to_bay_b_and_other_bays_remain_available() -> None:
    bay_b = get_bay("b")
    bays = get_bays()
    available = available_bays()

    assert bay_b.slot_id == "module_b"
    assert bay_b.component_id == "expansion_b_database"
    assert bay_b.role == "database"
    assert bay_b.contract == "database"
    assert bay_b.assigned is True
    assert len(available) == sum(not bay.assigned for bay in bays)
    assert "module_b" not in {bay.slot_id for bay in available}


def test_expansion_validation_rejects_false_validator(monkeypatch: pytest.MonkeyPatch) -> None:
    import expansion

    bay = SimpleNamespace(
        slot_id="module_a",
        component_id="false_component",
        module_import="expansion.bays.module_a",
        assigned=False,
    )
    monkeypatch.setattr(expansion, "audit_bays", lambda: True)
    monkeypatch.setattr(expansion, "get_bays", lambda: (bay,))
    monkeypatch.setattr(
        expansion,
        "import_module",
        lambda _module_name: SimpleNamespace(validate=lambda: False),
    )

    with pytest.raises(RuntimeError, match="false_component.*expected True"):
        expansion.validate()


def test_expansion_validation_does_not_import_strained_assignment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import expansion
    from config.settings import ArchitectureConfig

    bay = SimpleNamespace(
        slot_id="module_a",
        component_id="strained_component",
        module_import="expansion.bays.module_a",
        assigned=True,
        status="AVAILABLE",
    )
    config = ArchitectureConfig(
        active_gui="gui_primary",
        disabled_guis=(),
        strained_modules=("strained_component",),
        active_expansions=("expansion_b_database",),
        active_database_provider="expansion_b_database",
    )
    monkeypatch.setattr(expansion, "audit_bays", lambda: True)
    monkeypatch.setattr(expansion, "get_bays", lambda: (bay,))
    monkeypatch.setattr(
        expansion,
        "load_registered_component",
        lambda *_args: (_ for _ in ()).throw(
            AssertionError("strained assignment resolution was attempted")
        ),
    )

    assert expansion.validate(config) is True
