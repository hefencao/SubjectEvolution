from __future__ import annotations

import json
from pathlib import Path

from se.experiments.catalytic_attribution_a0 import (
    Parameters,
    _source,
    verify_target,
)

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "protocols/targets/catalytic_attribution_a0_v1.json"


def test_cat_a0_target_is_frozen_and_claim_bounded() -> None:
    verified = verify_target(TARGET)
    assert verified["valid"], verified
    payload = json.loads(TARGET.read_text(encoding="utf-8"))
    assert payload["credit_assignment_owner_claim_authorized"] is False
    assert payload["feedback_learning_claim_authorized"] is False
    assert payload["sg11_live_write_reopen_authorized"] is False
    assert payload["role_symmetric_chronic_selection_authorized"] is False


def test_cat_a0_development_source_separates_provenance_from_credit(tmp_path: Path) -> None:
    result = _source(
        source_index=0,
        seed=991,
        tick_offset=9_000_000,
        runtime_dir=tmp_path / "source",
        p=Parameters(),
    )
    assert result["source_qualified"] is True
    assert result["contested_consequence_count"] == 16
    assert result["exact_conditioning_edge_count"] == 16
    assert result["coverage_blind_spot_exact_count"] == 16
    assert result["responder_overwrite_count"] == 16
    assert result["staged_control_conditioning_event_id"] == 0


def test_cat_a0_formal_result_is_qualified_and_claim_bounded() -> None:
    result_path = ROOT / "studies/d1z_catalytic_attribution_a0_v1/final/catalytic_attribution_a0_result.json"
    assessment_path = ROOT / "studies/d1z_catalytic_attribution_a0_v1/final/cat_a0_assessment.json"
    result = json.loads(result_path.read_text(encoding="utf-8"))
    assessment = json.loads(assessment_path.read_text(encoding="utf-8"))
    assert result["qualified"] is True
    assert result["qualified_sources"] == 8
    assert result["required_sources"] == 7
    assert all(count == 8 for count in result["gate_counts"].values())
    assert result["contest_draw_fingerprints_unique"] is True
    assert assessment["route_decision"] == "REOPEN-NARROW-ATTRIBUTION-OWNER-ONLY"
    assert "credit assignment owner is qualified" in assessment["claims_not_authorized"]
