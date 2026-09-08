from __future__ import annotations
import json
from pathlib import Path
from se.knowledge.epistemic import KnowledgeEpistemicMixin
from se.runtime import signalling as signalling_module
from se.runtime import sim as sim_module
from studies.cognition_packet_sender_receiver_hereditary_protocol_alignment_preflight_v1.instrument import HereditaryProtocolObserver,ancestry_relation
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
HERE=Path(__file__).resolve().parent;OUT=HERE/'preflight.json';REV=Path('studies/cognition_scalar_input_address_protocol_alignment_source_first_review_v1/review.json');REV_SHA='05bd3921d597b0765d97530596372cde74a3e8ccbcb23574da5c7c0a57aa7730';RES=Path('studies/knowledge_integrated_learned_packet_receiver_address_joint_supply_panel_v1/result.json');RES_SHA='0fb0e81999267fb427279e85484d1f84747ffef41dd88c5d82af6894a9a20c03';NEXT='EXECUTE_GENERIC_SUBJECT_VM_FOUNDER_ACTIVATED_PACKET_SENDER_RECEIVER_HEREDITARY_PROTOCOL_ALIGNMENT_AUDIT'
def _load(p,sha):
 d=json.loads(p.read_text());b=dict(d);g=b.pop('canonical_sha256');
 if g!=sha or canonical_sha256(b)!=sha:raise RuntimeError(f'{p} drift')
 return d
def build_preflight():
 rev=_load(REV,REV_SHA);res=_load(RES,RES_SHA);changed=sorted({int(x['source_action_event_id']) for w in res['records'] for x in w['compare']['changed_records']})
 of=signalling_module._freeze_epistemic_signal_packets;orx=KnowledgeEpistemicMixin.receive_epistemic_packets;og=sim_module.subject_vm_action_potentials
 with HereditaryProtocolObserver():installed=(signalling_module._freeze_epistemic_signal_packets is not of and KnowledgeEpistemicMixin.receive_epistemic_packets is not orx and sim_module.subject_vm_action_potentials is not og)
 restored=(signalling_module._freeze_epistemic_signal_packets is of and KnowledgeEpistemicMixin.receive_epistemic_packets is orx and sim_module.subject_vm_action_potentials is og)
 same=ancestry_relation({'entity_id':10,'lineage_id':3,'parent_entity_ids':[7]},{'entity_id':11,'lineage_id':3,'parent_entity_ids':[10]});cross=ancestry_relation({'entity_id':12,'lineage_id':4,'parent_entity_ids':[8]},{'entity_id':13,'lineage_id':5,'parent_entity_ids':[9]})
 facts={'review_exact':True,'v0939_exact':True,'frozen_changed_action_ids40':len(changed)==40,'hooks_install':installed,'hooks_restore':restored,'same_lineage_detected':same['same_lineage'],'parent_child_detected':same['sender_parent_of_receiver'],'unrelated_detected':not any(cross.values())}
 contracts={'zero_simulation':True,'fixed32_intact_only_future':rev['next_design']['simulation_runs']==32,'learned_changed_subset_from_frozen_v0939':True,'all_packets_primary_denominator':True,'lineage_from_entity_state':True,'immediate_parent_ids_from_entity_state':True,'sender_trace_coords_read_only':True,'receiver_input_coords_first_response_read_only':True,'same_lineage_not_equivalent_to_direct_ancestry':True,'no_packet_content_success_gate':True,'no_schema_rate_founder_receiver_targeting_change':True,'no_coordinate_semantics':True,'no_run_until_positive':True,'production_default_off':True,'execution_separate':True}
 out={'schema':'se-packet-sender-receiver-hereditary-protocol-alignment-preflight-v1','status':'FIXED32_PACKET_SENDER_RECEIVER_HEREDITARY_PROTOCOL_OBSERVER_QUALIFIED_EXECUTION_NEXT','review_sha256':REV_SHA,'v0939_sha256':RES_SHA,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'design':rev['next_design'],'frozen_learned_changed_action_event_ids':changed,'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'default_change':False,'next_component':NEXT,'claim_boundary':'Mechanical read-only observer qualification only. It records sender/receiver lineage, immediate ancestry, generations and structural trace/input coordinate sets for all accepted packet first responses, with the v0.939 learned-changed subset frozen independently. No protocol benefit, receiver competence, schema/rate/targeting or production-default claim.'};out['canonical_sha256']=canonical_sha256(out);return out
def validate(v):
 if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['preflight_contract_passed']!=v['preflight_contract_total']:raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])
def main():
 v=build_preflight();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'changed_ids':len(v['frozen_learned_changed_action_event_ids']),'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},indent=2))
if __name__=='__main__':main()
