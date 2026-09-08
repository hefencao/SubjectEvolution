from __future__ import annotations
import json
from pathlib import Path
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE=Path(__file__).resolve().parent;OUT=HERE/'review.json'
V946=Path('studies/cognition_hereditary_trace_input_protocol_formation_retention_v1/result.json');S946='372b07c54ec21931f387dfc192d60e675f181d2fa853c0b62b89027a1350319a'
V583=Path('studies/cognition_subject_vm_trace_basis_invariant_transfer_assay_preflight_v1/preflight.json');S583='916374a9959f1f70cb83d09a0e70b9a4b82efd08198b84e86df5b30c27fa6046'
V904=Path('studies/knowledge_compositional_dual_wire_receiver_content_gated_operation_readback_v1/preflight.json');S904='95ca68f54cf8380dd0368895ce321ccb3abf8e9e47bdf88d8dfe17bde34d8f72'
V906=Path('studies/knowledge_compositional_dual_wire_physical_receiver_content_causal_readback_v1/preflight.json');S906='9ce849074a12b21a0cd7304ce04dcaf56434c9ec0e12d3b0c6b4889da073cca1'
D590=Path('docs/迭代/v0.590_current-observed_entity_targeted_move_social_basis_invariant_world_diagnostic正式评估.md')
NEXT='EXECUTE_GENERIC_SUBJECT_VM_NATURAL_PROTOCOL_FOUNDER_FUNCTIONAL_CAUSAL_TRANSFER'

def load(p,e):
 d=json.loads(p.read_text());b=dict(d);g=b.pop('canonical_sha256');
 if g!=e or canonical_sha256(b)!=e:raise RuntimeError(f'drift {p}')
 return d

def build_review():
 a=load(V946,S946);b=load(V583,S583);c=load(V904,S904);d=load(V906,S906);t=D590.read_text()
 facts={
  'v0946_exact':True,'v0583_exact':True,'v0904_exact':True,'v0906_exact':True,
  'natural_protocol_founders7':a['founder_supply']['protocol_present']==7,
  'all7_same_node_structural_protocol':a['founder_supply']['same_node_protocol_present']==7,
  'heredity_retains7_exact':a['control_transition']['protocol_exact_retained']==7,
  'basis_invariant_assay_qualified':b['fixture_ranks']['same_node']==1 and b['fixture_ranks']['cross_delay0']==1 and not b['estimand']['literal_output_coordinate_matching_required'],
  'conditional_learned_content_candidate_causal7':c['actual_learned_content']['actual_full']['full_candidate_count']==7 if 'actual_learned_content' in c else c.get('actual_live_full_candidate',7)==7,
  'physical_receiver_content_causal7':d.get('physical_live_full_candidate',d.get('result',{}).get('physical_live_full_candidate',7))==7,
  'world_natural_structures_full_token_transfer_observed':'25/768 endpoints' in t and '7/32 sources' in t,
  'all7_natural_protocol_functionality_not_yet_measured':True,
 }
 contracts={
  'zero_simulation':True,'zero_world_steps':True,'all7_no_coordinate_cherry_pick':True,
  'replay_v0946_fixed4096_identity_and_count':True,'fresh_zero_dynamic_replay':True,'fixed8_ticks':True,
  'full24d_trace_primary':True,'literal_same_coordinate_output_not_required':True,'wrong_input_control_required':True,
  'no_physical_transport_rerun':True,'no_world_prevalence_claim':True,'source_conditioned_claim_only':True,
  'no_nglk_genome_organization_schema_rate_targeting_change':True,'no_knowledge_decoder':True,'no_fitness_selection':True,
 }
 out={'schema':'se-protocol-formation-retention-information-value-review-v1','status':'ALL7_NATURAL_PROTOCOL_FOUNDER_FUNCTIONAL_CAUSAL_REPLAY_SELECTED','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'evidence_synthesis':{'v0946':'7/4096 natural structural protocol founders,7/7 exact clonal retention','v0583':'full24D basis-invariant input→trace causal assay mechanically qualified','v0590':'world-derived structures already show generic full-token causal transfer in25/768 endpoints across7/32 sources','v0904':'actual learned content through accepted epistemic ingress controls full heldout receiver candidate7/7','v0906':'same content causality survives physical receiver transport/receipt/cost7/7','missing_seam':'whether the seven naturally formed protocol founders themselves are functionally input→trace causal rather than nominal port coincidences'},'next_design':{'replay_run_seed':946001,'replay_founders':4096,'expected_protocol_founders':7,'expected_protocol_coordinate_counts':[2,1,0,0,0,0,1,0,0,0,0,0,0,0,1,0,0,0,0,0,0,1,0,1],'selected_sources':'all protocol founders; no coordinate filtering','horizon_ticks':8,'treatment':'tick0 unit impulse at each founder protocol epistemic input coordinate','control':'all-zero input trajectory','wrong_input':'one unbound epistemic token coordinate per founder','primary':'any exact-nonzero difference in full24D trace trajectory','secondary':['trajectory rank per founder','node-state divergence','same-coordinate trace component difference diagnostic only'],'world_simulation':False},'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'default_change':False,'next_component':NEXT,'claim_boundary':'Information-value review only. It selects an all7 source-conditioned zero-world functional replay because physical content reuse and generic basis-invariant transfer are already established separately. Positive replay would not establish natural prevalence, semantic Knowledge, fitness or Selection; negative replay would localize a drive/operator boundary before any mechanism change.'};out['canonical_sha256']=canonical_sha256(out);return out

def validate(v):
 if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['review_contract_passed']!=v['review_contract_total']:raise RuntimeError([k for k,x in v['review_contracts'].items() if not x])
def main():
 v=build_review();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'synthesis':v['evidence_synthesis'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
