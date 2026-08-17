"""PRED-AR0 study-only relation -> existing Action routing probe.

No shared SubjectVM or policy mechanism is added.  The experiment reuses the
PRED-CR0 relation scaffold, assigns its ordinary relation node an existing
``node_output_port/gate``, then passes the resulting SubjectVM action
potentials through the ordinary ``ParametricPolicy`` residual merge and
canonical categorical sampler.  Relation polarity remains semantically neutral.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..cfg import load_config
from ..policy import Action, ParametricPolicy
from ..subject_vm import SUBJECT_VM_FEEDBACK_ACTION_WIDTH
from ..subject_vm.activation import execute_activation
from . import subject_vm_prediction_candidate_interpretation_pci0 as pci0
from . import subject_vm_prediction_candidate_relation_pcr0 as pcr0
from .subject_vm_short_paired_study import _canonical_sha256, _write_json
from .subject_vm_thought_chain_action_prerequisite import _empty_information

STAGE = "PRED-AR0"
TARGET_SCHEMA = "se-subject-vm-pred-ar0-target-v1"
RECORD_SCHEMA = "se-subject-vm-pred-ar0-record-v1"
REPORT_SCHEMA = "se-subject-vm-pred-ar0-development-report-v1"
DEVELOPMENT_SEEDS = (68701, 68702, 68703, 68704, 68705, 68706, 68707, 68708)
BASE_CONFIG = "configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json"
ACTION_A = int(Action.REST)
ACTION_B = int(Action.MOVE_RESOURCE)


@dataclass(frozen=True)
class Parameters:
    output_gate: float = 6.0
    residual_abs_error_max: float = 1.0e-6
    relation_abs_error_max: float = 1.0e-6
    logit_abs_error_max: float = 1.0e-6
    cut_abs_error_max: float = 1.0e-7
    manifestation_min_seeds: int = 7

    def validate(self) -> None:
        if self.output_gate != 6.0:
            raise ValueError("PRED-AR0 frozen output gate changed")
        if any(v != e for v,e in (
            (self.residual_abs_error_max,1.0e-6),
            (self.relation_abs_error_max,1.0e-6),
            (self.logit_abs_error_max,1.0e-6),
            (self.cut_abs_error_max,1.0e-7),
        )):
            raise ValueError("PRED-AR0 frozen tolerance changed")
        if self.manifestation_min_seeds != 7:
            raise ValueError("PRED-AR0 frozen manifestation gate changed")


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _record_sha(payload: dict[str, Any]) -> str:
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",",":"), ensure_ascii=False).encode()).hexdigest()


def target_payload() -> dict[str, Any]:
    p=Parameters(); p.validate()
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "evidence_class": "DEVELOPMENT",
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "parameters": asdict(p),
        "actions": {"route_a": ACTION_A, "route_b": ACTION_B},
        "protocol": {
            "upstream": "fresh PRED-CI0 training and heldout interpretation; ordinary PRED-CR0 relation scaffold reused without shared runtime change",
            "route": "relation node uses existing node_output_port/gate; execute_activation yields ordinary SubjectVM action potentials",
            "policy": "zero inherited strategy, no knowledge plan, ordinary ParametricPolicy residual merge and canonical categorical sampler",
            "paired_randomness": "all arms within a seed use identical run_seed/tick/stable_id so categorical random_key/uniform_draw are exact-equal",
            "arms": ["intact", "relation-sign-flip", "output-gate-sign-flip", "output-gate-cut", "output-port-disabled", "output-port-swapped"],
            "formal_manifestation": "relation-sign-flip versus intact sampled Action must differ in at least 7/8 frozen independent seeds; this is secondary to residual/logit causal gates",
            "read_only": "all graph execution occurs on discarded clones; source storage/prediction owner arrays must remain exact-equal",
        },
        "stop_conditions": [
            "Stop if shared SubjectVM runtime/config/storage/checkpoint or a new comparator/policy owner is required.",
            "Stop if same-input relation-edge sign flip does not reverse the routed SubjectVM residual under the same output route.",
            "Stop if output-gate sign flip does not reverse the residual while relation is fixed.",
            "Stop if output-gate cut or disabled output port leaves a nonzero SubjectVM residual or policy-logit delta.",
            "Stop if output-port A0/A1 swap fails to move only the routed Action coordinate.",
            "Stop if paired arms change genetic/knowledge logits, random key/draw, enable legacy knowledge simultaneously, or mutate source live state.",
            "Even if positive, do not infer winner/preference/utility/Q/planning or open TOPO-T0.",
        ],
        "support_conditions": [
            "Routed Action residual equals relation*output_gate within 1e-6 using only existing output machinery.",
            "Relation-edge sign flip and output-gate sign flip independently negate the routed residual.",
            "Output-gate cut and output-port disabled cut are exact-null within 1e-7.",
            "Output-port A0/A1 swap moves the residual coordinate while preserving relation within 1e-6.",
            "ParametricPolicy subject_vm_logits exactly equal routed potentials; paired genetic and knowledge logits remain exact-equal.",
            "At least 7/8 frozen seeds show sampled-Action divergence between intact and relation-sign-flip under the exact same categorical random key/draw.",
            "Source live SubjectVM/prediction state remains exact-equal and no shared owner is added.",
        ],
        "a_e_competing_explanations": {
            "A_signal_exposure_insufficient": "reuse frozen zero-heldout-outcome candidate relation chain; no new outcome exposure",
            "B_owner_missing": "generic output port/gate, SubjectVM potentials, policy residual merge and sampler already exist; no new owner admitted",
            "C_value_system_absent": "relation polarity is semantically neutral; routing reachability only",
            "D_selection_pressure_insufficient": "not applicable to read-only composition probe",
            "E_task_not_identifiable": "relation-sign flip, output-gate sign flip, two cuts, port swap, paired random key and raw live-state equality separate relation, route polarity, route identity, policy merge and sampler luck",
        },
        "claim_boundary": "bounded study-only reachability: an existing ordinary candidate-relative graph signal can causally enter existing SubjectVM action potentials and ordinary policy distribution/sampler; no winner, preference/value semantics, utility/Q, planning, evolved routing or topology learning",
        "formal_evidence": False,
    }


SOURCE_IDENTITY_PATHS = (
    "src/se/subject_vm/activation.py",
    "src/se/policy.py",
    "src/se/experiments/subject_vm_prediction_candidate_interpretation_pci0.py",
    "src/se/experiments/subject_vm_prediction_candidate_relation_pcr0.py",
    "src/se/experiments/subject_vm_prediction_relation_action_routing_par0.py",
    "tests/test_subject_vm_prediction_relation_action_routing_experiment.py",
    "studies/d1z_subject_vm_prediction_relation_action_routing_par0_v1/LOCAL_RUN_COMMANDS.md",
    "studies/d1z_subject_vm_prediction_relation_action_routing_par0_v1/run_development.py",
    "studies/d1z_subject_vm_prediction_relation_action_routing_par0_v1/independent_assessment.py",
    "studies/d1z_subject_vm_prediction_relation_action_routing_par0_v1/owner_audit.json",
    "docs/迭代/v0.193_PRED_AR0_候选相对关系到既有Action路由.md",
    BASE_CONFIG,
)


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    payload=target_payload()
    payload["source_identity"]=[{"path":p,"sha256":_sha256_file(project/p)} for p in SOURCE_IDENTITY_PATHS]
    payload["canonical_sha256"]=_canonical_sha256(payload)
    _write_json(output,payload)
    return {"status":"WRITTEN","target_sha256":payload["canonical_sha256"],"source_count":len(SOURCE_IDENTITY_PATHS)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    doc=json.loads(target.read_text(encoding="utf-8"))
    if doc.get("schema") != TARGET_SCHEMA: raise ValueError("PRED-AR0 target schema mismatch")
    canonical=str(doc.get("canonical_sha256", ""))
    body={k:v for k,v in doc.items() if k != "canonical_sha256"}
    if _canonical_sha256(body) != canonical: raise ValueError("PRED-AR0 canonical SHA mismatch")
    expected=target_payload()
    for key in ("stage","evidence_class","development_seeds","parameters","actions","protocol","stop_conditions","support_conditions","a_e_competing_explanations","claim_boundary","formal_evidence"):
        if doc.get(key) != expected.get(key): raise ValueError(f"PRED-AR0 frozen target field changed: {key}")
    ids=doc.get("source_identity",[])
    if [x.get("path") for x in ids] != list(SOURCE_IDENTITY_PATHS): raise ValueError("PRED-AR0 source identity path set changed")
    for item in ids:
        if _sha256_file(project/item["path"]) != item["sha256"]: raise ValueError(f"PRED-AR0 source identity changed: {item['path']}")
    return {"status":"VERIFIED","target_sha256":canonical,"source_count":len(ids)}


def _policy_cfg():
    project=Path(__file__).resolve().parents[3]
    return load_config(project/BASE_CONFIG)


def _policy_decision(potentials: np.ndarray, *, seed: int, tick: int):
    cfg=_policy_cfg(); policy=ParametricPolicy(cfg)
    rows=np.asarray([0],dtype=np.int32); ids=np.asarray([83],dtype=np.uint64); n=1
    info=replace(_empty_information(n), partner_energy=np.full((n,1),100.0,dtype=np.float32), partner_group_match=np.zeros((n,1),dtype=bool), partner_mask=np.ones((n,1),dtype=bool))
    return policy.decide(
        active=rows, stable_ids=ids,
        energy=np.full(n,100.0,dtype=np.float32), integrity=np.ones(n,dtype=np.float32), fertility=np.ones(n,dtype=np.float32),
        genotype=np.zeros((n,ParametricPolicy.genome_size_for_config(cfg)),dtype=np.float32), memory=np.zeros((n,4),dtype=np.float32),
        local_resources=np.zeros((n,4),dtype=np.float32), resource_gradient=(np.zeros(n,dtype=np.float32),np.zeros(n,dtype=np.float32)),
        danger_gradient=(np.zeros(n,dtype=np.float32),np.zeros(n,dtype=np.float32)), group_direction=(np.zeros(n,dtype=np.float32),np.zeros(n,dtype=np.float32)),
        partners=np.zeros((n,1),dtype=np.int32), info=info, run_seed=int(seed), tick=int(tick), knowledge_plan=None,
        position_x=np.zeros(n,dtype=np.float32), position_y=np.zeros(n,dtype=np.float32),
        subject_vm_potentials=np.asarray(potentials,dtype=np.float32), capture_categorical_sampling_trace=True,
    )


def _route(runtime, *, seed:int, left:float, right:float, tick:int, relation_flip:bool=False, output_gate:float=6.0, output_port:int=ACTION_A, output_disabled:bool=False) -> dict[str,Any]:
    before=pcr0._raw_live_snapshot(runtime)
    sandbox=runtime.clone(); pcr0._configure_relation_scaffold(sandbox,seed=seed,flip_graph_sign=relation_flip)
    assert sandbox.storage is not None
    s=sandbox.storage
    s.node_output_port[0,pcr0.RELATION_NODE]=np.int16(-1 if output_disabled else int(output_port))
    s.node_output_gate[0,pcr0.RELATION_NODE]=np.float32(output_gate)
    s.validate_internal()
    inputs=np.zeros((1,16),dtype=np.float32); inputs[0,pcr0.LEFT_INPUT_PORT]=np.float32(left); inputs[0,pcr0.RIGHT_INPUT_PORT]=np.float32(right)
    result=execute_activation(s,rows=np.asarray([0],dtype=np.int32),input_values=inputs,tick=int(tick),output_width=SUBJECT_VM_FEEDBACK_ACTION_WIDTH)
    relation=float(s.node_state[0,pcr0.RELATION_NODE,0])
    after=pcr0._raw_live_snapshot(runtime)
    return {"relation":relation,"output_gate":float(output_gate),"output_port":-1 if output_disabled else int(output_port),"action_potentials":[float(x) for x in result.action_potentials[0]],"live_before":before,"live_after":after}


def _decision_payload(decision) -> dict[str,Any]:
    tr=decision.categorical_sampling_trace
    if tr is None: raise RuntimeError("PRED-AR0 requires categorical trace")
    def row(v): return [float(x) for x in np.asarray(v)[0].tolist()]
    return {
        "action":int(np.asarray(decision.action)[0]),
        "probability":float(np.asarray(decision.probability)[0]),
        "logits":row(decision.logits),
        "genetic_logits":row(decision.genetic_logits),
        "knowledge_logits":row(decision.knowledge_logits),
        "subject_vm_logits":row(decision.subject_vm_logits),
        "action_mask":[bool(x) for x in np.asarray(decision.action_mask)[0].tolist()],
        "categorical_probabilities":row(tr.probabilities),
        "uniform_draw":float(np.asarray(tr.uniform_draw)[0]),
        "random_key":int(np.asarray(tr.random_key)[0]),
    }


def _build_record(*,seed:int,heldout_fold:int,target_sha256:str="SMOKE") -> dict[str,Any]:
    p=Parameters(); p.validate(); context=pci0.CONTEXTS[int(heldout_fold)]
    runtime=pci0._train(seed=seed,heldout_fold=heldout_fold,swap_action_slots=False)
    upstream=pci0._probe(runtime,seed=seed,context=context,tick=800000+int(seed))
    left,right=map(float,upstream["interpretation"][:2])
    source_before=pcr0._raw_live_snapshot(runtime)
    base_tick=900000+int(seed)
    specs={
        "intact":dict(relation_flip=False,output_gate=p.output_gate,output_port=ACTION_A,output_disabled=False),
        "relation_sign_flip":dict(relation_flip=True,output_gate=p.output_gate,output_port=ACTION_A,output_disabled=False),
        "output_gate_sign_flip":dict(relation_flip=False,output_gate=-p.output_gate,output_port=ACTION_A,output_disabled=False),
        "output_gate_cut":dict(relation_flip=False,output_gate=0.0,output_port=ACTION_A,output_disabled=False),
        "output_port_disabled":dict(relation_flip=False,output_gate=p.output_gate,output_port=ACTION_A,output_disabled=True),
        "output_port_swapped":dict(relation_flip=False,output_gate=p.output_gate,output_port=ACTION_B,output_disabled=False),
    }
    arms={}
    for i,(name,spec) in enumerate(specs.items()):
        route=_route(runtime,seed=seed,left=left,right=right,tick=base_tick+i,**spec)
        decision=_policy_decision(np.asarray([route["action_potentials"]],dtype=np.float32),seed=seed,tick=1_000_000+int(seed))
        arms[name]={"route":route,"policy":_decision_payload(decision)}
    source_after=pcr0._raw_live_snapshot(runtime)
    record={
        "schema":RECORD_SCHEMA,"target_sha256":str(target_sha256),"seed":int(seed),"heldout_fold":int(heldout_fold),
        "heldout_context":[float(x) for x in context],"heldout_direct_outcome_samples":0,
        "upstream":{"interpretation":[float(x) for x in upstream["interpretation"]],"candidate_values":upstream["candidate_values"],"action_potentials":[float(x) for x in upstream["action_potentials"]]},
        "actions":{"route_a":ACTION_A,"route_b":ACTION_B},"arms":arms,"source_before":source_before,"source_after":source_after,
    }
    record["gates"]=_gates_from_record(record,p); record["supported_without_manifestation"]=all(record["gates"].values())
    record["sample_manifestation"] = int(arms["intact"]["policy"]["action"]) != int(arms["relation_sign_flip"]["policy"]["action"])
    record["record_sha256"]=_record_sha(record)
    return record


def _gates_from_record(record:dict[str,Any],p:Parameters)->dict[str,bool]:
    a=record["arms"]; intact=a["intact"]; relflip=a["relation_sign_flip"]; gateflip=a["output_gate_sign_flip"]; gatecut=a["output_gate_cut"]; portcut=a["output_port_disabled"]; portswap=a["output_port_swapped"]
    ri=float(intact["route"]["relation"]); rr=float(relflip["route"]["relation"])
    pi=np.asarray(intact["route"]["action_potentials"],float); pr=np.asarray(relflip["route"]["action_potentials"],float); pg=np.asarray(gateflip["route"]["action_potentials"],float); pc=np.asarray(gatecut["route"]["action_potentials"],float); pd=np.asarray(portcut["route"]["action_potentials"],float); ps=np.asarray(portswap["route"]["action_potentials"],float)
    expected=ri*p.output_gate
    policy=[x["policy"] for x in a.values()]
    genetic=[np.asarray(x["genetic_logits"],float) for x in policy]; knowledge=[np.asarray(x["knowledge_logits"],float) for x in policy]
    random_keys=[x["random_key"] for x in policy]; draws=[x["uniform_draw"] for x in policy]
    subject_match=all(np.max(np.abs(np.asarray(x["subject_vm_logits"],float)-np.asarray(y["route"]["action_potentials"],float))) <= p.logit_abs_error_max for x,y in zip(policy,a.values()))
    total_match=all(np.max(np.abs(np.asarray(x["logits"],float)-(np.asarray(x["genetic_logits"],float)+np.asarray(x["knowledge_logits"],float)+np.asarray(x["subject_vm_logits"],float)))) <= p.logit_abs_error_max for x in policy)
    live_exact=record["source_before"]==record["source_after"] and all(x["route"]["live_before"]==x["route"]["live_after"] for x in a.values())
    gates={
        "relation_preserved":abs(float(gateflip["route"]["relation"])-ri)<=p.relation_abs_error_max and abs(float(gatecut["route"]["relation"])-ri)<=p.relation_abs_error_max and abs(float(portcut["route"]["relation"])-ri)<=p.relation_abs_error_max and abs(float(portswap["route"]["relation"])-ri)<=p.relation_abs_error_max,
        "relation_sign_flip":abs(rr+ri)<=p.relation_abs_error_max,
        "residual_matches_route":abs(pi[ACTION_A]-expected)<=p.residual_abs_error_max and np.count_nonzero(np.abs(pi)>p.cut_abs_error_max)==1,
        "relation_flip_reverses_residual":np.max(np.abs(pr+pi))<=p.residual_abs_error_max,
        "output_gate_flip_reverses_residual":np.max(np.abs(pg+pi))<=p.residual_abs_error_max,
        "output_gate_cut_exact_null":np.max(np.abs(pc))<=p.cut_abs_error_max,
        "output_port_disabled_exact_null":np.max(np.abs(pd))<=p.cut_abs_error_max,
        "output_port_swap_moves_coordinate":abs(ps[ACTION_B]-pi[ACTION_A])<=p.residual_abs_error_max and abs(ps[ACTION_A])<=p.cut_abs_error_max and np.count_nonzero(np.abs(ps)>p.cut_abs_error_max)==1,
        "subject_vm_logits_exact":subject_match,
        "policy_logit_additivity":total_match,
        "genetic_logits_paired_exact":all(np.array_equal(genetic[0],x) for x in genetic[1:]),
        "knowledge_logits_paired_exact":all(np.array_equal(knowledge[0],x) for x in knowledge[1:]) and all(np.count_nonzero(x)==0 for x in knowledge),
        "paired_random_key_draw_exact":len(set(random_keys))==1 and max(draws)-min(draws)==0.0,
        "route_actions_available":all(bool(x["action_mask"][ACTION_A]) and bool(x["action_mask"][ACTION_B]) for x in policy),
        "source_live_state_exact":live_exact,
        "upstream_action_isolated":all(float(x)==0.0 for x in record["upstream"]["action_potentials"]),
        "heldout_zero_direct_samples":int(record["heldout_direct_outcome_samples"])==0,
    }
    return {k:bool(v) for k,v in gates.items()}


def run_record(*,seed:int,target:dict[str,Any])->dict[str,Any]:
    if int(seed) not in DEVELOPMENT_SEEDS: raise ValueError("PRED-AR0 seed is not frozen")
    p=Parameters(**target["parameters"]); p.validate(); fold=DEVELOPMENT_SEEDS.index(int(seed))%len(pci0.CONTEXTS)
    record=_build_record(seed=int(seed),heldout_fold=fold,target_sha256=target["canonical_sha256"])
    if _gates_from_record(record,p)!=record["gates"]: raise RuntimeError("PRED-AR0 internal gate mismatch")
    return record


def assemble(*,target:Path,input_root:Path,output:Path)->dict[str,Any]:
    doc=json.loads(target.read_text(encoding="utf-8")); p=Parameters(**doc["parameters"]);p.validate(); records=[]
    for seed in doc["development_seeds"]:
        rec=json.loads((input_root/f"seed_{seed}.json").read_text(encoding="utf-8")); digest=rec.pop("record_sha256")
        if _record_sha(rec)!=digest: raise ValueError(f"PRED-AR0 record SHA mismatch for seed {seed}")
        rec["record_sha256"]=digest
        if rec["target_sha256"]!=doc["canonical_sha256"] or int(rec["seed"])!=int(seed): raise ValueError("PRED-AR0 record identity mismatch")
        if _gates_from_record(rec,p)!=rec["gates"]: raise ValueError("PRED-AR0 record gate recomputation mismatch")
        records.append(rec)
    manifestation=sum(bool(r["sample_manifestation"]) for r in records)
    report={"schema":REPORT_SCHEMA,"target_sha256":doc["canonical_sha256"],"record_count":len(records),"mechanism_supported_seeds":sum(bool(r["supported_without_manifestation"]) for r in records),"manifestation_seeds":manifestation,"manifestation_required":p.manifestation_min_seeds,"all_supported":all(bool(r["supported_without_manifestation"]) for r in records) and manifestation>=p.manifestation_min_seeds,"records":[{"seed":r["seed"],"record_sha256":r["record_sha256"],"mechanism_supported":r["supported_without_manifestation"],"sample_manifestation":r["sample_manifestation"],"intact_action":r["arms"]["intact"]["policy"]["action"],"relation_flip_action":r["arms"]["relation_sign_flip"]["policy"]["action"]} for r in records]}
    report["report_sha256"]=_record_sha(report);_write_json(output,report);return report


def main()->None:
    import argparse
    pa=argparse.ArgumentParser(); sub=pa.add_subparsers(dest="command",required=True)
    w=sub.add_parser("write-target");w.add_argument("--project",default=".");w.add_argument("--output",required=True)
    v=sub.add_parser("verify-target");v.add_argument("--project",default=".");v.add_argument("--target",required=True)
    args=pa.parse_args(); result=write_target(project=Path(args.project).resolve(),output=Path(args.output).resolve()) if args.command=="write-target" else verify_target(project=Path(args.project).resolve(),target=Path(args.target).resolve());print(json.dumps(result,ensure_ascii=False))
if __name__=="__main__": main()
