import json
from pathlib import Path

from studies.knowledge_natural_horizontal_token_payload_address_overlap_observer_preflight_v1.preflight import build_preflight

HERE = Path(__file__).resolve().parent


def test_payload_address_overlap_observer_preflight_exact() -> None:
    value = build_preflight()
    assert value == json.loads((HERE / "preflight.json").read_text())
    assert value["mechanical_contract_passed"] == value["mechanical_contract_total"] == 30
    summary = value["natural_summary"]
    assert summary["frozen_packet_count"] > 0
    assert summary["delivered_packet_count"] > 0
    assert summary["ingress_packet_count"] > 0
    assert summary["delivered_payload_matches_frozen_by_source_action_count"] == summary["delivered_packet_count"]
    assert summary["ingress_payload_matches_delivery_by_physical_event_count"] == summary["ingress_packet_count"]
    assert summary["graph_payload_matches_ingress_by_physical_event_count"] == summary["ingress_packet_count"]
    controlled = value["controlled_fixture"]
    assert controlled["overlap_count"] == 1
    assert controlled["quantization_zero_example"] is True
    assert value["simulation_runs"] == 1
    assert value["simulation_step_calls"] == 192
    assert value["fresh_scientific_runs"] == 0
    assert value["fresh76900_reruns"] == 0
    assert value["natural_overlap_prevalence_qualified"] is False
