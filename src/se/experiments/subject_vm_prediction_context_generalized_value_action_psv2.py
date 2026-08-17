"""PRED-SV2 study-only nonzero-context generalized consequence -> selected value -> Action.

No shared runtime mechanism is added. Existing Action-conditioned prediction
filters action-tagged feature source nodes, allowing two fixed-topology linear
feature relations to be learned with ordinary prediction-error edge writes.
The zero-sample held-out nonzero context is then projected pre-sample and fed
through the already frozen SG-57 resource0 semantics and candidate-own route.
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
from . import subject_vm_prediction_learned_value_action_psv1 as psv1
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE="PRED-SV2"
TARGET_SCHEMA="se-subject-vm-pred-sv2-target-v1"
RECORD_SCHEMA="se-subject-vm-pred-sv2-record-v1"
REPORT_SCHEMA="se-subject-vm-pred-sv2-development-report-v1"
DEVELOPMENT_SEEDS=(69101,69102,69103,69104,69105,69106,69107,69108)
CONTEXTS=((-1.0,-1.0),(-1.0,1.0),(1.0,-1.0),(1.0,1.0))
ACTION_A=int(Action.REST); ACTION_B=int(Action.MOVE_RESOURCE); ACTIONS=(ACTION_A,ACTION_B)
RESOURCE0_FACT=pci0.RESOURCE0_FACT
CARRIER_FIXTURE=psv1.CARRIER_FIXTURE
BASE_CONFIG=psv1.BASE_CONFIG

@dataclass(frozen=True)
class Parameters:
    training_epochs:int=64
    feature_w0:float=0.75
    feature_w1:float=0.25
    output_gate:float=6.0
    learned_weight_abs_error_max:float=0.01
    candidate_abs_error_max:float=0.02
    cut_abs_max:float=1e-7
    logit_abs_error_max:float=1e-6
    source_preference_margin_min:float=0.1
    supported_source_min:int=8
    def validate(self)->None:
        if (self.training_epochs,self.feature_w0,self.feature_w1,self.output_gate)!=(64,0.75,0.25,6.0): raise ValueError("PRED-SV2 frozen constants changed")
        if (self.learned_weight_abs_error_max,self.candidate_abs_error_max,self.cut_abs_max,self.logit_abs_error_max)!=(0.01,0.02,1e-7,1e-6): raise ValueError("PRED-SV2 frozen tolerances changed")
        if self.source_preference_margin_min!=0.1 or self.supported_source_min!=8: raise ValueError("PRED-SV2 frozen support gate changed")

def _sha256_file(path:Path)->str: return hashlib.sha256(path.read_bytes()).hexdigest()
def _record_sha(payload:dict[str,Any])->str: return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
def _fixture(project:Path)->dict[str,Any]: return psv1._fixture(project)
def _source_manifest(project:Path)->list[dict[str,Any]]: return psv1._source_manifest(project)

def _coefficients(recoding:str)->dict[int,tuple[float,float]]:
    p=Parameters();p.validate()
    if recoding=="a0_basis": return {ACTION_A:(p.feature_w0,p.feature_w1),ACTION_B:(-p.feature_w0,-p.feature_w1)}
    if recoding=="a1_basis": return {ACTION_A:(-p.feature_w0,-p.feature_w1),ACTION_B:(p.feature_w0,p.feature_w1)}
    raise ValueError("unknown PRED-SV2 recoding")

def _relation(context,action:int,recoding:str)->float:
    w=_coefficients(recoding)[int(action)]; return float(w[0]*float(context[0])+w[1]*float(context[1]))

def _base_value(context)->float:
    p=Parameters(); return p.feature_w0*float(context[0])+p.feature_w1*float(context[1])

def target_payload(*,project:Path|None=None)->dict[str,Any]:
    p=Parameters();p.validate()
    return {
        "schema":TARGET_SCHEMA,"stage":STAGE,"evidence_class":"DEVELOPMENT",
        "development_seeds":list(DEVELOPMENT_SEEDS),
        "source_assignment":"development seed index maps one-to-one to frozen SG-57 source index 0..7; heldout_fold=source_index modulo 4",
        "carrier_fixture":CARRIER_FIXTURE,"carrier_fixture_sha256":None if project is None else _sha256_file(project/CARRIER_FIXTURE),
        "source_manifest":None if project is None else _source_manifest(project),
        "contexts":[list(x) for x in CONTEXTS],"heldout_rule":"source_index modulo 4","heldout_direct_outcome_samples_per_action":0,
        "mirror_context_rule":"negative of heldout context; used only as an in-model context-causality control and may be training-exposed",
        "actions":{"candidate_a":ACTION_A,"candidate_b":ACTION_B},
        "recodings":{"a0_basis":{"0":[0.75,0.25],"1":[-0.75,-0.25]},"a1_basis":{"0":[-0.75,-0.25],"1":[0.75,0.25]}},
        "parameters":asdict(p),
        "protocol":{
            "prediction_topology":"four ordinary feature source nodes: x1/x2 tagged A0 and x1/x2 tagged A1 by existing node_output_port identity; output gates zero; one terminal prediction node",
            "prediction_training":"for each recoding, ordinary sampled-Action activation -> commit_prediction -> ObjectiveEvent settlement on 3/4 corners for both Actions; candidate projection never used in training",
            "probe":"the assigned nonzero heldout corner receives zero direct outcome samples for both Actions; existing project_prediction_candidates only",
            "context_causality_control":"the same trained model is also probed at -heldout_context; candidate difference and source preference must reverse sign",
            "population_rule":"every final_population carrier from the assigned frozen SG-57 source exactly once and equal-weighted",
            "value_owner":"frozen hereditary resource0 modulation-gate sign only; magnitude not utility",
            "routing":"each learned candidate interpretation routes only to its own canonical Action coordinate",
            "controls":["reciprocal action-specific feature recoding","all learned action-feature edge cut","carrier-sign-flip","all-zero-carrier","output-cut","candidate-port-swap"],
            "policy":"existing ParametricPolicy with zero genetic strategy and no knowledge plan; SubjectVM residual only",
            "read_only":"heldout/mirror/cut candidate projection leaves trained prediction source exact-equal",
        },
        "stop_conditions":[
            "Stop if any shared SubjectVM/runtime/config/storage/checkpoint/policy/prediction mechanism must change.",
            "Stop if the held-out corner receives a direct outcome sample for either Action.",
            "Stop if action-specific feature generalization requires a lookup table, correct-Action label, winner/Q/utility scalar or topology mutation.",
            "Stop if learned action-feature edge cut fails to collapse held-out candidate difference and downstream preference.",
            "Stop if preferred Action does not change with held-out context sign under a fixed recoding or fails to swap under reciprocal recoding.",
            "Stop if any frozen SG-57 carrier is selected/dropped by sign, magnitude, fitness, lineage or outcome.",
            "Stop if carrier-sign-flip/all-zero/output-cut/port-swap controls fail or genetic/knowledge owners change.",
            "Even if positive, do not infer nonlinear/open-ended generalization, general value, optimal control, planning or TOPO-T0.",
        ],
        "support_conditions":[
            "Ordinary training on 3/4 corners for both Actions recovers four action-specific feature weights (+/-0.75,+/-0.25) within 0.01.",
            "At the held-out nonzero corner, pre-sample candidate resource0 values match the reciprocal action-specific linear relation within 0.02 with zero direct held-out samples for both Actions.",
            "For the same trained model, probing -heldout_context reverses candidate difference and whole-population preference sign.",
            "Across the four folds, source preference follows held-out learned candidate difference and reciprocal recoding swaps that identity.",
            "All learned action-feature edge cut collapses candidate difference and whole-population preference to <=1e-7.",
            "Every SG-57 final carrier is retained equal-weighted; nonzero carrier preference follows carrier sign times learned candidate difference; zero carrier ties.",
            "Carrier-sign-flip reverses source aggregate; all-zero/output-cut neutral; port-swap coordinate-only; policy owner isolation/live-state audit pass.",
            "All 8/8 frozen SG-57 sources satisfy the gates.",
        ],
        "a_e_competing_explanations":{
            "A_signal_exposure_insufficient":"three nonzero source corners observed for both Actions; heldout corner has zero direct outcomes for both Actions",
            "B_owner_missing":"fixed learned edges, Action-conditioned direct-edge filtering, candidate projection, frozen value semantics and candidate-own routing already exist",
            "C_value_system_absent":"only bounded frozen SG-57 resource0 sign is used; general value remains unqualified",
            "D_selection_pressure_insufficient":"no new selection; all frozen final carriers retained equal-weighted",
            "E_task_not_identifiable":"four folds, reciprocal action-specific relations, mirror context, learned-edge cut, carrier sign/zero, output cut/port swap and live-state audit separate generalization/value/route",
        },
        "claim_boundary":"bounded fixed-topology action-specific linear feature generalization -> frozen SG-57 resource0 selection-derived value -> context-dependent candidate-local Action preference only; no general value/context-general correctness, nonlinear/open-ended generalization, Q/planning, new selection or topology",
        "formal_evidence":False,
    }

SOURCE_IDENTITY_PATHS=(
    "src/se/subject_vm/prediction.py","src/se/subject_vm/runtime.py","src/se/policy.py",
    "src/se/experiments/subject_vm_prediction_candidate_interpretation_pci0.py",
    "src/se/experiments/subject_vm_prediction_selection_value_action_psv0.py",
    "src/se/experiments/subject_vm_prediction_learned_value_action_psv1.py",
    "src/se/experiments/subject_vm_prediction_context_generalized_value_action_psv2.py",
    "tests/test_subject_vm_prediction_context_generalized_value_action_experiment.py",
    "studies/d1z_subject_vm_prediction_context_generalized_value_action_psv2_v1/LOCAL_RUN_COMMANDS.md",
    "studies/d1z_subject_vm_prediction_context_generalized_value_action_psv2_v1/run_development.py",
    "studies/d1z_subject_vm_prediction_context_generalized_value_action_psv2_v1/independent_assessment.py",
    "studies/d1z_subject_vm_prediction_context_generalized_value_action_psv2_v1/owner_audit.json",
    "docs/迭代/v0.193_PRED_SV2_非零上下文泛化候选到选择来源价值行为.md",
    CARRIER_FIXTURE,BASE_CONFIG,
)

def write_target(*,project:Path,output:Path)->dict[str,Any]:
    payload=target_payload(project=project); payload["source_identity"]=[{"path":x,"sha256":_sha256_file(project/x)} for x in SOURCE_IDENTITY_PATHS]; payload["canonical_sha256"]=_canonical_sha256(payload); _write_json(output,payload); return {"status":"WRITTEN","target_sha256":payload["canonical_sha256"],"source_count":len(SOURCE_IDENTITY_PATHS)}

def verify_target(*,project:Path,target:Path)->dict[str,Any]:
    doc=json.loads(target.read_text(encoding="utf-8")); canonical=str(doc.get("canonical_sha256","")); body={k:v for k,v in doc.items() if k!="canonical_sha256"}
    if _canonical_sha256(body)!=canonical: raise ValueError("PRED-SV2 canonical SHA mismatch")
    expected=target_payload(project=project)
    for k,v in expected.items():
        if doc.get(k)!=v: raise ValueError(f"PRED-SV2 frozen target field changed: {k}")
    ids=doc.get("source_identity",[])
    if [x.get("path") for x in ids]!=list(SOURCE_IDENTITY_PATHS): raise ValueError("PRED-SV2 source identity path set changed")
    for x in ids:
        if _sha256_file(project/x["path"])!=x["sha256"]: raise ValueError(f"PRED-SV2 frozen source changed: {x['path']}")
    return {"status":"VERIFIED","target_sha256":canonical,"source_count":len(ids)}

def _runtime():
    runtime=pci0._runtime(); assert runtime.storage is not None; s=runtime.storage
    # Existing Action conditioning filters direct prediction ingress by source node_output_port.
    # Reuse the four already-existing source slots as action-tagged x1/x2 feature carriers.
    s.node_bias[0,:4]=np.float32(0.0)
    s.node_input_port[0,:4]=np.asarray([0,1,0,1],dtype=np.int16)
    s.node_input_gate[0,:4]=np.float32(1.0)
    s.node_output_port[0,:4]=np.asarray([ACTION_A,ACTION_A,ACTION_B,ACTION_B],dtype=np.int16)
    s.node_output_gate[0,:4]=np.float32(0.0)
    s.edge_source[0,:4]=np.asarray([0,1,2,3],dtype=np.int32)
    s.edge_target[0,:4]=np.int32(pci0.PREDICTION_NODE)
    s.edge_forward_gate[0,:4]=np.float32(0.0)
    s.edge_learned_forward_gate_delta[0,:4]=np.float32(0.0)
    s.validate_internal(); return runtime

def _train(*,seed:int,heldout_fold:int,recoding:str):
    p=Parameters();p.validate(); runtime=_runtime(); rng=np.random.default_rng(seed);tick=0;eid=1
    training=[(c,a) for i,c in enumerate(CONTEXTS) if i!=heldout_fold for a in ACTIONS]
    for _ in range(p.training_epochs):
        for idx in rng.permutation(len(training)).tolist():
            context,action=training[idx]; pci0._activate(runtime,context,tick=tick); runtime.commit_prediction(np.asarray([0],np.int32),tick=tick,sampled_actions=np.asarray([action],np.int16)); runtime.commit_objective_events(pci0._event(runtime,y=_relation(context,action,recoding),action=action,tick=tick+1,event_id=eid));tick+=2;eid+=1
    return runtime,tick

def _semantic_weights(runtime)->list[float]:
    assert runtime.storage is not None; return [float(x) for x in runtime.storage.edge_learned_forward_gate_delta[0,:4]]

def _project(runtime,context,*,tick:int,edge_cut:bool=False):
    source=runtime.clone() if edge_cut else runtime; assert source.storage is not None
    if edge_cut: source.storage.edge_learned_forward_gate_delta[0,:4]=np.float32(0.0)
    pci0._activate(source,context,tick=tick); before=pci0._raw_live_snapshot(source)
    mask=np.zeros((1,SUBJECT_VM_FEEDBACK_ACTION_WIDTH),bool);mask[0,ACTION_A]=True;mask[0,ACTION_B]=True
    batch=source.project_prediction_candidates(np.asarray([0],np.int32),tick=tick,action_mask=mask); after=pci0._raw_live_snapshot(source)
    vals=[float(batch.values[0,a,RESOURCE0_FACT]) for a in ACTIONS]; return batch,vals,before,after

def _margin(arm): return psv1._margin(arm)
def _carrier_arm(**kwargs): return psv1._carrier_arm(**kwargs)

def _build_record(*,project:Path,source_index:int,seed:int,target_sha256:str="SMOKE")->dict[str,Any]:
    p=Parameters();p.validate(); fixture=_fixture(project); source=fixture["sources"][source_index]; pop=source["final_population"]; fold=source_index%4; heldout=CONTEXTS[fold]; mirror=(-heldout[0],-heldout[1]); recoding_data={}; base_tick=4_000_000+seed*2000
    for ri,name in enumerate(("a0_basis","a1_basis")):
        runtime,tick=_train(seed=seed+ri*100000,heldout_fold=fold,recoding=name); weights=_semantic_weights(runtime); live_before=pci0._raw_live_snapshot(runtime)
        candidates,values,proj_before,proj_after=_project(runtime,heldout,tick=tick+100)
        mirror_candidates,mirror_values,mirror_before,mirror_after=_project(runtime,mirror,tick=tick+200)
        cut_candidates,cut_values,cut_before,cut_after=_project(runtime,heldout,tick=tick+300,edge_cut=True)
        live_after=pci0._raw_live_snapshot(runtime); carriers=[]
        for ci,c in enumerate(pop):
            gate=float(c["resource0_hereditary_modulation_gate"]); ct=base_tick+ri*200000+ci*30
            intact=_carrier_arm(gate=gate,candidates=candidates,seed=seed,tick=ct,output_gate=p.output_gate)
            mirror_arm=_carrier_arm(gate=gate,candidates=mirror_candidates,seed=seed,tick=ct+3,output_gate=p.output_gate)
            signflip=_carrier_arm(gate=-gate,candidates=candidates,seed=seed,tick=ct+6,output_gate=p.output_gate)
            zero=_carrier_arm(gate=0.0,candidates=candidates,seed=seed,tick=ct+9,output_gate=p.output_gate)
            outcut=_carrier_arm(gate=gate,candidates=candidates,seed=seed,tick=ct+12,output_gate=p.output_gate,cut=True)
            swap=_carrier_arm(gate=gate,candidates=candidates,seed=seed,tick=ct+15,output_gate=p.output_gate,swap_ports=True)
            edgecut=_carrier_arm(gate=gate,candidates=cut_candidates,seed=seed,tick=ct+18,output_gate=p.output_gate)
            carriers.append({"population_index":int(c["population_index"]),"entity_id":int(c["entity_id"]),"subject_id":int(c["lineage_subject_id"]),"carrier_gate":gate,"intact":intact,"mirror_context":mirror_arm,"carrier_sign_flip":signflip,"all_zero":zero,"output_cut":outcut,"port_swap":swap,"action_feature_edge_cut":edgecut})
        recoding_data[name]={"semantic_weights":weights,"heldout_candidate_resource0":values,"mirror_candidate_resource0":mirror_values,"edge_cut_candidate_resource0":cut_values,"prediction_live_before":live_before,"prediction_live_after":live_after,"heldout_projection_before":proj_before,"heldout_projection_after":proj_after,"mirror_projection_before":mirror_before,"mirror_projection_after":mirror_after,"edge_cut_projection_before":cut_before,"edge_cut_projection_after":cut_after,"carriers":carriers}
    record={"schema":RECORD_SCHEMA,"stage":STAGE,"target_sha256":target_sha256,"seed":seed,"source_index":source_index,"heldout_fold":fold,"heldout_context":list(heldout),"mirror_context":list(mirror),"heldout_base_value":_base_value(heldout),"heldout_direct_outcome_samples_per_action":0,"selection_seed":int(source["selection_seed"]),"original_physical_seed":int(source["original_physical_seed"]),"population_count":len(pop),"positive_count":sum(float(c["resource0_hereditary_modulation_gate"])>0 for c in pop),"negative_count":sum(float(c["resource0_hereditary_modulation_gate"])<0 for c in pop),"zero_count":sum(float(c["resource0_hereditary_modulation_gate"])==0 for c in pop),"recodings":recoding_data}
    record["gates"]=_gates_from_record(record,p);record["supported"]=all(record["gates"].values());record["record_sha256"]=_record_sha(record);return record

def _gates_from_record(record:dict[str,Any],p:Parameters)->dict[str,bool]:
    weights_ok=cand_ok=mirror_ok=cut_ok=carrier_ok=controls_ok=owner_ok=live_ok=True; source_margins={}
    heldout=tuple(float(x) for x in record["heldout_context"]); mirror=tuple(float(x) for x in record["mirror_context"])
    for name in ("a0_basis","a1_basis"):
        r=record["recodings"][name]; coeff=_coefficients(name); expected=[*coeff[ACTION_A],*coeff[ACTION_B]]; w=[float(x) for x in r["semantic_weights"]]; weights_ok &= max(abs(w[i]-expected[i]) for i in range(4))<=p.learned_weight_abs_error_max
        vals=[float(x) for x in r["heldout_candidate_resource0"]]; expvals=[_relation(heldout,a,name) for a in ACTIONS]; cand_ok &= max(abs(vals[i]-expvals[i]) for i in range(2))<=p.candidate_abs_error_max
        mvals=[float(x) for x in r["mirror_candidate_resource0"]]; expm=[_relation(mirror,a,name) for a in ACTIONS]; mirror_ok &= max(abs(mvals[i]-expm[i]) for i in range(2))<=p.candidate_abs_error_max and np.sign(mvals[0]-mvals[1])==-np.sign(vals[0]-vals[1])
        cutv=[float(x) for x in r["edge_cut_candidate_resource0"]]; cut_ok &= max(abs(x) for x in cutv)<=p.cut_abs_max and abs(cutv[0]-cutv[1])<=p.cut_abs_max
        hm=[];mm=[];fm=[];zm=[];cm=[]
        for c in r["carriers"]:
            gate=float(c["carrier_gate"]); im=_margin(c["intact"]); mir=_margin(c["mirror_context"]); flip=_margin(c["carrier_sign_flip"]); zero=_margin(c["all_zero"]); cutm=_margin(c["action_feature_edge_cut"]); hm.append(im);mm.append(mir);fm.append(flip);zm.append(zero);cm.append(cutm)
            if abs(gate)<=p.cut_abs_max: carrier_ok &= abs(im)<=p.cut_abs_max and abs(mir)<=p.cut_abs_max
            else:
                carrier_ok &= np.sign(im)==np.sign(gate*(vals[0]-vals[1])) and np.sign(mir)==np.sign(gate*(mvals[0]-mvals[1])) and np.sign(mir)==-np.sign(im) and np.sign(flip)==-np.sign(im)
            controls_ok &= abs(zero)<=p.cut_abs_max and abs(cutm)<=p.cut_abs_max
            op=np.asarray(c["output_cut"]["action_potentials"],float); controls_ok &= np.max(np.abs(op))<=p.cut_abs_max
            ip=np.asarray(c["intact"]["action_potentials"],float); sp=np.asarray(c["port_swap"]["action_potentials"],float); controls_ok &= abs(sp[ACTION_A]-ip[ACTION_B])<=p.logit_abs_error_max and abs(sp[ACTION_B]-ip[ACTION_A])<=p.logit_abs_error_max
            pol=c["intact"]["policy"]; owner_ok &= np.max(np.abs(np.asarray(pol["subject_vm_logits"],float)-ip))<=p.logit_abs_error_max and np.count_nonzero(np.asarray(pol["genetic_logits"],float))==0 and np.count_nonzero(np.asarray(pol["knowledge_logits"],float))==0
        source_margins[name]=(float(np.mean(hm)),float(np.mean(mm)),float(np.mean(fm)),float(np.mean(zm)),float(np.mean(cm)))
        live_ok &= r["heldout_projection_before"]==r["heldout_projection_after"] and r["mirror_projection_before"]==r["mirror_projection_after"] and r["edge_cut_projection_before"]==r["edge_cut_projection_after"]
    a0=source_margins["a0_basis"];a1=source_margins["a1_basis"]; base=float(record["heldout_base_value"])
    expected_sign=1 if base>0 else -1
    source_pref=abs(a0[0])>=p.source_preference_margin_min and abs(a1[0])>=p.source_preference_margin_min and np.sign(a0[0])==expected_sign and np.sign(a1[0])==-expected_sign and np.sign(a0[1])==-np.sign(a0[0]) and np.sign(a1[1])==-np.sign(a1[0]) and np.sign(a0[2])==-np.sign(a0[0]) and np.sign(a1[2])==-np.sign(a1[0]) and all(abs(x)<=p.cut_abs_max for x in (a0[3],a0[4],a1[3],a1[4]))
    pop_indices=[int(c["population_index"]) for c in record["recodings"]["a0_basis"]["carriers"]]; population_exact=pop_indices==list(range(int(record["population_count"]))) and len(record["recodings"]["a1_basis"]["carriers"])==int(record["population_count"])
    return {k:bool(v) for k,v in {"learned_action_specific_feature_weights":weights_ok,"heldout_nonzero_candidate_accuracy":cand_ok,"mirror_context_causality":mirror_ok,"action_feature_edge_cut":cut_ok,"whole_population_exact":population_exact,"per_carrier_context_value_behavior":carrier_ok,"source_context_dependent_reciprocal_preference":source_pref,"controls":controls_ok,"policy_owner_isolation":owner_ok,"prediction_projection_read_only":live_ok,"heldout_zero_direct_samples":int(record["heldout_direct_outcome_samples_per_action"])==0}.items()}

def run_record(*,project:Path,seed:int,target:dict[str,Any])->dict[str,Any]:
    if int(seed) not in DEVELOPMENT_SEEDS: raise ValueError("PRED-SV2 seed is not frozen")
    idx=DEVELOPMENT_SEEDS.index(int(seed)); return _build_record(project=project,source_index=idx,seed=int(seed),target_sha256=target["canonical_sha256"])

def assemble(*,target:Path,input_root:Path,output:Path)->dict[str,Any]:
    doc=json.loads(target.read_text(encoding="utf-8"));p=Parameters(**doc["parameters"]);p.validate();records=[]
    for idx,seed in enumerate(doc["development_seeds"]):
        rec=json.loads((input_root/f"seed_{seed}.json").read_text(encoding="utf-8"));digest=rec.pop("record_sha256")
        if _record_sha(rec)!=digest: raise ValueError(f"PRED-SV2 record SHA mismatch for seed {seed}")
        rec["record_sha256"]=digest
        if rec["target_sha256"]!=doc["canonical_sha256"] or int(rec["source_index"])!=idx or int(rec["heldout_fold"])!=idx%4: raise ValueError("PRED-SV2 record identity mismatch")
        if _gates_from_record(rec,p)!=rec["gates"]: raise ValueError("PRED-SV2 gate recomputation mismatch")
        records.append(rec)
    report={"schema":REPORT_SCHEMA,"target_sha256":doc["canonical_sha256"],"record_count":len(records),"supported_sources":sum(bool(r["supported"]) for r in records),"required_sources":p.supported_source_min,"all_supported":all(bool(r["supported"]) for r in records),"sources":[{"seed":r["seed"],"source_index":r["source_index"],"heldout_fold":r["heldout_fold"],"heldout_context":r["heldout_context"],"heldout_base_value":r["heldout_base_value"],"population_count":r["population_count"],"supported":r["supported"],"record_sha256":r["record_sha256"]} for r in records]};report["report_sha256"]=_record_sha(report);_write_json(output,report);return report

def main()->None:
    import argparse
    pa=argparse.ArgumentParser();sub=pa.add_subparsers(dest="command",required=True);w=sub.add_parser("write-target");w.add_argument("--project",default=".");w.add_argument("--output",required=True);v=sub.add_parser("verify-target");v.add_argument("--project",default=".");v.add_argument("--target",required=True);a=pa.parse_args();result=write_target(project=Path(a.project).resolve(),output=Path(a.output).resolve()) if a.command=="write-target" else verify_target(project=Path(a.project).resolve(),target=Path(a.target).resolve());print(json.dumps(result,ensure_ascii=False))
if __name__=="__main__": main()
