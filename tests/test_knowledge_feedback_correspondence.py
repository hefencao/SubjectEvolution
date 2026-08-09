from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import numpy as np

from se.cfg import load_config
from se.runtime.knowledge_feedback_correspondence import (
    shuffle_knowledge_feedback_correspondence,
)
from se.runtime.sim import Simulation

ROOT = Path(__file__).resolve().parents[1]


def _cfg(*, ticks: int = 3):
    cfg = load_config(ROOT / "configs" / "heterogeneous_smoke.json")
    return replace(
        cfg,
        run=replace(
            cfg.run,
            ticks=ticks,
            checkpoint_period=1,
            metrics_period=1,
            evolution_evaluation_period=1,
            full_checkpoint_enabled=True,
        ),
        world=replace(
            cfg.world,
            width=24.0,
            height=24.0,
            grid_x=6,
            grid_y=6,
            initial_entities=12,
            max_entities=16,
        ),
    )


def test_feedback_shuffle_is_deterministic_derangement_and_preserves_multiset() -> None:
    vectors = np.arange(30, dtype=np.float32).reshape(6, 5)
    ids = np.asarray([11, 12, 13, 14, 15, 16], dtype=np.uint64)
    a, audit_a = shuffle_knowledge_feedback_correspondence(
        vectors, stable_entity_ids=ids, seed=17, tick=9
    )
    b, audit_b = shuffle_knowledge_feedback_correspondence(
        vectors, stable_entity_ids=ids, seed=17, tick=9
    )
    np.testing.assert_array_equal(a, b)
    assert audit_a == audit_b
    assert audit_a.eligible_rows == 6
    assert audit_a.permuted_rows == 6
    assert audit_a.fixed_points == 0
    assert all(not np.array_equal(a[row], vectors[row]) for row in range(6))
    assert sorted(map(tuple, a.tolist())) == sorted(map(tuple, vectors.tolist()))


def test_feedback_shuffle_intervention_preserves_first_tick_world_and_tracks_dose(tmp_path: Path) -> None:
    cfg = _cfg(ticks=2)
    baseline = Simulation(cfg, tmp_path / "baseline", backend="cpu")
    shuffled = baseline.clone(tmp_path / "shuffled")
    shuffled.apply_intervention("shuffle-knowledge-feedback-correspondence")

    baseline.step()
    shuffled.step()

    active = np.flatnonzero(baseline.entities.alive)
    np.testing.assert_allclose(baseline.entities.energy[active], shuffled.entities.energy[active])
    np.testing.assert_allclose(baseline.entities.integrity[active], shuffled.entities.integrity[active])
    np.testing.assert_array_equal(baseline.entities.entity_id[active], shuffled.entities.entity_id[active])
    assert shuffled.knowledge_feedback_correspondence_ablation_enabled
    assert shuffled.knowledge_feedback_correspondence_eligible_rows_total > 1
    assert (
        shuffled.knowledge_feedback_correspondence_permuted_rows_total
        == shuffled.knowledge_feedback_correspondence_eligible_rows_total
    )
    assert shuffled.knowledge_feedback_correspondence_fixed_points_total == 0


def test_feedback_shuffle_flag_and_dose_survive_clone_and_checkpoint(tmp_path: Path) -> None:
    cfg = _cfg(ticks=3)
    source = Simulation(cfg, tmp_path / "source", backend="cpu")
    source.apply_intervention("shuffle-knowledge-feedback-correspondence")
    source.step()
    clone = source.clone(tmp_path / "clone")
    assert clone.knowledge_feedback_correspondence_ablation_enabled
    assert (
        clone.knowledge_feedback_correspondence_permuted_rows_total
        == source.knowledge_feedback_correspondence_permuted_rows_total
    )
    checkpoint = source.save_full_checkpoint(tmp_path / "source.sechk")
    restored = Simulation.from_checkpoint(
        checkpoint, tmp_path / "restored", backend="cpu", until_tick=3
    )
    assert restored.knowledge_feedback_correspondence_ablation_enabled
    assert (
        restored.knowledge_feedback_correspondence_permuted_rows_total
        == source.knowledge_feedback_correspondence_permuted_rows_total
    )
    row = restored.metric_row(restored.step(), 0.0, window_seconds=0.0, window_ticks=1)
    assert row["knowledge_feedback_correspondence_ablation_enabled"] == 1
    assert row["knowledge_feedback_correspondence_fixed_points_total"] == 0
