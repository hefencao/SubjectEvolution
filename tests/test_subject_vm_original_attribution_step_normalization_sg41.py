import hashlib
import json
from pathlib import Path
import math

from se.experiments.subject_vm_original_attribution_step_normalization_sg41 import DEVELOPMENT_SEEDS,TRAINING_EPISODES,SCHEMES,_factor


def test_sg41_step_schedules_are_feedback_count_only_and_parameter_free():
    assert DEVELOPMENT_SEEDS == (41001,41002)
    assert TRAINING_EPISODES == 192
    assert SCHEMES == ("fixed-step","inverse-sqrt-feedback-count","inverse-feedback-count")
    assert _factor("fixed-step",7) == 1.0
    assert math.isclose(_factor("inverse-sqrt-feedback-count",4),0.5)
    assert math.isclose(_factor("inverse-feedback-count",4),0.25)


def test_sg41_source_does_not_consult_causal_identity_for_step_schedule():
    source=Path("src/se/experiments/subject_vm_original_attribution_step_normalization_sg41.py").read_text(encoding="utf-8")
    assert '"causal_identity_observed":False' in source
    assert '"action_observed":False' in source
    assert '"loss_sign_observed":False' in source
    assert '"only_feedback_count_observed":True' in source


def test_sg41_fixed_wrapper_equivalence_audit():
    d=json.loads(Path("studies/d1z_subject_vm_original_attribution_step_normalization_sg41_v1/development_fixed_path_equivalence.json").read_text(encoding="utf-8"))
    assert d["sg38_record_exact"] is True
    assert d["direct_sha256"] == d["wrapped_sha256"]


def test_sg41_frozen_development_selects_inverse_sqrt_without_qualifying_runtime():
    d=json.loads(Path("studies/d1z_subject_vm_original_attribution_step_normalization_sg41_v1/development_report.json").read_text(encoding="utf-8"))
    assert d["record_count"] == 24
    by={r["scheme"]:r for r in d["summaries"]}
    fixed=by["fixed-step"]; sqrt=by["inverse-sqrt-feedback-count"]; inv=by["inverse-feedback-count"]
    assert sqrt["causal_gain_floor_pass_count"] == 8
    assert sqrt["causal_edge_floor_pass_count"] == 8
    assert sqrt["noncausal_gain_bound_pass_count"] > fixed["noncausal_gain_bound_pass_count"]
    assert sqrt["mean_absolute_noncausal_edge_alignment"] < fixed["mean_absolute_noncausal_edge_alignment"]
    assert sqrt["mean_absolute_noncausal_physical_gain"] < fixed["mean_absolute_noncausal_physical_gain"]
    assert inv["causal_edge_floor_pass_count"] == 0
    assert d["claim_boundary"]["production_step_normalization_qualified"] is False


def test_sg41_formal_contract_reuses_sg38_strength_and_controls():
    from se.experiments.subject_vm_original_attribution_step_normalization_sg41 import FORMAL_ARMS,SG38FormalCriteria
    c=SG38FormalCriteria();c.validate()
    assert c.causal_gain_floor == 0.20 and c.attribution_margin_floor == 0.15 and c.causal_edge_alignment_floor == 0.25
    assert c.noncausal_gain_abs_ceiling == 0.20 and c.required_source_count == 7
    assert FORMAL_ARMS == ("fixed-step-intact","inverse-sqrt-intact","inverse-sqrt-causal-recall-cut","inverse-sqrt-noncausal-recall-cut","inverse-sqrt-zero-value","inverse-sqrt-write-cut")


def test_sg41_frozen_formal_evidence_keeps_scientific_sources_while_chain_doc_may_evolve():
    target_path=Path("protocols/targets/subject_vm_original_attribution_step_normalization_sg41_v1.json")
    target=json.loads(target_path.read_text(encoding="utf-8"))
    report=json.loads(Path("studies/d1z_subject_vm_original_attribution_step_normalization_sg41_v1/formal/formal_report.json").read_text(encoding="utf-8"))
    bindings=target["bindings"]
    frozen_paths={
      "sg41_source_sha256":Path("src/se/experiments/subject_vm_original_attribution_step_normalization_sg41.py"),
      "sg41_development_sha256":Path("studies/d1z_subject_vm_original_attribution_step_normalization_sg41_v1/development_report.json"),
      "sg38_target_sha256":Path("protocols/targets/subject_vm_original_thought_attribution_sg38_v1.json"),
      "sg38_formal_report_sha256":Path("studies/d1z_subject_vm_original_thought_attribution_sg38_v1/formal/formal_report.json"),
      "sg38_formal_assessment_sha256":Path("studies/d1z_subject_vm_original_thought_attribution_sg38_v1/formal/formal_assessment.json"),
      "sg39_development_sha256":Path("studies/d1z_subject_vm_original_attribution_experience_sg39_v1/development/development_report.json"),
      "sg40_development_sha256":Path("studies/d1z_subject_vm_original_attribution_feedback_centering_sg40_v1/development_report.json"),
    }
    for key,path in frozen_paths.items():
        assert hashlib.sha256(path.read_bytes()).hexdigest()==bindings[key],key
    assert report["target_sha256"]==hashlib.sha256(target_path.read_bytes()).hexdigest()
    assert report["record_count"]==192
    assert len(bindings["chain_authority_sha256"])==64
    chain=Path("docs/迭代/v0.193_思维链分层归因主实验链路.md").read_text(encoding="utf-8")
    assert "SG-38 v2" in chain and "SG-44" in chain
    assert target["claim_boundary"]["production_step_normalization_qualified"] is False
    assert target["claim_boundary"]["causal_selector_used"] is False


def test_sg41_frozen_formal_is_negative_but_reduces_same_source_noise():
    d=json.loads(Path("studies/d1z_subject_vm_original_attribution_step_normalization_sg41_v1/formal/formal_assessment.json").read_text(encoding="utf-8"))
    assert d["status"] == "NOT-QUALIFIED-INVERSE-SQRT-FEEDBACK-COUNT-STEP-NORMALIZATION-COMPONENT"
    assert d["qualified_source_count"] == 3
    diag=json.loads(Path("studies/d1z_subject_vm_original_attribution_step_normalization_sg41_v1/formal/sg41_formal_diagnosis.json").read_text(encoding="utf-8"))
    s=diag["paired_same_source_summary"]
    assert s["fixed_core_combination_pass_count"] == 7
    assert s["inverse_sqrt_core_combination_pass_count"] == 26
    assert s["inverse_sqrt_mean_abs_noncausal_edge"] < s["fixed_mean_abs_noncausal_edge"]
    assert s["inverse_sqrt_mean_abs_noncausal_gain"] < s["fixed_mean_abs_noncausal_gain"]
    assert diag["claim_boundary"]["shared_runtime_change_authorized"] is False
