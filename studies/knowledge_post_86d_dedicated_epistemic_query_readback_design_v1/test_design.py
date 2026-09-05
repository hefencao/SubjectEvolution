from __future__ import annotations

from studies.knowledge_post_86d_dedicated_epistemic_query_readback_design_v1.design import build_design


def test_all_source_facts_pass() -> None:
    design = build_design()
    assert design["source_fact_passed"] == design["source_fact_total"] == 16


def test_all_design_contracts_pass() -> None:
    design = build_design()
    assert design["contract_passed"] == design["contract_total"]
    assert design["contract_total"] >= 28


def test_projection_is_dedicated_24d_plus_independent_request() -> None:
    design = build_design()["design"]
    projection = design["projection"]
    assert projection["query_width"] == 24
    assert projection["query_quantization"].startswith("existing quantize_thought_token")
    assert projection["request_field"] == "node_epistemic_request_gate"
    assert projection["operation_token_reuse"] is False
    assert projection["signal_carrier_reuse"] is False
    assert projection["second_network"] is False


def test_content_level_ranking_and_fail_closed_ties() -> None:
    result = build_design()
    examples = result["mechanical_examples"]
    primary = examples["primary"]
    excluded = examples["same_chain_excluded"]
    tied = examples["equal_best_distinct_tie"]
    assert primary["scanned_copies"] == 3
    assert primary["eligible_contents"] == 2
    assert primary["selected"] != 0
    assert excluded["scanned_copies"] == 3
    assert excluded["selected"] != 0
    assert excluded["selected"] != primary["selected"]
    assert tied["selected"] == 0
    assert tied["similarity"] is not None


def test_cost_and_scheduler_boundary() -> None:
    result = build_design()
    design = result["design"]
    examples = result["mechanical_examples"]
    assert examples["projection"]["projection_cost_units"] == 6
    assert design["cost"]["selected_fixed_units_excluding_projection_search"] == 29
    assert examples["successful_total_cost_units"] == 38
    assert design["scheduler"]["outer_existing_cognition_microsteps"] == 2
    assert design["scheduler"]["selection_only_when_a_next_internal_activation_remains"] is True
    assert design["scheduler"]["persistent_cursor"] is False


def test_next_action_is_mechanical_preflight_only() -> None:
    result = build_design()
    assert result["next_p0"] == "PREFLIGHT_POST_86D_DEDICATED_EPISTEMIC_QUERY_READBACK"
    assert "MECHANICAL_PREFLIGHT_NEXT" in result["classification"]
    assert result["shared_runtime_change"] is False
    assert result["simulation_runs"] == 0
    assert result["fresh_scientific_runs"] == 0
