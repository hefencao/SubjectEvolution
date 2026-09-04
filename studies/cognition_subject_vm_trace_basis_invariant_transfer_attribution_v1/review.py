from __future__ import annotations
import hashlib,json,sys,itertools
from collections import Counter,defaultdict
from pathlib import Path
from typing import Any
import numpy as np

STUDY=Path(__file__).resolve().parent
PROJECT=STUDY.parents[1]
RESULT_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/cognition_subject_vm_standing_ecological_input_trace_causal_transfer_v1')
RAW=RESULT_ROOT/'raw.json'; ASSESS=RESULT_ROOT/'assessment.json'
PIPE_STUDY=PROJECT/'studies/cognition_subject_vm_standing_ecological_input_trace_causal_transfer_v1'
sys.path.insert(0,str(PIPE_STUDY))
import contract  # type: ignore
from se.subject_vm.activation import execute_activation
from se.subject_vm.ports import subject_vm_input_port_names

SCHEMA='se-cognition-subject-vm-trace-basis-invariant-transfer-attribution-v1'
SLOTS=(1,2,3,4); HORIZON=8

def canonical_sha256(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def file_sha256(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()

def trajectory(arr:dict[str,np.ndarray],slot:int|None)->np.ndarray:
 rt=contract.PIPE.restore(arr);s=rt.storage;assert s is not None;n=len(s.owner_entity_id);names=subject_vm_input_port_names(s.cfg.activation);out=[]
 for tick in range(HORIZON):
  x=np.zeros((n,len(names)),np.float32)
  if tick==0 and slot is not None:x[:,contract.PIPE.input_port(slot)]=1.0
  res=execute_activation(s,rows=np.arange(n,dtype=np.int32),input_values=x,tick=tick,output_width=8,enable_learning_writes=False)
  if res.thought_tokens is None:raise RuntimeError('missing thought tokens')
  out.append(np.asarray(res.thought_tokens.tokens,np.float32))
 return np.stack(out,axis=1)

def full_matrix(arr:dict[str,np.ndarray])->np.ndarray:
 c=trajectory(arr,None);m=np.zeros((len(c),4,24),np.float32)
 for i,slot in enumerate(SLOTS):m[:,i,:]=np.max(np.abs(trajectory(arr,slot)-c),axis=1)
 return m

def build_review()->dict[str,Any]:
 raw=json.loads(RAW.read_text());ass=json.loads(ASSESS.read_text())
 if ass['canonical_sha256']!='c8f67d8f4f01c352a3a34dc86f701febcca977f93abad773aa1f6f23e4f7a05d':raise RuntimeError('assessment identity drift')
 trace_doc=(PROJECT/'docs/迭代/v0.447_generic_node_trace_projection_birth_evolvability工程实现.md').read_text()
 if 'role-neutral 地演化一个 node 的 trace projection' not in trace_doc or 'mutation 不知道 query port' not in trace_doc:raise RuntimeError('trace role-neutral authority drift')
 ext=[contract.PIPE.input_port(s) for s in SLOTS];tps=[1,2,3,4]
 pair=np.zeros((4,4),int);same=np.zeros((4,4),int);path=np.zeros((4,4),int);causal4=np.zeros((4,4),int)
 full_source_support=0;full_endpoint_support=0;full_nonzero=0;ranks=Counter();trace_support=Counter();input_support=Counter();full_digest=hashlib.sha256()
 slot_sets=[];ecological_input_trace_changed=set();both_rows=[]
 standing=Counter();ecological=Counter()
 ass_by={int(s['source_seed']):s for s in ass['secondary']['sources']}
 keys=('mutated_births','node_input_mutations','node_input_presence_mutations','node_input_address_mutations','node_input_address_suppressed_by_presence','node_input_address_unbound_noops','node_trace_mutations','edge_routing_mutations','edge_parameter_mutations')
 for src in raw['sources']:
  seed=int(src['source_seed']);arr=contract.PIPE.load_npz((RESULT_ROOT/src['snapshot_file']).read_bytes())
  inp=np.asarray(arr['node_input_port']);tr=np.asarray(arr['node_trace_port']);ne=np.asarray(arr['node_expressed']);ee=np.asarray(arr['edge_expressed']);es=np.asarray(arr['edge_source']);et=np.asarray(arr['edge_target'])
  ec=defaultdict(Counter)
  for g in src['standing_generation_records']:standing.update({k:int(g['topology_delta'].get(k,0)) for k in keys})
  for rec in src['ecological_records']:
   ecological.update({k:int(rec['topology_delta'].get(k,0)) for k in keys});lin=int(rec['lineage'])
   for k in ('node_input_presence_mutations','node_input_address_mutations','node_trace_mutations'):ec[lin][k]+=int(rec['topology_delta'].get(k,0))
  m24=full_matrix(arr);full_digest.update(m24.tobytes());nz=m24!=0;ep=np.any(nz,axis=(1,2));full_source_support+=int(np.any(ep));full_endpoint_support+=int(np.count_nonzero(ep));full_nonzero+=int(np.count_nonzero(nz))
  for i in range(4):input_support[i]+=int(np.count_nonzero(np.any(nz[:,i,:],axis=1)))
  for j in range(24):trace_support[j]+=int(np.count_nonzero(np.any(nz[:,:,j],axis=1)))
  for r in range(24):ranks[int(np.linalg.matrix_rank(m24[r],tol=1e-8))]+=1
  formal=np.asarray(ass_by[seed]['matrices'],float);causal4+=np.count_nonzero(formal,axis=0)
  for r in range(inp.shape[0]):
   ins=[set(np.flatnonzero(inp[r]==p).tolist()) for p in ext];trs=[set(np.flatnonzero(tr[r]==p).tolist()) for p in tps]
   I=[i for i,x in enumerate(ins) if x];T=[j for j,x in enumerate(trs) if x];slot_sets.append((I,T))
   if I and T:
    changed=sum(ec[r].values())>0;both_rows.append({'source_seed':seed,'lineage':r,'input_slots':I,'trace_slots':T,'ecological_input_trace_edit':changed});ecological_input_trace_changed.add((seed,r)) if changed else None
   adj={i:set() for i in np.flatnonzero(ne[r]).tolist()}
   for e in np.flatnonzero(ee[r]).tolist():
    s=int(es[r,e]);t=int(et[r,e]);
    if s in adj and t in adj:adj[s].add(t)
   reach={i:{i} for i in adj};changed=True
   while changed:
    changed=False
    for i in adj:
     new=set(reach[i])
     for j in tuple(reach[i]):new|=adj.get(j,set())
     if not new<=reach[i]:reach[i]|=new;changed=True
   for i in range(4):
    for j in range(4):
     if ins[i] and trs[j]:pair[i,j]+=1
     if ins[i]&trs[j]:same[i,j]+=1
     if any(t in reach.get(s,set()) for s in ins[i] for t in trs[j]):path[i,j]+=1
 # exact global trace-label permutation symmetry over selected 4-coordinate chart
 perm_counts=[]
 for perm in itertools.permutations(range(4)):
  count=0
  for I,T in slot_sets:
   T2={perm[j] for j in T};count+=int(any(i in T2 for i in I))
  perm_counts.append(count)
 if pair.diagonal().sum()!=0 or not np.array_equal(path,causal4):raise RuntimeError('frozen structural/causal attribution drift')
 if len(both_rows)!=10 or any(x['ecological_input_trace_edit'] for x in both_rows):raise RuntimeError('retention attribution drift')
 body={'schema':SCHEMA,'evidence_class':'SOURCE_FIRST_FROZEN_TRACE_BASIS_ATTRIBUTION','simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'frozen425_rerun_authorized':False,'assessor_rerun_authorized':False,
 'formal_assessment':{'classification':ass['classification'],'source_support_count':ass['primary']['source_support_count'],'endpoint_support_count':ass['primary']['endpoint_support_count'],'diagonal_nonzero_entries':ass['secondary']['diagonal_nonzero_entries'],'off_diagonal_nonzero_entries':ass['secondary']['off_diagonal_nonzero_entries'],'assessment_canonical_sha256':ass['canonical_sha256'],'assessment_file_sha256':file_sha256(ASSESS)},
 'trace_semantics':{'token_width':24,'production_owner':'continuous internal token / generic role-neutral node_trace_port projection','literal_entity_slot_to_equal_trace_coordinate_authority':False,'authority_doc':'docs/迭代/v0.447_generic_node_trace_projection_birth_evolvability工程实现.md'},
 'selected_4_coordinate_chart':{'pair_endpoint_matrix':pair.tolist(),'same_node_matrix':same.tolist(),'directed_path_matrix':path.tolist(),'causal_nonzero_matrix':causal4.tolist(),'path_matrix_equals_causal_nonzero_matrix':bool(np.array_equal(path,causal4)),'identity_diagonal_pair_count':int(np.trace(pair)),'global_trace_slot_permutation_matching_endpoint_counts':sorted(perm_counts),'identity_is_unique_zero_of_24':perm_counts[0]==0 and sum(x==0 for x in perm_counts)==1,'exact_global_permutation_zero_fraction':sum(x==0 for x in perm_counts)/24},
 'retention':{'both_endpoint_count':len(both_rows),'both_endpoints_with_ecological_input_or_trace_edit':sum(x['ecological_input_trace_edit'] for x in both_rows),'all_both_endpoint_slot_mismatches_preexist_ecological_continuation':all(not x['ecological_input_trace_edit'] for x in both_rows),'standing_mutation_totals':dict(standing),'ecological_mutation_totals':dict(ecological)},
 'full_24d_posthoc_diagnostic':{'interpretation':'post-hoc frozen diagnostic, not preregistered formal primary','source_support_count':full_source_support,'source_count':32,'endpoint_support_count':full_endpoint_support,'endpoint_count':768,'nonzero_causal_entries':full_nonzero,'rank_distribution':{str(k):v for k,v in sorted(ranks.items())},'input_slot_endpoint_support':{str(k+1):v for k,v in sorted(input_support.items())},'trace_coordinate_endpoint_support':{str(k):v for k,v in sorted(trace_support.items()) if v},'matrix_digest':full_digest.hexdigest()},
 'decision':{'formal_diagonal_negative_preserved':True,'general_functional_transfer_negative_supported':False,'diagonal_matching_is_chart_bound':True,'cross_field_address_linkage_engineering_authorized':False,'fresh_execution_authorized':False,'basis_invariant_assay_preflight_next':True,'selection_qualification':False,'V7_authorized':False,'next_p0':'PREFLIGHT_GENERIC_SUBJECT_VM_TRACE_BASIS_INVARIANT_INPUT_TRANSFER_ASSAY'},
 'classification':'FORMAL_DIAGONAL_NEGATIVE_IS_TRACE_CHART_BOUND_FULL_24D_CAUSAL_TRANSFER_POSTHOC_OBSERVED_BASIS_INVARIANT_ASSAY_PREFLIGHT_NEXT'}
 body['canonical_sha256']=canonical_sha256(body);return body

def main():
 v=build_review();(STUDY/'review.json').write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'canonical_sha256':v['canonical_sha256'],'classification':v['classification'],'full24_source_support':v['full_24d_posthoc_diagnostic']['source_support_count'],'full24_endpoint_support':v['full_24d_posthoc_diagnostic']['endpoint_support_count']}))
if __name__=='__main__':main()
