import json
from pathlib import Path

from studies.knowledge_natural_horizontal_token_content_effect_panel_pipeline_preflight_v1.preflight import build_preflight

HERE = Path(__file__).resolve().parent


def test_natural_token_content_panel_pipeline_preflight_exact() -> None:
    value = build_preflight()
    assert value == json.loads((HERE / "preflight.json").read_text())
    assert value["contract_passed"] == value["contract_total"] == 28
    worker = value["development_worker"]
    assert worker["seed"] == 755001
    assert worker["world_steps"] == 192
    assert worker["token_source_count"] == 0
    assert worker["seed_status"] == "SOURCE_ABSENT"
    fixtures = value["serialization_fixtures"]
    assert fixtures["right_censored"]["seed_status"] == "SOURCE_PRESENT_RIGHT_CENSORED_ONLY"
    assert fixtures["multi_event_same_seed"]["independent_unit_count"] == 1
    assert fixtures["multi_event_same_seed"]["source_event_count"] == 2
    assert fixtures["evaluable_negative"]["seed_status"] == "EVALUABLE_NO_EFFECT"
    assert value["fresh_identity_selected"] is False
    assert value["fresh_scientific_runs"] == 0
    assert value["consumed_760_reruns"] == 0
    assert value["natural_token_content_effect_qualified"] is False
    assert value["next_component"] == "REVIEW_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_TOKEN_CONTENT_EFFECT_TARGET_FREEZE"
