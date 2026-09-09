from __future__ import annotations

import json
from pathlib import Path

from studies.cognition_structured_operation_field_readout_design_v1.design import build_design, validate_design

HERE = Path(__file__).resolve().parent


def test_design_contract() -> None:
    tracked = json.loads((HERE / "design.json").read_text(encoding="utf-8"))
    value = build_design()
    validate_design(value)
    assert tracked == value
    assert value["selected_design"]["name"] == "GRAPH_OWNED_TYPED_DESCRIPTOR_FIELD_READOUT_V1"
    assert value["architecture_alternatives"]["A_DENSE_PER_FIELD_HEADS"]["decision"].startswith("KEEP_AS_FIXED_ENUM")
    assert value["architecture_alternatives"]["B_LOW_RANK_LATENT_TO_FIELD"]["decision"].startswith("DEFER")
    assert value["architecture_alternatives"]["C_OPTION_CONDITIONED_SHARED_SCORER"]["decision"].startswith("SELECT")
    assert value["next_component"] == "PREFLIGHT_GENERIC_SUBJECT_VM_GRAPH_OWNED_STRUCTURED_OPERATION_FIELD_READOUT"
