from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import sys
import tempfile
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np

PROJECT=Path(__file__).resolve().parents[2]
V3CORE=PROJECT/'studies/heredity_joint_reproduction_descendant_ancestry_fitness_v2'
CUT_DIR=PROJECT/'studies/heredity_natal_dispersal_expression_cut_common_prehistory_preflight_v1'
for p in (PROJECT/'src',V3CORE,CUT_DIR):
    sys.path.insert(0,str(p))

import runner_core as RC
import cut as CUT
from se.analysis.parity import _semantic_leaves
from se.checkpointing import read_checkpoint_bundle
from se.runtime.sim import Simulation

ENABLED_SCHEMA='inherited-energy-costed-isotropic-natal-dispersal-v1'
MAX_DISTANCE=4.0
ENERGY_PER_DISTANCE=0.01/0.35
MECHANICAL_SEED=17
SEARCH_WINDOW=1024


def _close(sim:Simulation)->None:
    sim.metrics.close(); sim.evolution_progress.close(); sim.knowledge.close()


def _cfg(seed:int, *, ticks:int):
    base=RC.build_config(seed,ticks=ticks,transaction_schema=RC.TRANSACTION_INDEPENDENT_SCHEMA)
    cfg=replace(base,entities=replace(
        base.entities,
        natal_dispersal_schema=ENABLED_SCHEMA,
        natal_dispersal_max_distance=MAX_DISTANCE,
        natal_dispersal_energy_per_distance=ENERGY_PER_DISTANCE,
    ))
    from se.cfg import validate_config
    validate_config(cfg)
    return cfg


def _exact(left:Any,right:Any,prefix='state')->tuple[bool,int,str|None]:
    a=_semantic_leaves(left,prefix=prefix); b=_semantic_leaves(right,prefix=prefix)
    if [x[0] for x in a] != [x[0] for x in b]: return False,min(len(a),len(b)),'leaf-path-mismatch'
    for (name,av),(_,bv) in zip(a,b,strict=True):
        if isinstance(av,np.ndarray) or isinstance(bv,np.ndarray):
            if not np.array_equal(np.asarray(av),np.asarray(bv), equal_nan=True): return False,len(a),name
        elif av!=bv: return False,len(a),name
    return True,len(a),None


def _mask_newborn_entity_rows(reference:Simulation, control:Simulation, newborns:np.ndarray)->tuple[bool,int,str|None,list[str]]:
    left=copy.deepcopy(reference._full_checkpoint_state()); right=copy.deepcopy(control._full_checkpoint_state())
    rows=np.asarray(newborns,dtype=np.int32); capacity=int(reference.entities.alive.size)
    left_ent=left['entities']; right_ent=right['entities']
    for name,value in vars(left_ent).items():
        other=getattr(right_ent,name,None)
        if isinstance(value,np.ndarray) and isinstance(other,np.ndarray) and value.ndim>=1 and value.shape==other.shape and value.shape[0]==capacity:
            value[rows]=other[rows]
    ok,n,first=_exact(left,right,prefix='simulation')
    differing=[]
    if not ok:
        a=dict(_semantic_leaves(left,prefix='simulation')); b=dict(_semantic_leaves(right,prefix='simulation'))
        for k in a:
            if k not in b: differing.append(k); continue
            av,bv=a[k],b[k]
            if isinstance(av,np.ndarray) or isinstance(bv,np.ndarray):
                same=np.array_equal(np.asarray(av),np.asarray(bv),equal_nan=True)
            elif isinstance(av,float) and isinstance(bv,float) and np.isnan(av) and np.isnan(bv):
                same=True
            else: same=av==bv
            if not same: differing.append(k)
            if len(differing)>=32: break
    return ok,n,first,differing


def _preexisting_entity_rows_exact(t:Simulation,c:Simulation,newborns:np.ndarray)->tuple[bool,list[str]]:
    rows=np.asarray(newborns,dtype=np.int32); capacity=int(t.entities.alive.size)
    keep=np.ones(capacity,dtype=bool); keep[rows]=False; failures=[]
    for name,value in vars(t.entities).items():
        other=getattr(c.entities,name,None)
        if isinstance(value,np.ndarray) and isinstance(other,np.ndarray) and value.ndim>=1 and value.shape==other.shape and value.shape[0]==capacity:
            if not np.array_equal(value[keep],other[keep],equal_nan=True): failures.append(name)
    return not failures,failures


def build_report()->dict[str,Any]:
    cfg=_cfg(MECHANICAL_SEED,ticks=SEARCH_WINDOW+2)
    with tempfile.TemporaryDirectory(prefix='se-natal-full-preexec-') as td:
        root=Path(td)
        source=Simulation(cfg,root/'source',backend='cpu')
        natural=RC.natural_module(); initial=np.flatnonzero(source.entities.alive).astype(np.int32)
        graph_sha=natural.randomize_graph_structure(source.subject_vm,initial,seed=MECHANICAL_SEED)
        rolling=root/'tick_start.sechk'; anchor=None; common_steps=0; scout_birth_ids=[]
        try:
            for _ in range(SEARCH_WINDOW):
                tick=int(source.tick)
                source.save_full_checkpoint(rolling)
                with CUT.natal_dispersal_expression_cut() as audit:
                    stats=source.step()
                common_steps+=1
                if audit.calls and int(source.last_birth_allocation.size)<=0:
                    raise AssertionError('cut called without committed birth')
                if int(source.last_birth_allocation.size)>0:
                    anchor=tick
                    scout_birth_ids=[int(x) for x in source.last_birth_allocation.offspring_entity_ids.tolist()]
                    scout_stats_births=int(stats.births)
                    break
            if anchor is None: raise AssertionError('mechanical full-runner fixture found no accepted birth in fixed window')
        finally:
            _close(source)

        meta,state=read_checkpoint_bundle(rolling)
        if int(meta['tick'])!=anchor or int(state['simulation']['tick'])!=anchor:
            raise AssertionError('rolling checkpoint is not anchor tick-start')
        final_tick=anchor+1
        t=Simulation.from_checkpoint(rolling,root/'treatment',backend='cpu',until_tick=final_tick)
        c=Simulation.from_checkpoint(rolling,root/'control',backend='cpu',until_tick=final_tick)
        try:
            pre_ok,pre_leaves,pre_first=_exact(t._full_checkpoint_state(),c._full_checkpoint_state(),prefix='simulation')
            if not pre_ok: raise AssertionError(f'branch prestate drift: {pre_first}')
            t_stats=t.step()
            with CUT.natal_dispersal_expression_cut() as cut_audit:
                c_stats=c.step()
            if int(t.last_birth_allocation.size)<=0 or int(c.last_birth_allocation.size)<=0:
                raise AssertionError('landmark replay lost accepted birth')
            alloc_ok,alloc_leaves,alloc_first=_exact(t.last_birth_allocation,c.last_birth_allocation,prefix='allocation')
            if not alloc_ok: raise AssertionError(f'landmark allocation drift: {alloc_first}')
            t_ids=np.asarray(t.last_birth_allocation.offspring_entity_ids,dtype=np.uint64)
            c_ids=np.asarray(c.last_birth_allocation.offspring_entity_ids,dtype=np.uint64)
            if not np.array_equal(t_ids,c_ids): raise AssertionError('child IDs drift')
            rows_t=np.asarray([np.flatnonzero(t.entities.entity_id==eid)[0] for eid in t_ids],dtype=np.int32)
            rows_c=np.asarray([np.flatnonzero(c.entities.entity_id==eid)[0] for eid in c_ids],dtype=np.int32)
            if not np.array_equal(rows_t,rows_c): raise AssertionError('child slot rows drift')
            if not np.array_equal(t.entities.genotype,c.entities.genotype): raise AssertionError('full-runner cut changed genotype')
            parentage_exact=(
                np.array_equal(t.entities.genetic_parent_count,c.entities.genetic_parent_count)
                and np.array_equal(t.entities.genetic_parent_entity_ids,c.entities.genetic_parent_entity_ids)
                and np.array_equal(t.entities.genetic_parent_subject_ids,c.entities.genetic_parent_subject_ids)
            )
            if not parentage_exact: raise AssertionError('full-runner cut changed parentage')
            allowed_nonzero={}
            for name in ('x','y','energy'):
                av=getattr(t.entities,name)[rows_t]; bv=getattr(c.entities,name)[rows_c]
                allowed_nonzero[name]=int(np.count_nonzero(av!=bv))
            preexisting_ok,preexisting_failures=_preexisting_entity_rows_exact(t,c,rows_t)
            if not preexisting_ok: raise AssertionError(f'pre-existing entity rows diverged: {preexisting_failures}')
            masked_ok,full_leaves,masked_first,diff=_mask_newborn_entity_rows(t,c,rows_t)
            if not masked_ok: raise AssertionError(f'full-world difference leaked outside newborn entity rows: {masked_first} {diff}')
            if cut_audit.calls<=0 or cut_audit.rows!=int(c.last_birth_allocation.size):
                raise AssertionError('control cut did not cover all landmark newborns')
            if int(t_stats.births)!=int(c_stats.births) or int(t_stats.births)!=int(t.last_birth_allocation.size):
                raise AssertionError('birth stats drift')
            report={
              'schema':'subjectevolution-natal-dispersal-full-runner-integration-preexec-v1',
              'status':'PASS',
              'mechanical_seed':MECHANICAL_SEED,
              'mechanical_seed_is_panel_seed':False,
              'search_window':SEARCH_WINDOW,
              'anchor_tick':anchor,
              'common_steps_executed':common_steps,
              'scout_birth_ids':scout_birth_ids,
              'scout_birth_count':scout_stats_births,
              'checkpoint_state_sha256':meta['state_sha256'],
              'same_enabled_config_both_branches':t.cfg==c.cfg,
              'branch_prestate_semantic_exact':pre_ok,
              'branch_prestate_semantic_leaf_count':pre_leaves,
              'landmark_allocation_exact':alloc_ok,
              'landmark_allocation_semantic_leaf_count':alloc_leaves,
              'landmark_child_ids_exact':True,
              'landmark_child_rows_exact':True,
              'landmark_genotype_full_exact':True,
              'landmark_parentage_arrays_exact':parentage_exact,
              'control_cut_calls':cut_audit.calls,
              'control_cut_rows':cut_audit.rows,
              'allowed_newborn_difference_counts':allowed_nonzero,
              'preexisting_entity_rows_exact':preexisting_ok,
              'preexisting_entity_row_failures':preexisting_failures,
              'masked_newborn_rows_full_world_semantic_exact':masked_ok,
              'masked_newborn_rows_full_world_semantic_leaf_count':full_leaves,
              'treatment_births':int(t_stats.births),'control_births':int(c_stats.births),
              'treatment_tick_after_landmark':int(t.tick),'control_tick_after_landmark':int(c.tick),
              'graph_initializer_sha256':graph_sha,
              'fresh_scientific_runs':0,
              'fresh_scientific_panel_steps':0,
              'mechanical_preexec_simulation_instances':3,
              'mechanical_preexec_world_step_calls':common_steps+2,
              'future_panel_seed_read':False,
              'hidden_heredity_or_outcome_used_for_anchor':False,
              'claim_boundary':'Nonfresh full-runner pre-execution integration only; validates common-prehistory checkpoint and landmark release/cut wiring without executing panel seeds or assessing scientific outcomes.'
            }
            canonical=hashlib.sha256(json.dumps(report,sort_keys=True,separators=(',',':')).encode()).hexdigest(); report['canonical_sha256']=canonical
            return report
        finally:
            _close(t); _close(c)


def main()->None:
    report=build_report(); out=Path(__file__).with_name('preexec_integration.json'); out.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'status':report['status'],'anchor_tick':report['anchor_tick'],'common_steps':report['common_steps_executed'],'masked_exact':report['masked_newborn_rows_full_world_semantic_exact'],'mechanical_world_steps':report['mechanical_preexec_world_step_calls'],'canonical_sha256':report['canonical_sha256']},sort_keys=True))

if __name__=='__main__': main()
