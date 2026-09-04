from __future__ import annotations
import hashlib,json,sys
from pathlib import Path
from typing import Any
PROJECT=Path(__file__).resolve().parents[2];STUDY=Path(__file__).resolve().parent
P593=PROJECT/'studies/cognition_subject_vm_operation_token_candidate_time_coactivation_observer_preflight_v1/preflight.json'
A426=Path('/home/unkloser/projects/SubjectEvolution-results/cognition_entity_targeted_movement_basis_invariant_world_diagnostic_v1/assessment.json')
SCHEMA='se-cognition-subject-vm-operation-token-candidate-time-coactivation-diagnostic-design-review-v1';NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_OPERATION_TOKEN_CANDIDATE_TIME_COACTIVATION_DIAGNOSTIC_RECORDER'
def c(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def f(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def exact(v):return c({k:q for k,q in v.items() if k!='canonical_sha256'})==v.get('canonical_sha256')
def build():
 p=json.loads(P593.read_text());a=json.loads(A426.read_text())
 if not exact(p):raise RuntimeError('v0.593 preflight drift')
 first=a['first_hit_tick_summaries']; max_move=int(first['move_social_candidate']['max']);max_ref=int(first['move_social_external_reference_any']['max'])
 metrics={
  'structural_projection': ['family_present','coordinate_present','active_trace_host_count'],
  'execution': ['projecting_hosts_total','projecting_hosts_executed','projecting_hosts_not_executed'],
  'contribution': ['positive_part_count','negative_part_count','zero_part_count','aggregate_positive','aggregate_zero','aggregate_negative','same_port_cancellation'],
  'consumer_groups': ['action_positive_count','entity_positive_count','relation_positive_count','objective_item_positive_count','argument_positive_count','query_positive_count'],
  'coexpression': ['action_and_entity','action_and_argument','action_and_relation','action_and_objective_item','action_entity_argument'],
  'candidate_outcome': ['candidate_emitted','silent_action','ambiguous_action','ambiguous_argument','entity_zero','entity_single','entity_multi'],
  'provenance': ['world_tick','cognition_ordinal','world_row','stable_subject_hash_only'],
 }
 body={'schema':SCHEMA,'evidence_class':'SOURCE_FIRST_DIAGNOSTIC_DESIGN','simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'future_fresh_family_selected':False,
 'observer_authority':{'preflight_canonical_sha256':p['canonical_sha256'],'preflight_file_sha256':f(P593),'token_reconstruction_exact':True,'paired_world_state_exact':True},
 'estimand':{'unit':'candidate-time runtime.activate row × cognition ordinal','primary_scope':'all configured operation-token consumer families and all emitted/silent rows; no MOVE_SOCIAL-specific weighting','metrics':metrics,'source_balanced_reporting':True,'row_totals_secondary_to_source_support':True,'no_pass_fail_threshold':True,'no_run_until_positive':True,'fresh426_move_social_slice_secondary_only':True},
 'diagnostic_stage_order':['structural_projection_present','projecting_host_executed','nonzero_token_contribution','aggregate_token_positive','consumer_group_exact_one','cross_group_coexpression','candidate_consumer_emitted'],
 'classification_rule':{'kind':'earliest_identifiable_loss_by_source_support','tie_break':'earliest stage','families_reported_separately':True,'do_not_pool_semantically_distinct_consumer_families':True,'zero_is_complete_result':True},
 'candidate_budget':{'source_count':32,'world_steps_per_source':256,'maximum_world_steps':8192,'fresh426_reference_world_steps':32768,'relative_world_step_cost':0.25,'standing_generations':3,'standing_owner_probability':0.75,'ecological_owner_probability':0.01,'source_count_preserved_for_structural_heterogeneity':True,'horizon_reduced_for_same_activation_diagnostic':True,'fresh426_move_candidate_first_hit_max':max_move,'fresh426_external_reference_first_hit_max':max_ref,'horizon_margin_over_latest_relevant_first_hit':256-max(max_move,max_ref),'budget_not_selected_from_positive_threshold':True},
 'raw_contract':{'stream_aggregate_counts_only_by_default':True,'do_not_persist_full_node_tape_for_all_rows':True,'bounded_debug_rows_per_source':0,'stable_raw_ids_not_required':True,'observer_does_not_change_execution':True,'scientific_assessment_separate':True},
 'decision_value':{'if_structural_projection_loss':'review generic standing structural diversity/entry geometry; no task-specific repair','if_execution_loss':'review phase/operator/edge dynamic coactivation geometry','if_sign_or_cancellation_loss':'review generic gate/sign/coactivation dynamics, not port sampler','if_exact_one_loss':'review consumer ambiguity/sparsity geometry','if_candidate_emits_but_world_binding_fails':'return to existing binder/currentness chain','same_next_action_for_all_results':False,'dedicated_diagnostic_information_value_positive':True},
 'classification':'FIXED_32X256_GENERIC_CANDIDATE_TIME_COACTIVATION_DIAGNOSTIC_ESTIMAND_ADMITTED_RECORDER_PREFLIGHT_NEXT','claim_boundary':'Zero-Simulation design only. Frozen426 first-hit data are used only to bound an exploratory same-activation observation window, not to set a success threshold. No fresh family is selected and no mechanism/rate/standing change is admitted. Recorder mechanics must be preflighted before any fresh execution; Selection/V7 HOLD.','next_p0':NEXT}
 body['canonical_sha256']=c(body);return body
if __name__=='__main__':
 v=build();(STUDY/'review.json').write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'classification':v['classification'],'canonical_sha256':v['canonical_sha256'],'world_steps':v['candidate_budget']['maximum_world_steps']}))
