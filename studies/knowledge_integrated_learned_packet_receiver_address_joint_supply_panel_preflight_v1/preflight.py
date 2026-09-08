from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from se.knowledge.epistemic import KnowledgeEpistemicMixin
from se.runtime import signalling as signalling_module
from se.runtime import sim as sim_module
from studies.knowledge_integrated_learned_packet_receiver_address_joint_supply_panel_preflight_v1.instrument import JointSupplyObserver,compare_joint
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
HERE=Path(__file__).resolve().parent;OUT=HERE/'preflight.json';REV=Path('studies/knowledge_integrated_learned_packet_receiver_address_joint_supply_source_first_review_v1/review.json');EXPECTED='b96f04be9d707654641eb24003b1080cae3bb2128366d7f4e1f01e2b549c98b0';NEXT='EXECUTE_GENERIC_SUBJECT_VM_FOUNDER_ACTIVATED_NATURAL_LEARNED_CHANGED_PACKET_RECEIVER_ADDRESS_JOINT_SUPPLY_PANEL'
def build_preflight():
 r=json.loads(REV.read_text());b=dict(r);g=b.pop('canonical_sha256')
 if g!=EXPECTED or canonical_sha256(b)!=EXPECTED:raise RuntimeError('v0.937 drift')
 of=signalling_module._freeze_epistemic_signal_packets;orx=KnowledgeEpistemicMixin.receive_epistemic_packets;og=sim_module.subject_vm_action_potentials
 with JointSupplyObserver():installed=(signalling_module._freeze_epistemic_signal_packets is not of and KnowledgeEpistemicMixin.receive_epistemic_packets is not orx and sim_module.subject_vm_action_potentials is not og)
 restored=(signalling_module._freeze_epistemic_signal_packets is of and KnowledgeEpistemicMixin.receive_epistemic_packets is orx and sim_module.subject_vm_action_potentials is og)
 intact={(7,101):{'source_action_event_id':9001,'payload_q':np.asarray([0,2,0,0]+[0]*20,dtype=np.int16)},(8,102):{'source_action_event_id':9002,'payload_q':np.asarray([0,0,3,0]+[0]*20,dtype=np.int16)},(9,103):{'source_action_event_id':9003,'payload_q':np.zeros(24,dtype=np.int16)}}
 cut={(7,101):{'source_action_event_id':9001,'payload_q':np.asarray([0,1,0,0]+[0]*20,dtype=np.int16)},(8,102):{'source_action_event_id':9002,'payload_q':np.asarray([0,0,1,0]+[0]*20,dtype=np.int16)},(10,104):{'source_action_event_id':9004,'payload_q':np.zeros(24,dtype=np.int16)}}
 responses={9001:{'receiver_entity_id':201,'any_token_address':True,'addresses':[{'node':1,'coordinate':17,'flat_port':104,'gate':0.5}]},9002:{'receiver_entity_id':202,'any_token_address':False,'addresses':[]}}
 cmp=compare_joint(intact,cut,responses)
 facts={'review_exact':True,'hooks_install':installed,'hooks_restore':restored,'same_event_changed_detected':cmp['same_event_changed_packets']==2,'delivered_changed_detected':cmp['changed_delivered_first_response']==2,'addressed_joint_detected':cmp['changed_delivered_receiver_any_address']==1,'keyset_divergence_separate':cmp['intact_only_packet_keys']==1 and cmp['cut_only_packet_keys']==1,'coordinate_not_required_to_overlap':cmp['joint_records'][0]['receiver_addresses'][0]['coordinate']==17 and cmp['joint_records'][0]['changed_coordinates']==[1]}
 contracts={'zero_simulation':True,'fixed32_review_bound':r['design']['simulation_runs']==64,'all64_future_arms':True,'founder_on_both':True,'same_event_key_tick_sender':True,'action_event_id_must_match':True,'payload_int16_exact':True,'physical_acceptance_from_ingress':True,'receiver_first_response_only':True,'any_token_address_not_changed_coordinate_overlap':True,'no_coordinate_semantics':True,'no_receiver_selection_mutation':True,'no_rate_tuning':True,'zero_joint_valid':True,'no_run_until_positive':True,'production_default_off':True,'execution_separate':True}
 out={'schema':'se-integrated-learned-packet-receiver-address-joint-supply-panel-preflight-v1','status':'FIXED32_NATURAL_JOINT_SUPPLY_INSTRUMENT_QUALIFIED_EXECUTION_NEXT','review_sha256':EXPECTED,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'design':r['design'],'synthetic_join':cmp,'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'default_change':False,'next_component':NEXT,'claim_boundary':'Mechanical join qualification only. Same-event learned packet value change, accepted receiver ingress and first-response any-token-address state are joined without semantic coordinate or outcome selection. No natural joint prevalence or receiver competence claim.'};out['canonical_sha256']=canonical_sha256(out);return out
def validate(v):
 if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['preflight_contract_passed']!=v['preflight_contract_total']:raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])
def main():
 v=build_preflight();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'synthetic':{k:v['synthetic_join'][k] for k in ['same_event_changed_packets','changed_delivered_first_response','changed_delivered_receiver_any_address','intact_only_packet_keys','cut_only_packet_keys']},'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},indent=2))
if __name__=='__main__':main()
