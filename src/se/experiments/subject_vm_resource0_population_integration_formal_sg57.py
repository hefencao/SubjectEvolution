"""SG-57 source-level whole-population evolved resource0 -> ThoughtEvent formal.

SG-55 failed because a fixed eight-donor Monte-Carlo panel can miss a sparse
carrier population even when exact-resource0 selection is healthy. SG-56 then
showed in 4/4 fresh development sources that long-horizon intact populations
retain a more positive resource0 sign composition than write-cut through 960
ticks. SG-57 removes the arbitrary donor-panel hit-rate from the main gate.

Every final-alive intact entity is transferred individually into the unchanged
SG-38/44 physical fixture with its own hereditary resource0 modulation scalar.
No population mean, carrier sign, fitness, lineage score, or physical outcome
is written into runtime. Source-level means are observer-only aggregates over
all final-alive entities; zero and negative carriers remain included with their
actual physical effects. Fresh selection source is the only replication unit.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import argparse, hashlib, json
from pathlib import Path
from typing import Any

import numpy as np

from ..cfg import load_config
from ..runtime.sim import Simulation
from . import subject_vm_multifact_value_readout_selection_sg14 as sg14
from . import subject_vm_original_attribution_distributed_boundary_sg44 as sg44
from . import subject_vm_resource0_carrier_penetrance_sg56 as sg56
from . import subject_vm_sg14_evolved_value_physical_integration_sg54 as sg54
from . import subject_vm_sg14_evolved_value_physical_integration_formal_sg55 as sg55
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "SG-57"
TARGET_SCHEMA = "se-sg57-population-resource0-physical-formal-target-v1"
SELECTION_RECORD_SCHEMA = "se-sg57-population-resource0-selection-record-v1"
PHYSICAL_RECORD_SCHEMA = "se-sg57-population-resource0-physical-record-v1"
REPORT_SCHEMA = "se-sg57-population-resource0-physical-formal-report-v1"
ASSESSMENT_SCHEMA = "se-sg57-population-resource0-physical-formal-assessment-v1"
EXECUTION_SCHEMA = "se-sg57-population-resource0-physical-formal-execution-v1"
PARENT_AUTHORITY = "c480551981d4f12b1d600f10525b1328e00c2d5a"
FORMAL_SEEDS = (1402708038, 1295433292, 483316320, 1895041237, 768908770, 86853763, 1235022386, 575428160)
PHYSICAL_SEEDS = {
    1402708038: 1777734549, 1295433292: 308830309, 483316320: 175900567, 1895041237: 1428694842,
    768908770: 979827024, 86853763: 1138375991, 1235022386: 1981104224, 575428160: 1009994493,
}
ARMS = ("intact", "write-cut")
WORLDS = sg54.PHYSICAL_WORLDS
RECODINGS = sg54.PHYSICAL_RECODINGS
PRIMARY_ARM = "evolved-intact"
CUT_ARMS = ("evolved-causal-recall-cut", "evolved-noncausal-recall-cut", "evolved-plasticity-write-cut")
CONTROL_ARMS = sg54.CONTROL_ARMS
REQUIRED_SOURCES = 7
EPS = sg14.EPS

@dataclass(frozen=True)
class FormalCriteria:
    required_source_count: int = REQUIRED_SOURCES
    def validate(self) -> None:
        if self.required_source_count != 7:
            raise ValueError("SG-57 required source count changed")


def _sha256_file(path: Path) -> str:
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024), b''): h.update(b)
    return h.hexdigest()


def _source_paths() -> tuple[str,...]:
    return (
        "src/se/experiments/subject_vm_resource0_population_integration_formal_sg57.py",
        "src/se/experiments/subject_vm_resource0_carrier_penetrance_sg56.py",
        "src/se/experiments/subject_vm_sg14_evolved_value_physical_integration_formal_sg55.py",
        "src/se/experiments/subject_vm_sg14_evolved_value_physical_integration_sg54.py",
        "src/se/experiments/subject_vm_multifact_value_readout_selection_sg14.py",
        "src/se/experiments/subject_vm_original_thought_attribution_sg38.py",
        "src/se/experiments/subject_vm_original_attribution_distributed_boundary_sg44.py",
        "configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json",
        "protocols/targets/subject_vm_multifact_value_readout_selection_sg14_v1.json",
        "protocols/targets/subject_vm_original_attribution_distributed_boundary_sg44_v1.json",
        "studies/d1z_subject_vm_resource0_carrier_penetrance_sg56_v1/final/sg56_diagnosis.json",
        "studies/d1z_sg14_evolved_value_physical_attribution_integration_formal_sg55_v1/final/sg55_formal_assessment.json",
        "studies/d1z_subject_vm_resource0_population_integration_formal_sg57_v1/run_formal_resumable_processes.py",
        "docs/results/SG56_RESOURCE0_CARRIER_PENETRANCE.md",
        "docs/迭代/v0.193_SG57_全最终群体价值载体接回物理归因正式复现.md",
    )


def route_audit() -> dict[str,Any]:
    return {
      "schema":"se-sg57-population-resource0-route-audit-v1",
      "status":"FORMAL-FROZEN-WHOLE-POPULATION-SOURCE-LEVEL-INTEGRATION",
      "replication_unit":"fresh long-horizon selection source",
      "all_final_alive_intact_entities_enter_primary_physical_aggregate":True,
      "fixed_donor_panel_present":False,
      "population_mean_written_to_runtime":False,
      "gate_sign_or_magnitude_used_to_select_primary_donors":False,
      "zero_or_negative_primary_donor_removed":False,
      "positive_only_subset_used_only_for_causal_control_audit":True,
      "selection_world_mutation_learning_changed_from_sg56":False,
      "physical_fixture_changed_from_sg44":False,
      "transferred_state":"each entity's hereditary resource0 node_modulation_gate scalar only",
      "full_evolved_graph_transferred":False,
      "claim_scope":"source-level whole-population resource0 sign-carrier compositional integration; not graded value magnitude, natural ecology, or full evolved-graph transplantation",
      "sg55_formal_replaced":False,
      "sg56_development_promoted_as_formal":False,
    }


def _sg14_target():
    return json.loads(Path('protocols/targets/subject_vm_multifact_value_readout_selection_sg14_v1.json').read_text())

def _sg44_target():
    return json.loads(Path('protocols/targets/subject_vm_original_attribution_distributed_boundary_sg44_v1.json').read_text())


def target_payload() -> dict[str,Any]:
    c=FormalCriteria(); c.validate()
    historical=set(int(v) for v in _sg14_target()['formal_seeds'])|set(sg14.DEVELOPMENT_SEEDS)|set(sg55.FORMAL_SEEDS)|set(sg56.DEVELOPMENT_SEEDS)
    if historical & set(FORMAL_SEEDS): raise ValueError('SG-57 seeds overlap prior sources')
    return {
      "schema":TARGET_SCHEMA,"stage":STAGE,"parent_authority":PARENT_AUTHORITY,
      "formal_seeds":list(FORMAL_SEEDS),"physical_seed_map":[{"selection_seed":s,"physical_seed":PHYSICAL_SEEDS[s]} for s in FORMAL_SEEDS],
      "selection_arms":list(ARMS),"horizon_ticks":sg56.HORIZON_TICKS,"checkpoint_ticks":list(sg56.CHECKPOINT_TICKS),
      "criteria":asdict(c),"sg14_parameters_except_horizon":{k:v for k,v in _sg14_target()['parameters'].items() if k!='horizon_ticks'},
      "sg44_frozen_criteria":dict(_sg44_target()['criteria']),"physical_worlds":list(WORLDS),"physical_recodings":list(RECODINGS),
      "primary_physical_arm":PRIMARY_ARM,"positive_carrier_control_arms":list(CUT_ARMS),"control_arms":list(CONTROL_ARMS),
      "expected_selection_records":len(FORMAL_SEEDS)*len(ARMS),
      "physical_record_count_is_selection_derived":True,
      "physical_record_contract":"all final-alive intact entities x worlds x recodings x evolved-intact; every positive carrier additionally x three causal/write cuts; shared zero/controlled fixtures per source/world/recoding",
      "physical_record_count_is_selection-derived":True,
      "qualification":"at least 7/8 fresh sources pass population-sign selection, whole-population signed physical aggregate, injection/null/sign/causal controls, and controlled fixture health",
      "route_audit":route_audit(),"formal_evidence":True,
    }


def write_target(*, project:Path, output:Path)->dict[str,Any]:
    import os
    old=Path.cwd()
    try: os.chdir(project); core=target_payload()
    finally: os.chdir(old)
    ident=[]
    for rel in _source_paths():
        path=project/rel
        if not path.is_file(): raise FileNotFoundError(path)
        ident.append({"path":rel,"sha256":_sha256_file(path)})
    payload={**core,"source_identity":ident}; payload['canonical_sha256']=_canonical_sha256(payload); _write_json(output,payload); return payload


def verify_target(*, project:Path, target:Path)->dict[str,Any]:
    payload=json.loads(target.read_text()); canon=payload.get('canonical_sha256')
    if _canonical_sha256({k:v for k,v in payload.items() if k!='canonical_sha256'})!=canon: raise ValueError('SG-57 target canonical SHA mismatch')
    import os
    old=Path.cwd()
    try: os.chdir(project); core=target_payload()
    finally: os.chdir(old)
    if {k:v for k,v in payload.items() if k not in {'canonical_sha256','source_identity'}} != core: raise ValueError('SG-57 scientific payload mismatch')
    for row in payload['source_identity']:
        if _sha256_file(project/row['path'])!=row['sha256']: raise ValueError(f"SG-57 frozen source changed: {row['path']}")
    return {"status":"VERIFIED","target_sha256":canon,"source_count":len(payload['source_identity'])}


def _sign(v:float)->str:
    return 'positive' if v>EPS else ('negative' if v<-EPS else 'zero')

def _dist(vals)->dict[str,Any]: return sg56._distribution(vals)

def _rate(n:int,d:int)->float: return float(n/d) if d else 0.0


def _snapshot(sim:Simulation, storage:Any)->dict[str,Any]:
    alive=sg14._alive_rows(sim); gens=np.asarray(sim.entities.generation[alive],dtype=np.int64)
    gates=np.asarray([sg14._gate_vector(storage,int(r))[0] for r in alive.tolist()],dtype=np.float64)
    return {"alive":int(alive.size),"generation0_count":int(np.count_nonzero(gens==0)),"generation0_fraction":float(np.mean(gens==0)) if gens.size else 0.0,
            "mean_generation":float(np.mean(gens)) if gens.size else 0.0,"max_generation":int(np.max(gens)) if gens.size else 0,
            "resource0_all":_dist(gates),"resource0_generation0":_dist(gates[gens==0]),"resource0_descendants":_dist(gates[gens>0])}


def run_selection_record(*, seed:int, arm:str, runtime_dir:Path, target:dict[str,Any])->dict[str,Any]:
    if int(seed) not in FORMAL_SEEDS or arm not in ARMS: raise ValueError('SG-57 selection outside frozen panel')
    p=sg56.Parameters(); p.validate(); base=load_config(sg14.BASE_CONFIG); cfg=sg14._configured_world(base,seed=int(seed),p=p,evolve_readout=True)
    sim=Simulation(cfg,runtime_dir,backend='cpu'); sim.freeze_genotype=True; initial=sg14._alive_rows(sim)
    sim.entities.genotype[initial]=np.float32(0); sim.entities.energy[initial]=np.float32(p.initial_energy); sim.entities.integrity[initial]=np.float32(1)
    sim.entities.fertility[initial]=np.float32(p.initial_fertility); sim.entities.x[initial]=np.float32(.5); sim.entities.y[initial]=np.float32(.5)
    sg14._configure_graph(sim,initial,p,controlled_value=False); storage=sim.subject_vm.storage
    if storage is None: raise RuntimeError('SG-57 requires SubjectVM storage')
    founder_neutral=all(all(abs(v)<=EPS for v in sg14._gate_vector(storage,int(r))) for r in initial.tolist())
    budget=True; supply=[]; checkpoints=[]
    cumulative_exposure={k:0 for k in ('positive','negative','zero')}; cumulative_births={k:0 for k in cumulative_exposure}; cumulative_deaths={k:0 for k in cumulative_exposure}
    interval_exposure={k:0 for k in cumulative_exposure}; interval_births={k:0 for k in cumulative_exposure}; interval_deaths={k:0 for k in cumulative_exposure}
    for tick in range(p.horizon_ticks):
        sim.tick=tick; budget &= bool(sg14._fixed_global_resource_budget(sim,p)); before={}
        for row in sg14._alive_rows(sim).tolist():
            eid=int(sim.entities.entity_id[row]); vec=sg14._gate_vector(storage,int(row)); sign=_sign(float(vec[0])); before[eid]={'vector':vec,'sign':sign}
            cumulative_exposure[sign]+=1; interval_exposure[sign]+=1
        sim.step(); row_by_id=sg14._row_by_entity_id(sim); plan=sim.last_birth_allocation
        for parent_id,child_id in zip(np.asarray(plan.requests.parent_entity_ids,dtype=np.uint64).tolist(),np.asarray(plan.offspring_entity_ids,dtype=np.uint64).tolist(),strict=True):
            parent=before[int(parent_id)]; ps=parent['sign']; cumulative_births[ps]+=1; interval_births[ps]+=1; row=row_by_id.get(int(child_id))
            if row is None: raise RuntimeError('SG-57 newborn missing')
            cv=sg14._gate_vector(storage,row); pv=parent['vector']
            if all(abs(float(v))<=EPS for v in pv):
                dif=np.asarray(cv)-np.asarray(pv); changed=np.flatnonzero(np.abs(dif)>EPS)
                if changed.size==1 and int(changed[0])==0: supply.append(float(cv[0]))
        after={int(sim.entities.entity_id[r]) for r in sg14._alive_rows(sim).tolist()}
        for eid,row in before.items():
            if eid not in after: cumulative_deaths[row['sign']]+=1; interval_deaths[row['sign']]+=1
        if arm=='write-cut':
            alive=sg14._alive_rows(sim); storage.node_learned_bias_delta[alive]=np.float32(0); storage.edge_learned_forward_gate_delta[alive]=np.float32(0)
        done=tick+1
        if done in sg56.CHECKPOINT_TICKS:
            snap=_snapshot(sim,storage); snap.update({"tick":done,"neutral_parent_resource0_mutation_supply":_dist(supply),
              "interval_parent_sign_births":dict(interval_births),"interval_sign_deaths":dict(interval_deaths),"interval_entity_tick_exposure":dict(interval_exposure),
              "interval_parent_sign_birth_rate":{k:_rate(interval_births[k],interval_exposure[k]) for k in interval_exposure},
              "interval_sign_death_rate":{k:_rate(interval_deaths[k],interval_exposure[k]) for k in interval_exposure},
              "cumulative_parent_sign_births":dict(cumulative_births),"cumulative_sign_deaths":dict(cumulative_deaths),"cumulative_entity_tick_exposure":dict(cumulative_exposure),
              "total_births":int(sim.total_births),"total_deaths":int(sim.total_deaths)})
            checkpoints.append(snap); interval_exposure={k:0 for k in interval_exposure}; interval_births={k:0 for k in interval_births}; interval_deaths={k:0 for k in interval_deaths}
    alive=sg14._alive_rows(sim); manifest=[]
    for idx,row in enumerate(sorted(alive.tolist(), key=lambda r:int(sim.entities.entity_id[r]))):
        vec=sg14._gate_vector(storage,int(row)); manifest.append({"population_index":idx,"entity_id":int(sim.entities.entity_id[row]),"lineage_subject_id":int(sim.entities.lineage_subject_id[row]),
          "generation":int(sim.entities.generation[row]),"resource0_hereditary_modulation_gate":float(vec[0]),"hereditary_readout_vector_sha256":hashlib.sha256(np.asarray(vec,dtype=np.float32).tobytes()).hexdigest()})
    return {"schema":SELECTION_RECORD_SCHEMA,"stage":STAGE,"status":"FORMAL-SELECTION-RECORD","formal_evidence":True,"target_sha256":str(target['canonical_sha256']),
      "selection_seed":int(seed),"physical_seed":int(PHYSICAL_SEEDS[int(seed)]),"arm":arm,"founder_readout_exact_neutral":bool(founder_neutral),"resource_budget_exact_every_tick":bool(budget),
      "checkpoints":checkpoints,"final_population":manifest,"route_audit":route_audit()}


def _cp(record): return {int(x['tick']):x for x in record['checkpoints']}

def _balance(d): return float(d['positive_prevalence'])-float(d['negative_prevalence'])

def population_selection_gate(intact:dict[str,Any], cut:dict[str,Any])->dict[str,bool]:
    i=_cp(intact)[960]; c=_cp(cut)[960]; isup=i['neutral_parent_resource0_mutation_supply']; csup=c['neutral_parent_resource0_mutation_supply']
    return {
      "mechanism_healthy":bool(intact['founder_readout_exact_neutral'] and cut['founder_readout_exact_neutral'] and intact['resource_budget_exact_every_tick'] and cut['resource_budget_exact_every_tick']),
      "intact_supply_both_signs":int(isup['positive'])>0 and int(isup['negative'])>0,
      "write_cut_supply_both_signs":int(csup['positive'])>0 and int(csup['negative'])>0,
      "intact_final_positive_prevalence_gt_cut":float(i['resource0_all']['positive_prevalence'])>float(c['resource0_all']['positive_prevalence']),
      "intact_descendant_positive_prevalence_gt_cut":float(i['resource0_descendants']['positive_prevalence'])>float(c['resource0_descendants']['positive_prevalence']),
      "intact_final_sign_balance_positive":_balance(i['resource0_all'])>0.0,
      "intact_final_sign_balance_gt_cut":_balance(i['resource0_all'])>_balance(c['resource0_all']),
      "intact_descendant_sign_balance_positive":_balance(i['resource0_descendants'])>0.0,
      "intact_descendant_sign_balance_gt_cut":_balance(i['resource0_descendants'])>_balance(c['resource0_descendants']),
    }


def _donor(selection:dict[str,Any], idx:int)->dict[str,Any]:
    manifest=selection['final_population']
    if not 0<=int(idx)<len(manifest): raise ValueError('SG-57 population index outside final population')
    row=manifest[int(idx)]
    if int(row['population_index'])!=int(idx): raise ValueError('SG-57 population manifest index mismatch')
    return row


def donor_required_arms(gate:float)->tuple[str,...]:
    return (PRIMARY_ARM,*CUT_ARMS) if gate>EPS else (PRIMARY_ARM,)


def run_population_physical_record(*, selection_record:dict[str,Any], population_index:int, world:str, recoding:str, integration_arm:str, runtime_dir:Path, target:dict[str,Any])->dict[str,Any]:
    if selection_record.get('schema')!=SELECTION_RECORD_SCHEMA or selection_record.get('target_sha256')!=target.get('canonical_sha256') or selection_record.get('arm')!='intact':
        raise ValueError('SG-57 intact selection identity mismatch')
    donor=_donor(selection_record,population_index); gate=float(donor['resource0_hereditary_modulation_gate'])
    if integration_arm not in donor_required_arms(gate): raise ValueError('SG-57 physical arm not authorized for this carrier sign')
    raw,injection=sg54._physical_base(physical_seed=int(selection_record['physical_seed']),world=world,recoding=recoding,integration_arm=integration_arm,donor_gate=gate,runtime_dir=runtime_dir)
    return {"schema":PHYSICAL_RECORD_SCHEMA,"stage":STAGE,"status":"FORMAL-POPULATION-PHYSICAL-RECORD","formal_evidence":True,"target_sha256":str(target['canonical_sha256']),
      "selection_seed":int(selection_record['selection_seed']),"physical_seed":int(selection_record['physical_seed']),"record_role":"population","population_index":int(population_index),"donor_identity":donor,
      "world":world,"recoding":recoding,"integration_arm":integration_arm,"injection_audit":injection,"sg38_record":raw}


def run_control_physical_record(*, selection_seed:int, world:str, recoding:str, integration_arm:str, runtime_dir:Path, target:dict[str,Any])->dict[str,Any]:
    if int(selection_seed) not in FORMAL_SEEDS or integration_arm not in CONTROL_ARMS: raise ValueError('SG-57 control outside frozen panel')
    raw,injection=sg54._physical_base(physical_seed=PHYSICAL_SEEDS[int(selection_seed)],world=world,recoding=recoding,integration_arm=integration_arm,donor_gate=None,runtime_dir=runtime_dir)
    return {"schema":PHYSICAL_RECORD_SCHEMA,"stage":STAGE,"status":"FORMAL-CONTROL-PHYSICAL-RECORD","formal_evidence":True,"target_sha256":str(target['canonical_sha256']),
      "selection_seed":int(selection_seed),"physical_seed":PHYSICAL_SEEDS[int(selection_seed)],"record_role":"control","population_index":None,"donor_identity":None,
      "world":world,"recoding":recoding,"integration_arm":integration_arm,"injection_audit":injection,"sg38_record":raw}


def _sel_path(d:Path,seed:int,arm:str)->Path: return d/f"{seed}__{arm}.json"
def _pop_key(seed:int,idx:int,world:str,recoding:str,arm:str)->str: return f"{seed}__p{idx:04d}__{world}__{recoding}__{arm}"
def _ctl_key(seed:int,world:str,recoding:str,arm:str)->str: return f"{seed}__control__{world}__{recoding}__{arm}"

def _load(path:Path,target_sha:str)->dict[str,Any]:
    row=json.loads(path.read_text())
    if row.get('schema')!=PHYSICAL_RECORD_SCHEMA or row.get('target_sha256')!=target_sha: raise ValueError(f'SG-57 physical identity mismatch: {path.name}')
    return row

def _zero_null(pair):
    m=sg44._record_pair_metrics(pair['exposure-causal'][PRIMARY_ARM]['sg38_record'],pair['defense-causal'][PRIMARY_ARM]['sg38_record'])
    return all(abs(float(v))<=1e-12 for k,v in m.items() if k.endswith('edge') or k.endswith('physical'))


def assemble_formal(*, selection_dir:Path, physical_dir:Path, output_root:Path, target:dict[str,Any]):
    criteria=FormalCriteria(**target['criteria']); criteria.validate(); sg44c=sg44.FormalCriteria(**target['sg44_frozen_criteria']); sg44c.validate(); source_rows=[]; physical_count=0
    for seed in FORMAL_SEEDS:
        intact=json.loads(_sel_path(selection_dir,seed,'intact').read_text()); cut=json.loads(_sel_path(selection_dir,seed,'write-cut').read_text())
        for row in (intact,cut):
            if row.get('schema')!=SELECTION_RECORD_SCHEMA or row.get('target_sha256')!=target['canonical_sha256']: raise ValueError('SG-57 selection identity mismatch')
        pg=population_selection_gate(intact,cut); population_ok=all(pg.values()); controls={}; fixture={}
        for rec in RECODINGS:
            cpair={}
            for world in WORLDS:
                controls[(world,rec)]={}
                for arm in CONTROL_ARMS:
                    row=_load(physical_dir/f"{_ctl_key(seed,world,rec,arm)}.json",target['canonical_sha256']); physical_count+=1; controls[(world,rec)][arm]=row
                cpair[world]=controls[(world,rec)]['controlled-intact']['sg38_record']
            fm=sg44._record_pair_metrics(cpair['exposure-causal'],cpair['defense-causal'])
            fixture[rec]={"distributed_direction":bool(fm['edge_reweight_exposure_to_defense']>0 and fm['physical_reweight_exposure_to_defense']>0),
              "causal_floor":bool(float(cpair['exposure-causal']['causal_contained_gain'])>=sg44c.causal_physical_gain_floor and float(cpair['defense-causal']['causal_contained_gain'])>=sg44c.causal_physical_gain_floor and float(cpair['exposure-causal']['causal_edge_alignment'])>=sg44c.causal_edge_alignment_floor and float(cpair['defense-causal']['causal_edge_alignment'])>=sg44c.causal_edge_alignment_floor),"metrics":fm}
        agg={r:{'edge':[],'physical':[]} for r in RECODINGS}; donors=[]; injection_ok=True; zero_ok=True; pos_controls_ok=True; neg_sign_ok=True; pos_direction_ok=True
        for donor in intact['final_population']:
            idx=int(donor['population_index']); gate=float(donor['resource0_hereditary_modulation_gate']); recrows={}
            for rec in RECODINGS:
                pair={}; combo={}
                for world in WORLDS:
                    arms={}
                    for arm in donor_required_arms(gate):
                        row=_load(physical_dir/f"{_pop_key(seed,idx,world,rec,arm)}.json",target['canonical_sha256']); physical_count+=1; arms[arm]=row
                        inj=row['injection_audit']; injection_ok &= bool(inj['mapping_exact'] and inj['feedback_port_matches_fixed_physical_loss'] and inj['fresh_acquired_node_l1']==0.0 and inj['fresh_acquired_edge_l1']==0.0)
                    pair[world]=arms
                    if gate>EPS:
                        combo[world]=sg44._raw_combo_controls(arms[PRIMARY_ARM]['sg38_record'],{'causal-recall-cut':arms['evolved-causal-recall-cut']['sg38_record'],'noncausal-recall-cut':arms['evolved-noncausal-recall-cut']['sg38_record'],'plasticity-write-cut':arms['evolved-plasticity-write-cut']['sg38_record'],'zero-value':controls[(world,rec)]['zero-value']['sg38_record']},sg44c)
                        pos_controls_ok &= all(combo[world].values())
                m=sg44._record_pair_metrics(pair['exposure-causal'][PRIMARY_ARM]['sg38_record'],pair['defense-causal'][PRIMARY_ARM]['sg38_record']); agg[rec]['edge'].append(float(m['edge_reweight_exposure_to_defense'])); agg[rec]['physical'].append(float(m['physical_reweight_exposure_to_defense']))
                if abs(gate)<=EPS: zero_ok &= _zero_null(pair)
                elif gate<0: neg_sign_ok &= bool(m['edge_reweight_exposure_to_defense']<0 and m['physical_reweight_exposure_to_defense']<0)
                else: pos_direction_ok &= bool(m['edge_reweight_exposure_to_defense']>0 and m['physical_reweight_exposure_to_defense']>0)
                recrows[rec]={"metrics":m,"positive_carrier_controls":combo if gate>EPS else None}
            donors.append({"donor":donor,"recodings":recrows})
        aggregate={}; aggregate_ok=True
        for rec in RECODINGS:
            e=float(np.mean(np.asarray(agg[rec]['edge'],dtype=np.float64))) if agg[rec]['edge'] else 0.; ph=float(np.mean(np.asarray(agg[rec]['physical'],dtype=np.float64))) if agg[rec]['physical'] else 0.; ok=e>0 and ph>0; aggregate[rec]={"whole_population_mean_edge_reweight":e,"whole_population_mean_physical_reweight":ph,"positive_direction":ok,"entity_count":len(agg[rec]['edge'])}; aggregate_ok &= ok
        fixture_ok=all(v['distributed_direction'] and v['causal_floor'] for v in fixture.values()); source_ok=bool(population_ok and aggregate_ok and injection_ok and zero_ok and pos_controls_ok and neg_sign_ok and pos_direction_ok and fixture_ok)
        source_rows.append({"selection_seed":seed,"qualified":source_ok,"population_selection_gate":pg,"population_selection_qualified":population_ok,"whole_population_physical_aggregate":aggregate,
          "injection_audit_healthy":bool(injection_ok),"zero_carrier_null_healthy":bool(zero_ok),"positive_carrier_controls_healthy":bool(pos_controls_ok),"negative_carrier_signed_direction_healthy":bool(neg_sign_ok),"positive_carrier_direction_healthy":bool(pos_direction_ok),"controlled_fixture":fixture,
          "intact_final_population_resource0":_cp(intact)[960]['resource0_all'],"write_cut_final_population_resource0":_cp(cut)[960]['resource0_all'],"donors":donors})
    q=sum(int(s['qualified']) for s in source_rows); formal_ok=q>=criteria.required_source_count; status='QUALIFIED-WHOLE-POPULATION-EVOLVED-RESOURCE0-PHYSICAL-THOUGHTEVENT-INTEGRATION' if formal_ok else 'NOT-QUALIFIED-WHOLE-POPULATION-EVOLVED-RESOURCE0-PHYSICAL-THOUGHTEVENT-INTEGRATION'
    report={"schema":REPORT_SCHEMA,"stage":STAGE,"status":"FORMAL-COMPLETE","formal_status":status,"formal_qualified":formal_ok,"qualified_source_count":q,"required_source_count":criteria.required_source_count,"source_count":len(source_rows),"physical_record_count":physical_count,"target_sha256":target['canonical_sha256'],"sources":source_rows,"route_audit":route_audit(),"claim_boundary":route_audit()['claim_scope']}
    assessment={"schema":ASSESSMENT_SCHEMA,"formal_status":status,"formal_qualified":formal_ok,"qualified_source_count":q,"required_source_count":criteria.required_source_count,"source_verdicts":[{"selection_seed":s['selection_seed'],"qualified":s['qualified'],"population_selection_qualified":s['population_selection_qualified'],"whole_population_aggregate_positive":all(x['positive_direction'] for x in s['whole_population_physical_aggregate'].values())} for s in source_rows],"claim_boundary":route_audit()['claim_scope']}
    execution={"schema":EXECUTION_SCHEMA,"status":"COMPLETE","target_sha256":target['canonical_sha256'],"selection_records":len(FORMAL_SEEDS)*2,"expected_selection_records":target['expected_selection_records'],"physical_records":physical_count,"physical_record_count_is_selection_derived":True}
    output_root.mkdir(parents=True,exist_ok=True); _write_json(output_root/'formal_report.json',report); _write_json(output_root/'formal_assessment.json',assessment); _write_json(output_root/'execution.json',execution); return report,assessment,execution


def main():
    ap=argparse.ArgumentParser(description=__doc__); sub=ap.add_subparsers(dest='command',required=True)
    p=sub.add_parser('write-target'); p.add_argument('--project',type=Path,default=Path('.')); p.add_argument('--output',type=Path,required=True)
    p=sub.add_parser('verify-target'); p.add_argument('--project',type=Path,default=Path('.')); p.add_argument('--target',type=Path,required=True)
    p=sub.add_parser('selection-record'); p.add_argument('--project',type=Path,default=Path('.')); p.add_argument('--target',type=Path,required=True); p.add_argument('--seed',type=int,required=True); p.add_argument('--arm',choices=ARMS,required=True); p.add_argument('--runtime-dir',type=Path,required=True); p.add_argument('--output',type=Path,required=True)
    p=sub.add_parser('population-physical-record'); p.add_argument('--project',type=Path,default=Path('.')); p.add_argument('--target',type=Path,required=True); p.add_argument('--selection-record',type=Path,required=True); p.add_argument('--population-index',type=int,required=True); p.add_argument('--world',choices=WORLDS,required=True); p.add_argument('--recoding',choices=RECODINGS,required=True); p.add_argument('--arm',choices=(PRIMARY_ARM,*CUT_ARMS),required=True); p.add_argument('--runtime-dir',type=Path,required=True); p.add_argument('--output',type=Path,required=True)
    p=sub.add_parser('control-physical-record'); p.add_argument('--project',type=Path,default=Path('.')); p.add_argument('--target',type=Path,required=True); p.add_argument('--selection-seed',type=int,required=True); p.add_argument('--world',choices=WORLDS,required=True); p.add_argument('--recoding',choices=RECODINGS,required=True); p.add_argument('--arm',choices=CONTROL_ARMS,required=True); p.add_argument('--runtime-dir',type=Path,required=True); p.add_argument('--output',type=Path,required=True)
    p=sub.add_parser('assemble-formal'); p.add_argument('--project',type=Path,default=Path('.')); p.add_argument('--target',type=Path,required=True); p.add_argument('--selection-dir',type=Path,required=True); p.add_argument('--physical-dir',type=Path,required=True); p.add_argument('--output-root',type=Path,required=True)
    a=ap.parse_args(); project=a.project.resolve()
    if a.command=='write-target': print(json.dumps({"target_sha256":write_target(project=project,output=a.output)['canonical_sha256']})); return
    target=json.loads(a.target.read_text()); verify_target(project=project,target=a.target)
    if a.command=='verify-target': print(json.dumps(verify_target(project=project,target=a.target),indent=2)); return
    if a.command=='selection-record': _write_json(a.output,run_selection_record(seed=a.seed,arm=a.arm,runtime_dir=a.runtime_dir,target=target)); return
    if a.command=='population-physical-record': _write_json(a.output,run_population_physical_record(selection_record=json.loads(a.selection_record.read_text()),population_index=a.population_index,world=a.world,recoding=a.recoding,integration_arm=a.arm,runtime_dir=a.runtime_dir,target=target)); return
    if a.command=='control-physical-record': _write_json(a.output,run_control_physical_record(selection_seed=a.selection_seed,world=a.world,recoding=a.recoding,integration_arm=a.arm,runtime_dir=a.runtime_dir,target=target)); return
    report,assessment,execution=assemble_formal(selection_dir=a.selection_dir,physical_dir=a.physical_dir,output_root=a.output_root,target=target); print(json.dumps({"assessment":assessment,"execution":execution},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
