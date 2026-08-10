from __future__ import annotations

from pathlib import Path

from se.experiments.catalytic_attribution_a8_consequence_content import audit_formal_result_validity


ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "protocols/targets/catalytic_attribution_a8_consequence_content_v1.json"
RESULT = ROOT / "studies/d1z_catalytic_attribution_a8_consequence_content_v1/final/catalytic_attribution_a8_consequence_content_result.json"


def test_cat_a8_raw_result_is_preserved_but_validity_audit_corrects_independence_owner() -> None:
    audit = audit_formal_result_validity(result_path=RESULT, target_path=TARGET)
    assert audit["trajectory_rerun"] is False
    assert audit["frozen_target_changed"] is False
    assert audit["raw_runner_qualified"] is False
    assert audit["raw_pair_fingerprint_unique"] is False
    assert audit["unregistered_extra_gate_detected"] is True
    assert audit["all_registered_gates_pass"] is True
    assert audit["stochastic_contained_fingerprints_unique"] is True
    assert audit["formal_seeds_unique"] is True
    assert audit["formal_tick_offsets_unique"] is True
    assert audit["corrected_source_independence"] is True
    assert audit["corrected_qualified"] is True
    assert len({row["contained_stochastic_outcome_fingerprint"] for row in audit["sources"]}) == 8
