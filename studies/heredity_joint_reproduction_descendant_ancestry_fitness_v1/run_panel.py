from __future__ import annotations
import argparse, copy, importlib.util, json, os, subprocess, sys, time
from dataclasses import replace
from pathlib import Path
from typing import Any
import numpy as np
PROJECT=Path(__file__).resolve().parents[2]; STUDY=Path(__file__).resolve().parent
sys.path.insert(0,str(PROJECT/'src')); sys.path.insert(0,str(STUDY))
from contract import EXECUTION_SCHEMA,EXPOSURE_WINDOW_STEPS,GENETIC_EXCHANGE_DISABLED_SCHEMA,POST_LANDMARK_FOLLOWUP_STEPS,RESULT_ROOT,SEEDS,SEED_RESULT_SCHEMA,TRANSACTION_INDEPENDENT_SCHEMA,TRANSACTION_JOINT_SCHEMA,canonical_sha256,verify_target
from se.analysis.parity import _semantic_leaves
from se.cfg import load_config,validate_config
from se.checkpointing import read_checkpoint_bundle
from se.evolution.lifecycle import joint_reproduction_birth_request_indices
from se.execution import DeterministicActionConflictResolver
import se.execution as execution_module
from se.intents import Action,FailureReason
from se.runtime.birth_ancestry import BirthAncestryEventBatch,materialize_birth_ancestry_events
from se.runtime.reproduction_transaction import plan_joint_reproduction_birth_requests
from se.runtime.sim import Simulation
import se.runtime.sim as sim_module
from se.subject_vm import SubjectVMStorage

def _natural_module():
 p=PROJECT/'studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py'; s=importlib.util.spec_from_file_location('joint_ancestry_natural',p)
 if s is None or s.loader is None: raise RuntimeError('cannot load frozen natural SubjectVM source')
 m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m

def _build_config(seed:int,*,ticks:int,transaction_schema:str=TRANSACTION_INDEPENDENT_SCHEMA):
 base=load_config(PROJECT/'configs/mvp_small.json'); natural=_natural_module(); subj=natural.subject_vm_config(); subj=replace(subj,thought_event=replace(subj.thought_event,capacity_per_subject=64,retention_ticks=48))
 cfg=replace(base,world=replace(base.world,initial_entities=24,max_entities=64),run=replace(base.run,seed=int(seed),ticks=int(ticks),metrics_period=int(ticks)+1,checkpoint_period=int(ticks)+1),entities=replace(base.entities,reproduction_transaction_schema=str(transaction_schema),reproduction_genetic_exchange_schema=GENETIC_EXCHANGE_DISABLED_SCHEMA),subject_vm=subj)
 validate_config(cfg)
 if not cfg.world.periodic or (cfg.world.grid_x,cfg.world.grid_y)!=(64,64): raise ValueError('frozen natural joint context geometry drift')
 if cfg.entities.reproduction_genetic_exchange_schema!=GENETIC_EXCHANGE_DISABLED_SCHEMA: raise ValueError('old post-acceptance exchange must remain disabled')
 return cfg

def _semantic_leaf_exact_report(a:dict[str,Any],b:dict[str,Any])->dict[str,Any]:
 left=_semantic_leaves(a); right=_semantic_leaves(b); ln=[n for n,_ in left]; rn=[n for n,_ in right]
 if ln!=rn:return {'passed':False,'reason':'semantic-leaf-path-mismatch','reference_leaf_count':len(left),'candidate_leaf_count':len(right)}
 for (name,x),(_,y) in zip(left,right,strict=True):
  if isinstance(x,np.ndarray) or isinstance(y,np.ndarray):
   if not isinstance(x,np.ndarray) or not isinstance(y,np.ndarray): return {'passed':False,'reason':'semantic-leaf-array-type-mismatch','path':name,'semantic_leaf_count':len(left)}
   if x.dtype!=y.dtype:return {'passed':False,'reason':'semantic-leaf-dtype-mismatch','path':name,'semantic_leaf_count':len(left)}
   if x.shape!=y.shape:return {'passed':False,'reason':'semantic-leaf-shape-mismatch','path':name,'semantic_leaf_count':len(left)}
   if not np.array_equal(x,y,equal_nan=True):return {'passed':False,'reason':'semantic-leaf-value-mismatch','path':name,'semantic_leaf_count':len(left)}
  else:
   if type(x) is not type(y):return {'passed':False,'reason':'semantic-leaf-scalar-type-mismatch','path':name,'semantic_leaf_count':len(left)}
   if isinstance(x,float) and np.isnan(x) and np.isnan(y):continue
   if x!=y:return {'passed':False,'reason':'semantic-leaf-value-mismatch','path':name,'semantic_leaf_count':len(left)}
 return {'passed':True,'reason':None,'semantic_leaf_count':len(left)}

def _subject_vm_structural_diff(storage:SubjectVMStorage,a:int,b:int)->tuple[int,int]:
 diff=width=0
 for name in SubjectVMStorage.structural_array_names():
  v=np.asarray(getattr(storage,name)); x,y=np.asarray(v[a]),np.asarray(v[b]); diff+=int(np.count_nonzero(x!=y)); width+=int(x.size)
 return diff,width

def _plan_payload(plan:Any)->dict[str,Any]:
 p={'tick':int(plan.tick),'source_rows':np.asarray(plan.source_rows,dtype=np.int64).tolist(),'parent_indices':np.asarray(plan.parent_indices,dtype=np.int64).tolist(),'parent_entity_ids':[int(x) for x in np.asarray(plan.parent_entity_ids,dtype=np.uint64).tolist()],'parent_subject_ids':[int(x) for x in np.asarray(plan.parent_subject_ids,dtype=np.uint64).tolist()],'capacity_arbitration':str(plan.capacity_arbitration),'capacity_candidate_count':int(plan.capacity_candidate_count),'capacity_available_slots':int(plan.capacity_available_slots)}
 j=plan.joint_participation
 if j is None:p['joint_participation']=None
 else:p['joint_participation']={'birth_request_indices':joint_reproduction_birth_request_indices(j,expected_birth_count=plan.size).astype(np.int64).tolist(),'participant_a_source_rows':np.asarray(j.participant_a_source_rows,dtype=np.int64).tolist(),'participant_b_source_rows':np.asarray(j.participant_b_source_rows,dtype=np.int64).tolist(),'participant_a_indices':np.asarray(j.participant_a_indices,dtype=np.int64).tolist(),'participant_b_indices':np.asarray(j.participant_b_indices,dtype=np.int64).tolist(),'participant_a_entity_ids':[int(x) for x in np.asarray(j.participant_a_entity_ids,dtype=np.uint64).tolist()],'participant_b_entity_ids':[int(x) for x in np.asarray(j.participant_b_entity_ids,dtype=np.uint64).tolist()],'participant_a_subject_ids':[int(x) for x in np.asarray(j.participant_a_subject_ids,dtype=np.uint64).tolist()],'participant_b_subject_ids':[int(x) for x in np.asarray(j.participant_b_subject_ids,dtype=np.uint64).tolist()],'compatibility_carrier_entity_ids':[int(x) for x in np.asarray(j.compatibility_carrier_entity_ids,dtype=np.uint64).tolist()]}
 return p

def _resolution_payload(intents:Any,resolutions:Any)->list[dict[str,Any]]:
 rows=np.flatnonzero(np.asarray(intents.action)==int(Action.REPRODUCE)).astype(np.int32)
 return [{'intent_row':int(r),'entity_id':int(np.asarray(intents.carrier_id)[r]),'success':bool(np.asarray(resolutions.success)[r]),'failure_reason':int(np.asarray(resolutions.failure_reason)[r]),'energy_cost':float(np.asarray(resolutions.energy_cost)[r])} for r in rows.tolist()]

class RecordingConflictResolver:
 scientific_safe=True
 def __init__(self,cfg:Any)->None:self._inner=DeterministicActionConflictResolver(cfg); self.cfg=cfg; self.pending:dict[str,Any]|None=None
 def resolve(self,snapshot:Any,intents:Any,harvest_allocator:Any):
  if self.pending is not None:raise RuntimeError('previous resolver record not consumed')
  original=execution_module.order_reproduction_candidates; calls=[]
  def order(candidates,carrier_ids,*,rule,run_seed,tick):
   ordered=original(candidates,carrier_ids,rule=rule,run_seed=run_seed,tick=tick); calls.append((np.asarray(candidates,dtype=np.int32).copy(),np.asarray(ordered,dtype=np.int32).copy())); return ordered
  execution_module.order_reproduction_candidates=order
  try: plan=self._inner.resolve(snapshot,intents,harvest_allocator)
  finally: execution_module.order_reproduction_candidates=original
  rr=np.flatnonzero(np.asarray(intents.action)==int(Action.REPRODUCE)).astype(np.int32)
  if len(calls)!=(1 if rr.size else 0):raise RuntimeError('reproduction capacity order call-count drift')
  cand,ordered=calls[0] if calls else (np.empty(0,dtype=np.int32),np.empty(0,dtype=np.int32))
  if set(cand.tolist())!=set(ordered.tolist()):raise RuntimeError('production candidate ordering changed candidate set')
  rec={'tick':int(intents.submit_tick),'candidate_intent_rows':cand.tolist(),'ordered_intent_rows':ordered.tolist(),'ordered_entity_ids':[int(np.asarray(intents.carrier_id)[r]) for r in ordered.tolist()],'actual_plan':_plan_payload(plan.birth_requests),'actual_reproduction_resolutions':_resolution_payload(intents,plan.resolutions),'prospective_plan':None,'prospective_reproduction_resolutions':None,'effective_joint_event':False,'prospective_joint_contrasts':[]}
  if self.cfg.entities.reproduction_transaction_schema==TRANSACTION_INDEPENDENT_SCHEMA:
   scratch=copy.deepcopy(plan.resolutions)
   if ordered.size:
    scratch.success[ordered]=True; scratch.failure_reason[ordered]=FailureReason.NONE; scratch.energy_cost[ordered]=np.float32(0.0)
   joint_cfg=replace(self.cfg,entities=replace(self.cfg.entities,reproduction_transaction_schema=TRANSACTION_JOINT_SCHEMA,reproduction_genetic_exchange_schema=GENETIC_EXCHANGE_DISABLED_SCHEMA))
   prospective=plan_joint_reproduction_birth_requests(snapshot,intents,ordered,scratch,cfg=joint_cfg)
   rec['prospective_plan']=_plan_payload(prospective); rec['prospective_reproduction_resolutions']=_resolution_payload(intents,scratch)
   j=prospective.joint_participation
   if j is not None:
    indices=joint_reproduction_birth_request_indices(j,expected_birth_count=prospective.size)
    rec['effective_joint_event']=bool(indices.size)
    for i in range(indices.size):
     a=int(j.participant_a_indices[i]); b=int(j.participant_b_indices[i]); body=int(np.count_nonzero(np.asarray(snapshot.genotype)[a]!=np.asarray(snapshot.genotype)[b])); svm,width=_subject_vm_structural_diff(self._simulation.subject_vm.storage,a,b) if hasattr(self,'_simulation') else (None,None)
     rec['prospective_joint_contrasts'].append({'participant_entity_ids':sorted((int(j.participant_a_entity_ids[i]),int(j.participant_b_entity_ids[i]))),'body_differing_locus_count':body,'subject_vm_structural_differing_element_count':svm,'subject_vm_structural_width':width})
  self.pending=rec; return plan
 def bind_simulation(self,simulation:Simulation)->None:self._simulation=simulation

def _consume_resolver_record(resolver:RecordingConflictResolver)->dict[str,Any]:
 if resolver.pending is None:raise RuntimeError('resolver did not produce record')
 r=resolver.pending; resolver.pending=None; return r

def _birth_event_observer(simulation:Simulation):
 class Ctx:
  def __enter__(self):
   self.original=sim_module.commit_subject_vm_birth_runtime; self.events=[]
   def wrapper(sim,allocation,accepted_parents,newborns):
    self.original(sim,allocation,accepted_parents,newborns)
    if sim is simulation and allocation.size:
     child=np.asarray(sim.entities.primary_subject_id[newborns],dtype=np.uint64); ev=materialize_birth_ancestry_events(allocation,child); self.events.append(copy.deepcopy(ev)); endpoint=sim.last_birth_ancestry_events
     if endpoint.size!=ev.size or not np.array_equal(endpoint.child_entity_ids,ev.child_entity_ids) or not np.array_equal(endpoint.genetic_parent_entity_ids,ev.genetic_parent_entity_ids):raise RuntimeError('runtime ancestry endpoint disagrees with materializer')
   sim_module.commit_subject_vm_birth_runtime=wrapper; return self.events
  def __exit__(self,*args):sim_module.commit_subject_vm_birth_runtime=self.original
 return Ctx()

def _restore_branch(checkpoint:Path,out:Path,*,schema:str,final_tick:int)->tuple[Simulation,RecordingConflictResolver,dict[str,Any]]:
 meta,record=read_checkpoint_bundle(checkpoint); base=record['config']; cfg=replace(base,entities=replace(base.entities,reproduction_transaction_schema=schema,reproduction_genetic_exchange_schema=GENETIC_EXCHANGE_DISABLED_SCHEMA),run=replace(base.run,ticks=final_tick,metrics_period=final_tick+1,checkpoint_period=final_tick+1)); validate_config(cfg); resolver=RecordingConflictResolver(cfg); sim=Simulation(cfg,out,backend='cpu',conflict_resolver=resolver); resolver.bind_simulation(sim); sim._restore_full_checkpoint_state(record['simulation']); sim.checkpoint_lineage=copy.deepcopy(record.get('checkpoint_lineage',[])); return sim,resolver,meta

def _assert_configs_equal_except_transaction(a:Simulation,b:Simulation)->None:
 x=replace(a.cfg,entities=replace(a.cfg.entities,reproduction_transaction_schema='__MASKED__')); y=replace(b.cfg,entities=replace(b.cfg.entities,reproduction_transaction_schema='__MASKED__'))
 if x!=y:raise RuntimeError('branch configs differ outside reproduction_transaction_schema')

def _initial_credit_map(sim:Simulation,parent_ids:set[int])->dict[int,float]:
 active=np.flatnonzero(sim.entities.alive).astype(np.int32); c={int(sim.entities.entity_id[r]):0.0 for r in active.tolist()}
 if not parent_ids.issubset(c):raise RuntimeError('landmark acting parent missing at tick start')
 for eid in parent_ids:c[eid]=1.0
 return c

def _apply_ancestry_events(c:dict[int,float],ev:BirthAncestryEventBatch)->tuple[float,int]:
 mass=0.; pairs=0
 for i in range(ev.size):
  child=int(ev.child_entity_ids[i]); n=int(ev.genetic_parent_count[i]); parents=[int(x) for x in ev.genetic_parent_entity_ids[i,:n].tolist()]
  if child in c or n not in (1,2) or any(p not in c for p in parents):raise RuntimeError('invalid ancestry event identity')
  credit=c[parents[0]] if n==1 else .5*(c[parents[0]]+c[parents[1]]); c[child]=float(credit); mass+=credit; pairs+=int(n==2)
 return mass,pairs

def _living_descendant_mass(sim:Simulation,c:dict[int,float],excluded:set[int])->float:
 active=np.flatnonzero(sim.entities.alive).astype(np.int32); ids=[int(sim.entities.entity_id[r]) for r in active.tolist()]
 if any(e not in c for e in ids):raise RuntimeError('living entity missing ancestry credit')
 return float(sum(c[e] for e in ids if e not in excluded))

def _branch_followup(sim:Simulation,resolver:RecordingConflictResolver,credits:dict[int,float],parent_ids:set[int],parent_count:int,*,landmark_weighted_mass:float,landmark_two_parent_births:int,landmark_accepted:int,landmark_deaths:int)->dict[str,Any]:
 mass=landmark_weighted_mass; pairs=landmark_two_parent_births; accepted=landmark_accepted; deaths=landmark_deaths; checkpoints={}
 for relative in range(1,POST_LANDMARK_FOLLOWUP_STEPS+1):
  with _birth_event_observer(sim) as batches: stats=sim.step()
  _consume_resolver_record(resolver); accepted+=int(stats.reproduction_accepted); deaths+=int(stats.deaths)
  if len(batches)>1:raise RuntimeError('multiple birth batches in one step')
  if batches:
   x,y=_apply_ancestry_events(credits,batches[0]); mass+=x; pairs+=y
  if relative in (256,512,1024):checkpoints[str(relative)]=_living_descendant_mass(sim,credits,parent_ids)/parent_count
 return {'final_tick':int(sim.tick),'final_alive':int(np.count_nonzero(sim.entities.alive)),'cumulative_births_per_initial':float(sim.total_births/sim.cfg.world.initial_entities),'successful_reproduce_participant_count_from_landmark':int(accepted),'ordinary_deaths_from_landmark':int(deaths),'final_living_descendant_ancestry_mass_per_landmark_acting_parent':_living_descendant_mass(sim,credits,parent_ids)/parent_count,'cumulative_ancestry_weighted_descendant_birth_mass_per_landmark_acting_parent':float(mass/parent_count),'two_parent_birth_count_from_landmark':int(pairs),'descendant_ancestry_mass_per_parent_at_post_landmark_steps':checkpoints}

def run_seed(*,target:Path,result_root:Path,seed:int)->dict[str,Any]:
 info=verify_target(target)
 if seed not in SEEDS:raise ValueError('seed outside frozen panel')
 final=result_root/f'seed_{seed}'; partial=result_root/f'_partial_seed_{seed}'
 if final.exists() or partial.exists():raise FileExistsError('seed output exists; no rerun')
 partial.mkdir(parents=True)
 cfg=_build_config(seed,ticks=EXPOSURE_WINDOW_STEPS+POST_LANDMARK_FOLLOWUP_STEPS,transaction_schema=TRANSACTION_INDEPENDENT_SCHEMA); resolver=RecordingConflictResolver(cfg); source=Simulation(cfg,partial/'common_source',backend='cpu',conflict_resolver=resolver); resolver.bind_simulation(source); natural=_natural_module(); initial=np.flatnonzero(source.entities.alive).astype(np.int32); graph_sha=natural.randomize_graph_structure(source.subject_vm,initial,seed=seed); rolling=partial/'tick_start.sechk'; source.save_full_checkpoint(rolling); exposure=None
 for _ in range(EXPOSURE_WINDOW_STEPS):
  tick=int(source.tick)
  stats=source.step(); rec=_consume_resolver_record(resolver)
  if int(rec['tick'])!=tick:raise RuntimeError('resolver tick drift')
  if rec['effective_joint_event']:
   j=rec['prospective_plan']['joint_participation']; parent_ids=set(j['participant_a_entity_ids']+j['participant_b_entity_ids']); parent_subjects=set(j['participant_a_subject_ids']+j['participant_b_subject_ids'])
   exposure={'tick':tick,'prospective_plan':rec['prospective_plan'],'prospective_reproduction_resolutions':rec['prospective_reproduction_resolutions'],'discarded_independent_plan':rec['actual_plan'],'discarded_independent_reproduction_resolutions':rec['actual_reproduction_resolutions'],'discarded_scout_semantic_state':source._full_checkpoint_state(),'landmark_parent_entity_ids':sorted(parent_ids),'landmark_parent_subject_ids':sorted(parent_subjects),'prospective_joint_contrasts':rec['prospective_joint_contrasts']}; break
  if rec['prospective_reproduction_resolutions']!=rec['actual_reproduction_resolutions']:raise RuntimeError('non-effective scout changed reproduction causal resolutions')
  # accepted physical rows may carry candidate-count provenance differences; actual accepted birth identities must remain equal
  pp=rec['prospective_plan']; ap=rec['actual_plan']
  for key in ('source_rows','parent_indices','parent_entity_ids','parent_subject_ids'):
   if pp[key]!=ap[key]:raise RuntimeError('non-effective scout changed accepted births')
  source.save_full_checkpoint(rolling)
 if exposure is None:
  record={'schema':SEED_RESULT_SCHEMA,'target_sha256':info['target_sha256'],'seed':seed,'graph_initializer_sha256':graph_sha,'effective_joint_exposure':False,'common_steps_executed':int(source.tick),'first_effective_exposure_tick':None,'landmark_acting_parent_count':0,'validity':{'common_source_independent':True,'no_effective_exposure_by_fixed_window':int(source.tick)==EXPOSURE_WINDOW_STEPS,'seed_replacement_used':False,'window_extension_used':False},'primary_delta':None,'secondary_mediation_delta':None,'secondary_itt_delta':{'cumulative_births_per_initial':0.0,'final_alive':0.0,'successful_reproduce_participant_count':0.0,'ordinary_deaths':0.0},'arms':None,'world_steps':int(source.tick),'scientific_assessment_performed':False,'selection_qualification':False,'V7_authorized':False}
 else:
  meta,_=read_checkpoint_bundle(rolling)
  if int(meta['tick'])!=int(exposure['tick']):raise RuntimeError('rolling checkpoint not first effective tick-start')
  final_tick=int(exposure['tick'])+1+POST_LANDMARK_FOLLOWUP_STEPS
  independent,ires,imeta=_restore_branch(rolling,partial/'independent',schema=TRANSACTION_INDEPENDENT_SCHEMA,final_tick=final_tick); joint,jres,jmeta=_restore_branch(rolling,partial/'joint',schema=TRANSACTION_JOINT_SCHEMA,final_tick=final_tick); _assert_configs_equal_except_transaction(independent,joint)
  if imeta['state_sha256']!=jmeta['state_sha256'] or imeta['state_sha256']!=meta['state_sha256']:raise RuntimeError('branch checkpoint identity mismatch')
  parent_ids=set(exposure['landmark_parent_entity_ids']); parent_count=len(parent_ids)
  if parent_count<2:raise RuntimeError('landmark parent cohort too small')
  ic=_initial_credit_map(independent,parent_ids); jc=_initial_credit_map(joint,parent_ids)
  with _birth_event_observer(independent) as ib: istats=independent.step()
  ir=_consume_resolver_record(ires)
  with _birth_event_observer(joint) as jb: jstats=joint.step()
  jr=_consume_resolver_record(jres)
  replay=_semantic_leaf_exact_report(exposure['discarded_scout_semantic_state'],independent._full_checkpoint_state())
  if replay.get('passed') is not True:raise RuntimeError(f'independent landmark replay mismatch: {replay}')
  if ir['actual_plan']!=exposure['discarded_independent_plan'] or ir['actual_reproduction_resolutions']!=exposure['discarded_independent_reproduction_resolutions']:raise RuntimeError('independent landmark plan/resolution replay mismatch')
  if jr['actual_plan']!=exposure['prospective_plan'] or jr['actual_reproduction_resolutions']!=exposure['prospective_reproduction_resolutions']:raise RuntimeError('joint landmark differs from prospective scratch plan')
  if len(ib)>1 or len(jb)>1:raise RuntimeError('multiple landmark birth batches')
  imass=ipairs=0; jmass=jpairs=0
  if ib: imass,ipairs=_apply_ancestry_events(ic,ib[0])
  if jb: jmass,jpairs=_apply_ancestry_events(jc,jb[0])
  independent_landmark_birth_count=int(independent.last_birth_allocation.size); joint_landmark_birth_count=int(joint.last_birth_allocation.size)
  im=_branch_followup(independent,ires,ic,parent_ids,parent_count,landmark_weighted_mass=imass,landmark_two_parent_births=ipairs,landmark_accepted=int(istats.reproduction_accepted),landmark_deaths=int(istats.deaths)); jm=_branch_followup(joint,jres,jc,parent_ids,parent_count,landmark_weighted_mass=jmass,landmark_two_parent_births=jpairs,landmark_accepted=int(jstats.reproduction_accepted),landmark_deaths=int(jstats.deaths))
  primary=float(jm['final_living_descendant_ancestry_mass_per_landmark_acting_parent']-im['final_living_descendant_ancestry_mass_per_landmark_acting_parent'])
  record={'schema':SEED_RESULT_SCHEMA,'target_sha256':info['target_sha256'],'seed':seed,'graph_initializer_sha256':graph_sha,'effective_joint_exposure':True,'common_steps_executed':int(exposure['tick']+1),'first_effective_exposure_tick':int(exposure['tick']),'landmark_acting_parent_count':parent_count,'landmark_acting_parent_entity_ids':sorted(parent_ids),'prospective_joint_contrasts':exposure['prospective_joint_contrasts'],'validity':{'common_source_independent':True,'rolling_tick_start_checkpoint_exact':True,'branch_configs_equal_except_transaction_schema':True,'independent_landmark_replay_exact_to_discarded_scout':True,'replay_identity_comparator':'src/se/analysis/parity.py::_semantic_leaves exact path/type/value','replay_semantic_leaf_count':int(replay['semantic_leaf_count']),'joint_landmark_exact_to_prospective_scratch_plan':True,'physical_birth_allocation_exact_between_arms_required':False,'study_local_materializer_used_both_arms':True,'legacy_lineage_id_used_for_primary':False,'seed_replacement_used':False,'window_extension_used':False},'primary_delta':primary,'secondary_mediation_delta':float(jm['cumulative_ancestry_weighted_descendant_birth_mass_per_landmark_acting_parent']-im['cumulative_ancestry_weighted_descendant_birth_mass_per_landmark_acting_parent']),'secondary_itt_delta':{'cumulative_births_per_initial':float(jm['cumulative_births_per_initial']-im['cumulative_births_per_initial']),'final_alive':int(jm['final_alive']-im['final_alive']),'successful_reproduce_participant_count':int(jm['successful_reproduce_participant_count_from_landmark']-im['successful_reproduce_participant_count_from_landmark']),'ordinary_deaths':int(jm['ordinary_deaths_from_landmark']-im['ordinary_deaths_from_landmark'])},'landmark':{'independent_birth_count':independent_landmark_birth_count,'joint_birth_count':joint_landmark_birth_count,'independent_successful_reproduce_participants':int(istats.reproduction_accepted),'joint_successful_reproduce_participants':int(jstats.reproduction_accepted)},'arms':{'independent-birth-v1':im,'local-reciprocal-joint-birth-v1':jm},'world_steps':int(exposure['tick']+1+2*(POST_LANDMARK_FOLLOWUP_STEPS+1)),'scientific_assessment_performed':False,'selection_qualification':False,'V7_authorized':False}
 unsigned=dict(record); record['record_sha256']=canonical_sha256(unsigned); (partial/'seed_result.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n'); partial.rename(final); return record

def _launch_panel(*,target:Path,result_root:Path,log_dir:Path,max_workers:int)->dict[str,Any]:
 info=verify_target(target)
 if max_workers not in (0,16):raise ValueError('max-workers must be 0 or 16')
 if result_root.exists():raise FileExistsError('formal result root exists; no rerun')
 result_root.mkdir(parents=True); log_dir.mkdir(parents=True,exist_ok=True); workers=len(SEEDS) if max_workers==0 else max_workers; pending=list(SEEDS); active={}; completed=[]; failure=None; script=Path(__file__).resolve()
 while pending or active:
  while pending and len(active)<workers and failure is None:
   seed=pending.pop(0); out=(log_dir/f'seed_{seed}.stdout.log').open('w'); err=(log_dir/f'seed_{seed}.stderr.log').open('w'); proc=subprocess.Popen([sys.executable,str(script),'run-seed','--target',str(target),'--result-root',str(result_root),'--seed',str(seed)],cwd=PROJECT,stdout=out,stderr=err,start_new_session=True); active[seed]=(proc,out,err)
  for seed,(proc,out,err) in list(active.items()):
   rc=proc.poll()
   if rc is None:continue
   out.close();err.close();active.pop(seed)
   if rc!=0 and failure is None:failure=(seed,int(rc))
   else:completed.append(seed)
  if failure:
   for proc,out,err in active.values():
    if proc.poll() is None:
     try:os.killpg(proc.pid,15)
     except ProcessLookupError:pass
   for proc,out,err in active.values():
    try:proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
     if proc.poll() is None:
      try:os.killpg(proc.pid,9)
      except ProcessLookupError:pass
     proc.wait()
    if not out.closed:out.close()
    if not err.closed:err.close()
   active.clear()
   raise RuntimeError(f'seed {failure[0]} failed rc={failure[1]}; panel halted; no automatic rerun')
  if pending or active:time.sleep(.2)
 finals=[result_root/f'seed_{s}'/'seed_result.json' for s in SEEDS]
 if len(completed)!=len(SEEDS) or list(result_root.glob('_partial_seed_*')) or not all(p.is_file() for p in finals):raise RuntimeError('mechanical panel completeness failed')
 execution={'schema':EXECUTION_SCHEMA,'target_sha256':info['target_sha256'],'requested_max_workers':max_workers,'resolved_max_workers':workers,'completed_source_count':len(completed),'expected_source_count':len(SEEDS),'partial_source_count':0,'scientific_assessment_performed':False,'automatic_resume_rerun_overwrite':False}; (result_root/'execution.json').write_text(json.dumps(execution,ensure_ascii=False,indent=2)+'\n'); return execution

def main()->None:
 ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest='cmd',required=True); s=sub.add_parser('run-seed'); s.add_argument('--target',required=True,type=Path);s.add_argument('--result-root',required=True,type=Path);s.add_argument('--seed',required=True,type=int); p=sub.add_parser('run-panel');p.add_argument('--target',required=True,type=Path);p.add_argument('--result-root',type=Path,default=RESULT_ROOT);p.add_argument('--log-dir',required=True,type=Path);p.add_argument('--max-workers',required=True,type=int,choices=(0,16)); a=ap.parse_args()
 if a.cmd=='run-seed':r=run_seed(target=a.target.resolve(),result_root=a.result_root.resolve(),seed=a.seed);print(json.dumps({'seed':r['seed'],'record_sha256':r['record_sha256']}))
 else:print(json.dumps(_launch_panel(target=a.target.resolve(),result_root=a.result_root.resolve(),log_dir=a.log_dir.resolve(),max_workers=a.max_workers)))
if __name__=='__main__':main()
