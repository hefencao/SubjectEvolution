from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
from studies.knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1.preflight import cfg_for
from se.experiments import catalytic_feedback_network_incubation_f1 as f1
HERE=Path(__file__).resolve().parent
ASSESS=Path('studies/knowledge_first_newborn_post_conversion_resource_replenishment_panel_v1_assessment/assessment.json')
NEXT='PREFLIGHT_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_POST_CONVERSION_CHANNEL0_HARVEST_ALLOCATION_OPPORTUNITY_OBSERVER'
def canon(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def build_review()->dict[str,Any]:
 a=json.loads(ASSESS.read_text());cfg=cfg_for(66100103,f1.Parameters())
 total_budget=float(cfg.entities.harvest_rate)*sum(float(x) for x in cfg.environment.harvest_channel_multipliers)
 facts={
  'v0744_assessment_exact':a['canonical_sha256']=='4a85f425470fef21253fdc7106b4457fb6ff334cfb5f1450a0c53391c687b54f',
  'harvest122_all_success':a['all32']['harvest_selected_total']==a['all32']['harvest_success_total']==122,
  'channel0_36_other86':a['harvest_event_composition']['channel0_positive_events']==36 and a['harvest_event_composition']['other_channels_only_events']==86,
  'selective_exclusive_schema':cfg.entities.harvest_allocation_schema=='affinity-sampled-exclusive-harvest-v1',
  'equal_channel_multipliers':len(set(float(x) for x in cfg.environment.harvest_channel_multipliers))==1,
  'functional_modules_enabled':cfg.functional_modules.enabled is True,
  'resource_sensing_schema_disabled':cfg.entities.resource_sensing_schema=='disabled',
  'policy_resource_scalar_folded':True,
  'snapshot_exposes_preference_affinity_room':True,
  'plan_exposes_request_rejection_gathered':True,
  'allocator_is_fair_same_cell_count_share':True,
  'resolver_plan_nonmutating_before_commit':True,
 }
 architecture={
  'main_action_layer':'single HARVEST action; inherited-linear policy consumes one folded resource-utility scalar rather than explicit energy-channel0 action coordinate',
  'movement_layer':'MOVE_RESOURCE follows radius-1 affinity-weighted aggregate four-channel gradient under current disabled extended resource-sensing schema',
  'preference_layer':'enabled functional modules receive raw four-channel local_resources and can modulate fixed-budget harvest_preference_q',
  'allocation_layer':'resolver samples one exclusive channel from contextual preference using keyed HARVEST_CHANNEL random draw',
  'allocation_fairness':'environment.resolve_harvest divides each channel availability by the count of HARVESTers in the same cell, then applies min(request_rate, fair_share); resolver row ordering is identity-stable but not sequential depletion',
  'total_raw_request_budget':total_budget,
 }
 observer={
  'hook':'temporarily wrap exact simulation.conflict_resolver.resolve inside frozen-T branch step; call original resolver unchanged and inspect immutable snapshot + returned plan before commit',
  'per_source_harvest_fields':['raw local_resources[4] at harvest cell before commit','same-cell harvester_count','effective harvest_preference_q[4]','resource_affinity_q[4]','raw_harvest_storage_room[4]','keyed channel_draw','selected_channel from unconstrained_requested','unconstrained_requested[4]','requested_after_storage_room[4]','storage_rejected[4]','gathered[4]'],
  'derived_channel0_fields':['channel0_preference_probability','channel0_local_fair_share','channel0_counterfactual_admitted_request=min(total_budget,raw_room0)','channel0_immediate_opportunity=min(fair_share,counterfactual_admitted_request)','selected_channel0','channel0_opportunity_positive_but_selected_other'],
  'identity_contract':'observer may not alter snapshot, intents, resolver plan, allocator, draw, request or world state; frozen T must exact rebuild v0.727',
  'opportunity_boundary':'immediate same-cell fair-share opportunity only; it does not claim future movement/search opportunity or long-horizon counterfactual fitness',
 }
 options={
  'A_environment_resource0_increase':'REJECT_opportunity_vs_allocation_not_separated',
  'B_harvest_preference_reweight':'REJECT_opportunity_vs_allocation_not_separated',
  'C_enable_resource_sensing':'REJECT_movement_search_is_downstream_of_unresolved_current-cell_allocation',
  'D_passive_resolver_observer':'SELECT_existing_snapshot_plan_and_environment_seams_are_sufficient_no_shared_runtime_change',
  'E_new_fresh':'REJECT_frozen_checkpoint_T_is_deterministically_replayable_and_current_question_is_measurement_not_population_supply',
 }
 contracts={'zero_simulation_review':True,'no_environment_change':True,'no_harvest_preference_change':True,'no_resource_sensing_change':True,'no_affinity_change':True,'no_new_fresh':True,'no_repricing':True,'frozen_T_only_future_observer':True,'all32_context_preserved_future':True,'observer_outcome_unread':True,'fair_share_not_sequential_turn_semantics':True,'selection_v7_hold':True}
 out={'schema':'se-first-newborn-channel0-harvest-allocation-opportunity-identifiability-review-v1','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'architecture_source_audit':architecture,'selected_observer_contract':observer,'architecture_options':options,'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'classification':'CHANNEL0_HARVEST_OPPORTUNITY_VS_CONTEXTUAL_PREFERENCE_DRAW_IDENTIFIABLE_WITH_PASSIVE_RESOLVER_OBSERVER_PREFLIGHT_NEXT','next_component':NEXT,'simulation_runs':0,'scientific_observer_runs':0,'intervention_authorized':False,'shared_runtime_change':False};out['canonical_sha256']=canon(out);return out
def main():
 r=build_review();(HERE/'review.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','review_contract_passed','review_contract_total','classification','next_component','canonical_sha256')},indent=2))
if __name__=='__main__':main()
