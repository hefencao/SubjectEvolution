"""SG-20 controlled joint-value mutation-load stability diagnostic.

SG-19 had adequate second-locus exposure but did not qualify joint-positive
selection.  This study does not change the mutation rate.  Instead it starts
with an already joint-positive value readout and asks whether the exact
SG-14/19 every-birth modulation-gate mutation regime destabilizes that state.
The frozen SG-18 context/opportunity and lifetime learner are reused unchanged.
"""
from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any
import argparse, json, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

from .subject_vm_denovo_context_joint_value_formation_sg19 import (
    Parameters, _configured, _configure_graph, _gate_vector, EPS,
)
from .subject_vm_context_conditioned_joint_opportunity_sg18 import (
    ACQ_EDGE, REP_EDGE, _apply_opportunities,
)
from .subject_vm_de_novo_static_value_selection_g3 import _alive_rows, _row_by_entity_id
from ..runtime.sim import Simulation
from ..policy import Action

SCHEMA = "se-subject-vm-joint-value-mutation-load-sg20-study-v1"
ARM_SCHEMA = "se-subject-vm-joint-value-mutation-load-sg20-arm-v1"
ARMS = (
    "joint-positive-no-mutation",
    "joint-positive-every-birth-mutation",
    "joint-positive-every-birth-mutation-write-cut",
)
DEVELOPMENT_SEEDS = (30001, 30002)
FORMAL_SEEDS = (1180562992, 1924964211, 642143180, 1505383914, 434262301, 1804535267, 907485226, 1298614733)
TARGET_SCHEMA = "se-subject-vm-joint-value-mutation-load-sg20-target-v1"
ASSESSMENT_SCHEMA = "se-subject-vm-joint-value-mutation-load-sg20-assessment-v1"


def _run_arm(*, seed: int, arm: str) -> dict[str, Any]:
    if arm not in ARMS:
        raise ValueError(arm)
    p = Parameters(seeds=(seed,)); p.validate()
    mutate = "every-birth-mutation" in arm
    write_cut = arm.endswith("write-cut")
    cfg = _configured(seed, p, evolve_readout=mutate)
    sim = Simulation(cfg, Path("/tmp") / f"sg20-{seed}-{arm}", backend="cpu")
    sim.freeze_genotype = True
    initial = _alive_rows(sim)
    sim.entities.genotype[initial] = np.float32(0.0)
    sim.entities.energy[initial] = np.float32(p.initial_energy)
    sim.entities.integrity[initial] = np.float32(1.0)
    sim.entities.fertility[initial] = np.float32(0.0)
    sim.entities.x[initial] = np.float32(0.5); sim.entities.y[initial] = np.float32(0.5)
    _configure_graph(sim, initial, p, controlled_value=True)
    storage = sim.subject_vm.storage; assert storage is not None
    founder_vectors = [_gate_vector(storage, int(r)) for r in initial.tolist()]
    if not all(v[0] > EPS and v[1] > EPS and abs(v[2]) <= EPS for v in founder_vectors):
        raise AssertionError("SG-20 founders must be joint-positive with neutral distractor")

    useful_mutations = destructive_useful_mutations = 0
    joint_positive_parent_births = joint_positive_child_births = 0
    acq_success = rep_success = 0
    schedule_exact = True

    for tick in range(p.horizon_ticks):
        sim.tick = int(tick)
        acq_open, rep_open, exact = _apply_opportunities(sim, p, tick)
        schedule_exact &= bool(exact)
        before = {int(sim.entities.entity_id[r]): _gate_vector(storage, int(r)) for r in _alive_rows(sim).tolist()}
        sim.step()
        intents, resolutions = sim.last_intents, sim.last_resolutions
        if intents is not None and resolutions is not None:
            a = np.asarray(intents.action, dtype=np.int16); ok = np.asarray(resolutions.success, dtype=bool)
            if acq_open: acq_success += int(np.count_nonzero((a == int(Action.HARVEST)) & ok))
            if rep_open: rep_success += int(np.count_nonzero((a == int(Action.REPRODUCE)) & ok))

        row_by_id = _row_by_entity_id(sim)
        plan = sim.last_birth_allocation
        for parent_id, child_id in zip(
            np.asarray(plan.requests.parent_entity_ids, dtype=np.uint64).tolist(),
            np.asarray(plan.offspring_entity_ids, dtype=np.uint64).tolist(), strict=True,
        ):
            pv = before.get(int(parent_id)); cr = row_by_id.get(int(child_id))
            if pv is None or cr is None: continue
            cv = _gate_vector(storage, int(cr))
            parent_joint = pv[0] > EPS and pv[1] > EPS
            child_joint = cv[0] > EPS and cv[1] > EPS
            if parent_joint:
                joint_positive_parent_births += 1
                if child_joint: joint_positive_child_births += 1
            changed_useful = abs(cv[0]-pv[0]) > EPS or abs(cv[1]-pv[1]) > EPS
            if changed_useful:
                useful_mutations += 1
                if parent_joint and not child_joint:
                    destructive_useful_mutations += 1
        if write_cut:
            alive = _alive_rows(sim)
            storage.node_learned_bias_delta[alive] = np.float32(0.0)
            storage.edge_learned_forward_gate_delta[alive] = np.float32(0.0)

    alive = _alive_rows(sim)
    vec = np.asarray([_gate_vector(storage, int(r)) for r in alive.tolist()], dtype=np.float64)
    if vec.size == 0: vec = np.zeros((0,3), dtype=np.float64)
    joint = (vec[:,0] > EPS) & (vec[:,1] > EPS) if vec.size else np.zeros(0, dtype=bool)
    both_nonzero = (np.abs(vec[:,0]) > EPS) & (np.abs(vec[:,1]) > EPS) if vec.size else np.zeros(0, dtype=bool)
    acq_edge = storage.edge_learned_forward_gate_delta[alive, ACQ_EDGE].astype(np.float64)
    rep_edge = storage.edge_learned_forward_gate_delta[alive, REP_EDGE].astype(np.float64)
    return {
        "schema": ARM_SCHEMA, "seed": int(seed), "arm": arm,
        "mutation_enabled": bool(mutate), "write_cut": bool(write_cut),
        "founder_gate_vectors": founder_vectors[:4], "schedule_exact": bool(schedule_exact),
        "total_births": int(sim.total_births), "final_alive": int(alive.size),
        "acquisition_successes": int(acq_success), "accepted_births": int(rep_success),
        "useful_readout_mutation_events": int(useful_mutations),
        "destructive_joint_positive_mutations": int(destructive_useful_mutations),
        "joint_positive_parent_births": int(joint_positive_parent_births),
        "joint_positive_child_births": int(joint_positive_child_births),
        "joint_positive_child_fraction_given_joint_parent": float(joint_positive_child_births/joint_positive_parent_births) if joint_positive_parent_births else 0.0,
        "final_joint_positive": int(np.count_nonzero(joint)),
        "final_both_nonzero": int(np.count_nonzero(both_nonzero)),
        "final_joint_positive_fraction_all_alive": float(np.mean(joint)) if joint.size else 0.0,
        "final_joint_positive_fraction_of_both_nonzero": float(np.count_nonzero(joint)/np.count_nonzero(both_nonzero)) if np.any(both_nonzero) else 0.0,
        "final_acquisition_positive_fraction": float(np.mean(vec[:,0] > EPS)) if vec.size else 0.0,
        "final_reproduction_positive_fraction": float(np.mean(vec[:,1] > EPS)) if vec.size else 0.0,
        "final_mean_acquisition_edge_delta": float(np.mean(acq_edge)) if acq_edge.size else 0.0,
        "final_mean_reproduction_edge_delta": float(np.mean(rep_edge)) if rep_edge.size else 0.0,
        "shared_runtime_changed": False,
    }


def _worker(job: tuple[int,str]) -> tuple[int,str,dict[str,Any]]:
    s,a=job; return s,a,_run_arm(seed=s,arm=a)


def run_panel(*, seeds: tuple[int,...], arm_dir: str|Path, max_workers: int) -> dict[str,Any]:
    root=Path(arm_dir); root.mkdir(parents=True,exist_ok=True)
    jobs=[]; done=[]
    for seed in seeds:
        for arm in ARMS:
            f=root/f"seed_{seed}__{arm}.json"
            if f.is_file():
                try:
                    d=json.loads(f.read_text());
                    if d.get("schema")==ARM_SCHEMA and d.get("seed")==seed and d.get("arm")==arm:
                        done.append(f.name); continue
                except Exception: pass
            jobs.append((seed,arm))
    new=[]
    if jobs:
        if max_workers==1:
            it=(_worker(j) for j in jobs)
            for s,a,d in it:
                f=root/f"seed_{s}__{a}.json"; f.write_text(json.dumps(d,indent=2)); new.append(f.name)
        else:
            with ProcessPoolExecutor(max_workers=max_workers,mp_context=mp.get_context("spawn")) as pool:
                fut={pool.submit(_worker,j):j for j in jobs}
                for x in as_completed(fut):
                    s,a,d=x.result(); f=root/f"seed_{s}__{a}.json"; f.write_text(json.dumps(d,indent=2)); new.append(f.name)
    return {"schema":SCHEMA,"seeds":list(seeds),"max_workers":max_workers,"completed_arm_count":len(done)+len(new),"planned_arm_count":len(seeds)*len(ARMS),"newly_completed":sorted(new)}


def assemble_seed(*, seed:int, arm_dir:str|Path, output:str|Path) -> dict[str,Any]:
    root=Path(arm_dir); arms={a:json.loads((root/f"seed_{seed}__{a}.json").read_text()) for a in ARMS}
    no=arms[ARMS[0]]; mut=arms[ARMS[1]]; cut=arms[ARMS[2]]
    out={
        "schema":SCHEMA,"seed":seed,"arms":arms,
        "diagnostic":{
            "no_mutation_joint_fraction":no["final_joint_positive_fraction_all_alive"],
            "mutation_joint_fraction":mut["final_joint_positive_fraction_all_alive"],
            "mutation_write_cut_joint_fraction":cut["final_joint_positive_fraction_all_alive"],
            "joint_fraction_drop_due_to_mutation":float(no["final_joint_positive_fraction_all_alive"]-mut["final_joint_positive_fraction_all_alive"]),
            "useful_mutation_events":mut["useful_readout_mutation_events"],
            "destructive_joint_mutations":mut["destructive_joint_positive_mutations"],
        },
    }
    Path(output).parent.mkdir(parents=True,exist_ok=True); Path(output).write_text(json.dumps(out,indent=2))
    return out



def assess_panel(*, seeds: tuple[int,...], source_dir: str|Path, qualification: dict[str,Any]) -> dict[str,Any]:
    records=[json.loads((Path(source_dir)/f"source_{seed}.json").read_text()) for seed in seeds]
    no_alive=sum(int(r["arms"][ARMS[0]]["final_alive"]) for r in records)
    no_joint=sum(int(r["arms"][ARMS[0]]["final_joint_positive"]) for r in records)
    mut_alive=sum(int(r["arms"][ARMS[1]]["final_alive"]) for r in records)
    mut_joint=sum(int(r["arms"][ARMS[1]]["final_joint_positive"]) for r in records)
    cut_alive=sum(int(r["arms"][ARMS[2]]["final_alive"]) for r in records)
    cut_joint=sum(int(r["arms"][ARMS[2]]["final_joint_positive"]) for r in records)
    useful=sum(int(r["arms"][ARMS[1]]["useful_readout_mutation_events"]) for r in records)
    destructive=sum(int(r["arms"][ARMS[1]]["destructive_joint_positive_mutations"]) for r in records)
    no_frac=float(no_joint/no_alive) if no_alive else 0.0
    mut_frac=float(mut_joint/mut_alive) if mut_alive else 0.0
    cut_frac=float(cut_joint/cut_alive) if cut_alive else 0.0
    drop=no_frac-mut_frac
    health=bool(no_frac >= float(qualification["minimum_no_mutation_joint_fraction"]) and useful >= int(qualification["minimum_useful_mutation_events"]) and destructive > 0)
    load=bool(health and drop >= float(qualification["minimum_joint_fraction_drop_for_sufficient_load"]) and mut_frac <= float(qualification["maximum_mutation_joint_fraction_for_sufficient_load"]))
    status = "QUALIFIED-JOINT-VALUE-MUTATION-LOAD-SUFFICIENT" if load else ("NOT-QUALIFIED-MUTATION-EXPOSURE" if not health else "NOT-QUALIFIED-MUTATION-LOAD-AS-SUFFICIENT-CAUSE")
    return {
        "schema":ASSESSMENT_SCHEMA,"formal":True,"status":status,"qualified":load,"mutation_exposure_health":health,
        "source_count":len(records),"pooled_no_mutation_joint_fraction":no_frac,"pooled_mutation_joint_fraction":mut_frac,
        "pooled_write_cut_joint_fraction":cut_frac,"joint_fraction_drop_due_to_mutation":drop,
        "useful_readout_mutation_events":useful,"destructive_joint_positive_mutations":destructive,
        "qualification":qualification,"shared_runtime_changed":False,
        "interpretation_boundary":"controlled stability diagnostic only; does not qualify endogenous value formation",
    }

def assemble_formal(*, target_path:str|Path, source_dir:str|Path, output:str|Path)->dict[str,Any]:
    target=json.loads(Path(target_path).read_text())
    if target.get("schema") != TARGET_SCHEMA: raise ValueError("SG-20 target schema mismatch")
    out=assess_panel(seeds=tuple(map(int,target["formal_seeds"])),source_dir=source_dir,qualification=dict(target["qualification"]))
    Path(output).parent.mkdir(parents=True,exist_ok=True); Path(output).write_text(json.dumps(out,indent=2))
    return out

def main()->None:
    ap=argparse.ArgumentParser(); sp=ap.add_subparsers(dest="cmd",required=True)
    p=sp.add_parser("arm-panel"); p.add_argument("--seeds",nargs="+",type=int,required=True); p.add_argument("--arm-dir",required=True); p.add_argument("--max-workers",type=int,required=True)
    q=sp.add_parser("assemble-seed"); q.add_argument("--seed",type=int,required=True); q.add_argument("--arm-dir",required=True); q.add_argument("--output",required=True)
    f=sp.add_parser("assemble-formal"); f.add_argument("--target",required=True); f.add_argument("--source-dir",required=True); f.add_argument("--output",required=True)
    a=ap.parse_args()
    if a.cmd=="arm-panel": print(json.dumps(run_panel(seeds=tuple(a.seeds),arm_dir=a.arm_dir,max_workers=a.max_workers),indent=2))
    elif a.cmd=="assemble-seed": print(json.dumps(assemble_seed(seed=a.seed,arm_dir=a.arm_dir,output=a.output),indent=2))
    else: print(json.dumps(assemble_formal(target_path=a.target,source_dir=a.source_dir,output=a.output),indent=2))

if __name__=="__main__": main()
