from __future__ import annotations

import json
from pathlib import Path

from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.preflight import (
    build_preflight,
)

HERE = Path(__file__).resolve().parent


def test_overlap_panel_pipeline_preflight_exact() -> None:
    value = build_preflight()
    assert value == json.loads((HERE / "preflight.json").read_text())
    assert value["contract_passed"] == value["contract_total"]
    assert value["development_worker"]["f1_record_sha256"] == (
        "1cf3810b89621be5432a03406308b29c373744102bbac252c089f629fd1c219c"
    )
    assert value["development_worker"]["token_address_ingress_any"] is False
    assert value["future_formal_source_count"] == 32
    assert value["future_formal_maximum_world_steps"] == 6144
    assert value["fresh_identity_selected"] is False
    assert value["fresh_scientific_runs"] == 0
    assert value["shared_runtime_change"] is False
