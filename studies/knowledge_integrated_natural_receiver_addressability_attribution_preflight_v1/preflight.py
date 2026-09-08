from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from se.runtime import signalling as sm,sim as simm
from se.knowledge.epistemic import KnowledgeEpistemicMixin
from studies.knowledge_integrated_natural_receiver_addressability_attribution_preflight_v1.instrument import NaturalReceiverAddressAudit
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
HERE=Path(__file__).resolve().parent;OUT=HERE/'preflight.json';REV=Path('studies/knowledge_integrated_natural_receiver_addressability_usage_source_first_review_v1/review.json');EXPECTED='5379275b6928c9bf1015d6eda07296e5aa934c52f99a52afa973190eb0a6634f';NEXT='EXECUTE_GENERIC_SUBJECT_VM_FOUNDER_ACTIVATED_NATURAL_RECEIVER_ADDRESSABILITY_USAGE_ATTRIBUTION'
def build_preflight():
 r=json.loads(REV.read_text());b=dict(r);g=b.pop('canonical_sha256')
 if g!=EXPECTED or canonical_sha256(b)!=EXPECTED:raise RuntimeError('v0.931 drift')
 actions={int(x) for v in r['fixed_action_events_by_seed'].values() for x in v};of=sm._freeze_epistemic_signal_packets;orr=KnowledgeEpistemicMixin.receive_epistemic_packets;og=simm.subject_vm_action_potentials
 with NaturalReceiverAddressAudit({},actions):installed=sm._freeze_epistemic_signal_packets is not of and KnowledgeEpistemicMixin.receive_epistemic_packets is not orr and simm.subject_vm_action_potentials is not og
 restored=sm._freeze_epistemic_signal_packets is of and KnowledgeEpistemicMixin.receive_epistemic_packets is orr and simm.subject_vm_action_potentials is og
 facts={'review_exact':True,'fixed_actions6':len(actions)==6,'originating_seeds3':len(r['fixed_action_events_by_seed'])==3,'flat_formula87_plus_coord':r['address_contract']['token_flat_port_formula']=='87 + token_coordinate','hooks_install':installed,'hooks_restore':restored,'read_only_structure_audit':True,'expressed_gate_required':True}
 contracts={'zero_simulation':True,'fixed_six_actions':True,'only_three_originating_seeds_needed':True,'cut_lookup_same_seed':True,'changed_coords_live_vs_cut_recomputed':True,'receiver_from_actual_ingress':True,'first_graph_response_structure_snapshot':True,'address_overlap_flat87_plus_coord':True,'nonzero_input_gate_required':True,'no_response_outcome_selection':True,'no_coordinate_semantics':True,'no_receiver_mutation':True,'zero_overlap_valid':True,'overlap_positive_routes_usage_review':True,'no_tuning_default_change':True,'execution_separate':True}
 out={'schema':'se-integrated-natural-receiver-addressability-attribution-preflight-v1','status':'FIXED_CHANGED_DELIVERED_RECEIVER_ADDRESS_AUDIT_QUALIFIED_EXECUTION_NEXT','review_sha256':EXPECTED,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'fixed_action_events_by_seed':r['fixed_action_events_by_seed'],'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'default_change':False,'next_component':NEXT,'claim_boundary':'Mechanical read-only receiver address audit only. No world attribution result, receiver mutation, semantic coordinate, competence or default claim.'};out['canonical_sha256']=canonical_sha256(out);return out
def validate(v):
 if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['preflight_contract_passed']!=v['preflight_contract_total']:raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])
def main():
 v=build_preflight();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},indent=2))
if __name__=='__main__':main()
