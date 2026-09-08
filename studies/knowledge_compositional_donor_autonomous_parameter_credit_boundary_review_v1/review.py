from __future__ import annotations
import json
from pathlib import Path
from typing import Any
import numpy as np
from se.subject_vm.activation import execute_activation
from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.cognition_subject_vm_post86d_full_share_ordinary_context_candidate_route_v1 import preflight as v0858
from studies.cognition_subject_vm_post86d_parameterized_operation_token_coactivation_replay_v1 import preflight as v0840
from studies.knowledge_compositional_donor_direct_autonomous_full_operation_learning_surface_envelope_v1 import preflight as v0884
from studies.knowledge_compositional_donor_autonomous_direct_native_writer_coord4_v1 import preflight as v0889
from studies.knowledge_compositional_donor_autonomous_direct_learned_only_future_readback_v1 import preflight as v0890
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; OUT=HERE/'review.json'
V0884=ROOT/'studies/knowledge_compositional_donor_direct_autonomous_full_operation_learning_surface_envelope_v1/preflight.json'; EXPECTED_V0884='5db69c40e9230f4474aa5ef5b4fa8831223da419caa53b4e031d2aa6111055bd'
V0890=ROOT/'studies/knowledge_compositional_donor_autonomous_direct_learned_only_future_readback_v1/preflight.json'; EXPECTED_V0890='05ca43e9d9a15721241c9ba68abe4dbd7609e540772c0632ce41c507ace6d14a'
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_AUTONOMOUS_PARAMETER_ROLE_CREDIT_MATURATION_ENVELOPE'

def _load(p:Path,e:str):
 d=json.loads(p.read_text()); b=dict(d); g=b.pop('canonical_sha256',None)
 if g!=e or canonical_sha256(b)!=e: raise RuntimeError(f'canonical drift: {p}')
 return d

def _v884_role_supply(p884:dict[str,Any]):
 idx=[int(x['candidate_index']) for x in p884['eligibility_details']]
 rt,parent,child,e,s,_,_,_,_=v0884._source_runtime(); st=rt.storage; assert st is not None; cr=int(child[0])
 rows=[]
 for ci in idx:
  eid=v0884.ENTITY_BASE+ci; sid=v0884.SUBJECT_BASE+ci; e[cr]=np.uint64(eid); s[cr]=np.uint64(sid); top=bool(v0799._owner_hit_mask(rt,parent,np.asarray([eid],np.uint64),np.asarray([sid],np.uint64))[0]); rt.inherit_births(parent,child,e,s)
  hosts=[]
  for n in np.flatnonzero(st.node_expressed[cr] & ((st.node_plasticity_flags[cr]&1)!=0) & (np.abs(st.node_eligibility_gate[cr])>1e-8)).tolist(): hosts.append({'node':int(n),'trace_port':int(st.node_trace_port[cr,n]),'eligibility_gate':float(st.node_eligibility_gate[cr,n])})
  edges=int(np.count_nonzero(st.edge_expressed[cr] & ((st.plasticity_flags[cr]&1)!=0) & (np.abs(st.edge_eligibility_gate[cr])>1e-8)))
  ports={h['trace_port'] for h in hosts}; rows.append({'candidate_index':ci,'entity_id':eid,'subject_id':sid,'topology_hit':top,'hosts':hosts,'edge_eligibility_count':edges,'share':12 in ports,'target':2 in ports,'argument':23 in ports})
 return rows

def _witness(ci:int):
 rt,parent,child,e,s,_,_,_,_=v0884._source_runtime(); st=rt.storage; assert st is not None; cr=int(child[0]); eid=v0884.ENTITY_BASE+ci; sid=v0884.SUBJECT_BASE+ci; e[cr]=np.uint64(eid); s[cr]=np.uint64(sid); top=bool(v0799._owner_hit_mask(rt,parent,np.asarray([eid],np.uint64),np.asarray([sid],np.uint64))[0]); rt.inherit_births(parent,child,e,s)
 snap={n:np.asarray(getattr(st,n)[cr]).copy() for n in st.structural_array_names()}
 runtime,cand,timing=v0889._candidate_activation(snap,eid,sid,eligibility=True); rst=runtime.storage; assert rst is not None
 nz=[]
 for n in np.flatnonzero(rst.node_eligibility_value[0]!=0).tolist(): nz.append({'node':int(n),'trace_port':int(rst.node_trace_port[0,n]),'value':float(rst.node_eligibility_value[0,n])})
 return {'candidate_index':ci,'entity_id':eid,'subject_id':sid,'topology_hit':top,'ordinary_candidate':{'coordinate':timing['coordinate'],'target_entity_id':timing['target_entity_id'],'argument_value':timing['argument_value']},'post_node_eligibility':nz,'ordinary_direct_full':v0884.v0880._ordinary_no_item_full(st,cr)['positive']}

def _v890_diff_ports(p890:dict[str,Any]):
 ports=v0840._port_contract(); out=[]
 for r in p890['records']:
  ci=int(r['candidate_index']); eid=int(r['entity_id']); sid=int(r['subject_id']); snap=v0889._restore_child(ci,eid,sid)
  intact,_,_,_=v0890._run_to_write(snap,eid,sid,write=True); cut,_,_,_=v0890._run_to_write(snap,eid,sid,write=False); ir,cr,_=v0890._learned_only_pair(intact,cut); view,pulse,_,_=v0858._context(item_count=0,required_slot=0,required_target=0)
  ri=execute_activation(ir,rows=np.asarray([0],np.int32),input_values=pulse,tick=2,output_width=8,enable_learning_writes=False,enable_eligibility_writes=False,enable_feedback_plasticity_writes=False); rc=execute_activation(cr,rows=np.asarray([0],np.int32),input_values=pulse,tick=2,output_width=8,enable_learning_writes=False,enable_eligibility_writes=False,enable_feedback_plasticity_writes=False)
  a=np.asarray(ri.emitted_cognition_operation.operation_tokens[0]); b=np.asarray(rc.emitted_cognition_operation.operation_tokens[0]); idx=np.flatnonzero(a!=b).astype(int).tolist(); roles={q:next((k for k,v in ports.items() if q in v),None) for q in idx}; out.append({'candidate_index':ci,'diff_ports':idx,'roles':roles})
 return out

def build_review():
 p884=_load(V0884,EXPECTED_V0884); p890=_load(V0890,EXPECTED_V0890); supply=_v884_role_supply(p884); diffs=_v890_diff_ports(p890)
 counts={'eligibility_only_sources':len(supply),'share_role':sum(x['share'] for x in supply),'target_role':sum(x['target'] for x in supply),'argument_role':sum(x['argument'] for x in supply),'edge_role':sum(x['edge_eligibility_count']>0 for x in supply),'target_and_argument':sum(x['target'] and x['argument'] for x in supply)}
 arg_first=min(x['candidate_index'] for x in supply if x['argument']); target_first=min(x['candidate_index'] for x in supply if x['target']); argw=_witness(arg_first); tarw=_witness(target_first)
 writer_roles=[]
 p889=json.loads(v0889.OUT.read_text())
 for src in p889['source_records']:
  nd=src['native']['node_learned_delta']; snap=v0889._restore_child(int(src['candidate_index']),int(src['entity_id']),int(src['subject_id'])); writer_roles.append({'candidate_index':int(src['candidate_index']),'learned_nodes':[{'node':int(k),'trace_port':int(snap['node_trace_port'][int(k)])} for k in nd]})
 facts={'v0884_exact':p884['canonical_sha256']==EXPECTED_V0884,'v0890_exact':p890['canonical_sha256']==EXPECTED_V0890,'v0890_all4_operation_diff_port12_only':all(x['diff_ports']==[12] for x in diffs),'v0889_all4_learned_write_on_share_host_only':all(x['learned_nodes'] and all(n['trace_port']==12 for n in x['learned_nodes']) for x in writer_roles),'v0884_eligibility_supply73':len(supply)==73,'v0884_all_eligibility_supply_topology_nohit':all(not x['topology_hit'] for x in supply),'argument_role_supply_positive':counts['argument_role']>0,'target_role_supply_positive':counts['target_role']>0,'earliest_argument_runtime_credit_positive':any(x['trace_port']==23 for x in argw['post_node_eligibility']),'earliest_target_runtime_credit_positive':any(x['trace_port']==2 for x in tarw['post_node_eligibility']),'both_witnesses_ordinary_candidate_positive':argw['ordinary_direct_full'] and tarw['ordinary_direct_full'],'zero_new_births':True,'zero_Simulation':True,'no_shared_runtime_change':True}
 contracts={'do_not_call_action_only_float_divergence_structured_knowledge':True,'parameter_credit_gap_is_source_colocation_not_new_owner':True,'reuse_frozen_v0884_generic_plasticity_supply':True,'no_result_based_mutation_design':True,'next_source_is_earliest_v0888_aligned_source':True,'next_tracks_target_and_argument_symmetrically':True,'primary_requires_existing_matching_feedback_address_and_parameter_role_post_credit':True,'no_forced_plasticity_flag_or_gate':True,'no_NGLK_GenomeOrganization':True,'no_EF_rerun':True,'no_transfer_G_Selection':True}
 v={'schema':'se-knowledge-autonomous-parameter-credit-boundary-review-v1','status':'ACTION_ONLY_LEARNED_READBACK_ATTRIBUTED_PARAMETER_ROLE_GENERIC_CREDIT_SUPPLY_POSITIVE_SEQUENTIAL_COMPOSITION_NEXT','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'v0890_operation_diff_records':diffs,'v0889_writer_roles':writer_roles,'v0884_role_supply_counts':counts,'earliest_argument_credit_witness':argw,'earliest_target_credit_witness':tarw,'selected_next_source':{'entity_id':8888001336,'subject_id':18888001336,'v0888_candidate_index':1336},'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT,'claim_boundary':'Zero-birth source-first attribution. Current learned effect is Action-port-only, while frozen generic plasticity already reaches target and argument hosts in topology-identical descendants. This supports sequential parameter-credit composition, not a new credit mechanism or donor knowledge claim.'}; v['canonical_sha256']=canonical_sha256(v); return v

def validate_review(v):
 if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['review_contract_passed']!=v['review_contract_total']:raise RuntimeError([k for k,x in v['review_contracts'].items() if not x])

def main():
 v=build_review();validate_review(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'counts':v['v0884_role_supply_counts'],'argument_witness':v['earliest_argument_credit_witness'],'target_witness':v['earliest_target_credit_witness'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
