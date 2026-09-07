import json
from pathlib import Path

from studies.knowledge_natural_horizontal_token_content_effect_replay_preflight_v1.preflight import build_preflight

HERE = Path(__file__).resolve().parent


def test_natural_horizontal_token_content_replay_preflight_exact() -> None:
    value = build_preflight()
    assert value == json.loads((HERE / "preflight.json").read_text())
    assert value["contract_passed"] == value["contract_total"] == 25
    c = value["counterfactual_contract"]
    assert c["live_presence"] == c["token_cut_presence"] == 1.0
    assert c["all_ingress_cut_presence"] == 0.0
    assert c["live_token_nonzero"] > 0
    assert c["token_cut_token_nonzero"] == c["all_cut_token_nonzero"] == 0
    assert value["replay"]["direct_token_nodes"]
    assert value["simulation_runs"] == 0
    assert value["fresh_scientific_runs"] == 0
    assert value["consumed_760_reruns"] == 0
    assert value["shared_runtime_change"] is False
    assert value["natural_token_content_effect_qualified"] is False
    assert value["next_component"] == "REVIEW_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_TOKEN_CONTENT_EFFECT_PANEL_PREREGISTRATION"
