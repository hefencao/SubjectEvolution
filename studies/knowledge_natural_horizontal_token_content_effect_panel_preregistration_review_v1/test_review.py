import json
from pathlib import Path

from studies.knowledge_natural_horizontal_token_content_effect_panel_preregistration_review_v1.review import build_review

HERE = Path(__file__).resolve().parent


def test_natural_horizontal_token_content_panel_preregistration_review_exact() -> None:
    value = build_review()
    assert value == json.loads((HERE / "review.json").read_text())
    assert value["source_fact_passed"] == value["source_fact_total"] == 12
    assert value["contract_passed"] == value["contract_total"] == 31
    assert value["design"]["future_source_count"] == 32
    assert value["design"]["phase_steps_per_source"] == 192
    assert value["design"]["maximum_world_step_budget"] == 6144
    assert value["classification_contract"]["preexisting_floor"] == 8
    assert value["fresh_identity_selected"] is False
    assert value["simulation_runs"] == 0
    assert value["fresh_scientific_runs"] == 0
    assert value["consumed_760_reruns"] == 0
    assert value["natural_token_content_effect_qualified"] is False
    assert value["next_component"] == "PREFLIGHT_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_TOKEN_CONTENT_EFFECT_PANEL_PIPELINE"
