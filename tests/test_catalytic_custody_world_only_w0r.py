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
