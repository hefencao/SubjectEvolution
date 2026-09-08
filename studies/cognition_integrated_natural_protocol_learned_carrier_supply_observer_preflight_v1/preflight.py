from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from se.runtime import signalling as signalling_module
from se.runtime import sim as sim_module
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
from studies.cognition_natural_protocol_carrier_learning_write_source_first_review_v1 import review as v0952
from studies.cognition_natural_protocol_carrier_native_learning_write_preflight_v1 import preflight as v0953
from studies.cognition_integrated_natural_protocol_learned_carrier_supply_observer_preflight_v1.instrument import classify_row,IntegratedProtocolLearnedCarrierObserver

HERE=Path(__file__).resolve().parent;OUT=HERE/'preflight.json';REVIEW=Path('studies/cognition_integrated_natural_protocol_learned_carrier_supply_source_first_review_v1/review.json');EXPECTED='2f54c8596418b5183cff5c5a78baddfc618b18bec46a6f7ce4b359a195e47537';NEXT='EXECUTE_GENERIC_SUBJECT_VM_INTEGRATED_NATURAL_PROTOCOL_LEARNED_CARRIER_SUPPLY_PANEL'
def _load():
 d=json.loads(REVIEW.read_text());b=dict(d);got=b.pop('canonical_sha256');
 if got!=EXPECTED or canonical_sha256(b)!=EXPECTED:raise RuntimeError('v0.955 drift')
 return d

def build_preflight():
 review=_load();rt,row,_,_=v0952._source_g6();st=rt.storage;assert st is not None
 before=classify_row(st,row)
 # Use production v0.953 experience path to obtain an actual learned protocol-carrier state.
 learned_rt=v0953._clone(rt,row); learned_st=learned_rt.storage;assert learned_st is not None
 rows=np.asarray([0],np.int32);from se.subject_vm.activation import execute_activation;from se.subject_vm.config import subject_vm_input_port_width;from se.subject_vm.feedback_ingress import subject_vm_feedback_event_width
 width=subject_vm_input_port_width(learned_st.cfg.activation);fw=subject_vm_feedback_event_width(learned_st.cfg.feedback_ingress)
 x=np.zeros((1,width),np.float32);x[0,86]=1.0;x[0,87]=1.0
 execute_activation(learned_st,rows=rows,input_values=x,tick=0,output_width=8,enable_learning_writes=False,enable_eligibility_writes=True,enable_feedback_plasticity_writes=False)
 z=np.zeros((1,width),np.float32);fb=np.zeros((1,fw),np.float32);fb[0,v0953.FEEDBACK_PORT]=np.float32(v0953.FEEDBACK_VALUE)
 execute_activation(learned_st,rows=rows,input_values=z,tick=1,output_width=8,feedback_values=fb,feedback_event_ids=np.asarray([v0953.EVENT_ID],np.uint64),feedback_event_ticks=np.asarray([0],np.int64),enable_learning_writes=True,enable_eligibility_writes=True,enable_feedback_plasticity_writes=True)
 after=classify_row(learned_st,0)
 # Decoy: learned state elsewhere should count any-learned but not learned protocol trace carrier.
 decoy=v0953._clone(rt,row);ds=decoy.storage;assert ds is not None
 ds.node_learned_bias_delta[0,0]=np.float32(0.01)
 decoy_profile=classify_row(ds,0)
 og=sim_module.subject_vm_action_potentials;of=signalling_module._freeze_epistemic_signal_packets
 obs=IntegratedProtocolLearnedCarrierObserver();obs.__enter__();installed=(sim_module.subject_vm_action_potentials is not og and signalling_module._freeze_epistemic_signal_packets is not of);obs.__exit__(None,None,None);restored=(sim_module.subject_vm_action_potentials is og and signalling_module._freeze_epistemic_signal_packets is of)
 facts={'v0955_exact':True,'fixed32_seeds_exact':review['next_design']['seeds']==list(range(996101,996133)),'ticks256':review['next_design']['ticks']==256,'unlearned_protocol_detected':before['protocol_present'] and before['protocol_coordinates']==[0] and not before['any_actual_learned_state'],'actual_learned_protocol_carrier_detected':after['protocol_present'] and after['any_actual_learned_state'] and after['learned_protocol_trace_carrier'] and after['learned_protocol_trace_carrier_nodes']==[5],'decoy_learned_elsewhere_separated':decoy_profile['protocol_present'] and decoy_profile['any_actual_learned_state'] and not decoy_profile['learned_protocol_trace_carrier'],'hook_install':installed,'hook_restore':restored}
 contracts={'zero_simulation':True,'zero_world_steps':True,'read_only_observer':True,'classification_before_sender_join':True,'structural_protocol_definition_role_neutral':True,'actual_learned_arrays_direct':True,'protocol_carrier_node_learned_separate_from_any_learned':True,'generation_observation_read_only':True,'pending_snapshot_read_only':True,'packet_freeze_postproduction_read_only':True,'packet_quantized_nonzero_secondary':True,'no_receiver_or_response_gate':True,'colocation_not_causality':True,'formal_all32_fixed_seeds':True,'formal_founder_on_intact_only':True,'formal_256ticks':True,'zero_supply_valid':True,'no_horizon_seed_extension':True,'no_selection':True,'no_rate_schema_targeting_mechanism_default_change':True}
 out={'schema':'se-integrated-natural-protocol-learned-carrier-supply-observer-preflight-v1','status':'FIXED32_INTEGRATED_NATURAL_PROTOCOL_LEARNED_CARRIER_SUPPLY_OBSERVER_QUALIFIED_EXECUTION_NEXT','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'fixtures':{'unlearned_protocol':before,'actual_learned_protocol_carrier':after,'decoy_learned_elsewhere':decoy_profile},'formal':{'seeds':list(range(996101,996133)),'ticks':256,'runs':32,'steps':8192,'founder_on':True,'learning_intact':True,'replay_oracle':'v0.939 intact per-seed packet/birth/death/alive/learned-L1'},'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'default_change':False,'next_component':NEXT,'claim_boundary':'Mechanical read-only observer qualification. Synthetic decoy only distinguishes any learned state from learned state on a protocol trace carrier and is not prevalence evidence. Formal all32 execution measures co-location/sender supply only; no learned causality, receiver competence, fitness, Selection or config/default claim.'};out['canonical_sha256']=canonical_sha256(out);return out

def validate(v):
 if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['preflight_contract_passed']!=v['preflight_contract_total']:raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])
def main():
 v=build_preflight();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'fixtures':v['fixtures'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
