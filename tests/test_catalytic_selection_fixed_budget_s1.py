from dataclasses import replace
from pathlib import Path

import numpy as np

from se.experiments.catalytic_selection_fixed_budget_s1 import (
    DEVELOPMENT_SEEDS,
    SEEDS,
    TICK_OFFSETS,
    Parameters,
    _formal_cfg,
    _opportunity_rows,
    _run_policy,
    verify_target,
)

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "protocols/targets/catalytic_selection_fixed_budget_s1_v1.json"


def test_cat_s1_target_is_frozen_and_formal_sources_exclude_development() -> None:
    checked = verify_target(TARGET)
    assert checked["valid"], checked
    assert not set(DEVELOPMENT_SEEDS) & set(SEEDS)
    p = Parameters()
    ranges = [(offset, offset + p.persistence_horizon - 1) for offset in TICK_OFFSETS]
    for index, (start, stop) in enumerate(ranges):
        for other_start, other_stop in ranges[index + 1 :]:
            assert stop < other_start or other_stop < start


def test_cat_s1_fixed_budget_and_pressure_reserve_are_forward_only_helper_changes() -> None:
    p = Parameters()
    cfg = _formal_cfg(seed=SEEDS[0], p=p)
    assert p.opportunities_per_cycle == p.focal_founders == 32
    assert p.pressure_initial_energy - p.persistence_horizon * p.base_maintenance_cost > 0.0
    assert cfg.environment.environment_object_exposed_access_base_probability == 0.95
    assert cfg.environment.environment_object_contained_access_base_probability == 0.12
    assert cfg.environment.environment_object_contained_maintenance_energy_cost == 0.02
    assert cfg.environment.environment_object_contested_failure_integrity_cost == 0.03
    assert cfg.entities.maintenance_cost == 0.012


def test_cat_s1_opportunity_selection_caps_total_slots_without_alive_scaled_supply() -> None:
    class E:
        entity_id = np.arange(1, 65, dtype=np.uint64)

    rows = np.arange(64, dtype=np.int32)
    selected = _opportunity_rows(E(), rows, seed=1777, cycle=3, limit=32)
    assert selected.size == 32
    assert len(set(selected.tolist())) == 32
    selected_again = _opportunity_rows(E(), rows, seed=1777, cycle=3, limit=32)
    assert np.array_equal(selected, selected_again)


def test_cat_s1_short_runtime_exercises_fixed_budget_and_pressure_reserve(tmp_path: Path) -> None:
    p = replace(
        Parameters(),
        focal_founders=2,
        pressure_entities=2,
        opportunities_per_cycle=2,
        pressure_initial_energy=5.0,
        max_entities=12,
        selection_horizon=3,
        persistence_horizon=4,
    )
    record = _run_policy(
        seed=1888,
        source_index=0,
        tick_offset=990000,
        policy="always-exposed",
        output_root=tmp_path,
        p=p,
    )
    assert record["horizon"] == 4
    assert record["selection_snapshot"]["opportunity_events"] <= 2 * 3
    assert record["persistence_snapshot"]["opportunity_events"] <= 2 * 4
    assert record["study_helper"]["fixed_opportunities_per_cycle"] == 2
    assert record["study_helper"]["opportunity_supply_reads_focal_population_size"] is False
    assert record["study_helper"]["pressure_initial_energy_fixed"] == 5.0
