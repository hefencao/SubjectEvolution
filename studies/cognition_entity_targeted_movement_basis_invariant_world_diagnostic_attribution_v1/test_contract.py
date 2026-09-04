import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
VALUE = json.loads((HERE / "review.json").read_text())


def test_formal_and_funnel_preserved():
    f = VALUE["candidate_funnel"]
    assert VALUE["formal_result_preserved"] == "DIAGNOSTIC_COMPLETE_GRAPH_EXTERNAL_SELECTION_SUPPORT_BREADTH_SCARCER_THAN_EXTERNAL_REFERENCE_SUPPLY"
    assert (f["rows_seen_source_support"], f["emitted_candidate_source_support"], f["move_social_candidate_source_support"], f["external_reference_supply_source_support"], f["graph_external_selection_source_support"]) == (32, 25, 4, 4, 0)
    assert (f["move_social_rows_total"], f["move_social_entity_token_zero_rows_total"], f["move_social_entity_token_single_rows_total"], f["move_social_entity_token_multi_rows_total"]) == (17503, 17503, 0, 0)


def test_basis_overlap():
    b = VALUE["basis_overlap"]
    assert b["transfer_source_support"] == 7
    assert b["overlap_sources"] == [426108, 426115]


def test_fixed_abi_geometry_is_not_structurally_empty():
    g = VALUE["final_snapshot_trace_geometry"]
    assert g["endpoint_count"] == 768
    assert g["active_trace_node_count"] == 1012
    assert g["trace_node_count_histogram"] == {"0": 112, "1": 346, "2": 264, "3": 46}
    assert (g["has_any_action"], g["has_move_action"], g["has_external_entity"], g["has_move_and_external"]) == (291, 25, 174, 8)
    assert g["observed_to_independent_expected_ratio"] > 1.0


def test_fixed_abi_causal_coaffordance_is_sparse():
    f = VALUE["external_input_causal_fixed_abi_sidecar"]
    assert f == {"rank_support": 25, "any_action": 15, "move_action": 0, "external_entity": 4, "any_action_and_external": 0}


def test_candidate_time_identifiability_is_fail_closed():
    b = VALUE["identifiability_boundary"]
    assert b["candidate_time_operation_token_magnitudes_persisted"] is False
    assert b["candidate_time_structural_snapshots_persisted"] is False
    assert b["final_snapshot_sidecars_can_identify_candidate_time_genotype_cause"] is False
    assert b["currentness_zero_is_downstream_vacuous"] is True


def test_next_step_is_geometry_review_not_repair():
    assert VALUE["next_p0"] == "REVIEW_GENERIC_SUBJECT_VM_OPERATION_TOKEN_TRACE_PROJECTION_SEARCH_GEOMETRY_SOURCE_FIRST"
    assert "SEARCH_GEOMETRY_REVIEW_NEXT" in VALUE["classification"]
    assert VALUE["source_facts"]["standing_scaffold_cause_is_identified_by_fresh426"] is False
