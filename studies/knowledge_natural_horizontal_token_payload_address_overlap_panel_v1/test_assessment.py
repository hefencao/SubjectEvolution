from __future__ import annotations

import json
from pathlib import Path

from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_v1.assess import (
    build_assessment,
)

HERE = Path(__file__).resolve().parent


def test_assessment_exact() -> None:
    value = build_assessment()
    assert value == json.loads((HERE / "assessment.json").read_text())
    assert value["assessment_contract_passed"] == value["assessment_contract_total"]
    assert value["source_gate"]["support"] == 23
    assert value["source_gate"]["passed"] is True
    assert value["primary_breadth"]["support"] == 0
    assert value["primary_breadth"]["classification"] == "ZERO"
    assert value["exclusive_deepest_stage_counts"] == {
        "NO_TOKEN_ADDRESS_SOURCE": 9,
        "TOKEN_ADDRESS_SOURCE_SENDER_FLOAT_ZERO": 4,
        "SENDER_FLOAT_NONZERO_ADDRESS_DISJOINT": 19,
        "SENDER_ADDRESS_OVERLAP_ALL_ERASED_BEFORE_QUANTIZED_OVERLAP": 0,
        "QUANTIZED_PAYLOAD_ADDRESS_OVERLAP_PRESENT": 0,
    }
    assert value["coordinate_geometry_support"]["global_sender_address_union_intersection_count"] == 20
    assert value["interpretation_boundary"]["quantization_erasure_explains_observed_primary_zero"] is False
    assert value["simulation_runs"] == 0
    assert value["raw_modified"] is False
