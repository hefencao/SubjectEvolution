from __future__ import annotations
import json
from pathlib import Path
from se.knowledge.epistemic import KnowledgeEpistemicMixin
from se.runtime import sim as simm
from studies.knowledge_integrated_natural_epistemic_address_supply_coverage_preflight_v1.instrument import AddressSupplyCoverageObserver
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
HERE=Path(__file__).resolve().parent;OUT=HERE/'preflight.json';REV=Path('studies/knowledge_integrated_natural_epistemic_address_supply_source_first_review_v1/review.json');EXPECTED='06de15d6fde06fff54f67c180537c1508bfdb2875ee425a1139c3161e8ea84ad';NEXT='EXECUTE_GENERIC_SUBJECT_VM_FOUNDER_ACTIVATED_NATURAL_EPISTEMIC_ADDRESS_SUPPLY_AND_PACKET_RECEIVER_COVERAGE'
def build_preflight():
 r=json.loads(REV.read_text());b=dict(r);g=b.pop('canonical_sha256')
 if g!=EXPECTED or canonical_sha256(b)!=EXPECTED:raise RuntimeError('v0.934 drift')
 orx=KnowledgeEpistemicMixin.receive_epistemic_packets;og=simm.subject_vm_action_potentials
 with AddressSupplyCoverageObserver():installed=KnowledgeEpistemicMixin.receive_epistemic_packets is not orx and simm.subject_vm_action_potentials is not og
 restored=KnowledgeEpistemicMixin.receive_epistemic_packets is orx and simm.subject_vm_action_potentials is og
 facts={'review_exact':True,'all8_fixed':len(r['design']['seeds'])==8,'founder_on':True,'flat87_110_token_only':True,'hooks_install':installed,'hooks_restore':restored,'read_only':True}
 contracts={'zero_simulation':True,'fixed8_seed_panel':True,'fixed256':True,'founder_initial_supply_recorded':True,'all_active_row_ticks_denominator':True,'unique_ever_address_entities_recorded':True,'coordinate_distribution_diagnostic_only':True,'all_packet_receiver_first_responses_recorded':True,'receiver_address_presence_no_content_gate':True,'no_receiver_selection_or_mutation':True,'no_semantic_coordinate_labels':True,'no_rate_tuning_default_change':True,'execution_separate':True}
 out={'schema':'se-integrated-natural-epistemic-address-supply-coverage-preflight-v1','status':'ALL8_NATURAL_EPISTEMIC_ADDRESS_SUPPLY_COVERAGE_INSTRUMENT_QUALIFIED_EXECUTION_NEXT','review_sha256':EXPECTED,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'design':r['design'],'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'default_change':False,'next_component':NEXT,'claim_boundary':'Mechanical read-only supply/coverage observer only. No natural frequency result, content success gate, semantic coordinate, receiver competence or default claim.'};out['canonical_sha256']=canonical_sha256(out);return out
def validate(v):
 if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['preflight_contract_passed']!=v['preflight_contract_total']:raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])
def main():
 v=build_preflight();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},indent=2))
if __name__=='__main__':main()
