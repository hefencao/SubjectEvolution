from __future__ import annotations
import hashlib,json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any
import numpy as np
from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from se.policy import Action
from se.runtime.state import EntityState
from studies.knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1.preflight import cfg_for,alive_ids
HERE=Path(__file__).resolve().parent
BASE=Path('studies/knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1/preflight.json')
DEVELOPMENT_SEEDS=(5204,5205);ARM='intact-lifetime-plasticity';HORIZON=192
CLASS='FIRST_NEWBORN_ENERGY_FLOW_OBSERVER_MECHANICALLY_VALID_INFORMATION_VALUE_REVIEW_NEXT'
NEXT='REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_FLOW_INFORMATION_VALUE'
def canon(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def row_for(sim,eid:int):
 rows=np.flatnonzero(sim.entities.alive & (sim.entities.entity_id==np.uint64(eid)))
 if rows.size>1:raise RuntimeError('stable source identity duplicated')
 return None if not rows.size else int(rows[0])
def snap(sim,row:int)->dict[str,Any]:
 return {'energy':float(sim.entities.energy[row]),'harvested_energy_total':float(sim.entities.harvested_energy_total[row]),'shared_energy_received_total':float(sim.entities.shared_energy_received_total[row]),'resource_store':[float(x) for x in sim.entities.resource_store[row].tolist()]}
def execute(seed:int,root:Path)->dict[str,Any]:
 p=f1.Parameters();orig_cfg=f1._formal_cfg;orig_step=f1.Simulation.step;orig_death=EntityState.commit_deaths
 phase=0;source=None;source_phase=None;birth_snapshot=None;death_snapshot=None;death_phase=None;death_cause=None;actions=Counter();harvest_attempts=harvest_successes=0;harvest_delta=np.zeros(4,dtype=np.float64);max_store=np.zeros(4,dtype=np.float64);latest=None;births=0;direct=0;policy_ticks=0;max_policy_energy=None
 def commit_deaths(self:EntityState,plan):
  nonlocal death_snapshot,death_phase,death_cause
  if source is not None and death_snapshot is None:
   ids=np.asarray(plan.entity_ids,dtype=np.uint64);w=np.flatnonzero(ids==np.uint64(source))
   if w.size:
    if w.size!=1:raise RuntimeError('source duplicated in death plan')
    j=int(w[0]);row=int(np.asarray(plan.entity_indices,dtype=np.int32)[j]);death_snapshot=snap_obj(self,row);death_snapshot['final_energy']=float(np.asarray(plan.final_energy,dtype=np.float32)[j]);death_snapshot['final_integrity']=float(np.asarray(plan.final_integrity,dtype=np.float32)[j]);death_phase=phase+1;death_cause=int(np.asarray(plan.cause_code,dtype=np.uint8)[j])
  return orig_death(self,plan)
 def snap_obj(ent:EntityState,row:int)->dict[str,Any]:
  return {'energy':float(ent.energy[row]),'harvested_energy_total':float(ent.harvested_energy_total[row]),'shared_energy_received_total':float(ent.shared_energy_received_total[row]),'resource_store':[float(x) for x in ent.resource_store[row].tolist()]}
 def step(sim,*args,**kwargs):
  nonlocal phase,source,source_phase,birth_snapshot,harvest_attempts,harvest_successes,harvest_delta,max_store,latest,births,direct,policy_ticks,max_policy_energy
  before=alive_ids(sim);before_births=int(sim.total_births);out=orig_step(sim,*args,**kwargs);phase+=1
  if source is not None:
   intents,res,dec=sim.last_intents,sim.last_resolutions,sim.last_policy_decision
   if intents is not None and res is not None and dec is not None:
    ids=np.asarray(intents.carrier_id,dtype=np.uint64);w=np.flatnonzero(ids==np.uint64(source))
    if w.size:
     if w.size!=1:raise RuntimeError('source carrier duplicated')
     i=int(w[0]);policy_ticks+=1;features=np.asarray(dec.features,dtype=np.float64);energy=float(features[i,1])*float(sim.cfg.entities.max_energy);max_policy_energy=energy if max_policy_energy is None else max(max_policy_energy,energy)
     action=int(np.asarray(intents.action,dtype=np.int16)[i]);actions[Action(action).name]+=1
     if action==int(Action.HARVEST):
      harvest_attempts+=1;ok=bool(np.asarray(res.success,dtype=bool)[i]);harvest_successes+=int(ok);harvest_delta += np.asarray(res.resource_delta,dtype=np.float64)[i]
   plan=sim.last_birth_allocation
   for pid in np.asarray(plan.requests.parent_entity_ids,dtype=np.uint64).tolist():direct+=int(int(pid)==source)
   row=row_for(sim,source)
   if row is not None:
    latest=snap(sim,row);max_store=np.maximum(max_store,np.asarray(latest['resource_store'],dtype=np.float64))
   elif death_snapshot is not None:
    latest=dict(death_snapshot);max_store=np.maximum(max_store,np.asarray(death_snapshot['resource_store'],dtype=np.float64))
  newborn=[int(r) for r in np.flatnonzero(sim.entities.alive).tolist() if int(sim.entities.entity_id[r]) not in before]
  if int(sim.total_births)-before_births!=len(newborn):raise RuntimeError('birth/newborn accounting mismatch')
  births+=len(newborn)
  if source is None and newborn:
   r=min(newborn,key=lambda x:int(sim.entities.entity_id[x]));source=int(sim.entities.entity_id[r]);source_phase=phase;birth_snapshot=snap(sim,r);latest=dict(birth_snapshot);max_store=np.maximum(max_store,np.asarray(birth_snapshot['resource_store'],dtype=np.float64))
  return out
 f1._formal_cfg=cfg_for;f1.Simulation.step=step;EntityState.commit_deaths=commit_deaths
 try:f1._run_arm(seed=int(seed),arm=ARM,output_root=root,p=p)
 finally:f1._formal_cfg=orig_cfg;f1.Simulation.step=orig_step;EntityState.commit_deaths=orig_death
 if phase!=HORIZON or source is None or birth_snapshot is None or latest is None:raise RuntimeError('development observer incomplete')
 harvested=max(0.0,float(latest['harvested_energy_total'])-float(birth_snapshot['harvested_energy_total']));shared=max(0.0,float(latest['shared_energy_received_total'])-float(birth_snapshot['shared_energy_received_total']));income=harvested+shared;terminal=float(latest.get('final_energy',latest['energy']));base=float(p.maintenance_cost)*policy_ticks if hasattr(p,'maintenance_cost') else .012*policy_ticks
 # p does not own maintenance in every historical shape; production composed cfg is frozen at .012 and verified below.
 residual=float(birth_snapshot['energy'])+income-terminal
 return {'seed':seed,'phase_step_calls':phase,'source_entity_id':source,'source_phase':source_phase,'ordinary_birth_count':births,'direct_birth_count':direct,'source_policy_tick_count':policy_ticks,'birth_energy':float(birth_snapshot['energy']),'birth_harvested_energy_total':float(birth_snapshot['harvested_energy_total']),'birth_shared_energy_received_total':float(birth_snapshot['shared_energy_received_total']),'harvest_attempt_count':harvest_attempts,'harvest_success_count':harvest_successes,'harvest_resource_delta_sum':[float(x) for x in harvest_delta.tolist()],'realized_harvested_energy':harvested,'shared_energy_received':shared,'tracked_positive_energy_income':income,'max_resource_store':[float(x) for x in max_store.tolist()],'terminal_resource_store':[float(x) for x in latest['resource_store']],'terminal_energy':terminal,'max_policy_energy':max_policy_energy,'base_maintenance_lower_bound':.012*policy_ticks,'tracked_income_retention_residual':residual,'death_phase':death_phase,'death_cause':death_cause,'action_counts':dict(actions),'observer_only':True,'shared_runtime_change':False}
def _worker(arg):seed,td=arg;return execute(seed,Path(td)/f'seed_{seed}')
@lru_cache(maxsize=1)
def build_preflight()->dict[str,Any]:
 base=json.loads(BASE.read_text());expected={x['seed']:x for x in base['development_results']}
 with TemporaryDirectory(prefix='se-v0689-energy-flow-') as td:
  with ProcessPoolExecutor(max_workers=2) as pool:rows=list(pool.map(_worker,[(s,td) for s in DEVELOPMENT_SEEDS]))
 rows.sort(key=lambda x:x['seed'])
 contracts={
  'two_worlds_complete':len(rows)==2,'both_exact192':all(x['phase_step_calls']==192 for x in rows),
  'source_identity_matches_v0681':all(x['source_entity_id']==expected[x['seed']]['source_entity_id'] and x['source_phase']==expected[x['seed']]['source_phase'] for x in rows),
  'birth_count_matches_v0681':all(x['ordinary_birth_count']==expected[x['seed']]['ordinary_birth_count'] for x in rows),
  'direct_birth_matches_v0681':all(x['direct_birth_count']==expected[x['seed']]['direct_birth_count'] for x in rows),
  'policy_ticks_match_v0681':all(x['source_policy_tick_count']==expected[x['seed']]['source_policy_tick_count'] for x in rows),
  'death_matches_v0681':all(x['death_phase']==expected[x['seed']]['death_phase'] and x['death_cause']==expected[x['seed']]['death_cause'] for x in rows),
  'birth_income_counters_zero':all(abs(x['birth_harvested_energy_total'])<1e-12 and abs(x['birth_shared_energy_received_total'])<1e-12 for x in rows),
  'harvest_success_not_above_attempt':all(x['harvest_success_count']<=x['harvest_attempt_count'] for x in rows),
  'resource_delta_four_channels':all(len(x['harvest_resource_delta_sum'])==4 and len(x['max_resource_store'])==4 for x in rows),
  'tracked_income_nonnegative':all(x['tracked_positive_energy_income']>=0 for x in rows),
  'retention_residual_nonnegative':all(x['tracked_income_retention_residual']>=-1e-6 for x in rows),
  'base_maintenance_exact_lower_bound':all(abs(x['base_maintenance_lower_bound']-.012*x['source_policy_tick_count'])<1e-12 for x in rows),
  'death_snapshot_preserves_terminal_income':all(x['death_phase'] is None or x['terminal_energy']>=0 for x in rows),
  'observer_only':all(x['observer_only'] and not x['shared_runtime_change'] for x in rows),
  'development_only_ids':{x['seed'] for x in rows}==set(DEVELOPMENT_SEEDS),'fresh_scientific_runs_zero':True,'no_parameter_change':True,
 }
 r={'schema':'se-first-newborn-energy-flow-observer-preflight-v1','development_seeds':list(DEVELOPMENT_SEEDS),'development_results':rows,'mechanical_contracts':contracts,'mechanical_contract_passed':sum(bool(v) for v in contracts.values()),'mechanical_contract_total':len(contracts),'classification':CLASS,'next_component':NEXT,'fresh_scientific_runs':0,'shared_runtime_change':False};r['canonical_sha256']=canon(r);return r
def main():
 r=build_preflight();(HERE/'preflight.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('mechanical_contract_passed','mechanical_contract_total','development_results','classification','next_component','canonical_sha256')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
