from __future__ import annotations
import hashlib,io,json,zipfile
from dataclasses import asdict,replace
from pathlib import Path
from typing import Any
import numpy as np
from se.experiments.catalytic_feedback_network_incubation_f1 import Parameters,_subject_vm_config
from se.experiments.subject_vm_feedback_mixing_standing_variation import prime_role_free_mixing_standing_variation
from se.subject_vm import SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,SubjectVMRuntime,validate_subject_vm_config
from se.subject_vm.activation import execute_activation
from se.subject_vm.ports import subject_vm_input_port_names

STUDY=Path(__file__).resolve().parent;PROJECT=STUDY.parents[1]
SCHEMA='se-cognition-subject-vm-standing-ecological-functional-supply-pipeline-preflight-v1'
SOURCE_SEEDS=tuple(range(5770001,5770009));LINEAGES=24;STANDING_GENERATIONS=3
ECO_BUDGETS=(53,53,53,53,52,52,52,52);SLOTS=(1,2,3,4);TRACE_PORTS=(1,2,3,4);HORIZON=8

def csha(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def sha(b:bytes)->str:return hashlib.sha256(b).hexdigest()
def fsha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def cfg(profile:str):
 b=_subject_vm_config(Parameters(),plasticity_enabled=True,mutation_profile=profile)
 c=replace(b,topology_evolution=replace(b.topology_evolution,node_input_address_mutation_schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,node_input_disable_probability=0.0,node_input_presence_probability=0.65))
 validate_subject_vm_config(c);return c

def _ids(source_index:int,family:int,count:int)->tuple[np.ndarray,np.ndarray]:
 base=577_100_000+source_index*1_000_000+family*100_000
 return np.arange(base+1,base+1+count,dtype=np.uint64),np.arange(base+50_001,base+50_001+count,dtype=np.uint64)

def _standing_source(source_index:int,seed:int):
 scfg=cfg('standing');cap=LINEAGES*2;parent=np.arange(LINEAGES,dtype=np.int32);child=np.arange(LINEAGES,cap,dtype=np.int32)
 pe,ps=_ids(source_index,0,LINEAGES);e=np.zeros(cap,np.uint64);s=np.zeros(cap,np.uint64);e[parent]=pe;s[parent]=ps
 rt=SubjectVMRuntime.initialize(scfg,entity_capacity=cap,active_rows=parent,entity_ids=e,subject_ids=s)
 bootstrap=prime_role_free_mixing_standing_variation(rt,parent,seed=seed)
 gens=[]
 for g in range(1,STANDING_GENERATIONS+1):
  ce,cs=_ids(source_index,g,LINEAGES);e[child]=ce;s[child]=cs
  before=asdict(rt.topology_evolution_accounting);rt.inherit_births(parent,child,e,s);after=asdict(rt.topology_evolution_accounting)
  gens.append({'generation':g,'topology_mutation_delta':{k:int(after[k])-int(before[k]) for k in before if isinstance(before[k],int)}})
  oe=rt.storage.owner_entity_id.copy();os=rt.storage.owner_subject_id.copy();rt.release_deaths(parent,oe,os);e[parent]=0;s[parent]=0;parent,child=child,parent
 st=rt.storage;assert st is not None
 return rt,parent.copy(),bootstrap,gens

def _copy_to_ecological(standing:SubjectVMRuntime,rows:np.ndarray):
 ecfg=cfg('ecological');e=np.asarray(standing.storage.owner_entity_id[rows],np.uint64);s=np.asarray(standing.storage.owner_subject_id[rows],np.uint64)
 rt=SubjectVMRuntime.initialize(ecfg,entity_capacity=LINEAGES*2,active_rows=np.arange(LINEAGES,dtype=np.int32),entity_ids=np.concatenate([e,np.zeros(LINEAGES,np.uint64)]),subject_ids=np.concatenate([s,np.zeros(LINEAGES,np.uint64)]))
 src=standing.storage;dst=rt.storage;assert src is not None and dst is not None
 for name in dst.structural_array_names():getattr(dst,name)[:LINEAGES]=getattr(src,name)[rows]
 dst.validate_internal()
 exact=all(np.array_equal(getattr(dst,n)[:LINEAGES],getattr(src,n)[rows]) for n in dst.structural_array_names())
 dynamic_zero=bool(np.all(dst.node_state==0.0) and np.all(dst.node_learned_bias_delta==0.0) and np.all(dst.edge_learned_forward_gate_delta==0.0))
 return rt,exact,dynamic_zero

def _ecological_continue(rt:SubjectVMRuntime,source_index:int,budget:int):
 current=np.arange(LINEAGES,dtype=np.int32);alternate=np.arange(LINEAGES,LINEAGES*2,dtype=np.int32);records=[]
 for i in range(budget):
  lin=i%LINEAGES;pr=int(current[lin]);ch=int(alternate[lin]);st=rt.storage;assert st is not None
  e=st.owner_entity_id.copy();s=st.owner_subject_id.copy();ce,cs=_ids(source_index,10+i,1);e[ch]=ce[0];s[ch]=cs[0]
  before=asdict(rt.topology_evolution_accounting);rt.inherit_births(np.asarray([pr],np.int32),np.asarray([ch],np.int32),e,s);after=asdict(rt.topology_evolution_accounting)
  records.append({'opportunity':i,'lineage':lin,'topology_mutation_delta':{k:int(after[k])-int(before[k]) for k in before if isinstance(before[k],int)}})
  oe=st.owner_entity_id.copy();os=st.owner_subject_id.copy();rt.release_deaths(np.asarray([pr],np.int32),oe,os);current[lin],alternate[lin]=ch,pr
 return current,records

def snapshot(rt:SubjectVMRuntime,rows:np.ndarray)->dict[str,np.ndarray]:
 st=rt.storage;assert st is not None
 out={n:np.asarray(getattr(st,n)[rows]).copy() for n in st.structural_array_names()};out['__owner_entity_id']=st.owner_entity_id[rows].copy();out['__owner_subject_id']=st.owner_subject_id[rows].copy();return out

def npz_bytes(arrays:dict[str,np.ndarray])->bytes:
 out=io.BytesIO()
 with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for name in sorted(arrays):
   b=io.BytesIO();np.lib.format.write_array(b,np.asarray(arrays[name]),allow_pickle=False);info=zipfile.ZipInfo(f'{name}.npy',(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.create_system=3;info.external_attr=0o600<<16;z.writestr(info,b.getvalue(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
 return out.getvalue()
def load_npz(blob:bytes):
 with np.load(io.BytesIO(blob),allow_pickle=False) as z:return {k:np.asarray(z[k]).copy() for k in z.files}
def restore(arrays:dict[str,np.ndarray]):
 ecfg=cfg('ecological');e=np.asarray(arrays['__owner_entity_id'],np.uint64);s=np.asarray(arrays['__owner_subject_id'],np.uint64);n=len(e)
 rt=SubjectVMRuntime.initialize(ecfg,entity_capacity=n,active_rows=np.arange(n,dtype=np.int32),entity_ids=e,subject_ids=s);st=rt.storage;assert st is not None
 actual=set(arrays)-{'__owner_entity_id','__owner_subject_id'};expected=set(st.structural_array_names())
 if actual!=expected:raise RuntimeError('snapshot surface drift')
 for name in st.structural_array_names():getattr(st,name)[:]=np.asarray(arrays[name],dtype=getattr(st,name).dtype)
 st.validate_internal();return rt

def input_port(slot:int)->int:
 names=subject_vm_input_port_names(cfg('ecological').activation);return names.index(f'entity-reference-{slot}-observed-current')
def _one(arrays:dict[str,np.ndarray],i:int):return {k:np.asarray(v)[i:i+1].copy() for k,v in arrays.items()}
def trajectory(arrays:dict[str,np.ndarray],i:int,slot:int|None):
 rt=restore(_one(arrays,i));st=rt.storage;assert st is not None;names=subject_vm_input_port_names(st.cfg.activation);vals=[]
 for tick in range(HORIZON):
  x=np.zeros((1,len(names)),np.float32)
  if tick==0 and slot is not None:x[0,input_port(slot)]=1.0
  res=execute_activation(st,rows=np.asarray([0],np.int32),input_values=x,tick=tick,output_width=8,enable_learning_writes=False)
  if res.thought_tokens is None:raise RuntimeError('missing thought tokens')
  vals.append(np.asarray(res.thought_tokens.tokens[0,list(TRACE_PORTS)],np.float32))
 return np.stack(vals)
def matrix(arrays,i):
 c=trajectory(arrays,i,None);m=np.zeros((4,4),np.float32)
 for j,slot in enumerate(SLOTS):m[j]=np.max(np.abs(trajectory(arrays,i,slot)-c),axis=0)
 return m

def build_preflight():
 source_rows=[];all_mats=[];snapshot_hashes=[];standing_births=eco_births=0;boundary_exact=boundary_zero=True
 for si,(seed,budget) in enumerate(zip(SOURCE_SEEDS,ECO_BUDGETS,strict=True)):
  srt,srows,boot,gens=_standing_source(si,seed);standing_births+=LINEAGES*STANDING_GENERATIONS
  ert,exact,zero=_copy_to_ecological(srt,srows);boundary_exact &= exact;boundary_zero &= zero
  erows,erecs=_ecological_continue(ert,si,budget);eco_births+=budget
  arr=snapshot(ert,erows);blob1=npz_bytes(arr);blob2=npz_bytes(arr)
  if blob1!=blob2:raise RuntimeError('snapshot non-deterministic')
  dec=load_npz(blob1)
  if any(not np.array_equal(arr[k],dec[k]) for k in arr):raise RuntimeError('snapshot roundtrip drift')
  pre=[matrix(arr,i) for i in range(LINEAGES)];post=[matrix(dec,i) for i in range(LINEAGES)]
  if any(not np.array_equal(a,b) for a,b in zip(pre,post,strict=True)):raise RuntimeError('replay roundtrip drift')
  all_mats.extend(post);snapshot_hashes.append(sha(blob1))
  source_rows.append({'seed':seed,'standing_births':LINEAGES*STANDING_GENERATIONS,'ecological_births':budget,'standing_bootstrap_generic_input_paths':int(boot['founder_generic_input_paths_total']),'standing_generation_mutation_deltas':gens,'ecological_topology_mutation_totals':{k:int(v) if isinstance(v,int) else v for k,v in asdict(ert.topology_evolution_accounting).items()},'snapshot_sha256':sha(blob1),'snapshot_bytes':len(blob1),'functional_positive_endpoints_non_scientific':sum(bool(np.any(np.diag(m)!=0.0)) for m in post)})
 h=hashlib.sha256()
 for m in all_mats:h.update(np.asarray(m,np.float32).tobytes())
 body={'schema':SCHEMA,'evidence_class':'MECHANICAL_STANDING_ECOLOGICAL_FUNCTIONAL_SUPPLY_PIPELINE_PREFLIGHT','simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'mechanical_source_seeds':list(SOURCE_SEEDS),'source_count':len(SOURCE_SEEDS),'lineages_per_source':LINEAGES,'standing_generations':STANDING_GENERATIONS,'standing_births_total':standing_births,'ecological_births_total':eco_births,'endpoint_count':len(all_mats),'profile_contract':{'standing_owner_probability':cfg('standing').topology_evolution.mutation_probability,'ecological_owner_probability':cfg('ecological').topology_evolution.mutation_probability,'address_probability':0.65,'presence_probability':0.65,'trace_probability':0.65,'schema':SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,'nglk_enabled':cfg('standing').node_local_mutation_linkage.enabled,'standing_role':'outcome-free entry only','ecological_role':'ordinary continuation only'},'pipeline_contract':{'production_role_free_bootstrap_used':True,'standing_to_ecological_structural_boundary_exact':bool(boundary_exact),'ecological_boundary_dynamic_state_zero':bool(boundary_zero),'all_endpoints_snapshotted':True,'snapshot_byte_repeat_exact':True,'snapshot_roundtrip_exact':True,'functional_replay_pre_post_snapshot_exact':True,'functional_result_used_as_gate':False},'snapshot_digest':csha(snapshot_hashes),'functional_matrix_digest':h.hexdigest(),'functional_positive_endpoints_non_scientific':sum(bool(np.any(np.diag(m)!=0.0)) for m in all_mats),'sources':source_rows,'classification':'STANDING_ECOLOGICAL_SNAPSHOT_FUNCTIONAL_REPLAY_PIPELINE_MECHANICALLY_QUALIFIED_FRESH_PREREGISTRATION_REVIEW_NEXT','fresh_execution_authorized':False,'selection_qualification':False,'V7_authorized':False,'next_p0':'REVIEW_GENERIC_SUBJECT_VM_STANDING_ECOLOGICAL_FUNCTIONAL_AUDIT_ESTIMAND_PREREGISTRATION_SOURCE_FIRST'}
 body['canonical_sha256']=csha(body);return body

def main():
 v=build_preflight();(STUDY/'preflight.json').write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'canonical_sha256':v['canonical_sha256'],'standing_births':v['standing_births_total'],'ecological_births':v['ecological_births_total'],'endpoint_count':v['endpoint_count'],'functional_positive_endpoints_non_scientific':v['functional_positive_endpoints_non_scientific'],'classification':v['classification']}))
if __name__=='__main__':main()
