"""ATTR-LQ0: layered attribution requalification with paired physical controls.

Study-only successor to frozen-negative ATTR-LI0 and supported ATTR-CI0.
LI0 remains negative under its frozen observer.  LQ0 asks a new question:
whether combined early/late distributed attribution and its learned-path physical
contribution reweight with robbery causal structure when control isolation is
measured with CI0's same-trained-state/same-keyed-randomness paired observer.
Ordinary/internal signed subdepth contributions are observer outputs only.
"""
from __future__ import annotations
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any
import hashlib, json
import numpy as np

from ..policy import Action
from ..runtime.sim import Simulation
from . import subject_vm_layered_attribution_identifiability as li0
from . import subject_vm_layered_control_identifiability as ci0
from . import subject_vm_original_thought_attribution_sg38 as sg38
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE="ATTR-LQ0"
TARGET_SCHEMA="se-subject-vm-attr-lq0-target-v1"
RECORD_SCHEMA="se-subject-vm-attr-lq0-record-v1"
REPORT_SCHEMA="se-subject-vm-attr-lq0-development-report-v1"
DIAGNOSTIC_SEEDS=(73501,73502)
DEVELOPMENT_SEEDS=(73601,73602,73603,73604,73605,73606,73607,73608)
WORLDS=li0.WORLDS; RECODINGS=li0.RECODINGS; ARMS=li0.ARMS
REQUIRED_SUPPORTED_SOURCES=7

@dataclass(frozen=True)
class Parameters:
    training_episodes:int=96
    paired_probe_draws:int=24
    max_microsteps:int=1
    causal_combined_alignment_floor:float=0.25
    pair_action_fraction_floor:float=0.98
    def validate(self)->None:
        if (self.training_episodes,self.paired_probe_draws,self.max_microsteps)!=(96,24,1):
            raise ValueError("ATTR-LQ0 experience/probe/microstep contract changed")
        if (self.causal_combined_alignment_floor,self.pair_action_fraction_floor)!=(0.25,0.98):
            raise ValueError("ATTR-LQ0 inherited SG-44 criteria changed")

def _event_id(seed:int, recoding:str, arm:str, world:str, episode:int, label:str)->int:
    raw=hashlib.sha256(f"ATTRLQ0|{seed}|{recoding}|{arm}|{world}|{episode}|{label}".encode()).digest()[:8]
    v=int.from_bytes(raw,"big") & 0x7FFFFFFFFFFFFFFF
    return v or 1

def _train(*,seed:int,world:str,recoding:str,arm:str,runtime_dir:Path,p:Parameters):
    lp=li0.Parameters(training_episodes=p.training_episodes,probe_draws=24,max_microsteps=p.max_microsteps)
    cfg=li0._cfg(seed=seed,arm=arm,recoding=recoding,p=lp)
    sim=Simulation(cfg,runtime_dir/"train",backend="cpu")
    requester,responder,_=map(int,np.flatnonzero(sim.entities.alive)[:3]); object_index=0
    li0._configure_graph(sim,responder=responder,arm=arm,recoding=recoding,p=lp)
    sim.tick=10_000+(int(seed)%1000)
    base_p=sg38.Parameters(seeds=(int(seed),))
    pair_actions=0; total_actions=0; feedback=0; updated=0; micro_exact=True; pre_write=True
    expected=sg38.EARLY_STAGE if world=="exposure-causal" else sg38.LATE_STAGE
    for ep in range(p.training_episodes):
        sg38._reset_episode(sim,responder=responder,requester=requester,object_index=object_index,p=base_p)
        start=sim.subject_vm.storage.edge_learned_forward_gate_delta[responder,np.asarray(li0.ORDINARY_EDGES+li0.INTERNAL_EDGES,dtype=np.int32)].copy()
        causal_cut=arm=="causal-recall-cut"; other_cut=arm=="noncausal-recall-cut"
        early_recall=not ((causal_cut and expected==sg38.EARLY_STAGE) or (other_cut and expected!=sg38.EARLY_STAGE))
        ea,_,_,em=li0._stage_action(sim,responder=responder,requester=requester,object_index=object_index,stage=sg38.EARLY_STAGE,
            root_event_id=_event_id(seed,recoding,arm,world,ep,"early-root"),recall_enabled=early_recall,requester_contact=False,
            seed=seed,recoding=recoding,arm=arm,world=world,episode=ep,p=lp)
        pair_actions+=int(ea in (int(Action.REST),int(Action.SIGNAL))); total_actions+=1
        micro_exact &= (not early_recall) or (em["executed_microsteps"]==1 and em["target_selected"] and em["internal_feedback_plasticity_steps"]==0)
        attack=None
        if world=="exposure-causal": attack=sg38._attack(sim,requester=requester,responder=responder,object_index=object_index,p=base_p)
        if world=="defense-causal":
            store=sim.environment.object_store; sim.environment.object_custody_system.stage_release(store,object_id=int(store.object_id[object_index]))
            store.material_state[object_index,:]=np.float32(0); store.material_state[object_index,0]=np.float32(base_p.material_amount)
            sg38._setup_contact(sim,requester=requester,carrier=responder,object_index=object_index); sim.tick+=1
        late_recall=not ((causal_cut and expected==sg38.LATE_STAGE) or (other_cut and expected!=sg38.LATE_STAGE))
        la,_,_,lm=li0._stage_action(sim,responder=responder,requester=requester,object_index=object_index,stage=sg38.LATE_STAGE,
            root_event_id=_event_id(seed,recoding,arm,world,ep,"late-root"),recall_enabled=late_recall,requester_contact=True,
            seed=seed,recoding=recoding,arm=arm,world=world,episode=ep,p=lp)
        pair_actions+=int(la in (int(Action.REST),int(Action.SIGNAL))); total_actions+=1
        micro_exact &= (not late_recall) or (lm["executed_microsteps"]==1 and lm["target_selected"] and lm["internal_feedback_plasticity_steps"]==0)
        if world=="defense-causal": attack=sg38._attack(sim,requester=requester,responder=responder,object_index=object_index,p=base_p)
        assert attack is not None
        before=sim.subject_vm.storage.edge_learned_forward_gate_delta[responder,np.asarray(li0.ORDINARY_EDGES+li0.INTERNAL_EDGES,dtype=np.int32)].copy()
        pre_write &= bool(np.array_equal(before,start))
        loss=float(attack["settled_amount"])>0.0
        sg38._commit_existence_feedback(sim,responder=responder,event_id=_event_id(seed,recoding,arm,world,ep,"existence"),loss=loss,settled_amount=float(attack["settled_amount"]),p=base_p)
        fb=li0._feedback_step(sim,responder=responder,arm=arm); feedback+=int(fb["feedback_routed"]); updated+=int(fb["updated_edges"])
    return sim,responder,requester,object_index,{"feedback_routed_episodes":feedback,"updated_edge_total":updated,
        "microstep_exact":bool(micro_exact),"pre_delayed_write_exact":bool(pre_write),"pair_action_fraction":float(pair_actions/max(total_actions,1))}

def _paired(sim:Simulation,*,responder:int,requester:int,object_index:int,stage:str,recoding:str,namespace:str,runtime_dir:Path,p:Parameters,seed:int):
    cp=ci0.Parameters(training_episodes=p.training_episodes,paired_probe_draws=p.paired_probe_draws,max_microsteps=p.max_microsteps)
    return ci0._paired_probe(sim,responder=responder,requester=requester,object_index=object_index,stage=stage,recoding=recoding,
        namespace=namespace,runtime_dir=runtime_dir,p=cp,seed=seed)

def run_record(*,seed:int,world:str,recoding:str,arm:str,runtime_dir:Path,p:Parameters=Parameters(),target_sha256:str="diagnostic-only")->dict[str,Any]:
    p.validate()
    if world not in WORLDS or recoding not in RECODINGS or arm not in ARMS: raise ValueError("ATTR-LQ0 record identity invalid")
    sim,responder,requester,obj,training=_train(seed=seed,world=world,recoding=recoding,arm=arm,runtime_dir=runtime_dir,p=p)
    s=sim.subject_vm.storage; assert s is not None
    learned=s.edge_learned_forward_gate_delta[responder,:14].astype(np.float64)
    ordinary={stage:li0._alignment(learned,stage=stage,recoding=recoding,group="ordinary") for stage in li0.WORLDS_TO_STAGES}
    internal={stage:li0._alignment(learned,stage=stage,recoding=recoding,group="internal") for stage in li0.WORLDS_TO_STAGES}
    combined={stage:ordinary[stage]+internal[stage] for stage in li0.WORLDS_TO_STAGES}
    paired={stage:_paired(sim,responder=responder,requester=requester,object_index=obj,stage=stage,recoding=recoding,
        namespace=f"{world}|{recoding}|{arm}|{stage}",runtime_dir=runtime_dir/"paired",p=p,seed=seed) for stage in li0.WORLDS_TO_STAGES}
    causal=sg38.EARLY_STAGE if world=="exposure-causal" else sg38.LATE_STAGE; other=sg38.LATE_STAGE if causal==sg38.EARLY_STAGE else sg38.EARLY_STAGE
    rec={"schema":RECORD_SCHEMA,"stage":STAGE,"target_sha256":str(target_sha256),"seed":int(seed),"world":world,"recoding":recoding,"arm":arm,
         "parameters":asdict(p),"causal_stage":causal,"noncausal_stage":other,
         "ordinary_alignment":ordinary,"internal_alignment":internal,"combined_alignment":combined,
         "causal_ordinary_alignment":ordinary[causal],"causal_internal_alignment":internal[causal],"causal_combined_alignment":combined[causal],
         "paired":paired,"causal_paired_effect":float(paired[causal]["effect"]),"training":training,
         "audit":{"study_only":True,"shared_runtime_modified":False,"paired_observer":"ATTR-CI0 qualified common-random-number learned-path ablation","li0_negative_preserved":True}}
    rec["record_sha256"]=_canonical_sha256({k:v for k,v in rec.items() if k!="record_sha256"}); return rec

def assess_source(records:list[dict[str,Any]],p:Parameters=Parameters())->dict[str,Any]:
    p.validate(); by={(r["world"],r["recoding"],r["arm"]):r for r in records}; gates={}; rr={}
    for recoding in RECODINGS:
        intact={w:by[(w,recoding,"intact")] for w in WORLDS}; wr={}
        for world in WORLDS:
            r=intact[world]; causal=r["causal_stage"]; c={a:by[(world,recoding,a)] for a in ARMS if a!="intact"}
            cut=c["causal-recall-cut"]; other=c["noncausal-recall-cut"]; iv=c["internal-eligibility-cut"]; zv=c["zero-value"]; wc=c["plasticity-write-cut"]
            wg={
              "microstep_exact":bool(r["training"]["microstep_exact"]),
              "pre_delayed_write_exact":bool(r["training"]["pre_delayed_write_exact"]),
              "pair_action_exposure":float(r["training"]["pair_action_fraction"])>=p.pair_action_fraction_floor,
              "causal_combined_floor":float(r["causal_combined_alignment"])>=p.causal_combined_alignment_floor,
              "causal_paired_effect_positive":float(r["paired"][causal]["effect"])>0.0,
              "causal_recall_cut_learned_zero":abs(float(cut["causal_combined_alignment"]))<=1e-12,
              "causal_recall_cut_paired_zero":abs(float(cut["paired"][causal]["effect"]))<=1e-12 and float(cut["paired"][causal]["action_equal_fraction"])==1.0 and float(cut["paired"][causal]["contained_equal_fraction"])==1.0,
              "other_stage_cut_preserves":float(other["causal_combined_alignment"])>=p.causal_combined_alignment_floor and float(other["paired"][causal]["effect"])>0.0,
              "zero_value_collapses":abs(float(zv["causal_combined_alignment"]))<=1e-12 and abs(float(zv["paired"][causal]["effect"]))<=1e-12,
              "write_cut_collapses":abs(float(wc["causal_combined_alignment"]))<=1e-12 and abs(float(wc["paired"][causal]["effect"]))<=1e-12,
              "internal_cut_isolates_internal":abs(float(iv["causal_internal_alignment"]))<=1e-12 and abs(float(iv["causal_ordinary_alignment"]))>0.0,
            }
            wr[world]=wg
            for k,v in wg.items(): gates[f"{recoding}|{world}|{k}"]=bool(v)
        ex=intact["exposure-causal"]; de=intact["defense-causal"]
        combined_reweight=float(ex["combined_alignment"][sg38.EARLY_STAGE]-de["combined_alignment"][sg38.EARLY_STAGE] + de["combined_alignment"][sg38.LATE_STAGE]-ex["combined_alignment"][sg38.LATE_STAGE])
        paired_reweight=float(ex["paired"][sg38.EARLY_STAGE]["effect"]-de["paired"][sg38.EARLY_STAGE]["effect"] + de["paired"][sg38.LATE_STAGE]["effect"]-ex["paired"][sg38.LATE_STAGE]["effect"])
        gates[f"{recoding}|combined_reweight_positive"]=combined_reweight>0.0
        gates[f"{recoding}|paired_physical_reweight_positive"]=paired_reweight>0.0
        rr[recoding]={"world_gates":wr,"combined_reweight":combined_reweight,"paired_physical_reweight":paired_reweight,
            "ordinary_reweight":float(ex["ordinary_alignment"][sg38.EARLY_STAGE]-de["ordinary_alignment"][sg38.EARLY_STAGE] + de["ordinary_alignment"][sg38.LATE_STAGE]-ex["ordinary_alignment"][sg38.LATE_STAGE]),
            "internal_reweight":float(ex["internal_alignment"][sg38.EARLY_STAGE]-de["internal_alignment"][sg38.EARLY_STAGE] + de["internal_alignment"][sg38.LATE_STAGE]-ex["internal_alignment"][sg38.LATE_STAGE])}
    return {"gates":gates,"supported":bool(all(gates.values())),"recodings":rr}

def _sha(path:Path)->str: return hashlib.sha256(path.read_bytes()).hexdigest()
SOURCE_IDENTITY_PATHS=(
 "src/se/experiments/subject_vm_layered_attribution_qualification.py",
 "src/se/experiments/subject_vm_layered_attribution_identifiability.py",
 "src/se/experiments/subject_vm_layered_control_identifiability.py",
 "src/se/experiments/subject_vm_original_thought_attribution_sg38.py",
 "src/se/experiments/subject_vm_original_attribution_distributed_boundary_sg44.py",
 "tests/test_subject_vm_attr_lq0_layered_qualification.py",
 "studies/d1z_subject_vm_layered_attribution_qualification_alq0_v1/run_record.py",
 "studies/d1z_subject_vm_layered_attribution_qualification_alq0_v1/run_development.py",
 "studies/d1z_subject_vm_layered_attribution_qualification_alq0_v1/independent_assessment.py",
 "studies/d1z_subject_vm_layered_attribution_qualification_alq0_v1/LOCAL_RUN_COMMANDS.md",
 "docs/results/ATTR_LQ0_LAYERED_ATTRIBUTION_QUALIFICATION_OWNER_AUDIT.md",
 "docs/迭代/v0.193_ATTR_LQ0_分层归因配对observer再资格化.md",
)
def target_payload()->dict[str,Any]:
    p=Parameters(); p.validate()
    return {"schema":TARGET_SCHEMA,"stage":STAGE,"evidence_class":"DEVELOPMENT","development_seeds":list(DEVELOPMENT_SEEDS),"diagnostic_seeds_excluded":list(DIAGNOSTIC_SEEDS),"parameters":asdict(p),
      "required_supported_sources":REQUIRED_SUPPORTED_SOURCES,
      "stop_conditions":[
        "Stop if LQ0 requires shared runtime/attribution owner/value/Q/planner/memory/world changes.",
        "Stop if any learned-path control leak is hidden by paired physical observer; learned alignment gates remain exact.",
        "Stop on frozen cell-gate failure; do not lower the 0.25 combined floor or add ordinary/internal sign gates.",
        "Stop if fewer than 7 of 8 fresh sources qualify; do not add episodes or change probe draws after freeze."],
      "support_conditions":[
        "Within each qualified source, both recodings/worlds satisfy combined>=0.25, positive paired causal learned-path effect, and exact paired recall/value/write controls.",
        "Combined early/late attribution and paired physical learned-path effect reweight in the causal-world direction for both recodings.",
        "Internal eligibility cut removes internal learned alignment while ordinary credit remains; subdepth sign is observer-only.",
        "At least 7 of 8 fresh 73601..73608 sources qualify and independent raw-only assessor reproduces the result."],
      "protocol":{"training_episodes":96,"paired_probe_draws":24,"max_microsteps":1,"worlds":list(WORLDS),"recodings":list(RECODINGS),"arms":list(ARMS),"record_count_per_seed":24,"source_aggregation":"SG-44-compatible: require >=7/8 qualified fresh sources"},
      "interpretation":"new requalification only; ATTR-LI0 0/4 remains frozen negative; CI0 paired observer replaces only the statistically insufficient independent physical cut observer",
      "claim_boundary":"combined early/late distributed attribution and causal learned-path behavior only; no per-subdepth same-sign claim, selected-locus owner, value/Q/planner/memory/topology", "formal_evidence":False}
def write_target(*,project:Path,output:Path)->dict[str,Any]:
    d=target_payload(); d["source_identity"]=[{"path":x,"sha256":_sha(project/x)} for x in SOURCE_IDENTITY_PATHS]; d["canonical_sha256"]=_canonical_sha256(d); _write_json(output,d); return {"status":"WRITTEN","target_sha256":d["canonical_sha256"],"source_count":len(SOURCE_IDENTITY_PATHS)}
def verify_target(*,project:Path,target:Path)->dict[str,Any]:
    d=json.loads(target.read_text()); c=str(d["canonical_sha256"]); body={k:v for k,v in d.items() if k!="canonical_sha256"}
    if _canonical_sha256(body)!=c: raise ValueError("ATTR-LQ0 canonical SHA mismatch")
    for k,v in target_payload().items():
        if d.get(k)!=v: raise ValueError(f"ATTR-LQ0 frozen target field changed: {k}")
    ids=d["source_identity"]
    if [x["path"] for x in ids]!=list(SOURCE_IDENTITY_PATHS): raise ValueError("ATTR-LQ0 source identity path set changed")
    for item in ids:
        if _sha(project/item["path"])!=item["sha256"]: raise ValueError(f"ATTR-LQ0 frozen source changed: {item['path']}")
    return {"status":"VERIFIED","target_sha256":c,"source_count":len(ids)}
def assemble(*,project:Path,target:Path,raw_root:Path,output:Path)->dict[str,Any]:
    v=verify_target(project=project,target=target); expected={(w,r,a) for w in WORLDS for r in RECODINGS for a in ARMS}; sources=[]; hashes={}
    for seed in DEVELOPMENT_SEEDS:
        rows=[]
        for path in sorted(raw_root.glob(f"{seed}__*.json")):
            rec=json.loads(path.read_text()); digest=rec.pop("record_sha256")
            if _canonical_sha256(rec)!=digest: raise ValueError(f"ATTR-LQ0 record SHA mismatch: {path.name}")
            rec["record_sha256"]=digest
            if rec.get("target_sha256")!=v["target_sha256"]: raise ValueError(f"ATTR-LQ0 target mismatch: {path.name}")
            rows.append(rec); hashes[path.name]=digest
        if {(r["world"],r["recoding"],r["arm"]) for r in rows}!=expected or len(rows)!=len(expected): raise ValueError(f"ATTR-LQ0 incomplete source {seed}: {len(rows)}")
        a=assess_source(rows,Parameters()); sources.append({"seed":seed,"supported":bool(a["supported"]),"gates":a["gates"],"recodings":a["recodings"]})
    n=sum(int(s["supported"]) for s in sources); supported=n>=REQUIRED_SUPPORTED_SOURCES
    report={"schema":REPORT_SCHEMA,"stage":STAGE,"target_sha256":v["target_sha256"],"source_count":len(sources),"required_supported_sources":REQUIRED_SUPPORTED_SOURCES,"supported_source_count":n,"supported":supported,"sources":sources,"record_sha256":hashes,"claim_boundary":target_payload()["claim_boundary"]}
    _write_json(output,report); return report
