from __future__ import annotations

from pathlib import Path

from se.analysis.generalization_control_owner_audit import audit_generalization_control_owner
from se.experiments.generalization_learning_control_gc01 import (
    CONTEXT_FEATURES,
    CONTEXT_KEYS,
    CONSEQUENCE_WEIGHTS,
    DEVELOPMENT_SEEDS,
    RECODINGS,
    _context_independent,
    _outcome_value,
    _source_observation,
    run_case,
    target_payload,
)
from se.experiments.subject_vm_short_paired_study import _canonical_sha256

ROOT = Path(__file__).resolve().parents[1]


def test_gc01_owner_audit_admits_only_experiment_side_comparison() -> None:
    audit = audit_generalization_control_owner()
    assert audit["existing_exact_context_k3_requires_identity"] is True
    assert audit["existing_latent_route_requires_context_identity"] is True
    assert audit["g4_forward_qualified_source_count"] == 7
    assert audit["g4_reversal_qualified_source_count"] == 0
    assert audit["sg51_cross_recoding_generalization_supported_source_count"] == 0
    assert audit["new_subject_vm_owner_required_for_control"] is False
    assert audit["comparison_side_mechanism_admission"] == "ADMITTED-EXPERIMENT-ONLY"


def test_gc01_fixture_is_leave_one_out_and_global_bias_points_wrong() -> None:
    for target_index in range(4):
        target = _outcome_value(target_index)
        source = [_outcome_value(i) for i in range(4) if i != target_index]
        assert target != 0.0
        assert target * (sum(source) / len(source)) < 0.0
    assert CONTEXT_FEATURES.shape == (4, 2)
    assert len(set(CONTEXT_KEYS)) == 4
    assert tuple(CONSEQUENCE_WEIGHTS.tolist()) == (0.75, 0.25)


def test_gc01_single_case_has_exact_controls_and_factorized_action_gain() -> None:
    payload = target_payload()
    target = {**payload, "canonical_sha256": _canonical_sha256(payload)}
    row = run_case(
        project=ROOT,
        seed=DEVELOPMENT_SEEDS[0],
        target_index=2,
        recoding=next(iter(RECODINGS)),
        target=target,
    )
    assert row["qualified"] is True
    assert row["checks"]["exact_context_exact_null"] is True
    assert row["checks"]["feature_cut_exact_null"] is True
    assert row["checks"]["context_independent_target_margin_negative"] is True
    assert row["checks"]["factorized_target_margin_positive"] is True
    assert row["probes"]["factorized-intact"]["correct_action_count"] > row["probes"]["exact-context"]["correct_action_count"]


def test_gc01_context_independent_uses_only_source_contexts() -> None:
    cfg, observation, _, _ = _source_observation(
        project=ROOT,
        seed=DEVELOPMENT_SEEDS[0],
        target_index=0,
        recoding=next(iter(RECODINGS)),
    )
    del cfg
    values = _context_independent(observation, actions=next(iter(RECODINGS.values())))
    assert values[0] > 0.0
    assert values[1] < 0.0
