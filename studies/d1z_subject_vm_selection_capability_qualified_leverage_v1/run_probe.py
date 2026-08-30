"""Run one frozen capability-qualified primary Selection arm; raw only."""
from __future__ import annotations

import argparse
from dataclasses import replace
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np

STUDY=Path(__file__).resolve().parent
PROJECT=STUDY.parents[1]
sys.path.insert(0,str(PROJECT/'src'))
sys.path.insert(0,str(STUDY))

from se.runtime.sim import Simulation
from contract import (
    ARM_SCHEMA, ASSIGNMENTS, CELLS, INITIAL_ENTITIES, MAX_ENTITIES, PANEL_TICKS,
    RESULT_SUBDIR, STATIC, THOUGHT_EVENT_CAPACITY, THOUGHT_EVENT_RETENTION_TICKS,
    assignment_indices, block_by_id, heredity_on, materialize_panel_arrays,
    panel_descriptor_sha, reciprocal_ok, replacement_index, selected_panel_descriptors,
    verify_target,
)

BASE_PATH=PROJECT/'studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py'
SPEC=importlib.util.spec_from_file_location('capability_qualified_selection_natural_base',BASE_PATH)
if SPEC is None or SPEC.loader is None: raise RuntimeError('could not load natural trajectory observer')
BASE=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(BASE)


def _close_sim(sim:Any|None)->None:
    if sim is None:return
    for owner in (getattr(sim,'knowledge',None),getattr(sim,'evolution_progress',None),getattr(sim,'metrics',None)):
        close=getattr(owner,'close',None)
        if callable(close): close()

def finalize_arm_directory(*,partial:Path,final:Path,simulation:Any|None)->None:
    if not partial.is_dir(): raise FileNotFoundError(partial)
    if final.exists(): raise FileExistsError(final)
    _close_sim(simulation)
    partial.rename(final)

def _subject_config()->Any:
    cfg=BASE.subject_vm_config()
    cfg=replace(cfg,inherit_structure_on_birth=True,thought_event=replace(cfg.thought_event,capacity_per_subject=THOUGHT_EVENT_CAPACITY,retention_ticks=THOUGHT_EVENT_RETENTION_TICKS))
    if not cfg.feedback_plasticity.enabled: raise RuntimeError('ordinary feedback plasticity must remain enabled')
    if cfg.feedback_plasticity.emission_credit_binding_enabled or cfg.feedback_plasticity.emission_carrier_consumption_enabled: raise RuntimeError('capability-qualified Selection requires E6 binding/consumption disabled')
    if cfg.feedback_plasticity.physical_cost.enabled: raise RuntimeError('capability-qualified Selection keeps V3 feedback-plasticity physical-cost boundary')
    if cfg.topology_evolution.enabled or cfg.feedback_ingress.evolution.enabled or cfg.feedback_plasticity.evolution.enabled: raise RuntimeError('mutation evolution must remain disabled')
    return cfg

def _sha(chunks:list[bytes])->str:return hashlib.sha256(b''.join(chunks)).hexdigest()
def _world_identity(sim:Simulation)->str:
    e=sim.entities
    return _sha([np.asarray(getattr(e,n)).tobytes() for n in ('entity_id','lineage_id','alive','x','y','energy','integrity','fertility','generation','genotype')])
def _hash_row(storage:Any,row:int)->str:return _sha([np.asarray(getattr(storage,n)[row]).tobytes() for n in storage.structural_array_names()])
def _learned_zero(storage:Any,row:int)->bool:
    return bool(np.count_nonzero(np.asarray(storage.node_learned_bias_delta[int(row)]))==0 and np.count_nonzero(np.asarray(storage.edge_learned_forward_gate_delta[int(row)]))==0)
def _row_nonstructural_hash(storage:Any,row:int)->str:
    structural=set(storage.structural_array_names()); chunks=[]
    for name,value in sorted(vars(storage).items()):
        if name in structural or not isinstance(value,np.ndarray) or value.ndim<1 or int(value.shape[0])!=int(storage.entity_capacity): continue
        chunks.extend((name.encode(),np.asarray(value[row]).tobytes()))
    return _sha(chunks)
def _entity_row_hash(entities:Any,row:int)->str:
    chunks=[]; capacity=int(entities.alive.size)
    for name,value in sorted(vars(entities).items()):
        if not isinstance(value,np.ndarray) or value.ndim<1 or int(value.shape[0])!=capacity: continue
        chunks.extend((name.encode(),np.asarray(value[row]).tobytes()))
    return _sha(chunks)
def _apply_structure(storage:Any,row:int,panel:dict[str,np.ndarray],index:int)->None:
    for name,values in panel.items(): getattr(storage,name)[int(row)]=values[int(index)]
def _inc(values:dict[str,int],key:int,value:int=1)->None: values[str(int(key))]=values.get(str(int(key)),0)+int(value)

def run_arm(*,target:Path,result_root:Path,block_id:str,assignment:str,cell:str)->dict[str,Any]:
    info=verify_target(project=PROJECT,target=target); block=block_by_id(block_id)
    if assignment not in ASSIGNMENTS or cell not in CELLS: raise ValueError('outside frozen arm')
    if result_root.name!=RESULT_SUBDIR: raise ValueError('wrong result root')
    name=f"{block_id}__{assignment}__{cell}"; final=result_root/name; partial=result_root/f"_partial_{name}"
    if final.exists() or partial.exists(): raise FileExistsError('arm exists; no rerun')
    result_root.mkdir(parents=True,exist_ok=True); partial.mkdir()
    sim:Simulation|None=None; finalized=False
    try:
        base=BASE.load_config('configs/mvp_small.json'); subject=_subject_config()
        cfg=replace(base,world=replace(base.world,initial_entities=INITIAL_ENTITIES,max_entities=MAX_ENTITIES),run=replace(base.run,seed=int(block['world_seed']),ticks=PANEL_TICKS,metrics_period=PANEL_TICKS+1,checkpoint_period=PANEL_TICKS+1),subject_vm=subject)
        BASE.validate_config(cfg); sim=Simulation(cfg,partial/'run',backend='cpu')
        initial=np.flatnonzero(sim.entities.alive).astype(np.int32); world_sha=_world_identity(sim); storage=sim.subject_vm.storage
        if storage is None or int(initial.size)!=INITIAL_ENTITIES: raise RuntimeError('initial SubjectVM storage/entity count mismatch')
        descriptors,_,_=selected_panel_descriptors(block['panel']); panel_arrays,panel_hashes=materialize_panel_arrays(block['panel'],descriptors)
        descriptor_sha=panel_descriptor_sha(block['panel']); panel_sha=hashlib.sha256(json.dumps(panel_hashes,separators=(',',':')).encode()).hexdigest()
        lineages=[int(x) for x in sim.entities.lineage_id[initial].tolist()]; ordered=sorted(lineages); rows_by_lineage={int(sim.entities.lineage_id[r]):int(r) for r in initial.tolist()}; canonical_rows=np.asarray([rows_by_lineage[x] for x in ordered],dtype=np.int32)
        perm=assignment_indices(int(block['assignment_seed']),assignment); perm_arr=np.asarray(perm,dtype=np.int32)
        for field,values in panel_arrays.items(): getattr(storage,field)[canonical_rows]=values[perm_arr]
        storage.validate_internal()
        initial_static=[]
        for row in canonical_rows.tolist(): initial_static.append(STATIC.static_affordance_record(storage,int(row))['static_policy_learning_affordance'] is True)
        if not all(initial_static): raise RuntimeError('installed founder panel is not uniformly static-positive')
        treatment_by_lineage={str(lin):int(perm[i]) for i,lin in enumerate(ordered)}
        current_index_by_entity={int(sim.entities.entity_id[rows_by_lineage[lin]]):int(treatment_by_lineage[str(lin)]) for lin in ordered}
        aperm=assignment_indices(int(block['assignment_seed']),'A'); bperm=assignment_indices(int(block['assignment_seed']),'B')
        accepted={}; desc={}; first_desc={}; parent_checks=[]; reset_checks=[]; copy_checks=[]
        replacement_diff=[]; replacement_panel=[]; replacement_static=[]; replacement_nonstruct=[]; replacement_timing=[]; replacement_count=0; deaths=0
        for _ in range(PANEL_TICKS):
            e=sim.entities; pre_parent={}
            for row in np.flatnonzero(e.alive).tolist():
                eid=int(e.entity_id[row]); idx=current_index_by_entity.get(eid)
                if idx is None: raise RuntimeError('alive entity missing current structure index')
                pre_parent[eid]={'lineage':int(e.lineage_id[row]),'generation':int(e.generation[row]),'structure_index':int(idx),'structure_hash':_hash_row(storage,int(row))}
            sim.step(); tick=int(sim.tick); e=sim.entities; alloc=sim.last_birth_allocation
            if alloc is not None and alloc.size:
                req=alloc.requests
                for i,child0 in enumerate(np.asarray(alloc.slots,dtype=np.int32).tolist()):
                    child=int(child0); parent_id=int(req.parent_entity_ids[i]); parent=pre_parent.get(parent_id)
                    if parent is None: parent_checks.append(False); continue
                    child_id=int(e.entity_id[child]); lineage=int(e.lineage_id[child]); treatment=treatment_by_lineage.get(str(lineage))
                    if treatment is None: raise RuntimeError('newborn lineage missing frozen founder treatment')
                    _inc(accepted,treatment)
                    if int(parent['generation'])>=1: _inc(desc,treatment); first_desc.setdefault(str(treatment),tick)
                    before_hash=_hash_row(storage,child); copy_checks.append(before_hash==str(parent['structure_hash']))
                    parent_checks.append(lineage==int(parent['lineage']) and int(e.generation[child])==int(parent['generation'])+1 and child_id==int(alloc.offspring_entity_ids[i]))
                    reset_checks.append(_learned_zero(storage,child))
                    if heredity_on(cell): current_index_by_entity[child_id]=int(parent['structure_index'])
                    else:
                        entity_before=_entity_row_hash(e,child); nonstruct_before=_row_nonstructural_hash(storage,child)
                        ri=replacement_index(child_entity_id=child_id,replacement_seed=int(block['replacement_seed']),parent_structure_index=int(parent['structure_index']))
                        _apply_structure(storage,child,panel_arrays,ri); storage.validate_internal(); replacement_count+=1
                        after_hash=_hash_row(storage,child)
                        replacement_diff.append(ri!=int(parent['structure_index']) and after_hash!=str(parent['structure_hash']))
                        replacement_panel.append(after_hash==panel_hashes[ri])
                        replacement_static.append(STATIC.static_affordance_record(storage,child)['static_policy_learning_affordance'] is True)
                        replacement_nonstruct.append(entity_before==_entity_row_hash(e,child) and nonstruct_before==_row_nonstructural_hash(storage,child))
                        replacement_timing.append(True); current_index_by_entity[child_id]=ri
            dp=sim.last_death_events; deaths+=0 if dp is None else int(dp.entity_indices.size)
        acc=sim.subject_vm.feedback_plasticity_accounting; h0=not heredity_on(cell); birth_count=sum(accepted.values())
        report={
            'schema':ARM_SCHEMA,'study_id':info.get('study_id',None) or 'SUBJECT-NN-SELECTION-CAPABILITY-QUALIFIED-STANDING-VARIATION-LEVERAGE-DIAGNOSTIC','block_id':block_id,'panel':block['panel'],'cohort':block['cohort'],
            'world_seed':int(block['world_seed']),'assignment_seed':int(block['assignment_seed']),'replacement_seed':int(block['replacement_seed']),'assignment':assignment,'cell':cell,
            'learning_writes_enabled':True,'parent_structure_identity_heredity_enabled':heredity_on(cell),'ticks_recorded':PANEL_TICKS,'world_identity_sha256':world_sha,
            'structure_panel_sha256':panel_sha,'structure_panel_descriptor_sha256':descriptor_sha,'structure_hash_by_index':{str(i):h for i,h in enumerate(panel_hashes)},
            'initial_static_policy_learning_affordance_all':all(initial_static),'treatment_structure_index_by_lineage':treatment_by_lineage,'assignment_indices':perm,'reciprocal_assignment_integrity':reciprocal_ok(aperm,bperm),
            'descendant_parent_births_by_treatment_structure_index':dict(sorted(desc.items(),key=lambda x:int(x[0]))),'accepted_births_by_treatment_structure_index':dict(sorted(accepted.items(),key=lambda x:int(x[0]))),'first_descendant_parent_birth_tick_by_treatment_structure_index':dict(sorted(first_desc.items(),key=lambda x:int(x[0]))),
            'birth_count':birth_count,'death_count':deaths,'parent_child_identity_all':all(parent_checks),'parent_child_identity_checks':len(parent_checks),'newborn_acquired_delta_zero_all':all(reset_checks),'newborn_acquired_delta_checks':len(reset_checks),'parent_copy_pre_replacement_all':all(copy_checks),'parent_copy_pre_replacement_checks':len(copy_checks),
            'inherit_structure_on_birth':True,'neutral_replacement_enabled':h0,'neutral_replacement_count':replacement_count,'neutral_replacement_parent_identity_different_all':all(replacement_diff) if h0 else True,'neutral_replacement_source_panel_all':all(replacement_panel) if h0 else True,'neutral_replacement_static_positive_all':all(replacement_static) if h0 else True,'neutral_replacement_nonstructural_unchanged_all':all(replacement_nonstruct) if h0 else True,'neutral_replacement_before_next_activation_all':all(replacement_timing) if h0 else True,
            'cumulative_updated_targets':int(acc.updated_nodes+acc.updated_edges),'cumulative_applied_l1_delta':float(acc.total_applied_l1_delta),'mutation_evolution_enabled':False,'observer_lineage_or_structure_feedback':False,'designer_fitness_or_reward':False,'selection_qualification_performed':False,'exact_B0_B4_branch_performed':False,'correlated_mutation_mechanism_used':False,'de_novo_enrichment_performed':False,
        }
        (partial/'observation_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        manifest={'schema':'se-subject-vm-selection-capability-qualified-leverage-arm-manifest-v1','block_id':block_id,'assignment':assignment,'cell':cell,'target_sha256':info['target_sha256'],'raw_report':'observation_report.json','raw_report_sha256':hashlib.sha256((partial/'observation_report.json').read_bytes()).hexdigest(),'scientific_assessment_performed':False}
        (partial/'arm_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        result={'block_id':block_id,'assignment':assignment,'cell':cell,'status':'raw_arm_complete_assessment_not_run'}
        finalize_arm_directory(partial=partial,final=final,simulation=sim); finalized=True; sim=None
        return result
    finally:
        if sim is not None: _close_sim(sim)
        if finalized and partial.exists(): raise RuntimeError('finalized arm retained partial directory')

def main()->None:
    p=argparse.ArgumentParser(); p.add_argument('--target',required=True,type=Path); p.add_argument('--output-root',required=True,type=Path); p.add_argument('--block',required=True); p.add_argument('--assignment',required=True,choices=ASSIGNMENTS); p.add_argument('--cell',required=True,choices=CELLS)
    a=p.parse_args(); print(json.dumps(run_arm(target=a.target.resolve(),result_root=a.output_root.resolve(),block_id=a.block,assignment=a.assignment,cell=a.cell),ensure_ascii=False))
if __name__=='__main__': main()
