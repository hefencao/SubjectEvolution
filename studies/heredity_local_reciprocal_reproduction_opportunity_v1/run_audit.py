from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys
from typing import Any

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / "src"))

from se.cfg import load_config, validate_config
from se.runtime.sim import Simulation
from contract import AUX_CONTEXT, AUX_SEEDS, PAIRING_SCHEMA, PRIMARY_CONTEXT, PRIMARY_SEEDS, RESULT_ROOT, RESULT_SCHEMA, TICKS, classify_result, verify_target


def _natural_module():
    path = PROJECT / "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py"
    spec = importlib.util.spec_from_file_location("natural_trajectory_observer_for_coparent_audit", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _build_config(context: str, seed: int):
    if context == PRIMARY_CONTEXT:
        base = load_config("configs/mvp_small.json")
        natural = _natural_module()
        subject_cfg = natural.subject_vm_config()
        subject_cfg = replace(subject_cfg, thought_event=replace(subject_cfg.thought_event, capacity_per_subject=64, retention_ticks=48))
        cfg = replace(base, world=replace(base.world, initial_entities=24, max_entities=64), run=replace(base.run, seed=seed, ticks=TICKS, metrics_period=TICKS+1, checkpoint_period=TICKS+1), subject_vm=subject_cfg)
    elif context == AUX_CONTEXT:
        base = load_config("configs/mvp_short_replay.json")
        cfg = replace(base, run=replace(base.run, seed=seed, ticks=TICKS, metrics_period=TICKS+1, checkpoint_period=TICKS+1))
    else:
        raise ValueError(context)
    validate_config(cfg)
    if not cfg.world.periodic:
        raise ValueError("opportunity audit requires frozen periodic geometry")
    return cfg


def _is_local(cell_a: int, cell_b: int, grid_x: int, grid_y: int) -> bool:
    ax, ay = cell_a % grid_x, cell_a // grid_x
    bx, by = cell_b % grid_x, cell_b // grid_x
    dx = abs(ax-bx); dy = abs(ay-by)
    dx = min(dx, grid_x-dx); dy = min(dy, grid_y-dy)
    return dx <= 1 and dy <= 1


def _edge_key(seed: int, tick: int, a: int, b: int) -> str:
    lo, hi = sorted((int(a), int(b)))
    return hashlib.sha256(f"{PAIRING_SCHEMA}:{seed}:{tick}:{lo}:{hi}".encode()).hexdigest()


def pair_opportunity(*, seed: int, tick: int, parent_rows: np.ndarray, parent_ids: np.ndarray, active_rows: np.ndarray, active_cells: np.ndarray, grid_x: int, grid_y: int, lineage_by_entity: dict[int,int]) -> dict[str, Any]:
    rows = np.asarray(parent_rows, dtype=np.int32); ids = np.asarray(parent_ids, dtype=np.uint64)
    if rows.size != ids.size or len(set(int(x) for x in ids.tolist())) != ids.size:
        raise ValueError("accepted reproduction parent identity alignment/uniqueness failed")
    cell_by_row = {int(r): int(c) for r,c in zip(np.asarray(active_rows,dtype=np.int32), np.asarray(active_cells,dtype=np.int32), strict=True)}
    actor_cells = []
    for row in rows.tolist():
        if int(row) not in cell_by_row: raise ValueError("accepted parent missing from resolver cell snapshot")
        actor_cells.append(cell_by_row[int(row)])
    edges=[]
    for i in range(ids.size):
        for j in range(i+1, ids.size):
            if _is_local(actor_cells[i], actor_cells[j], grid_x, grid_y):
                a,b=int(ids[i]),int(ids[j]); edges.append((_edge_key(seed,tick,a,b),a,b))
    pairable=set()
    for _,a,b in edges: pairable.update((a,b))
    used=set(); pairs=[]
    for key,a,b in sorted(edges):
        if a in used or b in used: continue
        used.update((a,b)); pairs.append((a,b,key))
    same=sum(lineage_by_entity.get(a,-1)==lineage_by_entity.get(b,-2) for _,a,b in edges)
    return {"accepted_actors":int(ids.size),"local_edges":len(edges),"pairable_actors":len(pairable),"canonical_pairs":len(pairs),"same_legacy_lineage_edges":int(same),"different_legacy_lineage_edges":int(len(edges)-same)}


def _run_one(context: str, seed: int, root: Path) -> dict[str, Any]:
    cfg=_build_config(context,seed)
    run_dir=root/f"{context}_{seed}_run"
    sim=Simulation(cfg,run_dir,backend="cpu")
    if context == PRIMARY_CONTEXT:
        natural=_natural_module(); initial=np.flatnonzero(sim.entities.alive).astype(np.int32); graph_hash=natural.randomize_graph_structure(sim.subject_vm,initial,seed=seed)
    else: graph_hash=None
    totals={"accepted_actors":0,"local_edges":0,"pairable_actors":0,"canonical_pairs":0,"ticks_with_edge":0,"ticks_with_pair":0,"same_legacy_lineage_edges":0,"different_legacy_lineage_edges":0}
    for tick in range(TICKS):
        alive=np.flatnonzero(sim.entities.alive).astype(np.int32)
        lineage_by_entity={int(sim.entities.entity_id[r]):int(sim.entities.lineage_id[r]) for r in alive.tolist()}
        sim.step()
        alloc=sim.last_birth_allocation
        if alloc is None or not alloc.size: continue
        req=alloc.requests
        obs=pair_opportunity(seed=seed,tick=tick,parent_rows=req.parent_indices,parent_ids=req.parent_entity_ids,active_rows=sim.last_active,active_cells=sim.last_cells,grid_x=cfg.world.grid_x,grid_y=cfg.world.grid_y,lineage_by_entity=lineage_by_entity)
        for k in ("accepted_actors","local_edges","pairable_actors","canonical_pairs","same_legacy_lineage_edges","different_legacy_lineage_edges"): totals[k]+=obs[k]
        totals["ticks_with_edge"] += int(obs["local_edges"]>0); totals["ticks_with_pair"] += int(obs["canonical_pairs"]>0)
    accepted=totals["accepted_actors"]
    result={"schema":"subjectevolution-local-reciprocal-reproduction-opportunity-seed-v1","context":context,"seed":seed,"ticks":TICKS,"grid":[cfg.world.grid_x,cfg.world.grid_y],"initial_entities":cfg.world.initial_entities,"max_entities":cfg.world.max_entities,"subject_vm_enabled":bool(cfg.subject_vm.enabled),"graph_initializer_sha256":graph_hash,**totals,"pairable_fraction_of_accepted_births":(totals["pairable_actors"]/accepted if accepted else 0.0),"canonical_paired_fraction_of_accepted_births":(2*totals["canonical_pairs"]/accepted if accepted else 0.0),"recombination_enabled":False,"genetic_parentage_writes":0}
    return result


def _aggregate(rows: list[dict[str,Any]], target_sha: str) -> dict[str,Any]:
    ordered=sorted(rows,key=lambda r:(r["context"],r["seed"]))
    if {(r["context"],r["seed"]) for r in ordered} != ({(PRIMARY_CONTEXT,s) for s in PRIMARY_SEEDS}|{(AUX_CONTEXT,s) for s in AUX_SEEDS}): raise ValueError("panel incomplete")
    contexts={}
    for context in (PRIMARY_CONTEXT,AUX_CONTEXT):
        rs=[r for r in ordered if r["context"]==context]; accepted=sum(r["accepted_actors"] for r in rs); pairs=sum(r["canonical_pairs"] for r in rs); pairable=sum(r["pairable_actors"] for r in rs)
        contexts[context]={"seed_count":len(rs),"accepted_reproduction_actor_ticks":accepted,"local_accepted_reproduction_pair_edges":sum(r["local_edges"] for r in rs),"pairable_accepted_actor_ticks":pairable,"canonical_one_to_one_pair_count":pairs,"pairable_fraction_of_accepted_births":pairable/accepted if accepted else 0.0,"canonical_paired_fraction_of_accepted_births":2*pairs/accepted if accepted else 0.0,"ticks_with_at_least_one_local_edge":sum(r["ticks_with_edge"] for r in rs),"ticks_with_at_least_one_canonical_pair":sum(r["ticks_with_pair"] for r in rs),"seeds_with_at_least_one_pair":sum(r["canonical_pairs"]>0 for r in rs),"same_legacy_lineage_edges_descriptive":sum(r["same_legacy_lineage_edges"] for r in rs),"different_legacy_lineage_edges_descriptive":sum(r["different_legacy_lineage_edges"] for r in rs)}
    classification=classify_result(contexts[PRIMARY_CONTEXT]["canonical_one_to_one_pair_count"])
    return {"schema":RESULT_SCHEMA,"target_canonical_sha256":target_sha,"panel_complete":True,"contexts":contexts,"primary_classification":classification,"selection_qualification":False,"V7_authorized":False,"runtime_pairing_authorized":False,"seed_results":ordered}


def main() -> None:
    ap=argparse.ArgumentParser(); ap.add_argument("--target",type=Path,default=Path(__file__).with_name("target.json")); ap.add_argument("--result-root",type=Path,default=RESULT_ROOT); ap.add_argument("--max-workers",type=int,default=16); args=ap.parse_args()
    target=verify_target(args.target)
    if args.result_root.exists(): raise SystemExit("result root already exists; refuse rerun/overwrite")
    args.result_root.mkdir(parents=True)
    tasks=[(PRIMARY_CONTEXT,s) for s in PRIMARY_SEEDS]+[(AUX_CONTEXT,s) for s in AUX_SEEDS]
    rows=[]
    with ProcessPoolExecutor(max_workers=args.max_workers) as pool:
        futs={pool.submit(_run_one,c,s,args.result_root):(c,s) for c,s in tasks}
        for fut in as_completed(futs):
            c,s=futs[fut]; row=fut.result(); (args.result_root/f"{c}_{s}.json").write_text(json.dumps(row,ensure_ascii=False,indent=2)+"\n"); rows.append(row)
    result=_aggregate(rows,target["canonical_sha256"]); (args.result_root/"result.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n"); print(json.dumps({"primary":result["contexts"][PRIMARY_CONTEXT],"auxiliary":result["contexts"][AUX_CONTEXT],"classification":result["primary_classification"]},ensure_ascii=False,indent=2))

if __name__=="__main__": main()
