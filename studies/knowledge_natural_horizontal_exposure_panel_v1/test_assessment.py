import json
from pathlib import Path

from studies.knowledge_natural_horizontal_exposure_panel_v1.assess import build_assessment

HERE = Path(__file__).resolve().parent


def test_natural_horizontal_exposure_assessment_exact() -> None:
    value = build_assessment()
    assert value == json.loads((HERE / "assessment.json").read_text())
    assert value["assessment_contract_passed"] == value["assessment_contract_total"] == 15
    support = {layer: row["source_support"] for layer, row in value["layer_stats"].items()}
    assert support == {
        "L0_ACTIVE": 32,
        "L1_PENDING_TOKEN": 32,
        "L2_SIGNAL_TARGET": 32,
        "L3_PACKET_FROZEN": 32,
        "L4_PHYSICAL_DELIVERY": 32,
        "L5_RECEIVER_COMMIT": 32,
        "L6_ADDRESS_SUPPLY": 32,
        "L7_RECEIVER_COEXPOSURE": 30,
    }
    assert value["l7_classification"] == "BROAD"
    assert value["bottleneck_classification"] == "NO_BREADTH_BOTTLENECK"
    assert value["interpretation_boundary"]["natural_exposure_qualified"] is True
    assert value["interpretation_boundary"]["utility_qualified"] is False
    assert value["interpretation_boundary"]["fitness_effect_qualified"] is False
    assert value["interpretation_boundary"]["selection_qualification"] is False
    assert value["interpretation_boundary"]["V7_authorized"] is False
    assert value["simulation_runs"] == 0
    assert value["fresh_scientific_reruns"] == 0
