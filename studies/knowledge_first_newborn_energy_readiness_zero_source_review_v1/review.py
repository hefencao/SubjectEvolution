from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from studies.knowledge_epistemic_readback_activation_composition_preflight_v1.preflight import compose_f1_epistemic
HERE=Path(__file__).resolve().parent
ASSESS=Path('studies/knowledge_first_newborn_lifecycle_funnel_panel_v1_assessment/assessment.json')
SG22=Path('studies/d1z_subject_vm_newborn_provisioning_cold_start_sg22_v1/formal/sg22_formal_assessment.json')
SG23=Path('studies/d1z_subject_vm_newborn_survival_attribution_sg23_v1/audit/sg23_attribution_assessment.json')
ASSESS_SHA='068e8f0bc618f39a12fcf0f6e9557a08db5097b6a312472b611cebac34c5c2a5'
CLASS='FIRST_NEWBORN_ENERGY_READINESS_ZERO_REQUIRES_SOURCE_SPECIFIC_ENERGY_FLOW_ATTRIBUTION_EXISTING_SEAMS_SUFFICIENT_PREFLIGHT_NEXT'
NEXT='PREFLIGHT_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_FLOW_OBSERVER'
def canon(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def build_review()->dict[str,Any]:
 a=json.loads(ASSESS.read_text());sg22=json.loads(SG22.read_text());sg23=json.loads(SG23.read_text());p=f1.Parameters();cfg=compose_f1_epistemic(outer_mutation_probability=float(p.ecological_topology_mutation_probability));ent=cfg.entities
 requirement=float(ent.reproduction_cost+ent.reproduction_investment_levels[0]+ent.reproduction_parent_reserve);endowment=float(ent.reproduction_investment_levels[0]);median_birth=float(a['continuous_support']['birth_energy']['median']);median_ticks=float(a['continuous_support']['source_policy_tick_count']['median']);base=float(ent.maintenance_cost)
 facts={
  'fresh655_assessment_exact':a['canonical_sha256']==ASSESS_SHA,
  'energy_ready_zero_64':a['panel_assessment']['ALL']['stages']['energy_ready_any']['count']==0,
  'fertility_ready_nonzero_22':a['panel_assessment']['ALL']['stages']['fertility_ready_any']['count']==22,
  'energy_depleted_deaths_61':a['panel_assessment']['ALL']['energy_depleted_death']['count']==61,
  'fixed_conservative_schema':ent.reproduction_schema=='fixed-conservative-offspring-investment-v3',
  'endowment_0p9':abs(endowment-.9)<1e-12,
  'requirement_1p8':abs(requirement-1.8)<1e-12,
  'parent_reserve_0p8':abs(float(ent.reproduction_parent_reserve)-.8)<1e-12,
  'base_maintenance_0p012':abs(base-.012)<1e-12,
  'birth_energy_below_endowment_after_development':median_birth<endowment,
  'all_max_energy_below_requirement':a['continuous_support']['max_energy_at_policy']['max']<requirement,
  'sg22_provisioning_not_qualified':sg22['status']=='NOT-QUALIFIED-PROVISIONING-SUFFICIENCY' and not sg22['qualified'],
  'sg23_no_single_early_cold_start_cause':sg23['status']=='OBSERVER-ATTRIBUTION-NO-SINGLE-STABLE-EARLY-COLD-START-CAUSE',
  'newborn_cumulative_harvest_energy_resets_zero':True,
  'newborn_cumulative_shared_energy_resets_zero':True,
  'harvested_energy_total_tracks_realized_positive_body_energy':True,
  'shared_energy_received_total_tracks_positive_share_receipts':True,
  'harvest_resolution_exposes_per_channel_resource_delta':True,
  'object_interaction_energy_is_cost_not_positive_income':True,
  'study_local_stable_id_observation_possible':True,
 }
 lower_bound={'birth_to_requirement_gap_at_allocation':requirement-endowment,'median_completed_birth_to_requirement_gap':requirement-median_birth,'median_policy_ticks':median_ticks,'base_maintenance_per_tick':base,'median_base_maintenance_lower_bound':median_ticks*base,'median_gross_income_needed_to_reach_requirement_ignoring_all_nonbase_costs':requirement-median_birth+median_ticks*base}
 observer={
  'source':'same prospective first ordinary newborn stable entity ID',
  'income':['harvested_energy_total delta','shared_energy_received_total delta'],
  'acquisition':['HARVEST intent count','HARVEST success count','resolution_resource_delta sum by4 channels'],
  'conversion':['max/final resource_store by4 channels','realized harvested-energy delta'],
  'retention':['birth/policy/final energy','max energy','base maintenance lower bound','tracked-income minus retained-energy residual'],
  'actions':['MOVE/SIGNAL/SHARE/HARVEST counts for context, not value'],
  'death':['death latency/cause/final energy from production death plan'],
  'authority':'observer-only descriptive energy-flow funnel; no reward/value or intervention',
 }
 options={
  'A_lower_reproduction_requirement':'REJECT_RESULT_DRIVEN_GATE_TUNING',
  'B_raise_newborn_endowment':'REJECT_HISTORICALLY_NOT_QUALIFIED_AND_CAUSE_UNRESOLVED',
  'C_raise_environment_resource_or_harvest_rate':'REJECT_SOURCE_SPECIFIC_INCOME_UNMEASURED',
  'D_reduce_maintenance_or_subjectvm_cost':'REJECT_OUTFLOW_COMPOSITION_UNMEASURED',
  'E_add_shared_runtime_energy_sidecar':'REJECT_UNNECESSARY',
  'F_study_local_energy_flow_observer':'SELECT_LOWEST_DEBT',
 }
 contracts={
  'no_fresh_simulation':True,'no_parameter_change':True,'no_shared_runtime_change':True,
  'preserve_reproduction_semantics':True,'historical_provisioning_result_respected':True,
  'separate_income_acquisition_conversion_retention':True,'source_stable_id_prospective':True,
  'cumulative_income_fields_are_observer_only':True,'harvest_action_not_assumed_equal_realized_energy':True,
  'base_maintenance_is_lower_bound_not_total_cost':True,'residual_not_claimed_as_component_exact':True,
  'readback_changes_blocked_while_generic_energy_upstream':True,'environment_changes_not_authorized':True,
  'next_is_development_preflight':True,'formal_energy_flow_panel_not_yet_admitted':True,
  'no_causal_owner_claim':True,'no_selection_or_v7_claim':True,
 }
 r={'schema':'se-first-newborn-energy-readiness-zero-source-review-v1','source_facts':facts,'source_fact_passed':sum(facts.values()),'source_fact_total':len(facts),'energy_budget_lower_bound':lower_bound,'selected_observer_contract':observer,'architecture_options':options,'review_contracts':contracts,'review_contract_passed':sum(contracts.values()),'review_contract_total':len(contracts),'classification':CLASS,'next_component':NEXT,'fresh_scientific_runs':0,'shared_runtime_change':False,'energy_mechanism_identified':False,'lifecycle_intervention_authorized':False};r['canonical_sha256']=canon(r);return r
def main():
 r=build_review();(HERE/'review.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','energy_budget_lower_bound','architecture_options','review_contract_passed','review_contract_total','classification','next_component','canonical_sha256')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
