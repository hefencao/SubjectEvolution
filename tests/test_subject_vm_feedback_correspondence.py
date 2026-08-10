from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import numpy as np

from se.experiments.subject_vm_feedback_ingress_fbi3_ecological_turnover import (
    Parameters,
    _base_config,
    prime_balanced_action_readout_scaffold,
)
from se.runtime.sim import Simulation
from se.subject_vm.feedback_correspondence import shuffle_subject_vm_feedback_correspondence
from se.subject_vm.trace import SubjectVMObjectiveEventBatch

ROOT = Path(__file__).resolve().parents[1]


def _batch() -> SubjectVMObjectiveEventBatch:
    n = 6
    return SubjectVMObjectiveEventBatch(
        tick=9,
        rows=np.arange(n, dtype=np.int32),
        event_ids=np.arange(101, 107, dtype=np.uint64),
        entity_ids=np.arange(11, 17, dtype=np.uint64),
        subject_ids=np.arange(21, 27, dtype=np.uint64),
        action_ids=np.arange(n, dtype=np.int16),
        target_subject_ids=np.zeros(n, dtype=np.uint64),
        success=np.ones(n, dtype=bool),
        failure_reason=np.zeros(n, dtype=np.uint8),
        sampled_probability=np.full(n, 0.5, dtype=np.float32),
        objective_delta=np.arange(n * 12, dtype=np.float32).reshape(n, 12),
        resolution_resource_delta=np.arange(n * 4, dtype=np.float32).reshape(n, 4),
        resolution_internal_resource_delta=np.arange(n * 4, dtype=np.float32).reshape(n, 4) + 100,
        resolution_energy_cost=np.arange(n, dtype=np.float32) + 200,
    )


def test_subject_vm_feedback_shuffle_preserves_complete_feedback_event_multiset() -> None:
    source = _batch()
    a, audit = shuffle_subject_vm_feedback_correspondence(
        source, stable_entity_ids=source.entity_ids, seed=17, tick=9
    )
    b, audit_b = shuffle_subject_vm_feedback_correspondence(
        source, stable_entity_ids=source.entity_ids, seed=17, tick=9
    )
    assert audit == audit_b
    assert (audit.eligible_rows, audit.permuted_rows, audit.fixed_points) == (6, 6, 0)
    np.testing.assert_array_equal(a.rows, source.rows)
    np.testing.assert_array_equal(a.entity_ids, source.entity_ids)
    np.testing.assert_array_equal(a.subject_ids, source.subject_ids)
    np.testing.assert_array_equal(a.event_ids, b.event_ids)
    original = sorted(
        (int(source.event_ids[i]), int(source.action_ids[i]), tuple(source.objective_delta[i]), tuple(source.resolution_resource_delta[i]), tuple(source.resolution_internal_resource_delta[i]), float(source.resolution_energy_cost[i]))
        for i in range(6)
    )
    shuffled = sorted(
        (int(a.event_ids[i]), int(a.action_ids[i]), tuple(a.objective_delta[i]), tuple(a.resolution_resource_delta[i]), tuple(a.resolution_internal_resource_delta[i]), float(a.resolution_energy_cost[i]))
        for i in range(6)
    )
    assert original == shuffled
    assert all(int(a.event_ids[i]) != int(source.event_ids[i]) for i in range(6))


def _sim(tmp_path: Path, name: str) -> Simulation:
    p = Parameters()
    merged = tmp_path / f"{name}_merged.json"
    cfg = _base_config(
        ROOT / "studies/d1n_staged_turnover_qualification_v1/frozen/qualification/source_config.json",
        ROOT / "configs/mvp_small.json",
        merged,
        p,
    )
    cfg = replace(cfg, run=replace(cfg.run, seed=13801, ticks=4))
    sim = Simulation(cfg, tmp_path / name, backend="cpu")
    prime_balanced_action_readout_scaffold(sim, p)
    return sim


def test_subject_vm_feedback_shuffle_preserves_zero_path_source_and_survives_checkpoint(tmp_path: Path) -> None:
    baseline = _sim(tmp_path, "baseline")
    shuffled = baseline.clone(tmp_path / "shuffled")
    shuffled.apply_intervention("shuffle-subject-vm-feedback-correspondence")
    baseline.step(); shuffled.step()
    active = np.flatnonzero(baseline.entities.alive)
    np.testing.assert_allclose(baseline.entities.energy[active], shuffled.entities.energy[active])
    np.testing.assert_allclose(baseline.entities.integrity[active], shuffled.entities.integrity[active])
    np.testing.assert_array_equal(baseline.action_counts, shuffled.action_counts)
    assert shuffled.subject_vm_feedback_correspondence_ablation_enabled
    assert shuffled.subject_vm_feedback_correspondence_eligible_rows_total > 1
    assert shuffled.subject_vm_feedback_correspondence_permuted_rows_total == shuffled.subject_vm_feedback_correspondence_eligible_rows_total
    assert shuffled.subject_vm_feedback_correspondence_fixed_points_total == 0
    clone = shuffled.clone(tmp_path / "clone")
    assert clone.subject_vm_feedback_correspondence_ablation_enabled
    assert clone.subject_vm_feedback_correspondence_permuted_rows_total == shuffled.subject_vm_feedback_correspondence_permuted_rows_total
    checkpoint = shuffled.save_full_checkpoint(tmp_path / "shuffle.sechk")
    restored = Simulation.from_checkpoint(checkpoint, tmp_path / "restored", backend="cpu", until_tick=4)
    assert restored.subject_vm_feedback_correspondence_ablation_enabled
    assert restored.subject_vm_feedback_correspondence_permuted_rows_total == shuffled.subject_vm_feedback_correspondence_permuted_rows_total
