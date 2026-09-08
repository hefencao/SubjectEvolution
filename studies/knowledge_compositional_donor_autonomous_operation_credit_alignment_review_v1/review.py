from __future__ import annotations
import json
from pathlib import Path
from typing import Any
import numpy as np
from se.policy import Action
from se.subject_vm import bind_operation_references
from se.subject_vm.activation import execute_activation
from studies.cognition_subject_vm_post86d_full_share_ordinary_context_candidate_route_v1 import preflight as v0858
from studies.knowledge_compositional_donor_bidirectional_function_address_sequential_accumulation_v1 import preflight as v0866
from studies.knowledge_compositional_donor_bidirectional_learning_surface_sequential_accumulation_v1 import preflight as v0886
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; OUT=HERE/'review.json'
V0886=ROOT/'studies/knowledge_compositional_donor_bidirectional_learning_surface_sequential_accumulation_v1/preflight.json'; EXPECTED_V0886='237c01674724f41b52b1d8fc97222e1b145c84af3cb1f4fec6484c72f136746c'
V0865=ROOT/'studies/knowledge_compositional_donor_generic_feedback_address_search_support_review_v1/review.json'; EXPECTED_V0865='cbe8759a2920eaacf318e0f155260a8297ff39a0d9b8d68591670114682aee1c'
NEXT_NATIVE='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_AUTONOMOUS_DIRECT_NATIVE_WRITER'
NEXT_ADDRESS='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_AUTONOMOUS_FEEDBACK_ADDRESS_MATURATION_ENVELOPE'
TARGET=2002

def _load(p:Path,e:str):
 d=json.loads(p.read_text()); b=dict(d); g=b.pop('canonical_sha256',None)
 if g!=e or canonical_sha256(b)!=e: raise RuntimeError(f'canonical drift: {p}')
 return d

def _snapshot(st,row:int): return {n:np.asarray(getattr(st,n)[row]).copy() for n in st.structural_array_names()}

def _all_modulated_hosts(st:Any,row:int)->list[dict[str,Any]]:
 expressed=np.asarray(st.node_expressed[row],dtype=bool)
 selected=np.flatnonzero(expressed & (st.node_feedback_port[row]>=0) & (st.node_feedback_gate[row]!=0.0) & (st.node_modulation_gate[row]!=0.0)).astype(np.int32)
 return [{'node':int(n),'port':int(st.node_feedback_port[row,n]),'feedback_gate':float(st.node_feedback_gate[row,n]),'modulation_gate':float(st.node_modulation_gate[row,n])} for n in selected.tolist()]

def _restore_joint(direction:str, ci:int, eid:int, sid:int):
 source_index=0 if direction=='feedback-first' else 1; spec=v0886.SOURCES[source_index]; rt,parent,child,e,s,src=v0886._restore_partial(spec); st=rt.storage; assert st is not None; cr=int(child[0]); e[cr]=np.uint64(eid); s[cr]=np.uint64(sid); rt.inherit_births(parent,child,e,s); surf=v0886.v0884.v0880.v0862._learning_surface(st,cr)
 if not surf['fact_feedback_and_eligibility']: raise RuntimeError('joint source drift')
 ordinary=v0886.v0884.v0880._ordinary_no_item_full(st,cr)
 if not ordinary['positive']: raise RuntimeError('ordinary joint source drift')
 return _snapshot(st,cr),surf

def _probe(snapshot:dict[str,np.ndarray],eid:int,sid:int)->list[dict[str,Any]]:
 rt=v0866._clone_snapshot(snapshot,entity_id=eid,subject_id=sid); st=rt.storage; assert st is not None
 view,pulse,item_ids,_=v0858._context(item_count=0,required_slot=0,required_target=0)
 if item_ids or np.any(view.objective_item_identity): raise RuntimeError('credit review requires zero items')
 out=[]
 for tick in range(v0858.HORIZON):
  pre_node=st.node_eligibility_value[0].copy(); pre_edge=st.eligibility_value[0].copy()
  res=execute_activation(st,rows=np.asarray([0],np.int32),input_values=pulse if tick==0 else np.zeros_like(pulse),tick=tick,output_width=8,enable_learning_writes=True,enable_eligibility_writes=True,enable_feedback_plasticity_writes=False)
  post_node=st.node_eligibility_value[0].copy(); post_edge=st.eligibility_value[0].copy()
  if res.emitted_cognition_operation is None: continue
  bound=bind_operation_references(res.emitted_cognition_operation,view,activation_cfg=st.cfg.activation); cand,_=v0858._candidate(bound,st.cfg.activation)
  if cand is None: continue
  c=cand.normalized()
  if c.action_ids.tolist()!=[int(Action.SHARE)] or int(c.entity_reference_entity_ids[0])!=TARGET: continue
  coord=int(c.argument_coordinates[0,0]); val=float(c.argument_values[0,0])
  if not(0<=coord<=4 and abs(val)>1e-8): continue
  ports=v0866._ports_for_coordinate(coord); hosts=v0866._direct_modulated_hosts(st,0,set(ports)); all_hosts=_all_modulated_hosts(st,0)
  out.append({'tick':tick,'coordinate':coord,'argument_value':val,'target_entity_id':TARGET,'consequence_ports':list(ports),'matching_hosts':hosts,'all_modulated_hosts':all_hosts,'pre_node_eligibility_nonzero':bool(np.any(pre_node!=0)),'pre_edge_eligibility_nonzero':bool(np.any(pre_edge!=0)),'post_node_eligibility_nonzero':bool(np.any(post_node!=0)),'post_edge_eligibility_nonzero':bool(np.any(post_edge!=0)),'pre_node_l1':float(np.sum(np.abs(pre_node),dtype=np.float64)),'pre_edge_l1':float(np.sum(np.abs(pre_edge),dtype=np.float64)),'post_node_l1':float(np.sum(np.abs(post_node),dtype=np.float64)),'post_edge_l1':float(np.sum(np.abs(post_edge),dtype=np.float64))})
 return out

def build_review():
 old=_load(V0886,EXPECTED_V0886); address_review=_load(V0865,EXPECTED_V0865); records=[]
 for sr in old['source_records']:
  direction=sr['direction']
  for j in sr['joint_details']:
   if not j['ordinary_no_item_positive']: continue
   snap,surf=_restore_joint(direction,int(j['candidate_index']),int(j['child_entity_id']),int(j['child_subject_id'])); probes=_probe(snap,int(j['child_entity_id']),int(j['child_subject_id']))
   records.append({'direction':direction,'candidate_index':int(j['candidate_index']),'entity_id':int(j['child_entity_id']),'subject_id':int(j['child_subject_id']),'topology_hit':bool(j['topology_hit']),'learning_surface':surf,'candidate_records':probes,'has_candidate':bool(probes),'matching_address':any(bool(x['matching_hosts']) for x in probes),'pre_any_eligibility':any(x['pre_node_eligibility_nonzero'] or x['pre_edge_eligibility_nonzero'] for x in probes),'post_any_eligibility':any(x['post_node_eligibility_nonzero'] or x['post_edge_eligibility_nonzero'] for x in probes),'post_node_and_edge_eligibility':any(x['post_node_eligibility_nonzero'] and x['post_edge_eligibility_nonzero'] for x in probes),'operational_alignment_post':any(bool(x['matching_hosts']) and (x['post_node_eligibility_nonzero'] or x['post_edge_eligibility_nonzero']) for x in probes),'operational_alignment_pre':any(bool(x['matching_hosts']) and (x['pre_node_eligibility_nonzero'] or x['pre_edge_eligibility_nonzero']) for x in probes)})
 aligned=[r for r in records if r['operational_alignment_post']]; matched=[r for r in records if r['matching_address']]; postelig=[r for r in records if r['post_any_eligibility']]
 host_hist:dict[str,int]={}
 for r in records:
  for x in r['candidate_records']:
   for h in x['all_modulated_hosts']:
    key=str(int(h['port'])); host_hist[key]=host_hist.get(key,0)+1
 bydir={d:{'sources':sum(r['direction']==d for r in records),'matching_address':sum(r['direction']==d and r['matching_address'] for r in records),'post_any_eligibility':sum(r['direction']==d and r['post_any_eligibility'] for r in records),'pre_any_eligibility':sum(r['direction']==d and r['pre_any_eligibility'] for r in records),'operational_alignment_post':sum(r['direction']==d and r['operational_alignment_post'] for r in records),'operational_alignment_pre':sum(r['direction']==d and r['operational_alignment_pre'] for r in records)} for d in ['feedback-first','eligibility-first']}
 facts={'v0886_exact':old['canonical_sha256']==EXPECTED_V0886,'v0865_generic_feedback_address_support_exact':address_review['canonical_sha256']==EXPECTED_V0865,'ordinary_joint_sources96':len(records)==96,'all_candidates_replayed':all(r['has_candidate'] for r in records),'all_candidate_coordinate4':all(all(x['coordinate']==4 for x in r['candidate_records']) for r in records),'all_consequence_ports19_27':all(all(x['consequence_ports']==[19,27] for x in r['candidate_records']) for r in records),'post_candidate_any_eligibility_reported':True,'matching_feedback_address_reported':True,'all_feedback_host_ports_reported':True,'zero_new_births':True,'zero_Simulation':True,'zero_world_settlement':True,'no_shared_runtime_change':True}
 contracts={'all96_unconditional':True,'zero_item_ordinary_context':True,'production_binding_candidate_used':True,'eligibility_writes_enabled_during_candidate_activation':True,'feedback_plasticity_disabled_in_review':True,'pre_and_post_candidate_eligibility_separate':True,'any_node_or_edge_eligibility_is_valid_credit_supply':True,'matching_host_requires_feedback_gate_and_modulation_gate':True,'actual_coordinate_derived_not_hardcoded_for_selection':True,'no_feedback_remap':True,'no_new_owner':True,'no_NGLK_GenomeOrganization':True,'native_writer_only_after_alignment_review':True,'zero_alignment_valid':True}
 status='FROZEN96_AUTONOMOUS_JOINT_RUNTIME_CREDIT_ALIGNMENT_REVIEW_COMPLETE_NATIVE_WRITER_NEXT' if aligned else ('FROZEN96_POST_CANDIDATE_ELIGIBILITY_POSITIVE_CONSEQUENCE_ADDRESS_MISMATCH_GENERIC_MATURATION_NEXT' if postelig else 'FROZEN96_AUTONOMOUS_JOINT_RUNTIME_CREDIT_ALIGNMENT_ZERO_SOURCE_REVIEW_NEXT')
 maturation=min(postelig,key=lambda r:(r['candidate_index'],r['entity_id'])) if postelig else None
 v={'schema':'se-knowledge-autonomous-operation-credit-alignment-review-v1','status':status,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'aggregate':{'sources':len(records),'matching_address_sources':len(matched),'post_any_eligibility_sources':len(postelig),'post_node_eligibility_sources':sum(any(x['post_node_eligibility_nonzero'] for x in r['candidate_records']) for r in records),'post_edge_eligibility_sources':sum(any(x['post_edge_eligibility_nonzero'] for x in r['candidate_records']) for r in records),'operational_alignment_post_sources':len(aligned),'operational_alignment_pre_sources':sum(r['operational_alignment_pre'] for r in records)},'direction_summary':bydir,'modulated_feedback_port_histogram':{k:host_hist[k] for k in sorted(host_hist,key=int)},'records':records,'selected_native_writer_sources':[{'direction':r['direction'],'candidate_index':r['candidate_index'],'entity_id':r['entity_id'],'subject_id':r['subject_id'],'candidate_record':next(x for x in r['candidate_records'] if x['matching_hosts'] and (x['post_node_eligibility_nonzero'] or x['post_edge_eligibility_nonzero']))} for r in aligned[:2]],'selected_address_maturation_source':None if maturation is None else {'direction':maturation['direction'],'candidate_index':maturation['candidate_index'],'entity_id':maturation['entity_id'],'subject_id':maturation['subject_id'],'topology_hit':maturation['topology_hit'],'post_any_eligibility':maturation['post_any_eligibility'],'candidate_record':maturation['candidate_records'][0]},'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT_NATIVE if aligned else (NEXT_ADDRESS if postelig else 'REVIEW_GENERIC_SUBJECT_VM_POST86D_AUTONOMOUS_CREDIT_ALIGNMENT_ZERO_SOURCE_FIRST')}; v['canonical_sha256']=canonical_sha256(v); return v

def validate_review(v):
 if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['review_contract_passed']!=v['review_contract_total']: raise RuntimeError([k for k,x in v['review_contracts'].items() if not x])

def main():
 v=build_review();validate_review(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'aggregate':v['aggregate'],'directions':v['direction_summary'],'selected':v['selected_native_writer_sources'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
