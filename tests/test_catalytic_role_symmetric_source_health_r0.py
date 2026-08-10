from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from se.experiments.catalytic_role_symmetric_source_health_r0 import (
    DEVELOPMENT_SEEDS,
    Parameters,
    SEEDS,
    TICK_OFFSETS,
    _action_map,
    _formal_cfg,
    _role_ids,
    _run_source,
    _run_sources,
    verify_target,
)

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / 'protocols/targets/catalytic_role_symmetric_source_health_r0_v1.json'


def test_cat_r0_target_is_frozen_and_development_sources_are_excluded() -> None:
    checked = verify_target(TARGET)
    assert checked['valid'], checked
    assert not set(DEVELOPMENT_SEEDS) & set(SEEDS)
    assert len(set(TICK_OFFSETS)) == 8
    assert 'max_workers' not in TARGET.read_text(encoding='utf-8')


def test_cat_r0_uses_s1_physics_fixed_budget_and_ordinary_owners() -> None:
    p = Parameters()
    cfg = _formal_cfg(seed=SEEDS[0], p=p)
    assert len(cfg.environment.environment_objects) == 16
    assert p.material_budget_per_phase == 1.6
    assert cfg.environment.environment_object_exposed_access_base_probability == 0.95
    assert cfg.environment.environment_object_contained_access_base_probability == 0.12
    assert cfg.environment.environment_object_custody_transition_energy_cost == 0.005
    assert cfg.environment.environment_object_contained_maintenance_energy_cost == 0.02
    assert cfg.environment.environment_object_contested_failure_integrity_cost == 0.03
    assert cfg.entities.maintenance_cost == 0.012
    assert cfg.entities.initial_energy == 2.5
    assert cfg.policy.subject_object_intent_schema == 'inherited-linear-local-object-intent-v1'
    assert cfg.policy.subject_object_custody_action_schema == 'canonical-action-local-custody-transition-v1'
    assert len(_action_map()) == 8


def test_cat_r0_role_schedule_is_disjoint_and_source_seed_dependent(tmp_path: Path) -> None:
    p = Parameters()
    from se.runtime.sim import Simulation
    a = Simulation(_formal_cfg(seed=SEEDS[0], p=p), tmp_path / 'a', backend='cpu')
    b = Simulation(_formal_cfg(seed=SEEDS[1], p=p), tmp_path / 'b', backend='cpu')
    ar, aq = _role_ids(a, seed=SEEDS[0], cycle=0, count=p.objects_per_phase)
    br, bq = _role_ids(b, seed=SEEDS[1], cycle=0, count=p.objects_per_phase)
    assert len(ar) == len(aq) == 16
    assert not set(ar) & set(aq)
    assert (ar, aq) != (br, bq)


def test_cat_r0_short_runtime_keeps_budget_fixed_and_interactions_endogenous(tmp_path: Path) -> None:
    # Execution-only short smoke; formal target remains 64 cycles.
    p = replace(Parameters(), cycles=2, minimum_founder_both_role_fraction=0.0)
    row = _run_source(
        source_index=0,
        seed=4101,
        tick_offset=9_100_000,
        runtime_root=tmp_path,
        p=p,
    )
    assert row['material_reset_events'] == 2 * 2 * 16
    assert row['observed_reset_material_budget'] == row['expected_reset_material_budget']
    assert row['interaction_audit']['explicit_staging_settlements'] == 0
    assert row['study_helper']['interaction_submission_helper'] is False
    assert row['study_helper']['custody_action_submission_helper'] is False


def test_cat_r0_parallel_source_execution_is_canonically_ordered(monkeypatch, tmp_path: Path) -> None:
    import se.experiments.catalytic_role_symmetric_source_health_r0 as mod

    def fake_source(*, source_index, seed, tick_offset, runtime_root, p):
        return {'source_index': int(source_index), 'seed': int(seed)}

    class FakeExecutor:
        def __init__(self, *, max_workers): self.max_workers = max_workers
        def __enter__(self): return self
        def __exit__(self, exc_type, exc, tb): return False
        def map(self, fn, jobs): return [fn(job) for job in reversed(list(jobs))]

    monkeypatch.setattr(mod, '_run_source', fake_source)
    sequential = _run_sources(runtime_root=tmp_path / 'seq', p=Parameters(), max_workers=1)
    monkeypatch.setattr(mod, 'ProcessPoolExecutor', FakeExecutor)
    parallel = _run_sources(runtime_root=tmp_path / 'par', p=Parameters(), max_workers=8)
    assert [x['source_index'] for x in sequential] == list(range(8))
    assert [x['source_index'] for x in parallel] == list(range(8))
