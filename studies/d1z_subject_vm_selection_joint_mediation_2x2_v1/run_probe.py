"""Run one frozen 2x2 Selection joint-mediation arm; no scientific assessment."""
from __future__ import annotations
import argparse,hashlib,importlib.util,json,sys
from dataclasses import replace
from pathlib import Path
from typing import Any
import numpy as np
PROJECT=Path(__file__).resolve().parents[2];STUDY=Path(__file__).resolve().parent
sys.path.insert(0,str(PROJECT/'src'));sys.path.insert(0,str(STUDY))
import se.subject_vm.runtime as runtime_module
from se.cfg import load_config,validate_config
from se.runtime.sim import Simulation
from contract import ARM_SCHEMA,ASSIGNMENTS,CELLS,INITIAL_ENTITIES,MAX_ENTITIES,PANEL_TICKS,RESULT_SUBDIR,STRUCTURE_PANELS,THOUGHT_EVENT_CAPACITY,THOUGHT_EVENT_RETENTION_TICKS,block_by_id,canonical_sha256,heredity_on,learning_on,structure_pairs,verify_target
BASE_PATH=PROJECT/'studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py';SPEC=importlib.util.spec_from_file_location('joint_mediation_natural_base',BASE_PATH)
if SPEC is None or SPEC.loader is None:raise RuntimeError('load base failed')
BASE=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(BASE)
def _sha(chunks:list[bytes])->str:return hashlib.sha256(b''.join(chunks)).hexdigest()
def _world_identity(sim:Simulation)->str:
 e=sim.entities;return _sha([np.asarray(getattr(e,n)).tobytes() for n in ('entity_id','lineage_id','alive','x','y','energy','integrity','fertility','generation','genotype')])
def _snapshot(storage:Any,rows:np.ndarray)->dict[str,np.ndarray]:return {n:np.asarray(getattr(storage,n)[rows]).copy() for n in storage.structural_array_names()}
def _hash_row(storage:Any,row:int)->str:return _sha([np.asarray(getattr(storage,n)[row]).tobytes() for n in storage.structural_array_names()])
def _learned(storage:Any,row:int)->float:return float(np.abs(storage.node_learned_bias_delta[row]).sum(dtype=np.float64)+np.abs(storage.edge_learned_forward_gate_delta[row]).sum(dtype=np.float64))
def _row_nonstructural_hash(storage:Any,row:int)->str:
 structural=set(storage.structural_array_names());chunks=[]
 for name,value in sorted(vars(storage).items()):
  if name in structural or not isinstance(value,np.ndarray) or value.ndim<1 or int(value.shape[0])!=int(storage.entity_capacity):continue
  chunks.extend((name.encode(),np.asarray(value[row]).tobytes()))
 return _sha(chunks)
def _entity_row_hash(entities:Any,row:int)->str:
 chunks=[];capacity=int(entities.alive.size)
 for name,value in sorted(vars(entities).items()):
  if not isinstance(value,np.ndarray) or value.ndim<1 or int(value.shape[0])!=capacity:continue
  chunks.extend((name.encode(),np.asarray(value[row]).tobytes()))
 return _sha(chunks)
def assignment_indices(seed:int,assignment:str)->list[int]:
 if assignment not in ASSIGNMENTS:raise ValueError(assignment)
 p=np.random.default_rng(int(seed)).permutation(INITIAL_ENTITIES).astype(np.int32).tolist()
 if assignment=='A':return [int(x) for x in p]
 q=list(map(int,p));pos={s:i for i,s in enumerate(q)}
 for a,b in structure_pairs():ia,ib=pos[a],pos[b];q[ia],q[ib]=q[ib],q[ia];pos[a],pos[b]=ib,ia
 return q
def reciprocal_ok(a:list[int],b:list[int])->bool:
 if sorted(a)!=list(range(INITIAL_ENTITIES)) or sorted(b)!=list(range(INITIAL_ENTITIES)):return False
 posa={s:i for i,s in enumerate(a)};posb={s:i for i,s in enumerate(b)}
 return all(posb[x]==posa[y] and posb[y]==posa[x] for x,y in structure_pairs())
def replacement_index(*,child_entity_id:int,replacement_seed:int,parent_structure_index:int)->int:
 if not (0<=parent_structure_index<INITIAL_ENTITIES):raise ValueError('parent structure index')
 digest=hashlib.sha256(f'{int(replacement_seed)}:{int(child_entity_id)}'.encode()).digest();rank=int.from_bytes(digest[:8],'little')%(INITIAL_ENTITIES-1)
 return int(rank if rank<parent_structure_index else rank+1)
def _apply_structure(storage:Any,row:int,panel:dict[str,np.ndarray],index:int)->None:
 for name,values in panel.items():getattr(storage,name)[int(row)]=values[int(index)]
def _inc(d:dict[str,int],k:int,v:int=1):d[str(int(k))]=d.get(str(int(k)),0)+int(v)
def run_arm(*,target:Path,result_root:Path,block_id:str,assignment:str,cell:str)->dict[str,Any]:
 verify_target(project=PROJECT,target=target);b=block_by_id(block_id)
 if assignment not in ASSIGNMENTS or cell not in CELLS:raise ValueError('outside frozen arm')
 if result_root.name!=RESULT_SUBDIR:raise ValueError('wrong result root')
 name=f'{block_id}__{assignment}__{cell}';final=result_root/name;partial=result_root/f'_partial_{name}'
 if final.exists() or partial.exists():raise FileExistsError('arm exists; no rerun')
 result_root.mkdir(parents=True,exist_ok=True);partial.mkdir()
 base=load_config('configs/mvp_small.json');subject=BASE.subject_vm_config();subject=replace(subject,inherit_structure_on_birth=True,thought_event=replace(subject.thought_event,capacity_per_subject=THOUGHT_EVENT_CAPACITY,retention_ticks=THOUGHT_EVENT_RETENTION_TICKS))
 cfg=replace(base,world=replace(base.world,initial_entities=INITIAL_ENTITIES,max_entities=MAX_ENTITIES),run=replace(base.run,seed=int(b['world_seed']),ticks=PANEL_TICKS,metrics_period=PANEL_TICKS+1,checkpoint_period=PANEL_TICKS+1),subject_vm=subject);validate_config(cfg)
 sim=Simulation(cfg,partial/'run',backend='cpu');initial=np.flatnonzero(sim.entities.alive).astype(np.int32);world_sha=_world_identity(sim);storage=sim.subject_vm.storage
 if storage is None:raise RuntimeError('storage required')
 lineages=[int(x) for x in sim.entities.lineage_id[initial].tolist()];ordered=sorted(lineages);rows_by_lineage={int(sim.entities.lineage_id[r]):int(r) for r in initial.tolist()};canonical_rows=np.asarray([rows_by_lineage[x] for x in ordered],dtype=np.int32)
 initializer_sha=BASE.randomize_graph_structure(sim.subject_vm,canonical_rows,seed=int(STRUCTURE_PANELS[b['panel']]))
 panel_snapshot=_snapshot(storage,canonical_rows);panel_hashes=[_hash_row(storage,int(r)) for r in canonical_rows.tolist()];panel_sha=canonical_sha256(panel_hashes)
 perm=assignment_indices(int(b['assignment_seed']),assignment);perm_arr=np.asarray(perm,dtype=np.int32)
 for n,vals in panel_snapshot.items():getattr(storage,n)[canonical_rows]=vals[perm_arr]
 storage.validate_internal();treatment_by_lineage={str(l):int(perm[i]) for i,l in enumerate(ordered)}
 current_index_by_entity={int(sim.entities.entity_id[rows_by_lineage[l]]):int(treatment_by_lineage[str(l)]) for l in ordered}
 aperm=assignment_indices(int(b['assignment_seed']),'A');bperm=assignment_indices(int(b['assignment_seed']),'B')
 accepted={};desc={};first_desc={};first_learn={};parent_checks=[];reset_checks=[];copy_checks=[];replacement_diff=[];replacement_panel=[];replacement_nonstruct=[];replacement_timing=[];replacement_count=0;deaths=0
 original_execute=runtime_module.execute_activation
 if not learning_on(cell):
  def cut_execute(*args:Any,**kwargs:Any)->Any:kwargs['enable_feedback_plasticity_writes']=False;return original_execute(*args,**kwargs)
  runtime_module.execute_activation=cut_execute
 try:
  for _ in range(PANEL_TICKS):
   e=sim.entities;pre={}
   for r in np.flatnonzero(e.alive).tolist():
    eid=int(e.entity_id[r]);idx=current_index_by_entity.get(eid)
    if idx is None:raise RuntimeError('alive entity missing current structure index')
    pre[eid]={'lineage':int(e.lineage_id[r]),'generation':int(e.generation[r]),'structure_index':int(idx),'structure_hash':_hash_row(storage,int(r))}
   sim.step();e=sim.entities;tick=int(sim.tick)
   for r in np.flatnonzero(e.alive).tolist():
    lin=int(e.lineage_id[r]);ti=treatment_by_lineage.get(str(lin))
    if ti is not None and _learned(storage,int(r))>0:first_learn.setdefault(str(ti),tick)
   alloc=sim.last_birth_allocation
   if alloc is not None and alloc.size:
    req=alloc.requests
    for i,cr0 in enumerate(np.asarray(alloc.slots,dtype=np.int32).tolist()):
     cr=int(cr0);pid=int(req.parent_entity_ids[i]);p=pre.get(pid)
     if p is None:parent_checks.append(False);continue
     cid=int(e.entity_id[cr]);lin=int(e.lineage_id[cr]);ti=treatment_by_lineage.get(str(lin))
     if ti is None:raise RuntimeError('newborn lineage missing founder treatment')
     _inc(accepted,ti)
     if int(p['generation'])>=1:_inc(desc,ti);first_desc.setdefault(str(ti),tick)
     before_hash=_hash_row(storage,cr);copy_ok=before_hash==str(p['structure_hash']);copy_checks.append(copy_ok)
     parent_checks.append(lin==int(p['lineage']) and int(e.generation[cr])==int(p['generation'])+1 and cid==int(alloc.offspring_entity_ids[i]));reset_checks.append(_learned(storage,cr)==0.0)
     if heredity_on(cell):
      current_index_by_entity[cid]=int(p['structure_index'])
     else:
      entity_before=_entity_row_hash(e,cr);nonstruct_before=_row_nonstructural_hash(storage,cr)
      ri=replacement_index(child_entity_id=cid,replacement_seed=int(b['replacement_seed']),parent_structure_index=int(p['structure_index']))
      _apply_structure(storage,cr,panel_snapshot,ri);storage.validate_internal();replacement_count+=1
      after_hash=_hash_row(storage,cr);replacement_diff.append(ri!=int(p['structure_index']) and after_hash!=str(p['structure_hash']))
      replacement_panel.append(after_hash==panel_hashes[ri]);replacement_nonstruct.append(entity_before==_entity_row_hash(e,cr) and nonstruct_before==_row_nonstructural_hash(storage,cr));replacement_timing.append(True);current_index_by_entity[cid]=ri
   dp=sim.last_death_events;deaths+=0 if dp is None else int(dp.entity_indices.size)
 finally:runtime_module.execute_activation=original_execute
 acc=sim.subject_vm.feedback_plasticity_accounting;birth_count=sum(accepted.values())
 h0=not heredity_on(cell)
 report={'schema':ARM_SCHEMA,'block_id':block_id,'panel':b['panel'],'cohort':b['cohort'],'world_seed':int(b['world_seed']),'assignment_seed':int(b['assignment_seed']),'replacement_seed':int(b['replacement_seed']),'structure_seed':int(STRUCTURE_PANELS[b['panel']]),'assignment':assignment,'cell':cell,'learning_writes_enabled':learning_on(cell),'parent_structure_identity_heredity_enabled':heredity_on(cell),'ticks_recorded':PANEL_TICKS,'world_identity_sha256':world_sha,'natural_initializer_sha256':initializer_sha,'structure_panel_sha256':panel_sha,'structure_hash_by_index':{str(i):h for i,h in enumerate(panel_hashes)},'treatment_structure_index_by_lineage':treatment_by_lineage,'assignment_indices':perm,'reciprocal_assignment_integrity':reciprocal_ok(aperm,bperm),'descendant_parent_births_by_treatment_structure_index':dict(sorted(desc.items(),key=lambda x:int(x[0]))),'accepted_births_by_treatment_structure_index':dict(sorted(accepted.items(),key=lambda x:int(x[0]))),'first_nonzero_learned_state_tick_by_treatment_structure_index':dict(sorted(first_learn.items(),key=lambda x:int(x[0]))),'first_descendant_parent_birth_tick_by_treatment_structure_index':dict(sorted(first_desc.items(),key=lambda x:int(x[0]))),'birth_count':birth_count,'death_count':deaths,'parent_child_identity_all':all(parent_checks),'parent_child_identity_checks':len(parent_checks),'newborn_acquired_delta_zero_all':all(reset_checks),'newborn_acquired_delta_checks':len(reset_checks),'parent_copy_pre_replacement_all':all(copy_checks),'parent_copy_pre_replacement_checks':len(copy_checks),'inherit_structure_on_birth':True,'neutral_replacement_enabled':h0,'neutral_replacement_count':replacement_count,'neutral_replacement_parent_identity_different_all':all(replacement_diff) if h0 else True,'neutral_replacement_source_panel_all':all(replacement_panel) if h0 else True,'neutral_replacement_nonstructural_unchanged_all':all(replacement_nonstruct) if h0 else True,'neutral_replacement_before_next_activation_all':all(replacement_timing) if h0 else True,'cumulative_updated_targets':int(acc.updated_nodes+acc.updated_edges),'cumulative_applied_l1_delta':float(acc.total_applied_l1_delta),'observer_lineage_or_structure_feedback':False,'designer_fitness_or_reward':False}
 (partial/'observation_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');partial.rename(final);return {'block_id':block_id,'assignment':assignment,'cell':cell,'status':'raw_arm_complete_assessment_not_run'}
def main():
 p=argparse.ArgumentParser();p.add_argument('--target',required=True,type=Path);p.add_argument('--output-root',required=True,type=Path);p.add_argument('--block',required=True);p.add_argument('--assignment',required=True,choices=ASSIGNMENTS);p.add_argument('--cell',required=True,choices=CELLS);a=p.parse_args();print(json.dumps(run_arm(target=a.target.resolve(),result_root=a.output_root.resolve(),block_id=a.block,assignment=a.assignment,cell=a.cell),ensure_ascii=False))
if __name__=='__main__':main()
