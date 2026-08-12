from dataclasses import replace

from se.experiments.catalytic_feedback_network_incubation_f1 import Parameters
from se.experiments.catalytic_feedback_network_incubation_f1_context_reversal import (
    CONTEXT_EPOCH_CYCLES,
    DEVELOPMENT_SEEDS,
    _context_schedule,
    _contest_slot,
    _regime_high,
)


def test_context_schedule_is_balanced_and_reverses_each_pair():
    for seed in DEVELOPMENT_SEEDS:
        audit = _context_schedule(seed, 256)
        assert audit["epochs"] == 4
        assert audit["high_epochs"] == 2
        assert audit["low_epochs"] == 2
        assert audit["balanced_high_low"] is True
        assert audit["every_epoch_pair_reverses"] is True
        assert audit["within_pair_reversals"] == 2
        assert audit["subject_visible"] is False
        assert audit["policy_consumer"] is False
        assert audit["subject_graph_consumer"] is False
        assert audit["feedback_consumer"] is False


def test_formal_horizon_has_sixteen_balanced_epochs_and_eight_forced_reversals():
    audit = _context_schedule(987654321, 1024)
    assert audit["epoch_cycles"] == CONTEXT_EPOCH_CYCLES
    assert audit["epochs"] == 16
    assert audit["high_epochs"] == 8
    assert audit["low_epochs"] == 8
    assert audit["within_pair_reversals"] == 8
    assert audit["every_epoch_pair_reverses"] is True


def test_contest_draw_uses_hidden_context_probability_without_subject_state():
    p = replace(Parameters(), cycles=128)
    # The two epochs in a pair must have opposite context. The draw function is
    # deterministic from stage/seed/cycle/object only; no subject state enters.
    assert _regime_high(12345, 0, p) != _regime_high(12345, 64, p)
    first = [_contest_slot(12345, 0, i, p) for i in range(16)]
    second = [_contest_slot(12345, 0, i, p) for i in range(16)]
    assert first == second


def test_context_schedule_cycle_boundary_checkpoint_resume_is_exact(tmp_path):
    from se.experiments import catalytic_feedback_network_incubation_f1_context_reversal as cr

    p = cr._parameters(cycles=128, population_scale=1, experience_density=2)
    identity = {
        "target_sha256": "test-target",
        "source_context_sha256": "test-context",
        "source_shared_world_sha256": "test-shared-world",
    }
    progress = tmp_path / "progress.json"
    first = cr._run_source(
        cr.DEVELOPMENT_SEEDS[0],
        tmp_path / "first",
        p,
        progress_path=progress,
        progress_identity=identity,
        checkpoint_interval_cycles=64,
    )
    resumed = cr._run_source(
        cr.DEVELOPMENT_SEEDS[0],
        tmp_path / "resumed",
        p,
        progress_path=progress,
        progress_identity=identity,
        checkpoint_interval_cycles=64,
    )
    for key in (
        "selection_contrast",
        "pair_outcomes",
        "final_cohorts",
        "treatment_audit",
        "context_schedule",
        "context_adaptation_audit",
        "role_schedule_fingerprint",
    ):
        assert resumed[key] == first[key]
