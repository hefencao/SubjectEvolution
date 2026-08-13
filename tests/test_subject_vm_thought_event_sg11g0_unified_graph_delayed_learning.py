from dataclasses import replace

import numpy as np

from se.cfg import load_config
from se.policy import Action
from se.subject_vm import SubjectVMRuntime
from se.experiments.subject_vm_unified_graph_delayed_learning_g0 import (
    ARMS,
    Parameters,
    _configure_graph,
    _cue_vector,
    _decide,
    _feedback_holder_permutation,
    _inputs,
    _policy,
    _run_arm,
    _subject_vm_config,
)

CONFIG = "configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json"


def _mini_parameters() -> Parameters:
    return replace(
        Parameters(),
        seeds=(99101,),
        subjects=4,
        training_episodes=4,
        hidden_ticks=(2,),
        thought_retention_ticks=6,
        eligibility_max_age_ticks=6,
    )


def test_sg11g0_subject_path_uses_existing_graph_feedback_plasticity_only() -> None:
    base = load_config(CONFIG)
    p = Parameters()
    cfg = _subject_vm_config(base, p, "intact")
    assert cfg.thought_event.enabled
    assert cfg.thought_event.recall.enabled
    assert cfg.feedback_ingress.enabled
    assert cfg.feedback_plasticity.enabled
    assert cfg.feedback_plasticity.physical_cost.enabled
    assert cfg.association.schema == "disabled"
    assert cfg.modulation.schema == "disabled"
    assert cfg.target_binding.schema == "disabled"
    assert cfg.update_safety.schema == "disabled"
    assert cfg.transaction.schema == "disabled"
    assert cfg.live_write.schema == "disabled" and not cfg.live_write.enabled
    assert cfg.evaluation.schema == "disabled" and not cfg.evaluation.enabled


def test_sg11g0_balanced_cues_and_holder_shuffle_are_content_independent() -> None:
    entity_ids = np.arange(1001, 1013, dtype=np.uint64)
    for pair in range(4):
        even = _cue_vector(17101, pair * 2, entity_ids)
        odd = _cue_vector(17101, pair * 2 + 1, entity_ids)
        assert int(np.count_nonzero(even > 0.0)) == 6
        assert np.array_equal(odd, -even)

    perm = _feedback_holder_permutation(17101, 7, entity_ids)
    assert sorted(perm.tolist()) == list(range(entity_ids.size))
    assert not np.any(perm == np.arange(entity_ids.size))
    outcome_a = np.arange(entity_ids.size, dtype=np.float32)
    outcome_b = -outcome_a
    assert np.array_equal(outcome_a[perm], outcome_a[_feedback_holder_permutation(17101, 7, entity_ids)])
    assert np.array_equal(outcome_b[perm], outcome_b[_feedback_holder_permutation(17101, 7, entity_ids)])


def test_sg11g0_does_not_narrow_the_ordinary_eight_action_surface() -> None:
    base = load_config(CONFIG)
    p = Parameters()
    svm = _subject_vm_config(base, p, "intact")
    cfg = replace(base, policy=replace(base.policy, temperature=p.temperature), subject_vm=svm)
    rows = np.arange(4, dtype=np.int32)
    entity_ids = np.arange(2001, 2005, dtype=np.uint64)
    subject_ids = np.arange(3001, 3005, dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        svm,
        entity_capacity=4,
        active_rows=rows,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    _configure_graph(runtime, rows, p)
    activation = runtime.activate(
        rows=rows,
        input_values=_inputs(np.asarray([1.0, -1.0, 1.0, -1.0], dtype=np.float32), 4),
        tick=1,
        output_width=len(Action),
    )
    decision = _decide(
        _policy(cfg), cfg, runtime, rows, entity_ids,
        tick=1, seed=17101, potentials=activation.action_potentials,
    )
    assert np.asarray(decision.action_mask).shape == (4, len(Action))
    assert bool(np.all(np.asarray(decision.action_mask, dtype=bool)))


def test_sg11g0_write_cut_executes_same_accounted_update_then_clears_delta() -> None:
    base = load_config(CONFIG)
    p = _mini_parameters()
    intact = _run_arm(base, seed=99101, arm="intact", hidden_ticks=2, p=p)
    cut = _run_arm(base, seed=99101, arm="plasticity-write-cut-equal-update", hidden_ticks=2, p=p)
    assert intact["feedback_routed_rows"] == cut["feedback_routed_rows"] == 16
    assert intact["plasticity_updated_targets"] == cut["plasticity_updated_targets"] == 32
    assert intact["plasticity_cost_units"] == cut["plasticity_cost_units"] == 48
    assert intact["plasticity_accounted_energy_cost"] == cut["plasticity_accounted_energy_cost"]
    assert cut["learned_edge_abs_mean"] == 0.0
    assert cut["learning_gain"] == 0.0
    assert intact["terminal_recall_rows"] == cut["terminal_recall_rows"] == 16


def test_sg11g0_zero_recall_preserves_feedback_work_but_removes_delayed_behavior_readout() -> None:
    base = load_config(CONFIG)
    p = _mini_parameters()
    zero = _run_arm(base, seed=99101, arm="zero-recall-content", hidden_ticks=2, p=p)
    assert zero["feedback_routed_rows"] == 16
    assert zero["plasticity_updated_targets"] == 32
    assert zero["plasticity_cost_units"] == 48
    assert zero["terminal_recall_rows"] == 16
    assert zero["learning_gain"] == 0.0
    assert zero["subject_path_uses_attribution_selector"] is False
    assert zero["subject_path_uses_a7_or_causal_resolver"] is False
    assert zero["subject_path_uses_candidate_credit_field"] is False
    assert set(ARMS) == {
        "intact",
        "plasticity-write-cut-equal-update",
        "zero-recall-content",
        "feedback-holder-shuffle",
    }
