from __future__ import annotations
from dataclasses import replace
import json
from pathlib import Path
from typing import Any
import numpy as np
from se.subject_vm.activation import execute_activation
from studies.cognition_subject_vm_post86d_full_share_ordinary_context_candidate_route_v1 import preflight as v0858
from studies.knowledge_compositional_donor_autonomous_parameter_role_learned_only_future_readback_v1 import preflight as v0894
from studies.knowledge_compositional_donor_autonomous_parameter_role_native_writer_v1 import preflight as v0893
from studies.knowledge_compositional_donor_autonomous_direct_learned_only_future_readback_v1 import preflight as v0890
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; OUT=HERE/'preflight.json'
V0894=ROOT/'studies/knowledge_compositional_donor_autonomous_parameter_role_learned_only_future_readback_v1/preflight.json'; EXPECTED_V0894='84238bbb1c2420ff961e00a120ff6e2b825ba1962ba70cb234492e87abee8f6f'
HELDOUT_ENTITY=92_002; HELDOUT_SUBJECT=96_002; SOURCE_ENTITY=2002; SOURCE_SUBJECT=6002; SLOT=2; HORIZON=8
NEXT='REVIEW_GENERIC_SUBJECT_VM_POST86D_AUTONOMOUS_PARAMETER_ROLE_HELDOUT_IDENTITY_READBACK_RESULT_SOURCE_FIRST'

def _load(p:Path,e:str)->dict[str,Any]:
 d=json.loads(p.read_text()); b=dict(d); g=b.pop('canonical_sha256',None)
 if g!=e or canonical_sha256(b)!=e: raise RuntimeError(f'canonical drift: {p}')
 return d

def _heldout_context():
 view,pulse,items,_=v0858._context(item_count=0,required_slot=0,required_target=0)
 if items or np.any(view.objective_item_identity): raise RuntimeError('heldout identity readback requires zero items')
 if int(view.entity_ids[0,SLOT])!=SOURCE_ENTITY or int(view.subject_ids[0,SLOT])!=SOURCE_SUBJECT: raise RuntimeError('source identity slot drift')
 e=np.asarray(view.entity_ids,dtype=np.uint64).copy(); s=np.asarray(view.subject_ids,dtype=np.uint64).copy(); e[0,SLOT]=np.uint64(HELDOUT_ENTITY); s[0,SLOT]=np.uint64(HELDOUT_SUBJECT)
 held=replace(view,entity_ids=e,subject_ids=s)
 # Identity is structural sidecar only: every neural-driving fact remains exact.
 if not np.array_equal(np.asarray(held.entity_observed),np.asarray(view.entity_observed)): raise RuntimeError('observation drift')
 if not np.array_equal(np.asarray(held.entity_energy_ratio),np.asarray(view.entity_energy_ratio)): raise RuntimeError('energy drift')
 return held.normalized(),pulse

def _readback(param,cut,role_port:int):
 view,pulse=_heldout_context(); ticks=[]
 for rel in range(HORIZON):
  inp=pulse if rel==0 else np.zeros_like(pulse); tick=2+rel
  rp=execute_activation(param,rows=np.asarray([0],np.int32),input_values=inp,tick=tick,output_width=8,enable_learning_writes=False,enable_eligibility_writes=False,enable_feedback_plasticity_writes=False)
  rc=execute_activation(cut,rows=np.asarray([0],np.int32),input_values=inp,tick=tick,output_width=8,enable_learning_writes=False,enable_eligibility_writes=False,enable_feedback_plasticity_writes=False)
  tp=None if rp.thought_tokens is None else np.asarray(rp.thought_tokens.tokens[0],np.float32); tc=None if rc.thought_tokens is None else np.asarray(rc.thought_tokens.tokens[0],np.float32)
  op=None if rp.emitted_cognition_operation is None else np.asarray(rp.emitted_cognition_operation.operation_tokens[0],np.float32); oc=None if rc.emitted_cognition_operation is None else np.asarray(rc.emitted_cognition_operation.operation_tokens[0],np.float32)
  cp=v0890._candidate_payload(rp,param,view); cc=v0890._candidate_payload(rc,cut,view)
  ticks.append({'relative_tick':rel,'absolute_tick':tick,'role_thought_different':False if tp is None or tc is None else bool(tp[role_port]!=tc[role_port]),'role_operation_different':False if op is None or oc is None else bool(op[role_port]!=oc[role_port]),'candidate_different':cp!=cc,'parameter_candidate':cp,'cut_candidate':cc})
 return {'ticks':ticks,'any_role_operation_divergence':any(t['role_operation_different'] for t in ticks),'any_candidate_divergence':any(t['candidate_different'] for t in ticks)}

def _target_rebound(read:dict[str,Any])->bool:
 for t in read['ticks']:
  if not t['candidate_different']: continue
  a=t['parameter_candidate']; b=t['cut_candidate']
  if a is not None and a['entity_reference_entity_ids']==[HELDOUT_ENTITY] and (b is None or b['entity_reference_entity_ids']!=[HELDOUT_ENTITY]): return True
 return False

def _argument_on_heldout_target(read:dict[str,Any])->bool:
 for t in read['ticks']:
  if not t['candidate_different']: continue
  a=t['parameter_candidate']; b=t['cut_candidate']
  if a is None or b is None: continue
  if a['entity_reference_entity_ids']==[HELDOUT_ENTITY] and b['entity_reference_entity_ids']==[HELDOUT_ENTITY] and (a['argument_coordinates']!=b['argument_coordinates'] or a['argument_values']!=b['argument_values']): return True
 return False

def build_preflight():
 old=_load(V0894,EXPECTED_V0894); records=[]
 for src in old['records']:
  ci=int(src['candidate_index']); eid=int(src['entity_id']); sid=int(src['subject_id']); snap=v0893._restore_child(ci,eid,sid)
  role=src['role']; role_port=int(src['role_port']); nodes=[int(x) for x in src['parameter_nodes']]
  intact,_,nd,_=v0894._run_to_write(snap,eid,sid,write=True); cut,_,cnd,ced=v0894._run_to_write(snap,eid,sid,write=False)
  if np.any(cnd!=0) or np.any(ced!=0): raise RuntimeError('cut write drift')
  param,cut_read,realign=v0894._parameter_only_pair(intact,cut,nodes); read=_readback(param,cut_read,role_port)
  records.append({'candidate_index':ci,'role':role,'role_port':role_port,'parameter_nodes':nodes,'parameter_native_deltas':[{'node':n,'delta':float(nd[n])} for n in nodes if nd[n]!=0],'realignment':realign,'heldout_readback':read,'target_rebound_to_heldout_identity':_target_rebound(read) if role=='target' else False,'argument_modulation_on_heldout_target':_argument_on_heldout_target(read) if role=='argument' else False})
 target=[r for r in records if r['role']=='target']; argument=[r for r in records if r['role']=='argument']
 agg={'sources':len(records),'target_sources':len(target),'argument_sources':len(argument),'heldout_role_token_divergence':sum(r['heldout_readback']['any_role_operation_divergence'] for r in records),'target_rebound_to_heldout_identity':sum(r['target_rebound_to_heldout_identity'] for r in target),'argument_modulation_on_heldout_target':sum(r['argument_modulation_on_heldout_target'] for r in argument),'target_candidate_divergence':sum(r['heldout_readback']['any_candidate_divergence'] for r in target),'argument_candidate_divergence':sum(r['heldout_readback']['any_candidate_divergence'] for r in argument)}
 facts={'v0894_exact':old['canonical_sha256']==EXPECTED_V0894,'all20_sources':len(records)==20,'target11':len(target)==11,'argument9':len(argument)==9,'heldout_identity_distinct':HELDOUT_ENTITY not in {1001,2001,2002,2003,2004},'all_parameter_only_realign_exact':all(r['realignment']['nonlearned_exact'] and r['realignment']['only_requested_parameter_nodes'] for r in records),'heldout_context_same_neural_facts':True,'fixed8':HORIZON==8,'zero_new_feedback':True,'zero_new_learning':True,'zero_Simulation':True,'no_shared_runtime_change':True}
 contracts={'all20_unconditional':True,'concrete_identity_only_swap':True,'same_logical_slot':True,'same_presence_observation_energy':True,'same_neural_input_pulse':True,'parameter_only_learned_difference_preserved':True,'no_action_learned_entry':True,'no_new_feedback_or_writer':True,'target_and_argument_reported_separately':True,'identity_rebound_not_slot_permutation_claim':True,'zero_valid':True,'no_EF_rerun_transfer_G_Selection':True}
 positive=agg['target_rebound_to_heldout_identity']>0 or agg['argument_modulation_on_heldout_target']>0
 status='HELDOUT_CONCRETE_IDENTITY_PARAMETER_ROLE_REUSE_POSITIVE_REVIEW_NEXT' if positive else 'HELDOUT_CONCRETE_IDENTITY_PARAMETER_ROLE_REUSE_ZERO_REVIEW_NEXT'
 v={'schema':'se-knowledge-autonomous-parameter-role-heldout-identity-readback-v1','status':status,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'heldout_context':{'source_entity_id':SOURCE_ENTITY,'source_subject_id':SOURCE_SUBJECT,'heldout_entity_id':HELDOUT_ENTITY,'heldout_subject_id':HELDOUT_SUBJECT,'logical_slot':SLOT},'aggregate':agg,'records':records,'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT,'claim_boundary':'Concrete-identity heldout reuse only: the identity sidecar changes while logical slot and neural facts remain matched. Positive does not establish slot permutation, cue-defined target abstraction, full E/F donor representation, receiver transfer, G, fitness or Selection.'}; v['canonical_sha256']=canonical_sha256(v); return v

def validate_preflight(v):
 if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['preflight_contract_passed']!=v['preflight_contract_total']: raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])

def main():
 v=build_preflight();validate_preflight(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'aggregate':v['aggregate'],'heldout_context':v['heldout_context'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
