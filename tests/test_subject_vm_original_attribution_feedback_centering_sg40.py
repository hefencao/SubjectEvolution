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
