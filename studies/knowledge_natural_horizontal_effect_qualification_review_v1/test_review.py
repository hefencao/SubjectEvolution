import json
from pathlib import Path

from studies.knowledge_natural_horizontal_effect_qualification_review_v1.review import build_review

HERE = Path(__file__).resolve().parent


def test_natural_horizontal_effect_qualification_review() -> None:
    value = build_review()
    assert value == json.loads((HERE / "review.json").read_text())
    assert value["source_fact_passed"] == value["source_fact_total"] == 12
    assert value["contract_passed"] == value["contract_total"] == 16
    assert value["selected_design"] == "DYNAMIC_L7_SELECTIVE_WORLD_ACTIVATION_TRACE_PLUS_PURE_TWO_ACTIVATION_REPLAY"
    assert value["natural_exposure_qualified"] is True
    assert value["natural_immediate_effect_qualified"] is False
    assert value["simulation_runs"] == 0
    assert value["fresh_scientific_runs"] == 0
    assert value["consumed_760_reruns"] == 0
    assert value["shared_runtime_change"] is False
    assert value["next_component"] == "PREFLIGHT_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_EPISTEMIC_EFFECT_TRACE_REPLAY"
