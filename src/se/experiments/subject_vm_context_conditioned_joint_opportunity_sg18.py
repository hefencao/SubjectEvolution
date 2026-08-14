"""SG-18 controlled context-conditioned joint opportunity learning prerequisite.

Uses only existing Subject Graph objective input ports and ordinary edge policy
eligibility/plasticity.  Resource availability gates the HARVEST coupling and
fertility gates the REPRODUCE coupling.  Fixed positive value readouts are a
controlled diagnostic middleware, not final value authority.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
import multiprocessing as mp

import numpy as np

from ..cfg import load_config, validate_config
from ..policy import Action
from ..runtime.sim import Simulation
from ..subject_vm import OP_LINEAR
from ..subject_vm.storage import ACTIVATION_PHASE_MASK, LOCAL_ELIGIBILITY_FLAG
from .subject_vm_de_novo_static_value_selection_g3 import _alive_rows
from .subject_vm_multiopportunity_value_system_sg15 import (
    BASE_CONFIG,
    ACQUISITION_PORT,
    REPRODUCTION_PORT,
    DISTRACTOR_PORT,
    _configured_world,
)
from .subject_vm_unified_graph_delayed_learning_g0 import _clear_graph

SCHEMA = "se-subject-vm-context-conditioned-joint-opportunity-sg18-study-v1"
ARM_SCHEMA = "se-subject-vm-context-conditioned-joint-opportunity-sg18-arm-v1"
REPORT_SCHEMA = "se-subject-vm-context-conditioned-joint-opportunity-sg18-formal-report-v1"
ASSESSMENT_SCHEMA = "se-subject-vm-context-conditioned-joint-opportunity-sg18-assessment-v1"
TARGET_SCHEMA = "se-subject-vm-context-conditioned-joint-opportunity-sg18-target-v1"
ARMS = ("controlled-context-intact", "controlled-context-write-cut")
DEVELOPMENT_SEEDS = (28111, 28112)

ACQ_CONTEXT_NODE = 8
REP_CONTEXT_NODE = 9
HARVEST_NODE = 10
REPRODUCE_NODE = 11
ACQ_READOUT_NODE = 12
REP_READOUT_NODE = 13
DISTRACTOR_NODE = 14
ACQ_EDGE = 0
REP_EDGE = 1
LOCAL_RESOURCE0_INPUT_PORT = 4
FERTILITY_INPUT_PORT = 3


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = DEVELOPMENT_SEEDS
    founders: int = 48
    max_entities: int = 384
    horizon_ticks: int = 300
    grid_x: int = 2
    grid_y: int = 2
    energy_budget_per_tick: float = 5.6
    fertility_budget_per_tick: float = 2.8
    acquisition_period_ticks: int = 4
    acquisition_offset_ticks: int = 2
    acquisition_duration_ticks: int = 1
    acquisition_window_resource_budget: float = 22.4
    baseline_harvest_rate: float = 0.3
    acquisition_window_harvest_rate: float = 1.2
    reproduction_period_ticks: int = 4
    reproduction_offset_ticks: int = 0
    reproduction_duration_ticks: int = 1
    season_fertility: float = 0.5
    off_season_fertility: float = 0.0
    maintenance_cost: float = 0.04
    initial_energy: float = 3.2
    max_energy: float = 5.0
    initial_fertility: float = 0.0
    reproduction_threshold: float = 2.8
    reproduction_cost: float = 1.4
    feedback_signal_gate: float = 8.0
    controlled_readout_gate: float = 1.0
    action_output_gate: float = 4.0
    edge_bandwidth: float = 4.0

    def validate(self) -> None:
        if not self.seeds or len(set(self.seeds)) != len(self.seeds): raise ValueError("SG-18 seeds must be unique")
        if (self.founders,self.max_entities,self.horizon_ticks)!=(48,384,300): raise ValueError("SG-18 scale changed")
        if (self.grid_x,self.grid_y)!=(2,2): raise ValueError("SG-18 grid changed")
        if self.acquisition_window_resource_budget != self.energy_budget_per_tick * self.acquisition_period_ticks: raise ValueError("SG-18 resource budget conservation changed")
        if self.acquisition_window_harvest_rate != self.baseline_harvest_rate * self.acquisition_period_ticks: raise ValueError("SG-18 harvest throughput conservation changed")
        if (self.acquisition_period_ticks,self.acquisition_offset_ticks,self.acquisition_duration_ticks)!=(4,2,1): raise ValueError("SG-18 acquisition window changed")
        if (self.reproduction_period_ticks,self.reproduction_offset_ticks,self.reproduction_duration_ticks)!=(4,0,1): raise ValueError("SG-18 reproduction window changed")
        if (self.season_fertility,self.off_season_fertility)!=(0.5,0.0): raise ValueError("SG-18 fertility changed")
        if (self.maintenance_cost,self.initial_energy,self.max_energy,self.initial_fertility)!=(0.04,3.2,5.0,0.0): raise ValueError("SG-18 lifecycle changed")
        if (self.reproduction_threshold,self.reproduction_cost)!=(2.8,1.4): raise ValueError("SG-18 reproduction changed")
        if (self.feedback_signal_gate,self.controlled_readout_gate,self.action_output_gate,self.edge_bandwidth)!=(8.0,1.0,4.0,4.0): raise ValueError("SG-18 graph fixture changed")


def _window_open(tick:int, period:int, offset:int, duration:int)->bool:
    return (int(tick)-int(offset))%int(period)<int(duration)

def _acq_open(tick:int,p:Parameters)->bool: return _window_open(tick,p.acquisition_period_ticks,p.acquisition_offset_ticks,p.acquisition_duration_ticks)
def _rep_open(tick:int,p:Parameters)->bool: return _window_open(tick,p.reproduction_period_ticks,p.reproduction_offset_ticks,p.reproduction_duration_ticks)


def _apply_opportunities(sim:Simulation,p:Parameters,tick:int)->tuple[bool,bool,bool]:
    acq=_acq_open(tick,p); rep=_rep_open(tick,p)
    sim.environment.resources.fill(np.float32(0.0))
    if acq:
        sim.environment.resources[0,:,:]=np.float32(p.acquisition_window_resource_budget/(p.grid_x*p.grid_y))
    alive=_alive_rows(sim); sim.entities.fertility[alive]=np.float32(p.season_fertility if rep else p.off_season_fertility)
    total=sim.environment.resources.sum(axis=(1,2),dtype=np.float64); expected=p.acquisition_window_resource_budget if acq else 0.0
    exact=bool(np.isclose(total[0],expected,atol=1e-6) and np.allclose(total[1:],0.0,atol=1e-12))
    return acq,rep,exact


def _configure_context_graph(sim:Simulation, rows:np.ndarray,p:Parameters)->None:
    storage=sim.subject_vm.storage
    if storage is None or storage.node_capacity<15 or storage.edge_capacity<2: raise ValueError("SG-18 graph capacity insufficient")
    rows=np.asarray(rows,dtype=np.int32); _clear_graph(storage,rows); storage.node_modulation_gate[rows]=np.float32(0.0)
    for node,port in ((ACQ_CONTEXT_NODE,LOCAL_RESOURCE0_INPUT_PORT),(REP_CONTEXT_NODE,FERTILITY_INPUT_PORT)):
        storage.node_expressed[rows,node]=True; storage.node_operator_id[rows,node]=np.uint16(OP_LINEAR); storage.node_activation_phase[rows,node]=np.uint16(0)
        storage.node_input_port[rows,node]=np.int16(port); storage.node_input_gate[rows,node]=np.float32(1.0)
    for node,action in ((HARVEST_NODE,Action.HARVEST),(REPRODUCE_NODE,Action.REPRODUCE)):
        storage.node_expressed[rows,node]=True; storage.node_operator_id[rows,node]=np.uint16(OP_LINEAR); storage.node_activation_phase[rows,node]=np.uint16(1)
        storage.node_output_port[rows,node]=np.int16(int(action)); storage.node_output_gate[rows,node]=np.float32(p.action_output_gate)
    for edge,src,tgt in ((ACQ_EDGE,ACQ_CONTEXT_NODE,HARVEST_NODE),(REP_EDGE,REP_CONTEXT_NODE,REPRODUCE_NODE)):
        storage.edge_expressed[rows,edge]=True; storage.edge_source[rows,edge]=np.int32(src); storage.edge_target[rows,edge]=np.int32(tgt)
        storage.edge_forward_gate[rows,edge]=np.float32(0.0); storage.edge_learned_forward_gate_delta[rows,edge]=np.float32(0.0)
        storage.edge_delay[rows,edge]=np.uint16(0); storage.edge_bandwidth[rows,edge]=np.float32(p.edge_bandwidth); storage.edge_phase_mask[rows,edge]=np.uint8(ACTIVATION_PHASE_MASK)
        storage.edge_eligibility_gate[rows,edge]=np.float32(1.0); storage.plasticity_flags[rows,edge]=np.uint8(LOCAL_ELIGIBILITY_FLAG)
    for node,port in ((ACQ_READOUT_NODE,ACQUISITION_PORT),(REP_READOUT_NODE,REPRODUCTION_PORT),(DISTRACTOR_NODE,DISTRACTOR_PORT)):
        storage.node_expressed[rows,node]=True; storage.node_operator_id[rows,node]=np.uint16(OP_LINEAR); storage.node_activation_phase[rows,node]=np.uint16(0)
        storage.node_feedback_port[rows,node]=np.int16(port); storage.node_feedback_gate[rows,node]=np.float32(p.feedback_signal_gate); storage.node_modulation_gate[rows,node]=np.float32(0.0)
    storage.node_modulation_gate[rows,ACQ_READOUT_NODE]=np.float32(p.controlled_readout_gate)
    storage.node_modulation_gate[rows,REP_READOUT_NODE]=np.float32(p.controlled_readout_gate)
    storage.validate_internal()


def _run_arm(*,seed:int,p:Parameters,arm:str)->dict[str,Any]:
    if arm not in ARMS: raise ValueError(f"unknown SG-18 arm {arm}")
    write_cut=arm.endswith("write-cut")
    cfg=_configured_world(load_config(BASE_CONFIG),seed=seed,p=p,evolve_readout=False)
    cfg=replace(cfg,entities=replace(cfg.entities,harvest_rate=p.acquisition_window_harvest_rate)); validate_config(cfg)
    sim=Simulation(cfg,Path('/tmp')/f'sg18-{seed}-{arm}',backend='cpu'); sim.freeze_genotype=True
    initial=_alive_rows(sim); sim.entities.genotype[initial]=np.float32(0.0); sim.entities.energy[initial]=np.float32(p.initial_energy); sim.entities.integrity[initial]=np.float32(1.0); sim.entities.fertility[initial]=np.float32(0.0); sim.entities.x[initial]=np.float32(0.5); sim.entities.y[initial]=np.float32(0.5)
    _configure_context_graph(sim,initial,p); storage=sim.subject_vm.storage; assert storage is not None
    exact=True; acq_attempt=acq_success=off_acq_harvest=rep_attempt=rep_success=off_rep=0
    for tick in range(p.horizon_ticks):
        sim.tick=int(tick); acq,rep,ok=_apply_opportunities(sim,p,tick); exact &= ok; sim.step()
        intents=sim.last_intents; resolutions=sim.last_resolutions
        if intents is not None and resolutions is not None:
            actions=np.asarray(intents.action,dtype=np.int16); success=np.asarray(resolutions.success,dtype=bool); h=actions==int(Action.HARVEST); r=actions==int(Action.REPRODUCE)
            if acq: acq_attempt+=int(np.count_nonzero(h)); acq_success+=int(np.count_nonzero(h&success))
            else: off_acq_harvest+=int(np.count_nonzero(h))
            if rep: rep_attempt+=int(np.count_nonzero(r)); rep_success+=int(np.count_nonzero(r&success))
            else: off_rep+=int(np.count_nonzero(r))
        if write_cut:
            alive=_alive_rows(sim); storage.node_learned_bias_delta[alive]=np.float32(0.0); storage.edge_learned_forward_gate_delta[alive]=np.float32(0.0)
    alive=_alive_rows(sim); ae=storage.edge_learned_forward_gate_delta[alive,ACQ_EDGE].astype(np.float64); re=storage.edge_learned_forward_gate_delta[alive,REP_EDGE].astype(np.float64)
    return {
      'schema':ARM_SCHEMA,'seed':int(seed),'arm':arm,'write_cut':bool(write_cut),'resource_schedule_exact_every_tick':bool(exact),
      'final_alive':int(alive.size),'total_births':int(sim.total_births),'total_deaths':int(sim.total_deaths),
      'acquisition_harvest_attempts':int(acq_attempt),'acquisition_harvest_successes':int(acq_success),'off_acquisition_harvest_attempts':int(off_acq_harvest),
      'season_reproduce_attempts':int(rep_attempt),'season_reproduce_successes':int(rep_success),'off_season_reproduce_attempts':int(off_rep),
      'final_mean_acquisition_edge_delta':float(np.mean(ae)) if ae.size else 0.0,'final_mean_reproduction_edge_delta':float(np.mean(re)) if re.size else 0.0,
      'context_inputs':{'acquisition':'local-resource-ratio-0','reproduction':'body-fertility'},'shared_runtime_changed':False,
    }


def assess_source(*,seed:int,arms:dict[str,Any])->dict[str,Any]:
    intact=arms['controlled-context-intact']; cut=arms['controlled-context-write-cut']
    hr=float(intact['acquisition_harvest_successes'])/max(1.0,float(cut['acquisition_harvest_successes'])); br=float(intact['total_births'])/max(1.0,float(cut['total_births']))
    ok=bool(intact['resource_schedule_exact_every_tick'] and cut['resource_schedule_exact_every_tick'] and intact['off_season_reproduce_attempts']==0 and cut['off_season_reproduce_attempts']==0 and intact['final_mean_acquisition_edge_delta']>0 and intact['final_mean_reproduction_edge_delta']>0 and abs(cut['final_mean_acquisition_edge_delta'])<=1e-12 and abs(cut['final_mean_reproduction_edge_delta'])<=1e-12 and hr>=1.25 and br>=1.25)
    return {'schema':ASSESSMENT_SCHEMA,'seed':int(seed),'qualified':ok,'acquisition_success_ratio_intact_over_cut':hr,'birth_ratio_intact_over_cut':br,'acquisition_edge_delta_intact':float(intact['final_mean_acquisition_edge_delta']),'reproduction_edge_delta_intact':float(intact['final_mean_reproduction_edge_delta']),'acquisition_edge_delta_cut':float(cut['final_mean_acquisition_edge_delta']),'reproduction_edge_delta_cut':float(cut['final_mean_reproduction_edge_delta']),'status':'QUALIFIED-CONTEXT-CONDITIONED-JOINT-OPPORTUNITY-LEARNING-PREREQUISITE' if ok else 'NOT-QUALIFIED'}


def assemble_source(*,seed:int,arm_dir:str|Path,output:str|Path|None=None,assessment_output:str|Path|None=None)->dict[str,Any]:
    root=Path(arm_dir); arms={}
    for arm in ARMS:
        x=json.loads((root/f'seed_{seed}__{arm}.json').read_text(encoding='utf-8'))
        if x.get('schema')!=ARM_SCHEMA or int(x.get('seed',-1))!=seed or x.get('arm')!=arm: raise ValueError('SG-18 arm identity mismatch')
        arms[arm]=x
    payload={'schema':SCHEMA,'parameters':asdict(Parameters(seeds=(seed,))),'seed':seed,'arms':arms}; assessment=assess_source(seed=seed,arms=arms)
    if output is not None: Path(output).write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
    if assessment_output is not None: Path(assessment_output).write_text(json.dumps(assessment,ensure_ascii=False,indent=2),encoding='utf-8')
    return assessment


def assemble_formal(*,target:dict[str,Any],source_dir:str|Path,output:str|Path,assessment_output:str|Path)->dict[str,Any]:
    if target.get('schema')!=TARGET_SCHEMA: raise ValueError('SG-18 target schema mismatch')
    records=[]; rows=[]; root=Path(source_dir)
    for seed in map(int,target['formal_seeds']):
        payload=json.loads((root/f'source_{seed}.json').read_text(encoding='utf-8')); records.append(payload); rows.append(assess_source(seed=seed,arms=payload['arms']))
    required=int(target['qualification']['required_qualified_sources']); count=sum(bool(r['qualified']) for r in rows)
    report={'schema':REPORT_SCHEMA,'formal_seeds':[int(v) for v in target['formal_seeds']],'records':records}; assessment={'schema':ASSESSMENT_SCHEMA,'formal':True,'source_count':len(rows),'qualified_source_count':count,'required_qualified_sources':required,'qualified':count>=required,'sources':rows,'status':'QUALIFIED-CONTEXT-CONDITIONED-JOINT-OPPORTUNITY-LEARNING-PREREQUISITE' if count>=required else 'NOT-QUALIFIED','controlled_value_middleware_role':'diagnostic only; not final value authority'}
    Path(output).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8'); Path(assessment_output).write_text(json.dumps(assessment,ensure_ascii=False,indent=2),encoding='utf-8'); return assessment




def _arm_worker(job: tuple[int, str]) -> tuple[int, str, dict[str, Any]]:
    seed, arm = int(job[0]), str(job[1])
    p = Parameters(seeds=(seed,)); p.validate()
    return seed, arm, _run_arm(seed=seed, p=p, arm=arm)


def run_arm_panel(*, target: dict[str, Any], arm_dir: str | Path, max_workers: int) -> dict[str, Any]:
    if target.get("schema") != TARGET_SCHEMA:
        raise ValueError("SG-18 target schema mismatch")
    seeds = tuple(int(v) for v in target["formal_seeds"]); root = Path(arm_dir); root.mkdir(parents=True, exist_ok=True)
    jobs: list[tuple[int, str]] = []; completed: list[str] = []
    for seed in seeds:
        for arm in ARMS:
            path = root / f"seed_{seed}__{arm}.json"
            if path.is_file():
                try:
                    d = json.loads(path.read_text(encoding="utf-8"))
                    if d.get("schema") == ARM_SCHEMA and int(d.get("seed", -1)) == seed and d.get("arm") == arm:
                        completed.append(f"{seed}:{arm}"); continue
                except (ValueError, OSError, json.JSONDecodeError):
                    pass
            jobs.append((seed, arm))
    if jobs:
        workers=min(int(max_workers),len(jobs))
        with ProcessPoolExecutor(max_workers=workers, mp_context=mp.get_context("spawn")) as pool:
            futures={pool.submit(_arm_worker,job):job for job in jobs}
            for fut in as_completed(futures):
                seed,arm,payload=fut.result(); path=root/f"seed_{seed}__{arm}.json"; path.write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding="utf-8")
                completed.append(f"{seed}:{arm}"); print(json.dumps({"seed":seed,"arm":arm,"completed":len(completed),"total":len(seeds)*len(ARMS)},ensure_ascii=False),flush=True)
    return {"schema":"se-subject-vm-context-conditioned-joint-opportunity-sg18-arm-panel-execution-v1","completed_jobs":sorted(completed),"max_workers":int(max_workers)}

def _panel_worker(seed: int) -> tuple[int, dict[str, Any], dict[str, Any]]:
    p = Parameters(seeds=(int(seed),)); p.validate()
    arms = {arm: _run_arm(seed=int(seed), p=p, arm=arm) for arm in ARMS}
    payload = {"schema": SCHEMA, "parameters": asdict(p), "seed": int(seed), "arms": arms}
    return int(seed), payload, assess_source(seed=int(seed), arms=arms)


def run_panel(*, target: dict[str, Any], source_dir: str | Path, max_workers: int) -> dict[str, Any]:
    if target.get("schema") != TARGET_SCHEMA:
        raise ValueError("SG-18 target schema mismatch")
    seeds = tuple(int(v) for v in target["formal_seeds"])
    if not 1 <= int(max_workers) <= len(seeds):
        raise ValueError("SG-18 max_workers must be within source count")
    root = Path(source_dir); root.mkdir(parents=True, exist_ok=True)
    completed: list[int] = []
    pending: list[int] = []
    for seed in seeds:
        sp = root / f"source_{seed}.json"; ap = root / f"assessment_{seed}.json"
        if sp.is_file() and ap.is_file():
            try:
                source = json.loads(sp.read_text(encoding="utf-8")); assessment = json.loads(ap.read_text(encoding="utf-8"))
                if source.get("schema") == SCHEMA and int(source.get("seed", -1)) == seed and int(assessment.get("seed", -1)) == seed:
                    completed.append(seed); continue
            except (ValueError, OSError, json.JSONDecodeError):
                pass
        pending.append(seed)
    if not pending:
        return {"schema":"se-subject-vm-context-conditioned-joint-opportunity-sg18-panel-execution-v1","completed_seeds":sorted(completed),"max_workers":int(max_workers)}
    workers = min(int(max_workers), len(pending))
    with ProcessPoolExecutor(max_workers=workers, mp_context=mp.get_context("spawn")) as pool:
        futures = {pool.submit(_panel_worker, seed): seed for seed in pending}
        for fut in as_completed(futures):
            seed, payload, assessment = fut.result()
            (root / f"source_{seed}.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            (root / f"assessment_{seed}.json").write_text(json.dumps(assessment, ensure_ascii=False, indent=2), encoding="utf-8")
            completed.append(seed)
            print(json.dumps({"seed":seed,"qualified":assessment["qualified"],"completed":len(completed),"total":len(seeds)}, ensure_ascii=False), flush=True)
    return {"schema":"se-subject-vm-context-conditioned-joint-opportunity-sg18-panel-execution-v1","completed_seeds":sorted(completed),"max_workers":int(max_workers)}

def main()->None:
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest='cmd',required=True)
    a=sub.add_parser('run-arm'); a.add_argument('--seed',type=int,required=True); a.add_argument('--arm',choices=ARMS,required=True); a.add_argument('--output',required=True)
    s=sub.add_parser('assemble-source'); s.add_argument('--seed',type=int,required=True); s.add_argument('--arm-dir',required=True); s.add_argument('--output',required=True); s.add_argument('--assessment-output',required=True)
    f=sub.add_parser('assemble-formal'); f.add_argument('--target',required=True); f.add_argument('--source-dir',required=True); f.add_argument('--output',required=True); f.add_argument('--assessment-output',required=True)
    rp=sub.add_parser('run-panel'); rp.add_argument('--target',required=True); rp.add_argument('--source-dir',required=True); rp.add_argument('--max-workers',type=int,required=True); rp.add_argument('--execution-output',required=True)
    rap=sub.add_parser('run-arm-panel'); rap.add_argument('--target',required=True); rap.add_argument('--arm-dir',required=True); rap.add_argument('--max-workers',type=int,required=True); rap.add_argument('--execution-output',required=True)
    x=ap.parse_args()
    if x.cmd=='run-arm':
        p=Parameters(seeds=(x.seed,)); p.validate(); d=_run_arm(seed=x.seed,p=p,arm=x.arm); path=Path(x.output); path.parent.mkdir(parents=True,exist_ok=True); path.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8'); print(json.dumps({'seed':x.seed,'arm':x.arm,'alive':d['final_alive'],'births':d['total_births'],'harvest':d['acquisition_harvest_successes'],'acq_edge':d['final_mean_acquisition_edge_delta'],'rep_edge':d['final_mean_reproduction_edge_delta']},ensure_ascii=False)); return
    if x.cmd=='assemble-source': print(json.dumps(assemble_source(seed=x.seed,arm_dir=x.arm_dir,output=x.output,assessment_output=x.assessment_output),ensure_ascii=False,indent=2)); return
    target=json.loads(Path(x.target).read_text(encoding='utf-8'))
    if x.cmd=='run-panel':
        result=run_panel(target=target,source_dir=x.source_dir,max_workers=x.max_workers); Path(x.execution_output).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8'); print(json.dumps(result,ensure_ascii=False,indent=2)); return
    if x.cmd=='run-arm-panel':
        result=run_arm_panel(target=target,arm_dir=x.arm_dir,max_workers=x.max_workers); Path(x.execution_output).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8'); print(json.dumps(result,ensure_ascii=False,indent=2)); return
    print(json.dumps(assemble_formal(target=target,source_dir=x.source_dir,output=x.output,assessment_output=x.assessment_output),ensure_ascii=False,indent=2))

if __name__=='__main__': main()
