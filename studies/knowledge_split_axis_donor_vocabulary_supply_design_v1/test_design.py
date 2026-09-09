from __future__ import annotations

import json
from pathlib import Path

from studies.knowledge_split_axis_donor_vocabulary_supply_design_v1.design import build_design, validate_design
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE = Path(__file__).resolve().parent


def test_design_is_reproducible_and_closed() -> None:
    tracked = json.loads((HERE / "design.json").read_text(encoding="utf-8"))
    rebuilt = build_design()
    validate_design(rebuilt)
    assert tracked == rebuilt
    body = dict(tracked)
    expected = body.pop("canonical_sha256")
    assert canonical_sha256(body) == expected
    assert tracked["deep_u0_role_supply"]["births"] == 262144
    assert tracked["deep_u0_role_supply"]["ever_E_role_complete_lineages"] == 0
    assert tracked["deep_u0_role_supply"]["ever_F_role_complete_lineages"] == 0
    assert tracked["favorable_random_mixing_reference"]["is_mathematical_upper_bound"] is False
    assert tracked["decision"]["H128_authorized"] is False
    assert tracked["decision"]["new_mechanism_admitted"] is False
