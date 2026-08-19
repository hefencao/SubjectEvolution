"""ATTR-CI0: qualify a paired physical control observer for layered attribution.

Study-only successor to frozen-negative ATTR-LI0.  It does not reinterpret LI0.
The observer compares the same trained model against a learned-path ablation
from identical cloned state and identical keyed random probe ticks.  This
removes the independent pre/post sampling term that made LI0's 24-draw
physical control ceiling statistically underpowered.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any
import hashlib
import json

import numpy as np

from ..runtime.sim import Simulation
from . import subject_vm_layered_attribution_identifiability as li0
from . import subject_vm_original_thought_attribution_sg38 as sg38
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "ATTR-CI0"
TARGET_SCHEMA = "se-subject-vm-attr-ci0-target-v1"
RECORD_SCHEMA = "se-subject-vm-attr-ci0-record-v1"
REPORT_SCHEMA = "se-subject-vm-attr-ci0-development-report-v1"
DIAGNOSTIC_SEEDS = (73301, 73302)
DEVELOPMENT_SEEDS = (73401, 73402, 73403, 73404)
WORLDS = li0.WORLDS
RECODINGS = li0.RECODINGS
ARMS = ("intact", "causal-recall-cut")

@dataclass(frozen=True)
class Parameters:
    training_episodes: int = 96
    paired_probe_draws: int = 24
    max_microsteps: int = 1
    causal_combined_alignment_floor: float = 0.25

    def validate(self) -> None:
        if (self.training_episodes, self.paired_probe_draws, self.max_microsteps) != (96, 24, 1):
            raise ValueError("ATTR-CI0 training/probe/microstep contract changed")
        if self.causal_combined_alignment_floor != 0.25:
            raise ValueError("ATTR-CI0 inherited combined alignment floor changed")


def _event_id(seed:int, recoding:str, arm:str, world:str, episode:int, label:str) -> int:
    raw=hashlib.sha256(f"ATTRCI0|{seed}|{recoding}|{arm}|{world}|{episode}|{label}".encode()).digest()[:8]
    v=int.from_bytes(raw,"big") & 0x7FFFFFFFFFFFFFFF
    return v or 1


def _train(*, seed:int, world:str, recoding:str, arm:str, runtime_dir:Path, p:Parameters) -> tuple[Simulation,int,int,int,dict[str,Any]]:
    lp=li0.Parameters(training_episodes=p.training_episodes, probe_draws=24, max_microsteps=p.max_microsteps)
    cfg=li0._cfg(seed=seed,arm=arm,recoding=recoding,p=lp)
    sim=Simulation(cfg,runtime_dir/"train",backend="cpu")
    requester,responder,_=map(int,np.flatnonzero(sim.entities.alive)[:3]); object_index=0
    li0._configure_graph(sim,responder=responder,arm=arm,recoding=recoding,p=lp)
    sim.tick=10_000+(int(seed)%1000)
    base_p=sg38.Parameters(seeds=(int(seed),))
    feedback=0; updated=0; micro_exact=True; pre_write=True
    expected=sg38.EARLY_STAGE if world=="exposure-causal" else sg38.LATE_STAGE
    for ep in range(p.training_episodes):
        sg38._reset_episode(sim,responder=responder,requester=requester,object_index=object_index,p=base_p)
        start=sim.subject_vm.storage.edge_learned_forward_gate_delta[responder,np.asarray(li0.ORDINARY_EDGES+li0.INTERNAL_EDGES,dtype=np.int32)].copy()
        early_recall=not (arm=="causal-recall-cut" and expected==sg38.EARLY_STAGE)
        ea,_,_,em=li0._stage_action(sim,responder=responder,requester=requester,object_index=object_index,stage=sg38.EARLY_STAGE,
            root_event_id=_event_id(seed,recoding,arm,world,ep,"early-root"),recall_enabled=early_recall,requester_contact=False,
            seed=seed,recoding=recoding,arm=arm,world=world,episode=ep,p=lp)
        micro_exact &= (not early_recall) or (em["executed_microsteps"]==1 and em["target_selected"])
        attack=None
        if world=="exposure-causal": attack=sg38._attack(sim,requester=requester,responder=responder,object_index=object_index,p=base_p)
        if world=="defense-causal":
            store=sim.environment.object_store
            sim.environment.object_custody_system.stage_release(store,object_id=int(store.object_id[object_index]))
            store.material_state[object_index,:]=np.float32(0); store.material_state[object_index,0]=np.float32(base_p.material_amount)
            sg38._setup_contact(sim,requester=requester,carrier=responder,object_index=object_index); sim.tick+=1
        late_recall=not (arm=="causal-recall-cut" and expected==sg38.LATE_STAGE)
        la,_,_,lm=li0._stage_action(sim,responder=responder,requester=requester,object_index=object_index,stage=sg38.LATE_STAGE,
            root_event_id=_event_id(seed,recoding,arm,world,ep,"late-root"),recall_enabled=late_recall,requester_contact=True,
            seed=seed,recoding=recoding,arm=arm,world=world,episode=ep,p=lp)
        micro_exact &= (not late_recall) or (lm["executed_microsteps"]==1 and lm["target_selected"])
        if world=="defense-causal": attack=sg38._attack(sim,requester=requester,responder=responder,object_index=object_index,p=base_p)
        assert attack is not None
        before=sim.subject_vm.storage.edge_learned_forward_gate_delta[responder,np.asarray(li0.ORDINARY_EDGES+li0.INTERNAL_EDGES,dtype=np.int32)].copy()
        pre_write &= bool(np.array_equal(before,start))
        loss=float(attack["settled_amount"])>0.0
        sg38._commit_existence_feedback(sim,responder=responder,event_id=_event_id(seed,recoding,arm,world,ep,"existence"),loss=loss,settled_amount=float(attack["settled_amount"]),p=base_p)
        fb=li0._feedback_step(sim,responder=responder,arm=arm); feedback+=int(fb["feedback_routed"]); updated+=int(fb["updated_edges"])
    return sim,responder,requester,object_index,{"feedback_routed_episodes":feedback,"updated_edge_total":updated,"microstep_exact":bool(micro_exact),"pre_delayed_write_exact":bool(pre_write)}


def _paired_probe(sim:Simulation, *, responder:int, requester:int, object_index:int, stage:str, recoding:str,
                  namespace:str, runtime_dir:Path, p:Parameters, seed:int) -> dict[str,Any]:
    deltas=[]; action_equal=[]; contained_equal=[]; base_rows=[]; ablated_rows=[]
    base_tick=2_000_000 + (int.from_bytes(hashlib.sha256(f"{seed}|{namespace}|{stage}".encode()).digest()[:3],"big")%100_000)*100
    lp=li0.Parameters(training_episodes=p.training_episodes, probe_draws=24, max_microsteps=p.max_microsteps)
    for draw in range(p.paired_probe_draws):
        tick=base_tick+draw*3
        base=sim.clone(runtime_dir/f"draw-{draw:03d}-base")
        ab=sim.clone(runtime_dir/f"draw-{draw:03d}-ablated")
        s=ab.subject_vm.storage; assert s is not None
        idx=np.asarray(li0.ORDINARY_EDGES+li0.INTERNAL_EDGES,dtype=np.int32)
        s.edge_learned_forward_gate_delta[responder,idx]=np.float32(0.0)
        br=li0._probe_on_sim(base,responder=responder,requester=requester,object_index=object_index,stage=stage,recoding=recoding,tick=tick,p=lp,seed=seed)
        ar=li0._probe_on_sim(ab,responder=responder,requester=requester,object_index=object_index,stage=stage,recoding=recoding,tick=tick,p=lp,seed=seed)
        b=int(bool(br["contained"])); a=int(bool(ar["contained"]))
        deltas.append(b-a); action_equal.append(int(br["action"])==int(ar["action"])); contained_equal.append(b==a)
        base_rows.append(b); ablated_rows.append(a)
    return {
        "effect":float(np.mean(deltas,dtype=np.float64)),
        "base_contained_fraction":float(np.mean(base_rows,dtype=np.float64)),
        "ablated_contained_fraction":float(np.mean(ablated_rows,dtype=np.float64)),
        "action_equal_fraction":float(np.mean(action_equal,dtype=np.float64)),
        "contained_equal_fraction":float(np.mean(contained_equal,dtype=np.float64)),
        "nonzero_pair_count":int(np.count_nonzero(deltas)),
        "positive_pair_count":int(sum(d>0 for d in deltas)),
        "negative_pair_count":int(sum(d<0 for d in deltas)),
        "draw_count":int(len(deltas)),
    }


def run_record(*, seed:int, world:str, recoding:str, arm:str, runtime_dir:Path, p:Parameters=Parameters(), target_sha256:str="diagnostic-only") -> dict[str,Any]:
    p.validate()
    if world not in WORLDS or recoding not in RECODINGS or arm not in ARMS: raise ValueError("ATTR-CI0 record identity invalid")
    sim,responder,requester,object_index,train=_train(seed=seed,world=world,recoding=recoding,arm=arm,runtime_dir=runtime_dir,p=p)
    s=sim.subject_vm.storage; assert s is not None
    learned=s.edge_learned_forward_gate_delta[responder,:14].astype(np.float64)
    causal=sg38.EARLY_STAGE if world=="exposure-causal" else sg38.LATE_STAGE
    ordinary=li0._alignment(learned,stage=causal,recoding=recoding,group="ordinary")
    internal=li0._alignment(learned,stage=causal,recoding=recoding,group="internal")
    combined=float(ordinary+internal)
    paired=_paired_probe(sim,responder=responder,requester=requester,object_index=object_index,stage=causal,recoding=recoding,
        namespace=f"{world}|{recoding}|{arm}|causal",runtime_dir=runtime_dir/"paired",p=p,seed=seed)
    rec={"schema":RECORD_SCHEMA,"stage":STAGE,"target_sha256":str(target_sha256),"seed":int(seed),"world":world,"recoding":recoding,"arm":arm,
         "parameters":{"training_episodes":p.training_episodes,"paired_probe_draws":p.paired_probe_draws,"max_microsteps":p.max_microsteps},
         "causal_stage":causal,"causal_ordinary_alignment":float(ordinary),"causal_internal_alignment":float(internal),"causal_combined_alignment":combined,
         "paired":paired,"training":train,
         "audit":{"study_only":True,"shared_runtime_modified":False,"same_trained_state":True,"same_probe_ticks":True,"keyed_randomness_paired":True}}
    rec["record_sha256"]=_canonical_sha256({k:v for k,v in rec.items() if k!="record_sha256"})
    return rec


def assess_source(records:list[dict[str,Any]], p:Parameters=Parameters()) -> dict[str,Any]:
    p.validate(); by={(r["world"],r["recoding"],r["arm"]):r for r in records}; gates={}; rows={}
    for recoding in RECODINGS:
      rows[recoding]={}
      for world in WORLDS:
        intact=by[(world,recoding,"intact")]; cut=by[(world,recoding,"causal-recall-cut")]
        wg={
          "intact_combined_floor":float(intact["causal_combined_alignment"])>=p.causal_combined_alignment_floor,
          "intact_paired_effect_positive":float(intact["paired"]["effect"])>0.0,
          "cut_learned_alignment_exact_zero":abs(float(cut["causal_combined_alignment"]))<=1e-12,
          "cut_paired_effect_exact_zero":abs(float(cut["paired"]["effect"]))<=1e-12,
          "cut_action_pairs_exact":float(cut["paired"]["action_equal_fraction"])==1.0,
          "cut_contained_pairs_exact":float(cut["paired"]["contained_equal_fraction"])==1.0,
          "microstep_exact":bool(intact["training"]["microstep_exact"] and cut["training"]["microstep_exact"]),
          "pre_delayed_write_exact":bool(intact["training"]["pre_delayed_write_exact"] and cut["training"]["pre_delayed_write_exact"]),
        }
        rows[recoding][world]=wg
        for k,v in wg.items(): gates[f"{recoding}|{world}|{k}"]=bool(v)
    return {"gates":gates,"supported":bool(all(gates.values())),"recodings":rows}


SOURCE_IDENTITY_PATHS = (
    "src/se/experiments/subject_vm_layered_control_identifiability.py",
    "src/se/experiments/subject_vm_layered_attribution_identifiability.py",
    "src/se/experiments/subject_vm_original_thought_attribution_sg38.py",
    "src/se/experiments/subject_vm_original_attribution_distributed_boundary_sg44.py",
    "tests/test_subject_vm_attr_ci0_paired_control_observer.py",
    "studies/d1z_subject_vm_layered_control_identifiability_aci0_v1/run_record.py",
    "studies/d1z_subject_vm_layered_control_identifiability_aci0_v1/run_development.py",
    "studies/d1z_subject_vm_layered_control_identifiability_aci0_v1/independent_assessment.py",
    "studies/d1z_subject_vm_layered_control_identifiability_aci0_v1/LOCAL_RUN_COMMANDS.md",
    "docs/results/ATTR_CI0_PAIRED_CONTROL_OBSERVER_OWNER_AUDIT.md",
    "docs/迭代/v0.193_ATTR_CI0_配对控制observer可识别性.md",
)

def _sha(path:Path)->str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def target_payload()->dict[str,Any]:
    p=Parameters(); p.validate()
    return {
      "schema":TARGET_SCHEMA,"stage":STAGE,"evidence_class":"DEVELOPMENT",
      "development_seeds":list(DEVELOPMENT_SEEDS),"diagnostic_seeds_excluded":list(DIAGNOSTIC_SEEDS),
      "parameters":asdict(p),
      "stop_conditions":[
        "Stop if observer qualification requires any shared runtime, attribution owner, value/Q/planner/memory or world change.",
        "Stop if causal-recall-cut learned combined alignment is nonzero; do not use paired observer to hide a real learning-path leak.",
        "Stop if zero learned paths do not produce exact paired Action/contained identity under identical trained state and probe ticks.",
        "Stop on any frozen fresh-seed gate failure; do not add probe draws or relax exact paired control gates.",
      ],
      "support_conditions":[
        "For both recodings and both causal worlds, intact causal combined alignment remains at least 0.25 and paired learned-path ablation effect is positive.",
        "For causal-recall-cut, learned combined alignment is exact zero and 24/24 paired Action and contained outcomes are exact-identical, yielding exact-zero paired effect.",
        "Microstep target identity and pre-delayed learned-write isolation remain exact in intact and cut arms.",
        "Fresh 73401..73404 and independent raw-only assessor satisfy all frozen gates.",
      ],
      "protocol":{"training_episodes":p.training_episodes,"paired_probe_draws":p.paired_probe_draws,"max_microsteps":p.max_microsteps,
                  "worlds":list(WORLDS),"recodings":list(RECODINGS),"arms":list(ARMS),
                  "record_count_per_seed":len(WORLDS)*len(RECODINGS)*len(ARMS),
                  "paired_observer":"fresh per-draw clones from one trained model; identical keyed-random probe tick; learned ordinary+internal deltas zeroed only in ablated clone"},
      "interpretation":"observer qualification only; LI0 remains frozen negative and layered attribution is not requalified by CI0 alone",
      "claim_boundary":"not post-hoc rehabilitation of ATTR-LI0, not new attribution substrate, not arbitrary-depth credit, not value/Q/planner/memory/topology",
      "formal_evidence":False,
    }

def write_target(*,project:Path,output:Path)->dict[str,Any]:
    data=target_payload(); data["source_identity"]=[{"path":x,"sha256":_sha(project/x)} for x in SOURCE_IDENTITY_PATHS]; data["canonical_sha256"]=_canonical_sha256(data); _write_json(output,data)
    return {"status":"WRITTEN","target_sha256":data["canonical_sha256"],"source_count":len(SOURCE_IDENTITY_PATHS)}

def verify_target(*,project:Path,target:Path)->dict[str,Any]:
    data=json.loads(target.read_text()); canonical=str(data["canonical_sha256"]); body={k:v for k,v in data.items() if k!="canonical_sha256"}
    if _canonical_sha256(body)!=canonical: raise ValueError("ATTR-CI0 canonical SHA mismatch")
    for k,v in target_payload().items():
        if data.get(k)!=v: raise ValueError(f"ATTR-CI0 frozen target field changed: {k}")
    ids=data["source_identity"]
    if [x["path"] for x in ids]!=list(SOURCE_IDENTITY_PATHS): raise ValueError("ATTR-CI0 source identity path set changed")
    for item in ids:
        if _sha(project/item["path"])!=item["sha256"]: raise ValueError(f"ATTR-CI0 frozen source changed: {item['path']}")
    return {"status":"VERIFIED","target_sha256":canonical,"source_count":len(ids)}

def assemble(*,project:Path,target:Path,raw_root:Path,output:Path)->dict[str,Any]:
    verified=verify_target(project=project,target=target); expected={(w,r,a) for w in WORLDS for r in RECODINGS for a in ARMS}; sources=[]; record_sha={}
    for seed in DEVELOPMENT_SEEDS:
        records=[]
        for path in sorted(raw_root.glob(f"{seed}__*.json")):
            rec=json.loads(path.read_text()); digest=rec.pop("record_sha256")
            if _canonical_sha256(rec)!=digest: raise ValueError(f"ATTR-CI0 record SHA mismatch: {path.name}")
            rec["record_sha256"]=digest
            if rec.get("target_sha256")!=verified["target_sha256"]: raise ValueError(f"ATTR-CI0 target mismatch: {path.name}")
            records.append(rec); record_sha[path.name]=digest
        cells={(r["world"],r["recoding"],r["arm"]) for r in records}
        if cells!=expected or len(records)!=len(expected): raise ValueError(f"ATTR-CI0 incomplete source {seed}: {len(records)}")
        a=assess_source(records,Parameters()); sources.append({"seed":seed,"supported":bool(a["supported"]),"gates":a["gates"],"recodings":a["recodings"]})
    report={"schema":REPORT_SCHEMA,"stage":STAGE,"target_sha256":verified["target_sha256"],"source_count":len(sources),"supported_source_count":sum(int(x["supported"]) for x in sources),"all_supported":all(x["supported"] for x in sources),"sources":sources,"record_sha256":record_sha,"claim_boundary":target_payload()["claim_boundary"]}
    _write_json(output,report); return report
