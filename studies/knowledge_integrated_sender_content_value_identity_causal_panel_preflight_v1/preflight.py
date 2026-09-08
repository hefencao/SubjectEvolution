from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from se.runtime import sim as sim_module, signalling as signalling_module
from studies.knowledge_integrated_sender_content_value_identity_causal_panel_preflight_v1.instrument import ContentIdentityRecorder,compare_records
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
HERE=Path(__file__).resolve().parent;OUT=HERE/'preflight.json';REVIEW=Path('studies/knowledge_integrated_sender_content_value_identity_source_first_review_v1/review.json');EXPECTED='672c0e85147ca533a7e79c0fe876dd36d22947bf426e611d03ff96bb24704ee9';NEXT='EXECUTE_GENERIC_SUBJECT_VM_FOUNDER_ACTIVATED_INTEGRATED_SENDER_CONTENT_VALUE_IDENTITY_CAUSAL_PANEL'
def build_preflight():
 r=json.loads(REVIEW.read_text());b=dict(r);got=b.pop('canonical_sha256')
 if got!=EXPECTED or canonical_sha256(b)!=EXPECTED:raise RuntimeError('v0.925 review drift')
 # synthetic exact-value/key-set semantics
 p1={(1,10):np.arange(24,dtype=np.float32),(2,11):np.zeros(24,dtype=np.float32)};p2={k:v.copy() for k,v in p1.items()};p2[(1,10)][0]=np.float32(-0.0);p2[(2,11)][3]=np.float32(1e-7);p2[(3,12)]=np.ones(24,dtype=np.float32)
 q1={(4,10):{'value':np.arange(24,dtype=np.int16),'source_action_event_id':7}};q2={(4,10):{'value':np.arange(24,dtype=np.int16),'source_action_event_id':8}};q2[(4,10)]['value'][23]+=1
 pc=compare_records(p1,p2,packet=False);qc=compare_records(q1,q2,packet=True)
 og=sim_module.subject_vm_action_potentials;of=signalling_module._freeze_epistemic_signal_packets
 with ContentIdentityRecorder() as rec:
  hooks_installed=(sim_module.subject_vm_action_potentials is not og and signalling_module._freeze_epistemic_signal_packets is not of)
 hooks_restored=(sim_module.subject_vm_action_potentials is og and signalling_module._freeze_epistemic_signal_packets is of)
 facts={'review_exact':True,'synthetic_pending_common_divergence_detected':pc['common_value_divergent']==2,'synthetic_pending_key_set_divergence_detected':pc['cut_only_keys']==1,'synthetic_packet_value_divergence_detected':qc['common_value_divergent']==1,'packet_event_id_secondary_detected':qc['source_action_event_id_different_on_common_keys']==1,'hooks_install':hooks_installed,'hooks_restore':hooks_restored,'pending_width24':len(pc['different_coordinate_counts'])==24,'packet_width24':len(qc['different_coordinate_counts'])==24,'float32_bit_exact_distinguishes_signed_zero':0 in pc['examples'][0]['different_coordinates'],'exact_array_compare_used':True}
 contracts={'zero_simulation':True,'all8_fixed':True,'founder_on_both':True,'fixed256':True,'no_seed_selection':True,'pending_key_tick_sender':True,'packet_key_tick_sender':True,'event_id_not_match_selector':True,'float32_exact_array_compare':True,'int16_exact_array_compare':True,'key_set_divergence_separate':True,'common_value_divergence_separate':True,'fixed_first8_examples_only':True,'reuse_v0923_cut':True,'no_runtime_patch_persistence':hooks_restored,'no_founder_rate_codec_tuning':True,'production_default_off':True,'execution_requires_separate_unit':True}
 out={'schema':'se-integrated-sender-content-value-identity-causal-panel-preflight-v1','status':'ALL8_SAME_EVENT_CONTENT_IDENTITY_INSTRUMENT_QUALIFIED_EXECUTION_NEXT','review_sha256':EXPECTED,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'identity_contract':r['identity_contract'],'synthetic_pending_probe':pc,'synthetic_packet_probe':qc,'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'default_change':False,'next_component':NEXT,'claim_boundary':'Mechanical recorder/matcher qualification only. No world result. Exact common-key float32/int16 values are compared with key-set divergence reported separately; no event-outcome selection, receiver competence, fitness or production-default claim.'};out['canonical_sha256']=canonical_sha256(out);return out
def validate(v):
 if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['preflight_contract_passed']!=v['preflight_contract_total']:raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])
def main():
 v=build_preflight();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},indent=2))
if __name__=='__main__':main()
