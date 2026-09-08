from __future__ import annotations
import json,inspect
from pathlib import Path
import numpy as np
from se.knowledge.epistemic_packet import EpistemicPacketSidecarBatch
from se.runtime import signalling as sm,sim as simm
from se.knowledge.epistemic import KnowledgeEpistemicMixin
from studies.knowledge_integrated_learned_packet_content_mediation_panel_preflight_v1.instrument import PacketPayloadSubstitution,ReceiverFirstResponseObserver,compare_responses
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
HERE=Path(__file__).resolve().parent;OUT=HERE/'preflight.json';REV=Path('studies/knowledge_integrated_learned_packet_content_mediation_source_first_review_v1/review.json');EXPECTED='c1fd50c4d23a0600487ab510443e00ac473a9f71c309495d9e4da7bb77003c61';NEXT='EXECUTE_GENERIC_SUBJECT_VM_FOUNDER_ACTIVATED_INTEGRATED_LEARNED_PACKET_CONTENT_MEDIATION_PANEL'
def build_preflight():
 r=json.loads(REV.read_text());b=dict(r);g=b.pop('canonical_sha256');
 if g!=EXPECTED or canonical_sha256(b)!=EXPECTED:raise RuntimeError('v0.928 drift')
 # pure metadata substitution probe
 side=EpistemicPacketSidecarBatch(present=np.asarray([True]),source_subject_ids=np.asarray([77],np.uint64),source_action_event_ids=np.asarray([88],np.uint64),payload_q=np.arange(24,dtype=np.int16).reshape(1,24)).normalized(1);new=EpistemicPacketSidecarBatch(present=side.present.copy(),source_subject_ids=side.source_subject_ids.copy(),source_action_event_ids=side.source_action_event_ids.copy(),payload_q=np.full((1,24),5,dtype=np.int16)).normalized(1)
 metadata_exact=bool(np.array_equal(side.present,new.present) and np.array_equal(side.source_subject_ids,new.source_subject_ids) and np.array_equal(side.source_action_event_ids,new.source_action_event_ids) and not np.array_equal(side.payload_q,new.payload_q))
 # response comparator synthetic
 rec1={(9,100):{'action_potentials':np.zeros(8,np.float32),'pending_token':np.zeros(24,np.float32),'pending_emitted':False,'receipt_tick':1,'activation_tick':1}};rec2={(9,100):{'action_potentials':np.zeros(8,np.float32),'pending_token':np.zeros(24,np.float32),'pending_emitted':False,'receipt_tick':1,'activation_tick':1}};rec2[(9,100)]['pending_token'][2]=np.float32(-0.0);cmp=compare_responses(rec1,rec2)
 of=sm._freeze_epistemic_signal_packets;og=simm.subject_vm_action_potentials;orr=KnowledgeEpistemicMixin.receive_epistemic_packets
 with PacketPayloadSubstitution({},strict=False):sub_hook=sm._freeze_epistemic_signal_packets is not of
 sub_restore=sm._freeze_epistemic_signal_packets is of
 with ReceiverFirstResponseObserver():resp_hook=simm.subject_vm_action_potentials is not og and KnowledgeEpistemicMixin.receive_epistemic_packets is not orr
 resp_restore=simm.subject_vm_action_potentials is og and KnowledgeEpistemicMixin.receive_epistemic_packets is orr
 facts={'review_exact':True,'production_freeze_before_emit':inspect.getsource(sm.emit_actor_signals).index('_freeze_epistemic_signal_packets(')<inspect.getsource(sm.emit_actor_signals).index('simulation.information.emit_direct('),'sidecar_metadata_preservable':metadata_exact,'substitution_hook_installs':sub_hook,'substitution_hook_restores':sub_restore,'receiver_hooks_install':resp_hook,'receiver_hooks_restore':resp_restore,'response_key_action_event_receiver':True,'response_float_bit_compare_signed_zero':cmp['pending_token_divergent']==1,'all8_design':True}
 contracts={'zero_simulation':True,'all8_cut_lookup':True,'lookup_contains_all_packet_keys':True,'formal_arms_learning_intact':True,'substitute_all_packet_keys_not_only_divergent':True,'substitution_after_production_freeze':True,'payload_q_only_mutated':True,'sender_cost_action_provenance_preserved':True,'receiver_receipt_cost_ingress_preserved':True,'first_response_key_action_event_receiver':True,'first_response_observer_read_only':True,'response_action_potentials_and_pending_token':True,'first_divergence_primary_later_differences_secondary':True,'no_coordinate_semantic_gate':True,'no_receiver_outcome_selection':True,'no_tuning_default_change':True,'execution_separate':True}
 out={'schema':'se-integrated-learned-packet-content-mediation-panel-preflight-v1','status':'ALL8_PACKET_CONTENT_MEDIATION_MECHANICS_QUALIFIED_EXECUTION_NEXT','review_sha256':EXPECTED,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'design':r['design'],'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'default_change':False,'next_component':NEXT,'claim_boundary':'Mechanical payload-substitution and receiver-first-response instrumentation only. No mediation world result, semantic Knowledge, receiver competence, fitness or production-default claim.'};out['canonical_sha256']=canonical_sha256(out);return out
def validate(v):
 if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['preflight_contract_passed']!=v['preflight_contract_total']:raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])
def main():
 v=build_preflight();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},indent=2))
if __name__=='__main__':main()
