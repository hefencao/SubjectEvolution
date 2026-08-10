from __future__ import annotations

from pathlib import Path

from se.experiments.catalytic_custody_world_only_w0 import Parameters, SEEDS
from se.experiments.catalytic_custody_world_only_w0r import (
    TICK_OFFSETS,
    _derived_tick_offsets,
    _policy_contained,
    verify_target,
)

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "protocols/targets/catalytic_custody_world_only_w0r_v1.json"


def test_cat_w0r_target_keeps_w0_parameters_but_varies_real_draw_coordinate() -> None:
    p = Parameters()
    p.validate()
    assert TICK_OFFSETS == _derived_tick_offsets()
    assert len(set(TICK_OFFSETS)) == 8
    result = verify_target(TARGET)
    assert result["valid"], result
    assert result["checks"]["tick_ranges_disjoint"]


def test_cat_w0r_random_policy_is_context_blind_and_nonconstant() -> None:
    seed = SEEDS[0]
    a = [_policy_contained("frozen-random", contest=False, seed=seed, orientation=0, episode=i) for i in range(64)]
    b = [_policy_contained("frozen-random", contest=True, seed=seed, orientation=0, episode=i) for i in range(64)]
    assert a == b
    assert 0 < sum(a) < 64


def test_cat_w0r_formal_result_has_real_source_independence() -> None:
    import json
    from se.experiments.subject_vm_short_paired_study import _canonical_sha256

    result = json.loads((ROOT / "studies/d1z_catalytic_custody_world_only_w0r_v1/final/cat_w0r_result.json").read_text())
    claimed = result.pop("canonical_sha256")
    assert claimed == _canonical_sha256(result)
    assert result["status"] == "QUALIFIED-INDEPENDENT-WORLD-ONLY-PHYSICAL-LEVERAGE"
    assert result["valid_independent_source_panel"] is True
    assert all(result["independence"].values())
    assert all(value == 8 for value in result["direction_counts"].values())


def test_cat_w0r_assessment_hash_and_claim_boundary() -> None:
    import json
    from se.experiments.subject_vm_short_paired_study import _canonical_sha256

    payload = json.loads((ROOT / "protocols/decisions/catalytic_custody_world_only_w0r_v1.json").read_text())
    claimed = payload.pop("decision_sha256")
    assert claimed == _canonical_sha256(payload)
    assert payload["scientific_qualification"] is True
    assert "feedback-dependent behavior" in payload["claims_not_authorized"]
