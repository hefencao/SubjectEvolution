from studies.knowledge_epistemic_readback_activation_composition_preflight_v1.preflight import (
    CLASSIFICATION,
    NEXT_COMPONENT,
    build_preflight,
)


def test_source_facts_pass() -> None:
    p = build_preflight()
    assert p["source_facts_passed"] == p["source_facts_total"] == 13


def test_mechanical_contracts_pass() -> None:
    p = build_preflight()
    assert p["mechanical_contracts_passed"] == p["mechanical_contracts_total"] == 20


def test_generic_ecological_supply_is_nonzero_without_becoming_rate_claim() -> None:
    p = build_preflight()
    s = p["ecological_supply_scan"]
    assert s["pair_count"] == 4096
    assert s["mutated_births"] > 0
    assert s["query_and_request_children"] > 0
    assert p["mechanical_contracts"]["generic_ecological_supply_scan_is_mechanical_feasibility_not_rate_estimate"]
    assert p["mechanical_contracts"]["no_support_floor_derived_from_4096_identity_scan"]


def test_f1_channel_physics_are_not_replaced_by_packet_control() -> None:
    p = build_preflight()
    channel = p["ecological_channel_physics"]
    assert channel["channel_loss"] == 0.15
    assert channel["receiver_noise"] == 0.1
    assert channel["source_noise"] == 0.03
    assert channel["max_signal_delay"] == 3


def test_preflight_selects_structural_supply_preregistration_only() -> None:
    p = build_preflight()
    assert p["classification"] == CLASSIFICATION
    assert p["next_component"] == NEXT_COMPONENT
    assert p["simulation_runs"] == p["simulation_step_calls"] == 0
    assert p["shared_runtime_change"] is False
