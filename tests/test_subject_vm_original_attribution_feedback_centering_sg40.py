import json
from pathlib import Path

from se.experiments.subject_vm_original_attribution_feedback_centering_sg40 import build_diagnosis


def test_sg40_diagnosis_authorizes_centering_not_selector_or_decay():
    d=build_diagnosis()
    assert d["status"] == "OBSERVER-SPARSE-ONE-SIDED-FEEDBACK-CENTERING-COMPONENT-AUTHORIZED"
    assert d["observer_only"] is True
    assert d["mechanism_boundary"]["generic_weight_decay_is_authorized"] is False
    assert d["mechanism_boundary"]["correct_stage_or_action_selector_is_authorized"] is False
    c=d["next_component"]
    assert c["baseline_hyperparameter"] is None
    assert c["baseline_observes_stage"] is False
    assert c["baseline_observes_action"] is False
    assert c["baseline_observes_causal_truth"] is False


def test_sg40_diagnosis_preserves_sg39_counterexample():
    d=json.loads(Path("studies/d1z_subject_vm_original_attribution_feedback_centering_sg40_v1/observer/sg40_feedback_centering_diagnosis.json").read_text(encoding="utf-8"))
    e=d["frozen_evidence"]
    assert e["sg39_first_48_prefix_exact"] is True
    assert e["sg39_noncausal_abs_correlation_192"] < e["sg39_noncausal_abs_correlation_48"]
    assert e["sg39_noncausal_abs_edge_192"] > e["sg39_noncausal_abs_edge_48"]
    assert e["sg39_noncausal_abs_gain_192"] > e["sg39_noncausal_abs_gain_48"]
    assert e["sg39_causal_gain_floor_192"] == 8
    assert e["sg39_causal_edge_floor_192"] == 8
    assert e["sg30_intact_nonzero_outcome_fraction"]["min"] > 0.98


def test_sg40_strict_prior_mean_has_no_future_leak():
    from se.experiments.subject_vm_original_attribution_feedback_centering_sg40 import StrictPriorMeanBaseline
    b=StrictPriorMeanBaseline(); values=[]; priors=[]
    for raw in (0.0,-0.3,0.0,-0.3):
        centered,prior=b.center_then_observe(raw); values.append(round(centered,10)); priors.append(round(prior,10))
    assert priors == [0.0,0.0,-0.15,-0.1]
    assert values == [0.0,-0.3,0.15,-0.2]
    assert round(b.mean,10) == -0.15


def test_sg40_development_contract_changes_feedback_centering_only():
    from se.experiments.subject_vm_original_attribution_feedback_centering_sg40 import ARMS, DEVELOPMENT_SEEDS, TRAINING_EPISODES, ARM_TO_SG38
    assert DEVELOPMENT_SEEDS == (40001,40002)
    assert TRAINING_EPISODES == 192
    assert len(ARMS) == 6
    assert ARM_TO_SG38["raw-loss"] == "intact"
    assert ARM_TO_SG38["prior-mean-centered-loss"] == "intact"
    assert ARM_TO_SG38["prior-mean-centered-write-cut"] == "plasticity-write-cut"


def test_sg40_frozen_raw_wrapper_equivalence_audit():
    d=json.loads(Path("studies/d1z_subject_vm_original_attribution_feedback_centering_sg40_v1/development_raw_path_equivalence.json").read_text(encoding="utf-8"))
    assert d["sg38_record_exact"] is True
    assert d["direct_sha256"] == d["wrapped_sha256"]
    assert d["component_wrapper_changes_raw_subject_path"] is False


def test_sg40_frozen_development_rejects_centering_as_sufficient_fix():
    d=json.loads(Path("studies/d1z_subject_vm_original_attribution_feedback_centering_sg40_v1/development_report.json").read_text(encoding="utf-8"))
    assert d["record_count"] == 48
    by={r["arm"]:r for r in d["summaries"]}
    raw=by["raw-loss"]; centered=by["prior-mean-centered-loss"]
    assert raw["causal_gain_floor_pass_count"] == centered["causal_gain_floor_pass_count"] == 8
    assert raw["causal_edge_floor_pass_count"] == centered["causal_edge_floor_pass_count"] == 8
    assert centered["mean_absolute_noncausal_edge_alignment"] > raw["mean_absolute_noncausal_edge_alignment"]
    assert centered["mean_absolute_noncausal_physical_gain"] > raw["mean_absolute_noncausal_physical_gain"]
    assert centered["noncausal_gain_bound_pass_count"] < raw["noncausal_gain_bound_pass_count"]
    assert by["prior-mean-centered-noncausal-recall-cut"]["mean_absolute_noncausal_edge_alignment"] == 0.0
    assert by["prior-mean-centered-write-cut"]["mean_causal_edge_alignment"] == 0.0
