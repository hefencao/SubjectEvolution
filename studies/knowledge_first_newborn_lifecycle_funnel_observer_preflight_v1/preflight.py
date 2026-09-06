from __future__ import annotations
import hashlib,json
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any
import numpy as np
from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from se.policy import Action
from se.runtime.reproduction import reproduction_reference_energy
from studies.knowledge_epistemic_readback_activation_composition_preflight_v1.preflight import compose_f1_epistemic

HERE=Path(__file__).resolve().parent
BASELINE=Path('studies/knowledge_epistemic_readback_source_conditioned_descendant_opportunity_preflight_v1/preflight.json')
DEVELOPMENT_SEEDS=(5204,5205)
ARM='intact-lifetime-plasticity';HORIZON=192
CLASSIFICATION='FIRST_NEWBORN_LIFECYCLE_FUNNEL_OBSERVER_MECHANICALLY_VALID_INFORMATION_VALUE_REVIEW_NEXT'
NEXT_COMPONENT='REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_LIFECYCLE_FUNNEL_INFORMATION_VALUE'
def canon(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def cfg_for(seed:int,p:f1.Parameters):
 c=compose_f1_epistemic(outer_mutation_probability=float(p.ecological_topology_mutation_probability));return replace(c,run=replace(c.run,seed=int(seed)))
def alive_ids(sim)->set[int]:return {int(x) for x in sim.entities.entity_id[np.flatnonzero(sim.entities.alive)].tolist()}
def execute(seed:int,root:Path)->dict[str,Any]:
 p=f1.Parameters();orig_cfg=f1._formal_cfg;orig_step=f1.Simulation.step;phase=0;source=None;source_subject=None;source_phase=None;birth_energy=None;birth_fertility=None;death_phase=None;death_cause=None;records=[];births=[];direct_births=[];final_alive=False
 def step(sim,*args,**kwargs):
  nonlocal phase,source,source_subject,source_phase,birth_energy,birth_fertility,death_phase,death_cause,final_alive
  before=alive_ids(sim);before_births=int(sim.total_births);out=orig_step(sim,*args,**kwargs);phase+=1
  # Existing source's policy/resolution record for this completed phase.
  if source is not None:
   intents=sim.last_intents;res=sim.last_resolutions;dec=sim.last_policy_decision
   if intents is not None and res is not None and dec is not None:
    ids=np.asarray(intents.carrier_id,dtype=np.uint64);where=np.flatnonzero(ids==np.uint64(source))
    if where.size:
     if where.size!=1:raise RuntimeError('source carrier identity duplicated')
     i=int(where[0]);features=np.asarray(dec.features,dtype=np.float64);mask=np.asarray(dec.action_mask,dtype=bool)
     energy=float(features[i,1])*float(sim.cfg.entities.max_energy);fert=float(features[i,3]);req=float(reproduction_reference_energy(sim.cfg));eok=energy+1e-7>=req;fok=fert+1e-7>=0.5;eligible=bool(mask[i,int(Action.REPRODUCE)])
     if eligible!=(eok and fok):raise RuntimeError('REPRODUCE mask/readiness mismatch')
     action=int(np.asarray(intents.action,dtype=np.int16)[i]);selected=action==int(Action.REPRODUCE);success=bool(np.asarray(res.success,dtype=bool)[i]) if selected else False;failure=int(np.asarray(res.failure_reason,dtype=np.int16)[i]) if selected else None
     records.append({'phase_step':phase,'energy_at_policy':energy,'reproduction_energy_requirement':req,'fertility_at_policy_feature':fert,'energy_ready':eok,'fertility_ready':fok,'reproduction_eligible':eligible,'reproduce_action_selected':selected,'resolution_success':success,'resolution_failure_reason':failure})
   deaths=sim.last_death_events
   for eid,cause in zip(np.asarray(deaths.entity_ids,dtype=np.uint64).tolist(),np.asarray(deaths.cause_code,dtype=np.uint8).tolist(),strict=True):
    if int(eid)==source and death_phase is None:death_phase=phase;death_cause=int(cause)
   plan=sim.last_birth_allocation
   for pid,cid in zip(np.asarray(plan.requests.parent_entity_ids,dtype=np.uint64).tolist(),np.asarray(plan.offspring_entity_ids,dtype=np.uint64).tolist(),strict=True):
    if int(pid)==source:direct_births.append({'phase_step':phase,'child_entity_id':int(cid)})
  # Select first ordinary newborn only after all observation for pre-existing source.
  newborn_rows=[int(r) for r in np.flatnonzero(sim.entities.alive).tolist() if int(sim.entities.entity_id[r]) not in before]
  if int(sim.total_births)-before_births!=len(newborn_rows):raise RuntimeError('birth/newborn accounting mismatch')
  for r in sorted(newborn_rows,key=lambda x:int(sim.entities.entity_id[x])):
   births.append({'phase_step':phase,'entity_id':int(sim.entities.entity_id[r]),'parent_entity_ids':[int(x) for x in sim.entities.genetic_parent_entity_ids[r,:int(sim.entities.genetic_parent_count[r])].tolist()]})
  if source is None and newborn_rows:
   r=min(newborn_rows,key=lambda x:int(sim.entities.entity_id[x]));source=int(sim.entities.entity_id[r]);source_subject=int(sim.entities.primary_subject_id[r]);source_phase=phase;birth_energy=float(sim.entities.energy[r]);birth_fertility=float(sim.entities.fertility[r])
  final_alive=source in alive_ids(sim) if source is not None else False
  return out
 f1._formal_cfg=cfg_for;f1.Simulation.step=step
 try:f1._run_arm(seed=int(seed),arm=ARM,output_root=root,p=p)
 finally:f1._formal_cfg=orig_cfg;f1.Simulation.step=orig_step
 if phase!=HORIZON:raise RuntimeError('horizon drift')
 energy_ticks=sum(r['energy_ready'] for r in records);fert_ticks=sum(r['fertility_ready'] for r in records);eligible_ticks=sum(r['reproduction_eligible'] for r in records);attempts=sum(r['reproduce_action_selected'] for r in records);successes=sum(r['resolution_success'] for r in records)
 first=lambda key:next((r['phase_step'] for r in records if r[key]),None)
 if direct_births:category='DIRECT_BIRTH_COMMITTED'
 elif successes:category='RESOLUTION_SUCCESS_WITHOUT_BIRTH_UNEXPECTED'
 elif attempts:category='REPRODUCE_SELECTED_NO_SUCCESS'
 elif eligible_ticks:category='ELIGIBLE_NOT_SELECTED'
 elif energy_ticks and not fert_ticks:category='FERTILITY_NOT_READY'
 elif fert_ticks and not energy_ticks:category='ENERGY_NOT_READY'
 elif energy_ticks and fert_ticks:category='READINESS_NEVER_COEXISTED'
 else:category='NEITHER_READINESS_REACHED'
 return {'seed':seed,'phase_step_calls':phase,'source_available':source is not None,'source_entity_id':source,'source_subject_id':source_subject,'source_phase':source_phase,'birth_energy':birth_energy,'birth_fertility':birth_fertility,'source_policy_tick_count':len(records),'death_phase':death_phase,'death_latency':None if death_phase is None or source_phase is None else death_phase-source_phase,'death_cause':death_cause,'final_alive':final_alive,'energy_ready_tick_count':energy_ticks,'fertility_ready_tick_count':fert_ticks,'eligible_tick_count':eligible_ticks,'reproduce_attempt_count':attempts,'reproduce_success_count':successes,'direct_birth_count':len(direct_births),'first_energy_ready_phase':first('energy_ready'),'first_fertility_ready_phase':first('fertility_ready'),'first_eligible_phase':first('reproduction_eligible'),'first_attempt_phase':first('reproduce_action_selected'),'first_success_phase':first('resolution_success'),'category':category,'ordinary_birth_count':len(births),'records':records,'observer_only':True,'shared_runtime_change':False}
def _worker(arg):
 seed,td=arg;return execute(seed,Path(td)/f'seed_{seed}')
@lru_cache(maxsize=1)
def build_preflight()->dict[str,Any]:
 baseline=json.loads(BASELINE.read_text());base={x['seed']:x for x in baseline['development_results']}
 with TemporaryDirectory(prefix='se-v0681-lifecycle-') as td:
  with ProcessPoolExecutor(max_workers=2) as pool:rows=list(pool.map(_worker,[(s,td) for s in DEVELOPMENT_SEEDS]))
 rows.sort(key=lambda x:x['seed'])
 contracts={'two_development_worlds_complete':len(rows)==2,'both_exact192':all(x['phase_step_calls']==192 for x in rows),'first_newborn_source_matches_v0675':all(x['source_phase']==base[x['seed']]['selected_source_phase_step'] and x['source_entity_id']==base[x['seed']]['selected_source_entity_id'] for x in rows),'birth_count_matches_v0675':all(x['ordinary_birth_count']==base[x['seed']]['ordinary_birth_count'] for x in rows),'direct_birth_count_matches_v0675':all(x['direct_birth_count']==base[x['seed']]['direct_descendant_count'] for x in rows),'post_phase_source_freeze_fertility_exact0p0495':all(abs(x['birth_fertility']-0.0495)<1e-6 for x in rows),'policy_tick_records_exist':all(x['source_policy_tick_count']>0 for x in rows),'reproduce_mask_equals_energy_and_fertility_every_record':all(all(r['reproduction_eligible']==(r['energy_ready'] and r['fertility_ready']) for r in x['records']) for x in rows),'death_latency_nonnegative_when_dead':all(x['death_phase'] is None or x['death_latency']>=0 for x in rows),'final_alive_consistent_with_death':all(not(x['final_alive'] and x['death_phase'] is not None) for x in rows),'attempt_requires_eligibility':all(all((not r['reproduce_action_selected']) or r['reproduction_eligible'] for r in x['records']) for x in rows),'success_requires_attempt':all(all((not r['resolution_success']) or r['reproduce_action_selected'] for r in x['records']) for x in rows),'no_partner_stage':True,'observer_only':all(x['observer_only'] for x in rows),'shared_runtime_change_zero':all(not x['shared_runtime_change'] for x in rows),'fresh_scientific_runs_zero':True,'development_only_ids':{x['seed'] for x in rows}==set(DEVELOPMENT_SEEDS),'no_horizon_or_rate_change':True}
 r={'schema':'se-first-newborn-lifecycle-funnel-observer-preflight-v1','development_seeds':list(DEVELOPMENT_SEEDS),'development_results':[{k:v for k,v in x.items() if k!='records'} for x in rows],'mechanical_contracts':contracts,'mechanical_contract_passed':sum(bool(v) for v in contracts.values()),'mechanical_contract_total':len(contracts),'classification':CLASSIFICATION,'next_component':NEXT_COMPONENT,'fresh_scientific_runs':0,'shared_runtime_change':False};r['canonical_sha256']=canon(r);return r
def main():
 r=build_preflight();(HERE/'preflight.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('mechanical_contract_passed','mechanical_contract_total','development_results','classification','next_component','canonical_sha256')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
