"""PRED-SV1 study-only learned candidate consequence -> selected value -> Action.

No shared runtime mechanism is added. Ordinary action-conditioned prediction
learning produces a pre-sample candidate resource0 surface. Frozen SG-57 whole-
population hereditary resource0 signs interpret that learned surface, and each
candidate score routes only to its own existing canonical Action coordinate.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib, json
from pathlib import Path
from typing import Any

import numpy as np

from ..policy import Action
from ..subject_vm import SUBJECT_VM_FEEDBACK_ACTION_WIDTH
from . import subject_vm_prediction_candidate_interpretation_pci0 as pci0
from . import subject_vm_prediction_selection_value_action_psv0 as psv0
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "PRED-SV1"
TARGET_SCHEMA = "se-subject-vm-pred-sv1-target-v1"
RECORD_SCHEMA = "se-subject-vm-pred-sv1-record-v1"
REPORT_SCHEMA = "se-subject-vm-pred-sv1-development-report-v1"
DEVELOPMENT_SEEDS = (69001, 69002, 69003, 69004, 69005, 69006, 69007, 69008)
TRAIN_CONTEXTS = ((-1.0,0.0),(1.0,0.0),(0.0,-1.0),(0.0,1.0))
PROBE_CONTEXT = (0.0,0.0)
ACTION_A = int(Action.REST); ACTION_B = int(Action.MOVE_RESOURCE)
ACTIONS=(ACTION_A,ACTION_B)
RESOURCE0_FACT=pci0.RESOURCE0_FACT
CARRIER_FIXTURE=psv0.CARRIER_FIXTURE
BASE_CONFIG=psv0.BASE_CONFIG

@dataclass(frozen=True)
class Parameters:
    training_epochs:int=64
    shared_context_weight:float=0.25
    action_effect_abs:float=1.0
    output_gate:float=6.0
    learned_weight_abs_error_max:float=0.01
    candidate_abs_error_max:float=0.02
    cut_abs_max:float=1e-7
    logit_abs_error_max:float=1e-6
    source_preference_margin_min:float=0.1
    supported_source_min:int=8
    def validate(self)->None:
        if (self.training_epochs,self.shared_context_weight,self.action_effect_abs,self.output_gate)!=(64,0.25,1.0,6.0): raise ValueError("PRED-SV1 frozen constants changed")
        if (self.learned_weight_abs_error_max,self.candidate_abs_error_max,self.cut_abs_max,self.logit_abs_error_max)!=(0.01,0.02,1e-7,1e-6): raise ValueError("PRED-SV1 frozen tolerances changed")
        if self.source_preference_margin_min!=0.1 or self.supported_source_min!=8: raise ValueError("PRED-SV1 frozen support gate changed")

def _sha256_file(path:Path)->str: return hashlib.sha256(path.read_bytes()).hexdigest()
def _record_sha(payload:dict[str,Any])->str: return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()

def _effects(name:str)->dict[int,float]:
    if name=="a0_plus": return {ACTION_A:1.0,ACTION_B:-1.0}
    if name=="a1_plus": return {ACTION_A:-1.0,ACTION_B:1.0}
    raise ValueError("unknown PRED-SV1 recoding")

def _relation(context:tuple[float,float],action:int,recoding:str)->float:
    p=Parameters(); p.validate(); e=_effects(recoding)
    return p.shared_context_weight*float(context[0])+p.shared_context_weight*float(context[1])+float(e[int(action)])

def _fixture(project:Path)->dict[str,Any]: return psv0._fixture(project)
def _source_manifest(project:Path)->list[dict[str,Any]]: return psv0._source_manifest(project)

def target_payload(*,project:Path|None=None)->dict[str,Any]:
    p=Parameters();p.validate()
    return {
        "schema":TARGET_SCHEMA,"stage":STAGE,"evidence_class":"DEVELOPMENT",
        "development_seeds":list(DEVELOPMENT_SEEDS),
        "source_assignment":"development seed index maps one-to-one to frozen SG-57 source index 0..7",
        "carrier_fixture":CARRIER_FIXTURE,"carrier_fixture_sha256":None if project is None else _sha256_file(project/CARRIER_FIXTURE),
        "source_manifest":None if project is None else _source_manifest(project),
        "train_contexts":[list(x) for x in TRAIN_CONTEXTS],"probe_context":list(PROBE_CONTEXT),"probe_direct_outcome_samples":0,
        "actions":{"candidate_a":ACTION_A,"candidate_b":ACTION_B},
        "recodings":{"a0_plus":{"0":1.0,"1":-1.0},"a1_plus":{"0":-1.0,"1":1.0}},
        "parameters":asdict(p),
        "protocol":{
            "prediction_training":"ordinary sampled-Action activation -> commit_prediction -> objective-event settlement; candidate projection is never used during training",
            "probe":"held-out zero context; existing project_prediction_candidates only; no hand-supplied candidate fact batch",
            "population_rule":"every final_population carrier from assigned frozen SG-57 source exactly once and equal-weighted",
            "value_owner":"frozen hereditary resource0 modulation-gate sign only; magnitude not utility",
            "routing":"each learned candidate interpretation routes only to its own canonical Action coordinate",
            "controls":["reciprocal learned Action-effect recoding","prediction-action-binding learned-edge cut","carrier-sign-flip","all-zero-carrier","output-cut","candidate-port-swap"],
            "policy":"existing ParametricPolicy with zero genetic strategy and no knowledge plan; SubjectVM residual only",
            "read_only":"probe projection/interpretation/routing leaves trained prediction source state exact-equal",
        },
        "stop_conditions":[
            "Stop if a new shared SubjectVM/runtime/config/storage/checkpoint/policy/prediction owner is required.",
            "Stop if formal probe candidate resource0 facts are hand-supplied rather than produced by existing candidate projection.",
            "Stop if prediction action-binding learned-edge cut fails to collapse candidate difference and downstream whole-population preference.",
            "Stop if any frozen SG-57 carrier is selected/dropped by sign, magnitude, fitness, lineage or outcome.",
            "Stop if reciprocal learned Action-effect recoding fails to exchange preferred Action identity.",
            "Stop if carrier-sign-flip/all-zero/output-cut/port-swap controls fail or genetic/knowledge owners change.",
            "Even if positive, do not infer general value, context-general correctness, winner/Q/planning or TOPO-T0.",
        ],
        "support_conditions":[
            "Ordinary training recovers shared context weights 0.25/0.25 and reciprocal action effects within 0.01.",
            "At held-out zero context, pre-sample candidate resource0 values match reciprocal +/-1 effects within 0.02 with no direct probe outcome sample.",
            "Prediction action-binding learned-edge cut collapses candidate difference and whole-population preference to <=1e-7.",
            "All carriers from all eight frozen SG-57 sources are retained equal-weighted; nonzero carrier preference follows carrier sign times learned candidate difference; zero carrier ties.",
            "Reciprocal learned recoding swaps source-level preference; carrier-sign-flip reverses; all-zero/output-cut neutral; port-swap coordinate-only.",
            "SubjectVM logits equal routed potentials; genetic/knowledge logits remain paired/zero; prediction source state remains exact-equal.",
            "All 8/8 frozen sources satisfy the gates.",
        ],
        "a_e_competing_explanations":{
            "A_signal_exposure_insufficient":"candidate surface must be learned from ordinary outcome settlement; held-out probe receives zero direct outcomes",
            "B_owner_missing":"prediction/binding, candidate projection, SG-57 value, interpretation and candidate-own routing already exist; no new owner admitted",
            "C_value_system_absent":"only bounded frozen SG-57 resource0 sign is used; general value remains unqualified",
            "D_selection_pressure_insufficient":"no new selection; all frozen final carriers retained equal-weighted",
            "E_task_not_identifiable":"reciprocal learned effects, prediction-binding cut, carrier sign/zero, output cut/port swap and live-state audit separate prediction, value and route identity",
        },
        "claim_boundary":"bounded held-out-zero-context learned Action-effect candidate consequence -> frozen SG-57 resource0 selection-derived preference composition only; no general value, context-general correctness, Q/planning, new selection or topology",
        "formal_evidence":False,
    }

SOURCE_IDENTITY_PATHS=(
    "src/se/subject_vm/prediction.py","src/se/subject_vm/runtime.py","src/se/policy.py",
    "src/se/experiments/subject_vm_prediction_candidate_interpretation_pci0.py",
    "src/se/experiments/subject_vm_prediction_selection_value_action_psv0.py",
    "src/se/experiments/subject_vm_prediction_learned_value_action_psv1.py",
    "tests/test_subject_vm_prediction_learned_value_action_experiment.py",
    "studies/d1z_subject_vm_prediction_learned_value_action_psv1_v1/LOCAL_RUN_COMMANDS.md",
    "studies/d1z_subject_vm_prediction_learned_value_action_psv1_v1/run_development.py",
    "studies/d1z_subject_vm_prediction_learned_value_action_psv1_v1/independent_assessment.py",
    "studies/d1z_subject_vm_prediction_learned_value_action_psv1_v1/owner_audit.json",
    "docs/迭代/v0.193_PRED_SV1_学习候选后果到选择来源价值行为闭环.md",
    CARRIER_FIXTURE, BASE_CONFIG,
)

def write_target(*,project:Path,output:Path)->dict[str,Any]:
    payload=target_payload(project=project); payload["source_identity"]=[{"path":x,"sha256":_sha256_file(project/x)} for x in SOURCE_IDENTITY_PATHS]; payload["canonical_sha256"]=_canonical_sha256(payload); _write_json(output,payload); return {"status":"WRITTEN","target_sha256":payload["canonical_sha256"],"source_count":len(SOURCE_IDENTITY_PATHS)}
def verify_target(*,project:Path,target:Path)->dict[str,Any]:
    doc=json.loads(target.read_text(encoding="utf-8")); canonical=str(doc.get("canonical_sha256","")); body={k:v for k,v in doc.items() if k!="canonical_sha256"}
    if _canonical_sha256(body)!=canonical: raise ValueError("PRED-SV1 canonical SHA mismatch")
    expected=target_payload(project=project)
    for k,v in expected.items():
        if doc.get(k)!=v: raise ValueError(f"PRED-SV1 frozen target field changed: {k}")
    ids=doc.get("source_identity",[])
    if [x.get("path") for x in ids]!=list(SOURCE_IDENTITY_PATHS): raise ValueError("PRED-SV1 source identity path set changed")
    for x in ids:
        if _sha256_file(project/x["path"])!=x["sha256"]: raise ValueError(f"PRED-SV1 frozen source changed: {x['path']}")
    return {"status":"VERIFIED","target_sha256":canonical,"source_count":len(ids)}

def _train(*,seed:int,recoding:str):
    p=Parameters();p.validate(); runtime=pci0._runtime(); rng=np.random.default_rng(seed); tick=0;eid=1
    training=[(c,a) for c in TRAIN_CONTEXTS for a in ACTIONS]
    for _ in range(p.training_epochs):
        for idx in rng.permutation(len(training)).tolist():
            context,action=training[idx]; pci0._activate(runtime,context,tick=tick)
            runtime.commit_prediction(np.asarray([0],np.int32),tick=tick,sampled_actions=np.asarray([action],np.int16))
            runtime.commit_objective_events(pci0._event(runtime,y=_relation(context,action,recoding),action=action,tick=tick+1,event_id=eid));tick+=2;eid+=1
    return runtime,tick

def _project(runtime,*,tick:int,binding_cut:bool=False):
    source=runtime.clone() if binding_cut else runtime
    assert source.storage is not None
    if binding_cut: source.storage.edge_learned_forward_gate_delta[0,2:4]=np.float32(0.0)
    pci0._activate(source,PROBE_CONTEXT,tick=tick)
    before=pci0._raw_live_snapshot(source)
    mask=np.zeros((1,SUBJECT_VM_FEEDBACK_ACTION_WIDTH),bool);mask[0,ACTION_A]=True;mask[0,ACTION_B]=True
    batch=source.project_prediction_candidates(np.asarray([0],np.int32),tick=tick,action_mask=mask)
    after=pci0._raw_live_snapshot(source)
    vals=[float(batch.values[0,a,RESOURCE0_FACT]) for a in ACTIONS]
    return batch,vals,before,after

def _interpret_batch(*,gate:float,candidates,tick:int)->list[float]:
    runtime=psv0._runtime_for_carrier(gate)
    batch=runtime.interpret_prediction_candidates(np.asarray([0],np.int32),input_values=pci0._inputs(PROBE_CONTEXT),tick=int(candidates.tick),candidates=candidates)
    return [float(x) for x in batch.values[0].tolist()]

def _carrier_arm(*,gate:float,candidates,seed:int,tick:int,output_gate:float,cut:bool=False,swap_ports:bool=False)->dict[str,Any]:
    scores=_interpret_batch(gate=gate,candidates=candidates,tick=tick)
    potentials,_,_=psv0._route_candidate_local(scores=scores,tick=tick+1,output_gate=output_gate,cut=cut,swap_ports=swap_ports)
    policy=psv0._policy_payload(potentials,seed=seed,tick=tick+2)
    return {"interpretation":[scores[ACTION_A],scores[ACTION_B]],"action_potentials":potentials,"policy":policy}

def _margin(arm:dict[str,Any])->float:
    p=arm["policy"]["categorical_probabilities"]; return float(p[ACTION_A])-float(p[ACTION_B])

def _build_record(*,project:Path,source_index:int,seed:int,target_sha256:str="SMOKE")->dict[str,Any]:
    p=Parameters();p.validate(); fixture=_fixture(project); source=fixture["sources"][source_index]; pop=source["final_population"]
    recoding_data={}; base_tick=3_000_000+seed*1000
    for ri,name in enumerate(("a0_plus","a1_plus")):
        runtime,tick=_train(seed=seed+ri*100000,recoding=name); weights=pci0._semantic_weights(runtime); live_before=pci0._raw_live_snapshot(runtime)
        candidates,values,proj_before,proj_after=_project(runtime,tick=tick+100)
        cut_candidates,cut_values,cut_before,cut_after=_project(runtime,tick=tick+200,binding_cut=True)
        live_after=pci0._raw_live_snapshot(runtime)
        carriers=[]
        for ci,c in enumerate(pop):
            gate=float(c["resource0_hereditary_modulation_gate"]); ct=base_tick+ri*100000+ci*20
            intact=_carrier_arm(gate=gate,candidates=candidates,seed=seed,tick=ct,output_gate=p.output_gate)
            signflip=_carrier_arm(gate=-gate,candidates=candidates,seed=seed,tick=ct+3,output_gate=p.output_gate)
            zero=_carrier_arm(gate=0.0,candidates=candidates,seed=seed,tick=ct+6,output_gate=p.output_gate)
            outcut=_carrier_arm(gate=gate,candidates=candidates,seed=seed,tick=ct+9,output_gate=p.output_gate,cut=True)
            swap=_carrier_arm(gate=gate,candidates=candidates,seed=seed,tick=ct+12,output_gate=p.output_gate,swap_ports=True)
            bindcut=_carrier_arm(gate=gate,candidates=cut_candidates,seed=seed,tick=ct+15,output_gate=p.output_gate)
            carriers.append({"population_index":int(c["population_index"]),"entity_id":int(c["entity_id"]),"subject_id":int(c["lineage_subject_id"]),"carrier_gate":gate,
                "intact":intact,"carrier_sign_flip":signflip,"all_zero":zero,"output_cut":outcut,"port_swap":swap,"prediction_binding_cut":bindcut})
        recoding_data[name]={"semantic_weights":weights,"candidate_resource0":values,"binding_cut_candidate_resource0":cut_values,
            "prediction_live_before":live_before,"prediction_live_after":live_after,"projection_live_before":proj_before,"projection_live_after":proj_after,"binding_cut_live_before":cut_before,"binding_cut_live_after":cut_after,"carriers":carriers}
    record={"schema":RECORD_SCHEMA,"stage":STAGE,"target_sha256":target_sha256,"seed":seed,"source_index":source_index,
        "selection_seed":int(source["selection_seed"]),"original_physical_seed":int(source["original_physical_seed"]),"population_count":len(pop),
        "positive_count":sum(float(c["resource0_hereditary_modulation_gate"])>0 for c in pop),"negative_count":sum(float(c["resource0_hereditary_modulation_gate"])<0 for c in pop),"zero_count":sum(float(c["resource0_hereditary_modulation_gate"])==0 for c in pop),
        "probe_context":list(PROBE_CONTEXT),"probe_direct_outcome_samples":0,"recodings":recoding_data}
    record["gates"]=_gates_from_record(record,p);record["supported"]=all(record["gates"].values());record["record_sha256"]=_record_sha(record);return record

def _gates_from_record(record:dict[str,Any],p:Parameters)->dict[str,bool]:
    source_pref=True; weights_ok=True;cand_ok=True;bindcut_ok=True;carrier_ok=True;controls_ok=True;owner_ok=True;live_ok=True
    expected_effects={"a0_plus":[1.0,-1.0],"a1_plus":[-1.0,1.0]}
    source_margins={}
    for name in ("a0_plus","a1_plus"):
        r=record["recodings"][name]; w=[float(x) for x in r["semantic_weights"]]; exp=[p.shared_context_weight,p.shared_context_weight,*expected_effects[name]]
        weights_ok &= max(abs(w[i]-exp[i]) for i in range(4))<=p.learned_weight_abs_error_max
        vals=[float(x) for x in r["candidate_resource0"]]; cand_ok &= max(abs(vals[i]-expected_effects[name][i]) for i in range(2))<=p.candidate_abs_error_max
        cutv=[float(x) for x in r["binding_cut_candidate_resource0"]]; bindcut_ok &= abs(cutv[0]-cutv[1])<=p.cut_abs_max and max(abs(x) for x in cutv)<=p.cut_abs_max
        margins=[];flip=[];zero=[];bcut=[]
        for c in r["carriers"]:
            gate=float(c["carrier_gate"]); im=_margin(c["intact"]); fm=_margin(c["carrier_sign_flip"]); zm=_margin(c["all_zero"]); bm=_margin(c["prediction_binding_cut"])
            margins.append(im);flip.append(fm);zero.append(zm);bcut.append(bm)
            if abs(gate)<=p.cut_abs_max: carrier_ok &= abs(im)<=p.cut_abs_max
            else: carrier_ok &= np.sign(im)==np.sign(gate*(vals[0]-vals[1])) and np.sign(fm)==-np.sign(im)
            controls_ok &= abs(zm)<=p.cut_abs_max and abs(bm)<=p.cut_abs_max
            op=np.asarray(c["output_cut"]["action_potentials"],float); controls_ok &= np.max(np.abs(op))<=p.cut_abs_max
            ip=np.asarray(c["intact"]["action_potentials"],float); sp=np.asarray(c["port_swap"]["action_potentials"],float)
            controls_ok &= abs(sp[ACTION_A]-ip[ACTION_B])<=p.logit_abs_error_max and abs(sp[ACTION_B]-ip[ACTION_A])<=p.logit_abs_error_max
            pol=c["intact"]["policy"]; owner_ok &= np.max(np.abs(np.asarray(pol["subject_vm_logits"],float)-ip))<=p.logit_abs_error_max and np.count_nonzero(np.asarray(pol["genetic_logits"],float))==0 and np.count_nonzero(np.asarray(pol["knowledge_logits"],float))==0
        source_margins[name]=(float(np.mean(margins)),float(np.mean(flip)),float(np.mean(zero)),float(np.mean(bcut)))
        live_ok &= r["projection_live_before"]==r["projection_live_after"] and r["binding_cut_live_before"]==r["binding_cut_live_after"]
    a0=source_margins["a0_plus"];a1=source_margins["a1_plus"]
    source_pref &= a0[0]>=p.source_preference_margin_min and a1[0]<=-p.source_preference_margin_min and a0[1]<=-p.source_preference_margin_min and a1[1]>=p.source_preference_margin_min and all(abs(x)<=p.cut_abs_max for x in (a0[2],a0[3],a1[2],a1[3]))
    pop_indices=[int(c["population_index"]) for c in record["recodings"]["a0_plus"]["carriers"]]
    population_exact=pop_indices==list(range(int(record["population_count"]))) and len(record["recodings"]["a1_plus"]["carriers"])==int(record["population_count"])
    return {k:bool(v) for k,v in {
        "learned_prediction_weights":weights_ok,"heldout_candidate_accuracy":cand_ok,"prediction_binding_cut":bindcut_ok,"whole_population_exact":population_exact,
        "per_carrier_value_from_learned_prediction":carrier_ok,"reciprocal_source_preference":source_pref,"controls":controls_ok,"policy_owner_isolation":owner_ok,"prediction_live_state_exact":live_ok,"heldout_zero_direct_samples":int(record["probe_direct_outcome_samples"])==0}.items()}

def run_record(*,project:Path,seed:int,target:dict[str,Any])->dict[str,Any]:
    if int(seed) not in DEVELOPMENT_SEEDS: raise ValueError("PRED-SV1 seed is not frozen")
    idx=DEVELOPMENT_SEEDS.index(int(seed)); return _build_record(project=project,source_index=idx,seed=int(seed),target_sha256=target["canonical_sha256"])

def assemble(*,target:Path,input_root:Path,output:Path)->dict[str,Any]:
    doc=json.loads(target.read_text(encoding="utf-8"));p=Parameters(**doc["parameters"]);p.validate();records=[]
    for idx,seed in enumerate(doc["development_seeds"]):
        rec=json.loads((input_root/f"seed_{seed}.json").read_text(encoding="utf-8"));digest=rec.pop("record_sha256")
        if _record_sha(rec)!=digest: raise ValueError(f"PRED-SV1 record SHA mismatch for seed {seed}")
        rec["record_sha256"]=digest
        if rec["target_sha256"]!=doc["canonical_sha256"] or int(rec["source_index"])!=idx: raise ValueError("PRED-SV1 record identity mismatch")
        if _gates_from_record(rec,p)!=rec["gates"]: raise ValueError("PRED-SV1 gate recomputation mismatch")
        records.append(rec)
    report={"schema":REPORT_SCHEMA,"target_sha256":doc["canonical_sha256"],"record_count":len(records),"supported_sources":sum(bool(r["supported"]) for r in records),"required_sources":p.supported_source_min,"all_supported":all(bool(r["supported"]) for r in records),"sources":[{"seed":r["seed"],"source_index":r["source_index"],"population_count":r["population_count"],"supported":r["supported"],"record_sha256":r["record_sha256"]} for r in records]}
    report["report_sha256"]=_record_sha(report);_write_json(output,report);return report

def main()->None:
    import argparse
    pa=argparse.ArgumentParser();sub=pa.add_subparsers(dest="command",required=True)
    w=sub.add_parser("write-target");w.add_argument("--project",default=".");w.add_argument("--output",required=True)
    v=sub.add_parser("verify-target");v.add_argument("--project",default=".");v.add_argument("--target",required=True)
    a=pa.parse_args(); result=write_target(project=Path(a.project).resolve(),output=Path(a.output).resolve()) if a.command=="write-target" else verify_target(project=Path(a.project).resolve(),target=Path(a.target).resolve());print(json.dumps(result,ensure_ascii=False))
if __name__=="__main__":main()
