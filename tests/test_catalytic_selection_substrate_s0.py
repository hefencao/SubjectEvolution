from dataclasses import replace
from pathlib import Path

from se.experiments.catalytic_selection_substrate_s0 import (
    DEVELOPMENT_SEEDS,
    SEEDS,
    TICK_OFFSETS,
    Parameters,
    _formal_cfg,
    _random_action,
    _run_policy,
    _scheduled_contest,
    verify_target,
)

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "protocols/targets/catalytic_selection_substrate_s0_v1.json"


def test_cat_s0_target_is_frozen_and_formal_sources_exclude_development() -> None:
    checked = verify_target(TARGET)
    assert checked["valid"], checked
    assert not set(DEVELOPMENT_SEEDS) & set(SEEDS)
    p = Parameters()
    ranges = [(offset, offset + p.persistence_horizon - 1) for offset in TICK_OFFSETS]
    for index, (start, stop) in enumerate(ranges):
        for other_start, other_stop in ranges[index + 1 :]:
            assert stop < other_start or other_stop < start


def test_cat_s0_formal_config_freezes_forward_only_exposed_access_and_lifecycle() -> None:
    p = Parameters()
    cfg = _formal_cfg(seed=SEEDS[0], p=p)
    assert cfg.environment.environment_object_exposed_access_base_probability == 0.95
    assert cfg.environment.environment_object_contained_access_base_probability == 0.12
    assert cfg.environment.environment_object_contained_maintenance_energy_cost == 0.02
    assert cfg.environment.environment_object_contested_failure_integrity_cost == 0.03
    assert cfg.entities.maintenance_cost == 0.012
    assert cfg.entities.initial_energy == 1.8
    assert cfg.policy.mutation_probability == 0.0


def test_cat_s0_random_action_and_contest_schedule_are_context_blind_and_nonzero() -> None:
    p = Parameters()
    actions = {_random_action(seed=888, cycle=cycle, entity_id=1) for cycle in range(256)}
    assert actions == set(range(8))
    contests = [_scheduled_contest(seed=888, cycle=cycle, entity_id=1, p=p) for cycle in range(256)]
    assert any(contests) and not all(contests)
    assert sum(contests) > 128


def test_cat_s0_short_runtime_exercises_real_settlement_and_lifecycle(tmp_path: Path) -> None:
    p = replace(
        Parameters(),
        focal_founders=2,
        pressure_entities=2,
        max_entities=12,
        selection_horizon=3,
        persistence_horizon=4,
    )
    record = _run_policy(
        seed=888,
        source_index=0,
        tick_offset=900000,
        policy="frozen-random-action",
        output_root=tmp_path,
        p=p,
    )
    assert record["horizon"] == 4
    assert record["selection_snapshot"] is not None
    assert record["persistence_snapshot"] is not None
    assert record["final"]["focal_alive"] > 0
    assert record["world_audit"]["exposed_access_base_probability"] == 0.95
    assert record["study_helper"]["environment_parameter_adaptation"] is False
