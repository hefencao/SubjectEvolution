import json
from pathlib import Path

from studies.knowledge_natural_immediate_horizontal_flow_observer_preflight_v1.preflight import build_preflight

HERE = Path(__file__).resolve().parent


def test_natural_immediate_horizontal_flow_observer_preflight() -> None:
    result = build_preflight()
    assert result == json.loads((HERE / "preflight.json").read_text())
    assert result["mechanical_contract_passed"] == result["mechanical_contract_total"] == 19
    assert result["controlled_positive"]["observer"]["packet_frozen_total"] == 1
    assert result["controlled_positive"]["observer"]["delivered_packet_total"] == 1
    assert result["controlled_positive"]["observer"]["receiver_committed_total"] == 1
    assert result["controlled_positive"]["structure_only_selected_presence_addressed"] is True
    natural = result["natural_development"]
    assert natural["seed"] == 755001
    assert natural["exact_record_parity"] is True
    assert natural["natural_outcome_used_for_seed_selection"] is False
    assert natural["natural_packet_positive_required_for_preflight"] is False
    assert result["fresh_scientific_runs"] == 0
    assert result["shared_runtime_change"] is False
    assert result["new_mechanism_admitted"] is False
    assert result["selection_v7_authorized"] is False
    assert result["next_component"] == "REVIEW_UNIFIED_SUBJECT_GRAPH_NATURAL_IMMEDIATE_HORIZONTAL_EPISTEMIC_FLOW_INFORMATION_VALUE"
