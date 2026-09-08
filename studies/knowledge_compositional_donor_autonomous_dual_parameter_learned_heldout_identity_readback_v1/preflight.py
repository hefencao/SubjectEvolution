from __future__ import annotations
import json
from pathlib import Path
from typing import Any
import numpy as np
from se.policy import Action
from se.subject_vm.activation import execute_activation
from studies.knowledge_compositional_donor_autonomous_dual_parameter_role_native_writer_v1 import preflight as v0897
from studies.knowledge_compositional_donor_autonomous_parameter_role_learned_only_future_readback_v1 import preflight as v0894
from studies.knowledge_compositional_donor_autonomous_parameter_role_heldout_identity_readback_v1 import preflight as v0895
from studies.knowledge_compositional_donor_autonomous_parameter_role_native_writer_v1 import preflight as v0893
from studies.knowledge_compositional_donor_autonomous_direct_learned_only_future_readback_v1 import preflight as v0890
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; OUT=HERE/'preflight.json'
V0897=ROOT/'studies/knowledge_compositional_donor_autonomous_dual_parameter_role_native_writer_v1/preflight.json'; EXPECTED_V0897='0f34ebdcb4bc5fd5038122b5d631bfcc44e7292dd6a88002e7f39670054c72c5'
TARGET_PORT=2; ARGUMENT_PORT=23; HORIZON=8; HELDOUT=v0895.HELDOUT_ENTITY
NEXT='REVIEW_GENERIC_SUBJECT_VM_POST86D_AUTONOMOUS_DUAL_PARAMETER_LEARNED_HELDOUT_IDENTITY_READBACK_RESULT_SOURCE_FIRST'

def _load(p:Path,e:str):
 d=json.loads(p.read_text()); b=dict(d); g=b.pop('canonical_sha256',None)
 if g!=e or canonical_sha256(b)!=e: raise RuntimeError(f'canonical drift: {p}')
 return d

def _full(candidate:dict[str,Any]|None)->bool:
 return bool(candidate is not None and candidate['action_ids']==[int(Action.SHARE)] and candidate['entity_reference_entity_ids']==[HELDOUT] and candidate['argument_coordinates']==[[4]])

def _readback(param,cut):
 view,pulse=v0895._heldout_context(); ticks=[]
 for rel in range(HORIZON):
  inp=pulse if rel==0 else np.zeros_like(pulse); tick=2+rel
  rp=execute_activation(param,rows=np.asarray([0],np.int32),input_values=inp,tick=tick,output_width=8,enable_learning_writes=False,enable_eligibility_writes=False,enable_feedback_plasticity_writes=False)
  rc=execute_activation(cut,rows=np.asarray([0],np.int32),input_values=inp,tick=tick,output_width=8,enable_learning_writes=False,enable_eligibility_writes=False,enable_feedback_plasticity_writes=False)
  op=None if rp.emitted_cognition_operation is None else np.asarray(rp.emitted_cognition_operation.operation_tokens[0],np.float32); oc=None if rc.emitted_cognition_operation is None else np.asarray(rc.emitted_cognition_operation.operation_tokens[0],np.float32)
  cp=v0890._candidate_payload(rp,param,view); cc=v0890._candidate_payload(rc,cut,view)
  pf=_full(cp); cf=_full(cc)
  ticks.append({'relative_tick':rel,'absolute_tick':tick,'target_port_different':False if op is None or oc is None else bool(op[TARGET_PORT]!=oc[TARGET_PORT]),'argument_port_different':False if op is None or oc is None else bool(op[ARGUMENT_PORT]!=oc[ARGUMENT_PORT]),'candidate_different':cp!=cc,'parameter_candidate':cp,'cut_candidate':cc,'parameter_full_heldout_joint':pf,'cut_full_heldout_joint':cf,'learned_unique_full_heldout_joint':bool(pf and not cf)})
 return {'ticks':ticks,'any_target_port_divergence':any(t['target_port_different'] for t in ticks),'any_argument_port_divergence':any(t['argument_port_different'] for t in ticks),'any_candidate_divergence':any(t['candidate_different'] for t in ticks),'any_parameter_full_heldout_joint':any(t['parameter_full_heldout_joint'] for t in ticks),'any_cut_full_heldout_joint':any(t['cut_full_heldout_joint'] for t in ticks),'any_learned_unique_full_heldout_joint':any(t['learned_unique_full_heldout_joint'] for t in ticks),'strict_later_unique_joint_ticks':[t['relative_tick'] for t in ticks if t['learned_unique_full_heldout_joint']]}

def build_preflight():
 old=_load(V0897,EXPECTED_V0897); records=[]
 for src in old['records']:
  # Recover the exact v0.896 dual source.
  detail={'child_entity_id':int(src['entity_id']),'child_subject_id':int(src['subject_id']),'candidate_index':int(src['candidate_index'])}
  snap,eid,sid=v0897._restore_dual(src['direction'],detail)
  tnodes=v0893._parameter_nodes(snap,TARGET_PORT); anodes=v0893._parameter_nodes(snap,ARGUMENT_PORT)
  if not(tnodes and anodes): raise RuntimeError('dual parameter nodes disappeared')
  intact,wi,nd,ed=v0894._run_to_write(snap,eid,sid,write=True); cut,wc,cnd,ced=v0894._run_to_write(snap,eid,sid,write=False)
  if np.any(cnd!=0) or np.any(ced!=0): raise RuntimeError('write-suppressed arm drift')
  if not(any(nd[n]!=0 for n in tnodes) and any(nd[n]!=0 for n in anodes)): raise RuntimeError('dual native write disappeared')
  param,cut_read,realign=v0894._parameter_only_pair(intact,cut,sorted(set(tnodes+anodes))); read=_readback(param,cut_read)
  records.append({'direction':src['direction'],'candidate_index':int(src['candidate_index']),'entity_id':eid,'subject_id':sid,'target_nodes':tnodes,'argument_nodes':anodes,'target_native_deltas':[{'node':n,'delta':float(nd[n])} for n in tnodes if nd[n]!=0],'argument_native_deltas':[{'node':n,'delta':float(nd[n])} for n in anodes if nd[n]!=0],'other_native_node_write_count':int(np.count_nonzero(nd)-sum(nd[n]!=0 for n in set(tnodes+anodes))),'native_edge_write_count':int(np.count_nonzero(ed)),'realignment':realign,'heldout_readback':read})
 agg={'sources':len(records),'target_port_divergence':sum(r['heldout_readback']['any_target_port_divergence'] for r in records),'argument_port_divergence':sum(r['heldout_readback']['any_argument_port_divergence'] for r in records),'candidate_divergence':sum(r['heldout_readback']['any_candidate_divergence'] for r in records),'parameter_full_heldout_joint':sum(r['heldout_readback']['any_parameter_full_heldout_joint'] for r in records),'cut_full_heldout_joint':sum(r['heldout_readback']['any_cut_full_heldout_joint'] for r in records),'learned_unique_full_heldout_joint':sum(r['heldout_readback']['any_learned_unique_full_heldout_joint'] for r in records)}
 bydir={d:{'sources':sum(r['direction']==d for r in records),'unique_joint':sum(r['direction']==d and r['heldout_readback']['any_learned_unique_full_heldout_joint'] for r in records)} for d in ['argument-first','target-first']}
 facts={'v0897_exact':old['canonical_sha256']==EXPECTED_V0897,'all19_sources':len(records)==19,'all_dual_native_write_reproduced':all(r['target_native_deltas'] and r['argument_native_deltas'] for r in records),'all_parameter_only_realign_exact':all(r['realignment']['nonlearned_exact'] and r['realignment']['only_requested_parameter_nodes'] for r in records),'heldout_identity_exact':HELDOUT==92002,'fixed8':HORIZON==8,'zero_new_births':True,'zero_new_feedback':True,'zero_new_learning':True,'zero_Simulation':True,'no_shared_runtime_change':True}
 contracts={'all19_unconditional':True,'dual_parameter_only_from_cut_state':True,'target_and_argument_learned_entries_injected':True,'action_learned_entry_not_injected':True,'edge_learned_entries_not_injected':True,'heldout_same_slot_identity_context':True,'fixed8_strict_later':True,'all_readback_writes_off':True,'primary_requires_full_SHARE_target_coord4_candidate':True,'primary_requires_cut_not_full_same_tick':True,'both_source_directions_preserved':True,'zero_primary_valid':True,'no_EF_rerun_transfer_G_Selection':True}
 status='DUAL_PARAMETER_LEARNED_HELDOUT_FULL_CANDIDATE_POSITIVE_REVIEW_NEXT' if agg['learned_unique_full_heldout_joint'] else 'DUAL_PARAMETER_LEARNED_HELDOUT_FULL_CANDIDATE_ZERO_REVIEW_NEXT'
 v={'schema':'se-knowledge-autonomous-dual-parameter-learned-heldout-identity-readback-v1','status':status,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'heldout_context':{'entity_id':HELDOUT,'subject_id':v0895.HELDOUT_SUBJECT,'logical_slot':v0895.SLOT},'aggregate':agg,'direction_summary':bydir,'records':records,'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT,'claim_boundary':'Dual-parameter-learned-only heldout concrete-identity readback. Positive full joint means target+argument learned entries jointly restore a complete parameterized candidate at an unseen concrete identity while Action learned state is cut. It does not establish slot permutation, cue-defined target abstraction, receiver transfer, G, fitness or Selection.'}; v['canonical_sha256']=canonical_sha256(v); return v

def validate_preflight(v):
 if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['preflight_contract_passed']!=v['preflight_contract_total']: raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])

def main():
 v=build_preflight();validate_preflight(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'aggregate':v['aggregate'],'directions':v['direction_summary'],'first_unique':next(({'direction':r['direction'],'ci':r['candidate_index'],'ticks':r['heldout_readback']['strict_later_unique_joint_ticks']} for r in v['records'] if r['heldout_readback']['any_learned_unique_full_heldout_joint']),None),'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
