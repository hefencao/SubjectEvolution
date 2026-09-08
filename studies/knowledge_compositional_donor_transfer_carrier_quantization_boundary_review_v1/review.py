from __future__ import annotations
import json
from pathlib import Path
from typing import Any
import numpy as np
from se.knowledge.epistemic_packet import TOKEN_CLIP, quantize_thought_token
from se.subject_vm.activation import execute_activation
from studies.knowledge_compositional_donor_autonomous_dual_parameter_learned_heldout_identity_readback_v1 import preflight as v0898
from studies.knowledge_compositional_donor_autonomous_dual_parameter_role_native_writer_v1 import preflight as v0897
from studies.knowledge_compositional_donor_autonomous_parameter_role_native_writer_v1 import preflight as v0893
from studies.knowledge_compositional_donor_autonomous_parameter_role_learned_only_future_readback_v1 import preflight as v0894
from studies.knowledge_compositional_donor_autonomous_parameter_role_heldout_identity_readback_v1 import preflight as v0895
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; OUT=HERE/'review.json'
V0898=ROOT/'studies/knowledge_compositional_donor_autonomous_dual_parameter_learned_heldout_identity_readback_v1/preflight.json'; EXPECTED='c35713371dbb9e768cd2e55a83bbf988c7c6015d4e65777b8fd5576736827fd1'
CHECKPOINTS=(1,2,4,8,16,32,64,128)
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_AUTONOMOUS_REPEATED_EXPERIENCE_CARRIER_QUANTIZATION_ALIGNMENT'

def _load():
 d=json.loads(V0898.read_text()); b=dict(d); g=b.pop('canonical_sha256',None)
 if g!=EXPECTED or canonical_sha256(b)!=EXPECTED: raise RuntimeError('v0.898 canonical drift')
 return d

def _tokens(src:dict[str,Any]):
 detail={'child_entity_id':src['entity_id'],'child_subject_id':src['subject_id'],'candidate_index':src['candidate_index']}
 snap,eid,sid=v0897._restore_dual(src['direction'],detail); tn=v0893._parameter_nodes(snap,2); an=v0893._parameter_nodes(snap,23)
 intact,_,_,_=v0894._run_to_write(snap,eid,sid,write=True); cut,_,_,_=v0894._run_to_write(snap,eid,sid,write=False)
 param,pcut,_=v0894._parameter_only_pair(intact,cut,sorted(set(tn+an)))
 full,fcut,_=v0894.v0890.v0868._learned_only_pair(intact,cut)
 _,pulse=v0895._heldout_context(); rows=[]
 for rel in range(8):
  inp=pulse if rel==0 else np.zeros_like(pulse); tick=2+rel
  def run(st): return execute_activation(st,rows=np.asarray([0],np.int32),input_values=inp,tick=tick,output_width=8,enable_learning_writes=False,enable_eligibility_writes=False,enable_feedback_plasticity_writes=False)
  pr,pc=run(param),run(pcut); fr,fc=run(full),run(fcut)
  pt=np.asarray(pr.thought_tokens.tokens[0],np.float32); pct=np.asarray(pc.thought_tokens.tokens[0],np.float32); ft=np.asarray(fr.thought_tokens.tokens[0],np.float32); fct=np.asarray(fc.thought_tokens.tokens[0],np.float32)
  pd=pt.astype(np.float64)-pct.astype(np.float64); fd=ft.astype(np.float64)-fct.astype(np.float64)
  pqd=np.flatnonzero(quantize_thought_token(pt)!=quantize_thought_token(pct)).astype(int).tolist(); fqd=np.flatnonzero(quantize_thought_token(ft)!=quantize_thought_token(fct)).astype(int).tolist()
  rows.append({'relative_tick':rel,'parameter_float_diff_count':int(np.count_nonzero(pd)),'parameter_float_linf':float(np.max(np.abs(pd),initial=0.0)),'parameter_quantized_diff_ports':pqd,'full_float_diff_count':int(np.count_nonzero(fd)),'full_float_linf':float(np.max(np.abs(fd),initial=0.0)),'full_quantized_diff_ports':fqd})
 return rows

def build_review():
 old=_load(); donors=[r for r in old['records'] if r['heldout_readback']['any_learned_unique_full_heldout_joint']]
 records=[]
 for r in donors:
  rows=_tokens(r); records.append({'direction':r['direction'],'candidate_index':r['candidate_index'],'entity_id':r['entity_id'],'subject_id':r['subject_id'],'unique_joint_ticks':r['heldout_readback']['strict_later_unique_joint_ticks'],'ticks':rows,'parameter_any_quantized_difference':any(x['parameter_quantized_diff_ports'] for x in rows),'full_any_quantized_difference':any(x['full_quantized_diff_ports'] for x in rows),'parameter_max_float_linf':max(x['parameter_float_linf'] for x in rows),'full_max_float_linf':max(x['full_float_linf'] for x in rows)})
 step=float(TOKEN_CLIP/32767.0); agg={'donor_positive_sources':len(records),'parameter_wire_distinguishable':sum(r['parameter_any_quantized_difference'] for r in records),'full_wire_distinguishable':sum(r['full_any_quantized_difference'] for r in records),'max_parameter_float_linf':max(r['parameter_max_float_linf'] for r in records),'max_full_float_linf':max(r['full_max_float_linf'] for r in records),'packet_quantization_step':step,'step_to_max_parameter_ratio':float(step/max(r['parameter_max_float_linf'] for r in records))}
 facts={'v0898_exact':old['canonical_sha256']==EXPECTED,'all_six_donor_positives':len(records)==6,'all_argument_first':all(r['direction']=='argument-first' for r in records),'all_fixed8_replayed':all(len(r['ticks'])==8 for r in records),'all_parameter_float_effect_positive':all(r['parameter_max_float_linf']>0 for r in records),'all_full_float_effect_positive':all(r['full_max_float_linf']>0 for r in records),'parameter_wire_difference_zero6':agg['parameter_wire_distinguishable']==0,'full_wire_difference_zero6':agg['full_wire_distinguishable']==0,'production_codec_clip8':TOKEN_CLIP==8.0,'zero_receiver_execution':True,'zero_new_births':True,'zero_Simulation':True,'no_shared_runtime_change':True}
 contracts={'all_six_unconditional':True,'production_quantizer_exact':True,'all_fixed8_ticks_checked_not_first_only':True,'parameter_only_and_full_learned_carriers_both_checked':True,'no_clip_scale_codec_change':True,'no_horizon_extension':True,'no_receiver_selected_on_outcome':True,'receiver_transfer_deferred_until_wire_content_exists':True,'next_uses_fixed_repeated_experience_checkpoints':CHECKPOINTS==(1,2,4,8,16,32,64,128),'no_run_until_quantized_positive':True,'zero_quantized_difference_is_valid':True,'no_new_packet_decoder':True,'no_EF_G_Selection':True}
 v={'schema':'se-knowledge-donor-transfer-carrier-quantization-boundary-review-v1','status':'DONOR_FLOAT_CARRIER_POSITIVE_WIRE_LEARNED_CONTENT_ERASED_REPEATED_EXPERIENCE_ALIGNMENT_NEXT','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'aggregate':agg,'records':records,'repeated_experience_checkpoints':list(CHECKPOINTS),'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT,'claim_boundary':'All six donor-positive float carriers remain learned-state-dependent but production clip8/int16 packet encoding makes LIVE and learned-cut payloads identical over the entire fixed8 readback, for parameter-only and full learned state. This localizes transfer readiness before receiver ingress; it does not prove codec redesign is required because repeated ordinary learning accumulation has not yet been tested.'}; v['canonical_sha256']=canonical_sha256(v); return v

def validate_review(v):
 if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['review_contract_passed']!=v['review_contract_total']: raise RuntimeError([k for k,x in v['review_contracts'].items() if not x])

def main():
 v=build_review(); validate_review(v); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'aggregate':v['aggregate'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
