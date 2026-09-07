import json
from pathlib import Path

from studies.knowledge_natural_horizontal_token_content_effect_panel_v1.assess import (
    build_assessment,
)

HERE = Path(__file__).resolve().parent


def test_natural_horizontal_token_content_effect_assessment_exact() -> None:
    value = build_assessment()
    assert value == json.loads((HERE / "assessment.json").read_text())
    assert value["assessment_contract_passed"] == value["assessment_contract_total"] == 15
    assert value["source_gate"] == {
        "support": 24,
        "denominator": 32,
        "threshold": 8,
        "passed": True,
    }
    assert value["followup_gate"] == {
        "support": 24,
        "denominator": 32,
        "threshold": 8,
        "passed": True,
    }
    assert value["effect_breadth"] == {
        "support": 0,
        "denominator": 32,
        "classification": "ZERO",
        "classification_interpretable": True,
    }
    diagnostics = value["diagnostics"]
    assert diagnostics["token_source_event_count"] == diagnostics["evaluable_event_count"] == 45
    assert diagnostics["right_censored_event_count"] == 0
    assert diagnostics["positive_primary_event_count"] == 0
    assert diagnostics["content_active_event_count"] == 0
    assert diagnostics["content_active_seed_count"] == 0
    assert diagnostics["direct_nonzero_input_contribution_event_count"] == 0
    assert diagnostics["token_source_same_world_non_direct_positive_event_count"] == 0
    assert diagnostics["token_followup_non_direct_positive_event_count"] == 0
    assert diagnostics["all_ingress_source_non_direct_positive_seed_count"] == 5
    assert diagnostics["all_ingress_followup_non_direct_positive_seed_count"] == 4
    assert value["localization"] == (
        "ADDRESSED_TOKEN_CONTENT_ACTIVATION_ABSENT_WITH_PRESENCE_ALL_INGRESS_SUPPORT"
    )
    boundary = value["interpretation_boundary"]
    assert boundary["natural_token_source_breadth_qualified"] is True
    assert boundary["immediate_followup_opportunity_qualified"] is True
    assert boundary["natural_token_content_effect_breadth"] == "ZERO"
    assert boundary["natural_token_content_causal_penetration_qualified"] is False
    assert boundary["addressed_nonzero_token_content_activation_observed"] is False
    assert boundary["nonzero_token_content_transfer_sensitivity_identified"] is False
    assert boundary["zero_effect_is_dose_zero_dominated"] is True
    assert boundary["presence_all_ingress_non_direct_support_observed"] is True
    assert boundary["presence_all_ingress_next_world_support_observed"] is True
    assert boundary["utility_qualified"] is False
    assert boundary["fitness_effect_qualified"] is False
    assert boundary["semantic_correctness_qualified"] is False
    assert boundary["selection_qualification"] is False
    assert boundary["V7_authorized"] is False
    assert value["formal_assessment_invocation_count"] == 1
    assert value["simulation_runs"] == 0
    assert value["fresh_scientific_reruns"] == 0
    assert value["raw_modified"] is False
