from __future__ import annotations
import json, math
from pathlib import Path
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
from studies.knowledge_natural_horizontal_u0_composition_review_v1.review import build_candidate
HERE=Path(__file__).resolve().parent;PROJECT=HERE.parents[1];OUT=HERE/'review.json'
ASSESS=PROJECT/'studies/knowledge_natural_horizontal_u0_source_health_formal_panel_assessment_v1/assessment.json'
V0784=PROJECT/'studies/knowledge_natural_horizontal_u0_config_composition_preflight_v1/preflight.json'
EXPECTED_ASSESS='5342f7e78da54aebd4f8c4f00bc018df23b4e514d5f8339358413b0a33c2f8b8';EXPECTED_V0784='5cf8e3583f4ce77f1491ec959738818806a8fd3f2d6e52e0e98423f626d5afcc'
NEXT='PREFLIGHT_UNIFIED_SUBJECT_GRAPH_U0_NONZERO_THOUGHT_TOKEN_INTERNAL_DRIVE_OBSERVER'
CLASS='U0_ADDRESS_ZERO_COMPATIBLE_WITH_SPARSE_LEGACY_FLAT_SEARCH_NONZERO_CONTENT_ZERO_REQUIRES_GENERIC_INTERNAL_DRIVE_ATTRIBUTION_NO_ASSISTED_RESCUE'
def contains(p,*xs):
 s=Path(p).read_text();return all(x in s for x in xs)
def build_review():
 a=json.loads(ASSESS.read_text());m=json.loads(V0784.read_text());_,cfg=build_candidate();t=cfg.subject_vm.topology_evolution
 births=int(a['stage_assessment']['W0']['event_count_total']);p=.01*.65*24/112;pm=7/4096
 planning={'births':births,'legacy_flat_optimistic_per_birth_address':p,'optimistic_expected_pooled':births*p,'optimistic_iid_pooled_zero_probability':(1-p)**births,'mechanical_grid_rate':pm,'mechanical_iid_expected_pooled':births*pm,'mechanical_iid_pooled_zero_probability':(1-pm)**births,'iid_prevalence_authority':False}
 facts={
  'assessment_exact':a['canonical_sha256']==EXPECTED_ASSESS,'v0784_exact':m['canonical_sha256']==EXPECTED_V0784,
  'fresh_w3_zero':a['stage_assessment']['W3']['event_count_total']==0,'fresh_w4_zero':a['stage_assessment']['W4']['event_count_total']==0,
  'fresh_trace_present':a['stage_assessment']['W2']['world_support']==10,'fresh_transport_present':a['stage_assessment']['W5']['world_support']==9 and a['stage_assessment']['W7']['world_support']==6,
  'legacy_flat_active':t.node_input_address_mutation_schema=='legacy-flat-v1' and t.node_input_presence_probability==0.0,
  'legacy_flat_width_prior_source_exact':contains(PROJECT/'src/se/subject_vm/lifecycle.py','choice = int(_draw(seed, 92) * (input_width + 1))','port = -1 if choice == input_width else choice'),
  'address_zero_not_extreme_under_optimistic_geometry':planning['optimistic_iid_pooled_zero_probability']>0.05,
  'mechanical_anchor_also_sparse':planning['mechanical_iid_pooled_zero_probability']>0.05,
  'mechanical_anchor_not_prevalence':m['preflight_contracts']['natural_supply_not_classified_from_mechanical_grid'],
  'trace_value_is_node_value_times_gate':contains(PROJECT/'src/se/subject_vm/activation.py','current[node] * float(storage.node_trace_gate[row, node])'),
  'new_node_state_zero':contains(PROJECT/'src/se/subject_vm/lifecycle.py','storage.node_state[child_row, node] = np.float32(0.0)'),
  'u0_bias_period_retention_off':t.node_bias_probability==t.node_period_probability==t.node_retention_probability==0.0,
  'bias_period_are_generic_but_default_off':contains(PROJECT/'docs/迭代/v0.404_intrinsic_evolvability_source_health后plasticity_selection_alignment_source-first审查.md','default-off identity','node_period_probability','node_bias_probability'),
  'retention_default_off':contains(PROJECT/'studies/d1z_subject_vm_retained_state_evolvability_sg13_v1/README.md','node_retention_probability','默认 `0`'),
  'nglk_remains_assisted_only':contains(PROJECT/'docs/迭代/v0.603_generic_subject_vm_unassisted_architecture_authority_source-first审查.md','NGLK只能作为 coordinated-innovation treatment','schema-factorized input mutation'),
  'whole_node_heredity_already_exists':contains(PROJECT/'docs/迭代/v0.603_generic_subject_vm_unassisted_architecture_authority_source-first审查.md','Heritable whole-node allele','组合形成/创新几何'),
 }
 options={'A_enable_NGLK':'REJECT_ASSISTED_COVARIANCE_RESCUE','B_enable_schema_factorized_operations':'REJECT_DESIGNER_PRIOR_RESCUE','C_enable_bias_retention_now':'REJECT_DEFAULT_OFF_GENERIC_TREATMENT_NOT_BASELINE_RESTORATION','D_new_Knowledge_content_router':'REJECT_TRANSPORT_CONTENT_SPECIALIZATION','E_more_fresh_worlds':'REJECT_ADDRESS_ZERO_ALREADY_COMPATIBLE_WITH_SPARSE_GEOMETRY_AND_W4_NEEDS_INTERNAL_ATTRIBUTION','F_nonfresh_internal_drive_observer':'SELECT_LOWEST_DEBT'}
 contracts={'zero_simulation_review':True,'fresh77100_no_rerun':True,'address_zero_not_hard_mechanism_claim':True,'content_zero_separate_from_address_zero':True,'transport_not_primary_blocker':True,'no_nglk':True,'no_operations_prior':True,'no_bias_retention_promotion':True,'no_rate_or_horizon_rescue':True,'no_new_knowledge_router':True,'whole_node_gene_not_reopened':True,'generic_composition_geometry_is_current_question':True,'reuse_fixed_nonfresh_v0787_next':True,'observer_read_only_parity_required':True,'no_fresh_next':True,'no_new_mechanism':True,'utility_semantics_fitness_selection_v7_hold':True}
 out={'schema':'se-u0-natural-horizontal-knowledge-dual-zero-source-attribution-review-v1','planning':planning,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'options':options,'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'classification':CLASS,'scientific_conclusion':'Fresh77100 W3=0 is compatible with already-known sparse legacy-flat address search and is not by itself a hard mechanism failure. W4/W5F=0 is more diagnostic: production ThoughtToken content is direct trace projection of node state, while minimal U0 starts new node state at zero and keeps qualified bias/period/retention components default-off. The unresolved question is therefore whether existing ordinary input/edge drive naturally reaches trace hosts, i.e. generic composition/innovation geometry. Enabling NGLK, operations prior or intrinsic components now would be assisted treatments, not baseline restoration.','next_component':NEXT,'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'new_mechanism_admitted':False,'selection_qualification':False,'V7_authorized':False};out['canonical_sha256']=canonical_sha256(out);return out
def main():
 v=build_review();OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'planning':v['planning'],'selected':v['options']['F_nonfresh_internal_drive_observer'],'next':v['next_component'],'canonical':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
