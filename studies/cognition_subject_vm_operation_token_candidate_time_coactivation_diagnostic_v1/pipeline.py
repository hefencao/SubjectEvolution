from __future__ import annotations
from dataclasses import asdict
import importlib.util,sys
from pathlib import Path
from typing import Any
import numpy as np
PROJECT=Path(__file__).resolve().parents[2]
P588_PATH=PROJECT/'studies/cognition_entity_targeted_movement_basis_invariant_world_diagnostic_v1/pipeline.py'
sys.path.insert(0,str(PROJECT/'src'))

def _load588():
 spec=importlib.util.spec_from_file_location('v0597_p588_world_authority',P588_PATH)
 if spec is None or spec.loader is None:raise RuntimeError('cannot load v0.588 world authority')
 m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);return m
P588=_load588()
from se.subject_vm import SubjectVMRuntime
STANDING_GENERATIONS=3;LINEAGES_PER_SOURCE=24;STANDING_ENTITY_BASE=428400001;STANDING_SUBJECT_BASE=428500001

def world_config(seed:int,ticks:int):return P588.world_config(seed,ticks)
def close(sim):return P588.close(sim)
def standing_identity(source_index:int,generation:int,row:int)->tuple[int,int]:
 if not 0<=source_index<32 or not 1<=generation<=3 or not 0<=row<24:raise ValueError('standing identity coordinate outside frozen range')
 off=source_index*72+(generation-1)*24+row
 return STANDING_ENTITY_BASE+off,STANDING_SUBJECT_BASE+off

def prime_standing(sim,rows:np.ndarray,*,seed:int,source_index:int)->dict[str,Any]:
 rows=np.asarray(rows,np.int32);count=int(rows.size)
 if count!=LINEAGES_PER_SOURCE:raise RuntimeError(f'standing founder count drift: {count}')
 parent=np.arange(count,dtype=np.int32);child=np.arange(count,count*2,dtype=np.int32)
 entity=np.zeros(count*2,np.uint64);subject=np.zeros(count*2,np.uint64)
 entity[parent]=sim.entities.entity_id[rows];subject[parent]=sim.entities.primary_subject_id[rows]
 rt=SubjectVMRuntime.initialize(P588.subject_vm_profile('standing'),entity_capacity=count*2,active_rows=parent,entity_ids=entity,subject_ids=subject)
 bootstrap=P588.prime_role_free_mixing_standing_variation(rt,parent,seed=seed);gens=[]
 for generation in range(1,STANDING_GENERATIONS+1):
  for local,cr in enumerate(child.tolist()):entity[cr],subject[cr]=standing_identity(source_index,generation,local)
  before=asdict(rt.topology_evolution_accounting);rt.inherit_births(parent,child,entity,subject);after=asdict(rt.topology_evolution_accounting)
  gens.append({'generation':generation,'topology_delta':{k:int(after[k])-int(before[k]) for k in before if isinstance(before[k],int)}})
  st=rt.storage;assert st is not None;rt.release_deaths(parent,st.owner_entity_id.copy(),st.owner_subject_id.copy());entity[parent]=0;subject[parent]=0;parent,child=child,parent
 src=rt.storage;dst=sim.subject_vm.storage;assert src is not None and dst is not None
 if tuple(src.structural_array_names())!=tuple(dst.structural_array_names()):raise RuntimeError('standing/ecological structural surface drift')
 for name in dst.structural_array_names():getattr(dst,name)[rows]=getattr(src,name)[parent]
 dst.validate_internal()
 dynamic_zero=bool(np.all(dst.node_state[rows]==0)&np.all(dst.node_learned_bias_delta[rows]==0)&np.all(dst.edge_learned_forward_gate_delta[rows]==0))
 if not dynamic_zero:raise RuntimeError('standing copy contaminated dynamic state')
 return {'bootstrap_schema':str(bootstrap['schema']),'generations':gens,'topology_accounting':{k:int(v) if isinstance(v,int) else v for k,v in asdict(rt.topology_evolution_accounting).items()},'dynamic_state_zero_after_copy':True}
