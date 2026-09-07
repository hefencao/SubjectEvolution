from __future__ import annotations

import json
from pathlib import Path

from studies.knowledge_natural_horizontal_u0_config_composition_preflight_v1.preflight import (
    build_preflight,
)

HERE = Path(__file__).resolve().parent


def test_preflight_exact() -> None:
    value = build_preflight()
    assert value == json.loads((HERE / "preflight.json").read_text())
    assert value["source_fact_passed"] == value["source_fact_total"]
    assert value["preflight_contract_passed"] == value["preflight_contract_total"]
    assert value["simulation_runs"] == 0
    assert value["fresh_identity_selected"] is False
    assert value["new_mechanism_admitted"] is False


def test_u0_birth_grid_remains_unassisted() -> None:
    value = build_preflight()
    birth = value["fixed_birth_grid"]
    assert birth["parent_with_any_expressed_node"] == 0
    assert birth["child_with_any_expressed_node"] > 0
    assert birth["child_with_any_active_epistemic_token_address"] > 0
    assert birth["nglk_accounting"]["enabled_births"] == 0
    assert birth["selection_or_positive_filter_used"] is False


def test_controlled_fixture_is_read_only_typing_only() -> None:
    value = build_preflight()
    controlled = value["controlled_packet_observer_typing"]
    assert controlled["fixture_kind"] == "CONTROLLED_TYPING_ONLY_NOT_NATURAL_SUPPLY"
    assert controlled["structural_address_overlap_mask"] == [5]
    assert controlled["observer_read_only"] is True
    assert controlled["packet_wire_bytes"] == 64
