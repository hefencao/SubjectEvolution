from __future__ import annotations

from dataclasses import asdict
from pathlib import Path

from se.experiments.catalytic_custody_world_only_w0 import (
    DEVELOPMENT_SMOKE_SEED,
    Parameters,
    SEEDS,
    _derived_seeds,
    _policy_contained,
    verify_target,
)

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "protocols/targets/catalytic_custody_world_only_w0_v1.json"


def test_cat_w0_target_is_frozen_and_excludes_development_smoke() -> None:
    assert SEEDS == _derived_seeds()
    assert DEVELOPMENT_SMOKE_SEED not in SEEDS
    result = verify_target(TARGET)
    assert result["valid"], result


def test_cat_w0_policy_contract_separates_context_and_static_baselines() -> None:
    p = Parameters()
    p.validate()
    assert asdict(p)["episodes_per_orientation"] == 64
    seed = SEEDS[0]
    assert _policy_contained("context-sensitive", contest=True, seed=seed, orientation=0, episode=0)
    assert not _policy_contained("context-sensitive", contest=False, seed=seed, orientation=0, episode=1)
    assert _policy_contained("always-contained", contest=False, seed=seed, orientation=0, episode=1)
    assert not _policy_contained("always-exposed", contest=True, seed=seed, orientation=0, episode=0)


def test_cat_w0_random_policy_is_context_blind_and_deterministic() -> None:
    seed = SEEDS[0]
    first = [
        _policy_contained("frozen-random", contest=bool(i % 2), seed=seed, orientation=0, episode=i)
        for i in range(64)
    ]
    second = [
        _policy_contained("frozen-random", contest=not bool(i % 2), seed=seed, orientation=0, episode=i)
        for i in range(64)
    ]
    assert first == second
    assert 0 < sum(first) < len(first)


def test_cat_w0_independence_assessment_rejects_pseudoreplication() -> None:
    import json
    from se.experiments.subject_vm_short_paired_study import _canonical_sha256

    path = ROOT / "protocols/decisions/catalytic_custody_world_only_w0_independence_v1.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    claimed = payload.pop("decision_sha256")
    assert claimed == _canonical_sha256(payload)
    assert payload["status"] == "INVALID-INDEPENDENT-SOURCE-PANEL"
    assert payload["scientific_qualification"] is False
    assert payload["independent_source_count_for_contest_draws"] == 1
    assert payload["static_arm_metrics_identical_across_all_declared_sources"] is True
    assert payload["root_cause"]["simulation_seed_in_contested_draw_key"] is False
