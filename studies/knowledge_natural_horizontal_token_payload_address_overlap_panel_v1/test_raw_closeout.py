from __future__ import annotations

import json
from pathlib import Path

from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_v1.closeout_raw import (
    build_closeout,
)

HERE = Path(__file__).resolve().parent


def test_raw_closeout_exact() -> None:
    value = build_closeout()
    assert value == json.loads((HERE / "raw_closeout.json").read_text())
    assert value["completed_source_count"] == value["source_count"] == 32
    assert value["partial_source_count"] == 0
    assert value["formal_invocation_count"] == 1
    assert value["nonempty_stderr_log_count"] == 0
    assert value["scientific_assessment_performed"] is False
    assert value["zero_sparse_broad_classification_performed"] is False
    assert value["external_raw_payload_modified_during_closeout"] is False
