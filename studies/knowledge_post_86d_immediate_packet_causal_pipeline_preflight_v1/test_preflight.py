from studies.knowledge_post_86d_immediate_packet_causal_pipeline_preflight_v1.preflight import (
    CLASSIFICATION,
    NEXT,
    build_preflight,
)


def test_pipeline_contracts_all_pass_without_simulation() -> None:
    result = build_preflight()
    assert result["simulation_runs"] == result["simulation_step_calls"] == 0
    assert result["fresh_scientific_runs"] == 0
    assert result["shared_runtime_change"] is False
    assert result["classification"] == CLASSIFICATION
    assert result["next_p0"] == NEXT
    assert result["contract_passed"] == result["contract_total"] == 15
    assert all(result["contracts"].values())


def test_structural_supply_is_outcome_free_and_contains_both_strata() -> None:
    supply = build_preflight()["structural_supply"]
    assert supply["seed"] == 628001
    assert supply["candidate_count"] == 64
    assert supply["bootstrap"]["founder_generic_input_paths_total"] == 0
    assert supply["bootstrap"]["uses_world_state"] is False
    assert supply["bootstrap"]["uses_outcome"] is False
    assert supply["presence_candidate_count"] == 3
    assert supply["token_candidate_count"] == 4
    assert supply["selected_presence"]["port"] == 86
    assert 87 <= supply["selected_token"]["port"] <= 110


def test_post_receipt_pair_preserves_storage_and_has_downstream_readout() -> None:
    pair = build_preflight()["primary_post_receipt_pair"]
    assert pair["storage_exact_before_cut"] is True
    assert pair["receiver_energy_exact_before_cut"] is True
    assert pair["live_ingress_nonzero"] is True
    assert pair["cut_ingress_zero"] is True
    assert pair["presence"]["input_trace_nonzero_contribution"] is True
    assert pair["token"]["input_trace_nonzero_contribution"] is True
    assert pair["presence"]["downstream_or_trace_nonzero"] is True
    assert pair["token"]["downstream_or_trace_nonzero"] is True


def test_content_and_transport_support_are_mechanically_identifiable() -> None:
    result = build_preflight()
    content = result["content_support"]
    assert content["same_physical_event_id"] is True
    assert content["presence_equal"] is True
    assert content["tokens_sign_opposite"] is True
    assert content["nonzero"] is True
    transport = result["transport_support"]
    assert transport["same_ordinary_event_id"] is True
    assert transport["packet_sidecar_present"] is False
    assert transport["packet_committed"] == 0
    assert transport["arena_active_count"] == 0
