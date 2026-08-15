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

from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from ..policy import Action
from ..subject_vm import SubjectVMObjectiveEventBatch
from ..subject_vm.trace import OBJECTIVE_EVENT_DELTA_NAMES
from . import subject_vm_original_thought_attribution_sg38 as sg38
from .subject_vm_original_attribution_experience_sg39 import ExperienceParameters
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

DEVELOPMENT_SCHEMA = "se-subject-vm-original-attribution-feedback-centering-sg40-development-v1"
RECORD_SCHEMA = "se-subject-vm-original-attribution-feedback-centering-sg40-record-v1"
DEVELOPMENT_SEEDS = (40001, 40002)
TRAINING_EPISODES = 192
ARMS = (
    "raw-loss",
    "prior-mean-centered-loss",
    "prior-mean-centered-causal-recall-cut",
    "prior-mean-centered-noncausal-recall-cut",
    "prior-mean-centered-zero-value",
    "prior-mean-centered-write-cut",
)

ARM_TO_SG38 = {
    "raw-loss":"intact",
    "prior-mean-centered-loss":"intact",
    "prior-mean-centered-causal-recall-cut":"causal-recall-cut",
    "prior-mean-centered-noncausal-recall-cut":"noncausal-recall-cut",
    "prior-mean-centered-zero-value":"zero-value",
    "prior-mean-centered-write-cut":"plasticity-write-cut",
}


@dataclass
class StrictPriorMeanBaseline:
    count: int = 0
    total: float = 0.0

    @property
    def mean(self) -> float:
        return float(self.total / self.count) if self.count else 0.0

    def center_then_observe(self, raw_value: float) -> tuple[float, float]:
        prior=float(self.mean)
        centered=float(raw_value-prior)
        self.total += float(raw_value)
        self.count += 1
        return centered,prior


def _component_parameters(*, seed:int, episodes:int=TRAINING_EPISODES) -> ExperienceParameters:
    p=ExperienceParameters(seeds=(int(seed),),training_episodes=int(episodes)); p.validate(); return p


def _centered_commit_factory(history: list[dict[str, float]]) -> Callable[..., float]:
    baseline=StrictPriorMeanBaseline()

    def _commit(
        sim,
        *,
        responder:int,
        event_id:int,
        loss:bool,
        settled_amount:float,
        p,
    ) -> float:
        storage=sim.subject_vm.storage
        assert storage is not None
        before=float(sim.entities.integrity[responder])
        paid=min(before,float(p.existence_integrity_debit)) if loss else 0.0
        sim.entities.integrity[responder]=np.float32(before-paid)
        objective=np.zeros((1,len(OBJECTIVE_EVENT_DELTA_NAMES)),dtype=np.float32)
        objective[0,OBJECTIVE_EVENT_DELTA_NAMES.index("integrity")]=np.float32(-paid)
        raw_signed_loss=float(-max(float(settled_amount),0.0))
        centered,prior=baseline.center_then_observe(raw_signed_loss)
        resource=np.zeros((1,4),dtype=np.float32); resource[0,0]=np.float32(centered)
        batch=SubjectVMObjectiveEventBatch(
            tick=max(int(sim.tick)-1,0),
            rows=np.asarray([responder],dtype=np.int32),
            event_ids=np.asarray([event_id],dtype=np.uint64),
            entity_ids=np.asarray([storage.owner_entity_id[responder]],dtype=np.uint64),
            subject_ids=np.asarray([storage.owner_subject_id[responder]],dtype=np.uint64),
            action_ids=np.asarray([int(Action.MOVE_RESOURCE)],dtype=np.int16),
            target_subject_ids=np.zeros(1,dtype=np.uint64),
            success=np.asarray([True],dtype=bool),
            failure_reason=np.zeros(1,dtype=np.uint8),
            sampled_probability=np.ones(1,dtype=np.float32),
            objective_delta=objective,
            resolution_resource_delta=resource,
            resolution_internal_resource_delta=np.zeros((1,4),dtype=np.float32),
            resolution_energy_cost=np.zeros(1,dtype=np.float32),
        )
        sim.subject_vm.commit_objective_events(batch)
        history.append({
            "raw_signed_material_loss":raw_signed_loss,
            "prior_mean_signed_material_loss":prior,
            "centered_feedback_fact":centered,
            "history_count_before":float(baseline.count-1),
            "physical_integrity_debit":float(paid),
        })
        return float(paid)
    return _commit


def run_centering_record(
    *,seed:int,world:str,recoding:str,arm:str,runtime_dir:Path,episodes:int=TRAINING_EPISODES
) -> dict[str,Any]:
    if arm not in ARMS: raise ValueError(f"unknown SG-40 arm {arm!r}")
    p=_component_parameters(seed=seed,episodes=episodes)
    sg38_arm=ARM_TO_SG38[arm]
    centered=arm != "raw-loss"
    history: list[dict[str,float]]=[]
    original=sg38._commit_existence_feedback
    try:
        if centered:
            sg38._commit_existence_feedback=_centered_commit_factory(history)
        record=sg38._run_record(seed=int(seed),world=world,recoding=recoding,arm=sg38_arm,runtime_dir=runtime_dir,p=p)
    finally:
        sg38._commit_existence_feedback=original
    if not centered:
        # Observer-only counterfactual baseline trace from actual frozen raw loss
        # episodes; it does not feed the raw arm.
        shadow=StrictPriorMeanBaseline()
        for episode in record["episodes"]:
            raw=float(-max(float(episode["settled_amount"]),0.0))
            value,prior=shadow.center_then_observe(raw)
            history.append({"raw_signed_material_loss":raw,"prior_mean_signed_material_loss":prior,"centered_feedback_fact":value,"history_count_before":float(shadow.count-1),"physical_integrity_debit":float(episode["existence_integrity_debit"])})
    raw=np.asarray([row["raw_signed_material_loss"] for row in history],dtype=np.float64)
    centered_values=np.asarray([row["centered_feedback_fact"] for row in history],dtype=np.float64)
    prior=np.asarray([row["prior_mean_signed_material_loss"] for row in history],dtype=np.float64)
    return {
        "schema":RECORD_SCHEMA,"seed":int(seed),"world":world,"recoding":recoding,"arm":arm,
        "sg38_arm":sg38_arm,"training_episodes":int(episodes),"centered_feedback_enabled":bool(centered),
        "sg38_record":record,
        "baseline_trace":history,
        "baseline_metrics":{
            "observation_count":len(history),
            "final_prior_mean_signed_material_loss":float(prior[-1]) if prior.size else 0.0,
            "mean_raw_signed_material_loss":float(np.mean(raw)) if raw.size else 0.0,
            "mean_centered_feedback_fact":float(np.mean(centered_values)) if centered_values.size else 0.0,
            "mean_absolute_centered_feedback_fact":float(np.mean(np.abs(centered_values))) if centered_values.size else 0.0,
            "positive_centered_fact_count":int(np.count_nonzero(centered_values>0.0)),
            "negative_centered_fact_count":int(np.count_nonzero(centered_values<0.0)),
            "zero_centered_fact_count":int(np.count_nonzero(centered_values==0.0)),
        },
        "metrics":{
            "causal_physical_gain":float(record["causal_contained_gain"]),
            "noncausal_physical_gain":float(record["noncausal_contained_gain"]),
            "attribution_margin":float(record["attribution_margin"]),
            "causal_edge_alignment":float(record["causal_edge_alignment"]),
            "noncausal_edge_alignment":float(record["noncausal_edge_alignment"]),
            "pre_delayed_write_exact":bool(record["pre_delayed_write_exact"]),
        },
        "component_boundary":{
            "physical_world_changed":False,"eligibility_changed":False,"plasticity_rule_changed":False,
            "causal_stage_enters_centering":False,"action_enters_centering":False,"thought_event_identity_enters_centering":False,
            "baseline_is_strictly_prior":True,"baseline_has_tunable_decay":False,"production_capability_qualified":False,
        },
    }


def _key(seed:int,world:str,recoding:str,arm:str)->str:
    return f"{seed}__{world}__{recoding}__{arm}"


def assemble_development(*,record_dir:Path,output:Path)->dict[str,Any]:
    records={}
    for seed in DEVELOPMENT_SEEDS:
        for world in sg38.WORLDS:
            for recoding in sg38.RECODINGS:
                for arm in ARMS:
                    key=_key(seed,world,recoding,arm); path=record_dir/f"{key}.json"
                    d=json.loads(path.read_text(encoding="utf-8"))
                    if (d.get("schema"),d.get("seed"),d.get("world"),d.get("recoding"),d.get("arm")) != (RECORD_SCHEMA,seed,world,recoding,arm):
                        raise ValueError(f"SG-40 record identity mismatch: {key}")
                    records[key]=d
    summaries=[]
    for arm in ARMS:
        rows=[d for d in records.values() if d["arm"]==arm]; ms=[d["metrics"] for d in rows]
        summaries.append({
            "arm":arm,"combination_count":len(rows),
            "mean_absolute_noncausal_edge_alignment":float(np.mean([abs(m["noncausal_edge_alignment"]) for m in ms])),
            "mean_absolute_noncausal_physical_gain":float(np.mean([abs(m["noncausal_physical_gain"]) for m in ms])),
            "mean_causal_edge_alignment":float(np.mean([m["causal_edge_alignment"] for m in ms])),
            "mean_causal_physical_gain":float(np.mean([m["causal_physical_gain"] for m in ms])),
            "causal_gain_floor_pass_count":sum(m["causal_physical_gain"]>=.20 for m in ms),
            "causal_edge_floor_pass_count":sum(m["causal_edge_alignment"]>=.25 for m in ms),
            "noncausal_gain_bound_pass_count":sum(abs(m["noncausal_physical_gain"])<=.20 for m in ms),
            "attribution_margin_pass_count":sum(m["attribution_margin"]>=.15 for m in ms),
            "pre_delayed_write_exact_count":sum(m["pre_delayed_write_exact"] for m in ms),
            "positive_centered_fact_total":sum(d["baseline_metrics"]["positive_centered_fact_count"] for d in rows),
            "negative_centered_fact_total":sum(d["baseline_metrics"]["negative_centered_fact_count"] for d in rows),
        })
    by={row["arm"]:row for row in summaries}
    raw=by["raw-loss"]; centered=by["prior-mean-centered-loss"]
    paired=[]
    for seed in DEVELOPMENT_SEEDS:
        for world in sg38.WORLDS:
            for recoding in sg38.RECODINGS:
                r=records[_key(seed,world,recoding,"raw-loss")]["metrics"]
                c=records[_key(seed,world,recoding,"prior-mean-centered-loss")]["metrics"]
                paired.append({"seed":seed,"world":world,"recoding":recoding,
                    "abs_noncausal_edge_change":abs(c["noncausal_edge_alignment"])-abs(r["noncausal_edge_alignment"]),
                    "abs_noncausal_gain_change":abs(c["noncausal_physical_gain"])-abs(r["noncausal_physical_gain"]),
                    "causal_edge_change":c["causal_edge_alignment"]-r["causal_edge_alignment"],
                    "causal_gain_change":c["causal_physical_gain"]-r["causal_physical_gain"]})
    report={
        "schema":DEVELOPMENT_SCHEMA,"status":"DEVELOPMENT-COMPLETE-NO-FORMAL-CLAIM",
        "seeds":list(DEVELOPMENT_SEEDS),"training_episodes":TRAINING_EPISODES,"worlds":list(sg38.WORLDS),"recodings":list(sg38.RECODINGS),"arms":list(ARMS),"record_count":len(records),
        "summaries":summaries,
        "paired_centered_minus_raw":paired,
        "aggregate_centered_minus_raw":{
            "mean_abs_noncausal_edge_change":float(centered["mean_absolute_noncausal_edge_alignment"]-raw["mean_absolute_noncausal_edge_alignment"]),
            "mean_abs_noncausal_gain_change":float(centered["mean_absolute_noncausal_physical_gain"]-raw["mean_absolute_noncausal_physical_gain"]),
            "causal_edge_mean_change":float(centered["mean_causal_edge_alignment"]-raw["mean_causal_edge_alignment"]),
            "causal_gain_mean_change":float(centered["mean_causal_physical_gain"]-raw["mean_causal_physical_gain"]),
            "noncausal_bound_pass_change":int(centered["noncausal_gain_bound_pass_count"]-raw["noncausal_gain_bound_pass_count"]),
            "margin_pass_change":int(centered["attribution_margin_pass_count"]-raw["attribution_margin_pass_count"]),
        },
        "claim_boundary":{
            "formal_qualification":False,"production_feedback_baseline_qualified":False,"generic_weight_decay_tested":False,
            "only_scientific_delta":"controlled material-loss feedback transformed by strictly-prior cumulative empirical mean in centered arms",
        },
        "study_sha256":_canonical_sha256({k:records[k] for k in sorted(records)}),
    }
    _write_json(output,report); return report
