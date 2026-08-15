"""SG-40 feedback-centering diagnosis for the original attribution benchmark.

SG-38 formal and SG-39 experience scaling establish a narrow failure pattern:
causal ThoughtEvent credit is healthy, while a non-causal layer performs a
zero-mean random walk in retained lifetime deltas.  This module first freezes
an observer-only mechanism diagnosis.  It does not modify Subject VM runtime.

The next component may test a strictly-prior, role-neutral empirical baseline
for the already-controlled physical material-loss fact.  Such centering is an
experiment middleware hypothesis only: it may not inspect stage, Action,
ThoughtEvent identity, causal truth or a correct output.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

DIAGNOSIS_SCHEMA = "se-subject-vm-original-attribution-feedback-centering-sg40-diagnosis-v1"

SG38_FORMAL = Path("studies/d1z_subject_vm_original_thought_attribution_sg38_v1/formal/formal_report.json")
SG39_DEVELOPMENT = Path("studies/d1z_subject_vm_original_attribution_experience_sg39_v1/development/development_report.json")
SG30_FORMAL = Path("studies/d1z_subject_vm_controlled_value_temporal_attribution_sg30_v1/formal/sg30_formal_report.json")
SG38_SOURCE = Path("src/se/experiments/subject_vm_original_thought_attribution_sg38.py")
SG30_SOURCE = Path("src/se/experiments/subject_vm_controlled_value_temporal_attribution_sg30.py")
PLASTICITY_SOURCE = Path("src/se/subject_vm/feedback_plasticity.py")
MODULATION_SOURCE = Path("src/se/subject_vm/modulation.py")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _sg30_nonzero_outcome_stats(report: dict[str, Any]) -> dict[str, float]:
    values=[]
    for source in report["records"].values():
        for key, record in source.items():
            if "|intact|" not in key:
                continue
            values.append(float(record["causal_nonzero_outcome_fraction"]))
    if len(values) != 32:
        raise ValueError(f"SG-40 expected 32 SG-30 intact records, got {len(values)}")
    return {
        "count":len(values),
        "min":float(np.min(values)),
        "mean":float(np.mean(values)),
        "max":float(np.max(values)),
    }


def build_diagnosis() -> dict[str, Any]:
    sg38=json.loads(SG38_FORMAL.read_text(encoding="utf-8"))
    sg39=json.loads(SG39_DEVELOPMENT.read_text(encoding="utf-8"))
    sg30=json.loads(SG30_FORMAL.read_text(encoding="utf-8"))
    summaries={int(row["horizon"]):row for row in sg39["summaries"]}
    h48=summaries[48]; h192=summaries[192]
    nonzero=_sg30_nonzero_outcome_stats(sg30)
    return {
        "schema":DIAGNOSIS_SCHEMA,
        "status":"OBSERVER-SPARSE-ONE-SIDED-FEEDBACK-CENTERING-COMPONENT-AUTHORIZED",
        "observer_only":True,
        "shared_runtime_changed":False,
        "source_files":{str(path):_sha256(path) for path in (
            SG38_FORMAL,SG39_DEVELOPMENT,SG30_FORMAL,SG38_SOURCE,SG30_SOURCE,PLASTICITY_SOURCE,MODULATION_SOURCE
        )},
        "frozen_evidence":{
            "sg38_formal_status":str(sg38["status"]),
            "sg38_qualified_source_count":int(sg38["qualified_source_count"]),
            "sg39_first_48_prefix_exact":bool(sg39["first_48_episode_prefix_exact_across_horizons"]),
            "sg39_noncausal_abs_correlation_48":float(h48["mean_absolute_noncausal_action_loss_correlation"]),
            "sg39_noncausal_abs_correlation_192":float(h192["mean_absolute_noncausal_action_loss_correlation"]),
            "sg39_noncausal_abs_edge_48":float(h48["mean_absolute_noncausal_edge_alignment"]),
            "sg39_noncausal_abs_edge_192":float(h192["mean_absolute_noncausal_edge_alignment"]),
            "sg39_noncausal_abs_gain_48":float(h48["mean_absolute_noncausal_physical_gain"]),
            "sg39_noncausal_abs_gain_192":float(h192["mean_absolute_noncausal_physical_gain"]),
            "sg39_causal_gain_floor_192":int(h192["causal_gain_floor_pass_count"]),
            "sg39_causal_edge_floor_192":int(h192["causal_edge_floor_pass_count"]),
            "sg30_intact_nonzero_outcome_fraction":nonzero,
        },
        "mechanism_boundary":{
            "current_plasticity_update":"retained_delta += eligibility * modulation * fixed_step (bounded/clipped)",
            "current_lifetime_learned_delta_has_running_feedback_baseline":False,
            "current_lifetime_learned_delta_has_generic_decay_or_normalization":False,
            "sg38_controlled_loss_feedback":"actual settled material loss is nonzero on loss episodes and exactly zero on no-loss episodes",
            "sg30_controlled_outcome":"balanced signed outcome is nonzero for almost every subject-episode",
            "one_sided_feedback_is_proven_sufficient_cause":False,
            "generic_weight_decay_is_authorized":False,
            "correct_stage_or_action_selector_is_authorized":False,
        },
        "next_component":{
            "name":"strictly-prior empirical feedback centering",
            "formula":"centered_fact_t = raw_signed_material_loss_t - mean(raw_signed_material_loss_<t)",
            "baseline_initial_value":0.0,
            "baseline_update_order":"compute centered current fact from strictly prior history, commit feedback, then include current raw fact in cumulative mean",
            "baseline_hyperparameter":None,
            "baseline_observes_stage":False,
            "baseline_observes_action":False,
            "baseline_observes_thought_event_identity":False,
            "baseline_observes_causal_truth":False,
            "physical_world_changed":False,
            "production_capability_qualified":False,
            "interpretation":"diagnostic controlled-value middleware only; positive development would justify considering a generic graph/runtime normalization owner, not immediately add one",
        },
    }
