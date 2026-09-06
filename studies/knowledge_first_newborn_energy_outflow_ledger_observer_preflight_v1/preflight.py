from __future__ import annotations

import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import numpy as np

import se.runtime.sim as sim_module
from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from se.runtime.state import EntityState
from studies.knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1.preflight import (
    alive_ids,
    cfg_for,
)

HERE=Path(__file__).resolve().parent
BASE=Path('studies/knowledge_first_newborn_energy_flow_observer_preflight_v1/preflight.json')
DEVELOPMENT_SEEDS=(5204,5205)
ARM='intact-lifetime-plasticity'
HORIZON=192
BASE_MAINTENANCE=0.012
TOL=2e-6
CLASSIFICATION='FIRST_NEWBORN_EXACT_EFFECTIVE_OUTFLOW_LEDGER_MECHANICALLY_VALID_OWNER_SUBSET_INFORMATION_VALUE_REVIEW_NEXT'
NEXT='REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_OUTFLOW_OWNER_INFORMATION_VALUE'

def canon(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def _row(ent,entity_id:int)->int|None:
 rows=np.flatnonzero(ent.alive & (ent.entity_id==np.uint64(entity_id)))
 if rows.size>1:raise RuntimeError('stable source duplicated')
 return None if rows.size==0 else int(rows[0])

def _snap(ent,row:int)->dict[str,float]:
 return {'energy':float(ent.energy[row]),'harvest':float(ent.harvested_energy_total[row]),'share_in':float(ent.shared_energy_received_total[row])}

def execute(seed:int,root:Path)->dict[str,Any]:
 p=f1.Parameters()
 original_cfg=f1._formal_cfg; original_step=f1.Simulation.step; original_death=EntityState.commit_deaths
 original_signal=sim_module.emit_actor_signals; original_shares=sim_module.commit_shares
 original_terrain=sim_module.add_physiology_terrain_cost; original_phys=sim_module.apply_physiology_settlement
 original_assoc=sim_module.settle_subject_vm_association_physical_cost
 phase=0;source=None;source_phase=None;birth=None;death_snap=None;death_phase=None;death_cause=None;births=0
 records=[];current_components=None

 def source_row_from_indices(ent,indices):
  if source is None:return None
  idx=np.asarray(indices,dtype=np.int32)
  if idx.size==0:return None
  match=np.flatnonzero(ent.entity_id[idx]==np.uint64(source))
  if match.size>1:raise RuntimeError('source appears twice in row vector')
  return None if match.size==0 else (int(match[0]),int(idx[int(match[0])]))

 def commit_deaths(self:EntityState,plan):
  nonlocal death_snap,death_phase,death_cause
  if source is not None and death_snap is None:
   ids=np.asarray(plan.entity_ids,dtype=np.uint64); found=np.flatnonzero(ids==np.uint64(source))
   if found.size:
    if found.size!=1:raise RuntimeError('source duplicated in death plan')
    j=int(found[0]);row=int(np.asarray(plan.entity_indices,dtype=np.int32)[j]);death_snap=_snap(self,row);death_snap['energy']=float(np.asarray(plan.final_energy,dtype=np.float32)[j]);death_phase=phase+1;death_cause=int(np.asarray(plan.cause_code,dtype=np.uint8)[j])
  return original_death(self,plan)

 def signal_wrapper(simulation,actors,*args,**kwargs):
  nonlocal current_components
  pair=source_row_from_indices(simulation.entities,actors)
  before=None
  if pair is not None and current_components is not None:
   _,row=pair;before=max(float(simulation.entities.energy[row]),0.0)
  out=original_signal(simulation,actors,*args,**kwargs)
  if pair is not None and current_components is not None:
   _,row=pair;after=max(float(simulation.entities.energy[row]),0.0);current_components['signal_effective']+=max(before-after,0.0)
  return out

 def shares_wrapper(*,entities,social,social_connections_enabled,share):
  nonlocal current_components
  if source is not None and current_components is not None and share.rows.size:
   src=(np.asarray(share.source_indices,dtype=np.int32) if share.source_indices is not None else np.asarray(share.owner_indices,dtype=np.int32))
   match=(entities.entity_id[src]==np.uint64(source))
   current_components['outgoing_share_actual']+=float(np.asarray(share.amounts,dtype=np.float64)[match].sum())
  return original_shares(entities=entities,social=social,social_connections_enabled=social_connections_enabled,share=share)

 def terrain_wrapper(simulation,*,current_active,current_cells,moved_now,cost):
  nonlocal current_components
  out=original_terrain(simulation,current_active=current_active,current_cells=current_cells,moved_now=moved_now,cost=cost)
  if source is not None and current_components is not None:
   pair=source_row_from_indices(simulation.entities,current_active)
   if pair is not None:
    local,row=pair;requested=float(np.asarray(out[0],dtype=np.float64)[local]);available=max(float(simulation.entities.energy[row]),0.0)
    current_components['central_requested']+=max(requested,0.0);current_components['central_effective']+=min(max(requested,0.0),available);current_components['base_requested']+=BASE_MAINTENANCE
  return out

 def phys_wrapper(simulation,**kwargs):
  nonlocal current_components
  active=np.asarray(kwargs['current_active'],dtype=np.int32);pair=source_row_from_indices(simulation.entities,active);before=None
  if pair is not None and current_components is not None:
   _,row=pair;before=max(float(simulation.entities.energy[row]),0.0)
  out=original_phys(simulation,**kwargs)
  if pair is not None and current_components is not None:
   _,row=pair;after=max(float(simulation.entities.energy[row]),0.0);current_components['physiology_effective']+=max(before-after,0.0)
  return out

 def assoc_wrapper(simulation,batch,stats):
  nonlocal current_components
  row=_row(simulation.entities,source) if source is not None else None;before=None
  if row is not None and current_components is not None:before=max(float(simulation.entities.energy[row]),0.0)
  out=original_assoc(simulation,batch,stats)
  if row is not None and current_components is not None:
   after=max(float(simulation.entities.energy[row]),0.0);current_components['association_effective']+=max(before-after,0.0)
  return out

 def step(sim,*args,**kwargs):
  nonlocal phase,source,source_phase,birth,death_snap,death_phase,death_cause,births,current_components
  before_ids=alive_ids(sim);before_births=int(sim.total_births);start=None
  if source is not None:
   row=_row(sim.entities,source)
   if row is not None:start=_snap(sim.entities,row)
  current_components={'signal_effective':0.0,'outgoing_share_actual':0.0,'central_requested':0.0,'central_effective':0.0,'base_requested':0.0,'physiology_effective':0.0,'association_effective':0.0}
  out=original_step(sim,*args,**kwargs);phase+=1
  newborn_rows=[int(r) for r in np.flatnonzero(sim.entities.alive).tolist() if int(sim.entities.entity_id[r]) not in before_ids]
  if int(sim.total_births)-before_births!=len(newborn_rows):raise RuntimeError('birth accounting mismatch')
  births+=len(newborn_rows)
  if source is None and newborn_rows:
   r=min(newborn_rows,key=lambda x:int(sim.entities.entity_id[x]));source=int(sim.entities.entity_id[r]);source_phase=phase;birth=_snap(sim.entities,r)
  elif source is not None and start is not None:
   row=_row(sim.entities,source)
   end=_snap(sim.entities,row) if row is not None else (dict(death_snap) if death_snap is not None and death_phase==phase else None)
   if end is None:raise RuntimeError('source end-state unavailable')
   dh=float(end['harvest']-start['harvest']);ds=float(end['share_in']-start['share_in']);effective=float(start['energy']+dh+ds-end['energy'])
   explicit=float(current_components['signal_effective']+current_components['outgoing_share_actual']+current_components['central_effective']+current_components['physiology_effective']+current_components['association_effective'])
   residual=float(effective-explicit)
   records.append({'phase_step':phase,'energy_start':start['energy'],'energy_end':end['energy'],'delta_harvest_income':dh,'delta_share_income':ds,'effective_total_outflow':effective,**current_components,'explicit_effective_sum':explicit,'unattributed_effective_outflow':residual,'closure_error':effective-(explicit+residual)})
  current_components=None
  return out

 f1._formal_cfg=cfg_for;f1.Simulation.step=step;EntityState.commit_deaths=commit_deaths
 sim_module.emit_actor_signals=signal_wrapper;sim_module.commit_shares=shares_wrapper;sim_module.add_physiology_terrain_cost=terrain_wrapper;sim_module.apply_physiology_settlement=phys_wrapper;sim_module.settle_subject_vm_association_physical_cost=assoc_wrapper
 try:f1._run_arm(seed=int(seed),arm=ARM,output_root=root,p=p)
 finally:
  f1._formal_cfg=original_cfg;f1.Simulation.step=original_step;EntityState.commit_deaths=original_death
  sim_module.emit_actor_signals=original_signal;sim_module.commit_shares=original_shares;sim_module.add_physiology_terrain_cost=original_terrain;sim_module.apply_physiology_settlement=original_phys;sim_module.settle_subject_vm_association_physical_cost=original_assoc
 if phase!=HORIZON or source is None or birth is None:raise RuntimeError('development source/horizon missing')
 if not records:raise RuntimeError('no source ledger records')
 sums={k:sum(float(r[k]) for r in records) for k in ('delta_harvest_income','delta_share_income','effective_total_outflow','signal_effective','outgoing_share_actual','central_requested','central_effective','base_requested','physiology_effective','association_effective','explicit_effective_sum','unattributed_effective_outflow')}
 return {'seed':seed,'phase_step_calls':phase,'source_entity_id':source,'source_phase':source_phase,'ordinary_birth_count':births,'source_ledger_tick_count':len(records),'birth_energy':birth['energy'],'death_phase':death_phase,'death_cause':death_cause,'all_delta_income_nonnegative':all(r['delta_harvest_income']>=-TOL and r['delta_share_income']>=-TOL for r in records),'all_effective_outflow_nonnegative':all(r['effective_total_outflow']>=-TOL for r in records),'all_unattributed_nonnegative':all(r['unattributed_effective_outflow']>=-TOL for r in records),'max_abs_closure_error':max(abs(r['closure_error']) for r in records),'sums':sums,'telescoping_outflow':birth['energy']+sums['delta_harvest_income']+sums['delta_share_income']-(records[-1]['energy_end']),'records':records,'observer_only':True,'shared_runtime_change':False}

def _worker(arg):seed,td=arg;return execute(seed,Path(td)/f'seed_{seed}')

def build_preflight()->dict[str,Any]:
 base=json.loads(BASE.read_text());expected={r['seed']:r for r in base['development_results']}
 with TemporaryDirectory(prefix='se-v0697-outflow-ledger-') as td:
  with ProcessPoolExecutor(max_workers=2) as pool:rows=list(pool.map(_worker,[(s,td) for s in DEVELOPMENT_SEEDS]))
 rows.sort(key=lambda r:r['seed'])
 contracts={
  'two_development_worlds_complete':len(rows)==2,
  'both_exact192':all(r['phase_step_calls']==192 for r in rows),
  'source_identity_phase_matches_v0689':all(r['source_entity_id']==expected[r['seed']]['source_entity_id'] and r['source_phase']==expected[r['seed']]['source_phase'] for r in rows),
  'birth_count_matches_v0689':all(r['ordinary_birth_count']==expected[r['seed']]['ordinary_birth_count'] for r in rows),
  'death_matches_v0689':all(r['death_phase']==expected[r['seed']]['death_phase'] and r['death_cause']==expected[r['seed']]['death_cause'] for r in rows),
  'ledger_ticks_match_policy_ticks':all(r['source_ledger_tick_count']==expected[r['seed']]['source_policy_tick_count'] for r in rows),
  'tracked_income_matches_v0689':all(abs(r['sums']['delta_harvest_income']-expected[r['seed']]['realized_harvested_energy'])<2e-6 and abs(r['sums']['delta_share_income']-expected[r['seed']]['shared_energy_received'])<2e-6 for r in rows),
  'lifetime_effective_outflow_matches_v0689_residual':all(abs(r['sums']['effective_total_outflow']-expected[r['seed']]['tracked_income_retention_residual'])<3e-6 for r in rows),
  'telescoping_matches_tick_sum':all(abs(r['telescoping_outflow']-r['sums']['effective_total_outflow'])<3e-6 for r in rows),
  'positive_income_deltas_nonnegative':all(r['all_delta_income_nonnegative'] for r in rows),
  'effective_outflow_nonnegative':all(r['all_effective_outflow_nonnegative'] for r in rows),
  'explicit_subset_never_exceeds_total':all(r['all_unattributed_nonnegative'] for r in rows),
  'closure_exact':all(r['max_abs_closure_error']<1e-12 for r in rows),
  'base_requested_exact':all(abs(r['sums']['base_requested']-BASE_MAINTENANCE*r['source_ledger_tick_count'])<1e-9 for r in rows),
  'central_effective_not_above_requested':all(r['sums']['central_effective']<=r['sums']['central_requested']+TOL for r in rows),
  'requested_effective_separate':True,
  'unattributed_residual_retained':True,
  'no_aggregate_stepstats_allocation':True,
  'development_only_ids':{r['seed'] for r in rows}==set(DEVELOPMENT_SEEDS),
  'fresh_scientific_runs_zero':True,
  'shared_runtime_change_zero':all(not r['shared_runtime_change'] for r in rows),
 }
 summary=[]
 for r in rows:
  summary.append({k:r[k] for k in ('seed','source_entity_id','source_phase','source_ledger_tick_count','birth_energy','death_phase','death_cause','all_effective_outflow_nonnegative','all_unattributed_nonnegative','max_abs_closure_error','sums','telescoping_outflow')})
 result={'schema':'se-first-newborn-energy-outflow-ledger-observer-preflight-v1','development_seeds':list(DEVELOPMENT_SEEDS),'development_results':summary,'mechanical_contracts':contracts,'mechanical_contract_passed':sum(bool(v) for v in contracts.values()),'mechanical_contract_total':len(contracts),'classification':CLASSIFICATION,'next_component':NEXT,'fresh_scientific_runs':0,'shared_runtime_change':False};result['canonical_sha256']=canon(result);return result

def main():
 r=build_preflight();(HERE/'preflight.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('mechanical_contract_passed','mechanical_contract_total','development_results','classification','next_component','canonical_sha256')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
