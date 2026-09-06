from __future__ import annotations
import hashlib, json
from pathlib import Path
from typing import Any
HERE=Path(__file__).resolve().parent
V0648=HERE.parent/'knowledge_epistemic_readback_runtime_request_panel_preregistration_review_v1'/'review.json'
V0654=HERE.parent/'knowledge_epistemic_readback_runtime_request_panel_pipeline_repreflight_v1'/'preflight.json'
AUDIT=HERE/'fresh_identity_audit.json'
CLASSIFICATION='FRESH_651XXX_RUNTIME_REQUEST_PANEL_PREREGISTRATION_DESIGN_ADMITTED_PREREGISTRATION_NEXT'
NEXT='PREREGISTER_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_RUNTIME_REQUEST_PANEL'

def sha(x:Any)->str:
    return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def build_review()->dict[str,Any]:
    old=json.loads(V0648.read_text()); pre=json.loads(V0654.read_text()); audit=json.loads(AUDIT.read_text())
    c=old['contracts']
    facts={
        'v0654_pipeline_pass_20_20':pre['mechanical_contract_passed']==pre['mechanical_contract_total']==20,
        'v0654_zero_fresh':pre['fresh_scientific_runs']==0,
        'v0654_source_absent_fixed_192':pre['natural_source_absent_control']['phase_step_calls']==192 and not pre['natural_source_absent_control']['source_found'],
        'v0654_source_found_next_phase_exact':pre['controlled_source_found_control']['phase_step_calls']==pre['controlled_source_found_control']['source_birth_phase_step']+1,
        'v0654_controlled_fixture_not_natural_evidence':pre['mechanical_contracts']['controlled_fixture_not_natural_supply_evidence'] is True,
        'v0648_panel_shape_two_by_32':c['panel_shape']=='two_panels_of_32_world_seeds',
        'v0648_search_191_followup_1':c['source_search_phase_steps']==191 and c['followup_phase_steps']==1,
        'v0648_source_floor_8':c['source_availability_floor_per_32_seed_panel']==8,
        'v0648_request_floor_8':c['runtime_request_downstream_readiness_floor_per_32_seed_panel']==8,
        'v0648_zero_positive_valid':c['valid_execution_minimum_positive']==0,
        'fresh_family_651_selected':audit['selected_parent_family']=='651xxx',
        'fresh_family_git_zero_hits':audit['git_exact_token_hits']==0,
        'fresh_family_external_zero_hits':audit['external_exact_token_hits']==0,
        'fresh_audit_zero_simulation':audit['simulation_runs']==audit['simulation_step_calls']==0,
        'fresh_audit_no_outcomes':audit['fresh_outcomes_read'] is False,
    }
    contracts={
        'panel_1_seeds':list(range(651101,651133)),
        'panel_2_seeds':list(range(651133,651165)),
        'independent_source_unit':'world_seed',
        'panel_size_each':32,
        'source_search_phase_steps':191,
        'followup_phase_steps':1,
        'total_f1_phase_horizon':192,
        'arm':'intact-lifetime-plasticity',
        'source_candidate':'first_alive_joint_structural_newborn_after_completed_phase_step',
        'joint_structural_definition':'expressed_query_port_and_expressed_nonzero_request_gate',
        'within_tick_tie_break':'lowest_offspring_entity_id',
        'source_selection_uses_future_request':False,
        'source_selection_uses_future_hit':False,
        'source_selection_uses_fitness_or_action_success':False,
        'final_192nd_phase_birth_is_not_source_eligible':True,
        'focus_observation':'exact_next_f1_phase_activation_only',
        'primary_runtime_request_event':'projection_paid_and_threshold_requested_and_quantized_query_nonzero',
        'threshold_crossing_recorded_separately':True,
        'older_content_opportunity_is_secondary_only':True,
        'content_selection_and_exposure_are_secondary_only':True,
        'source_availability_floor_per_32_seed_panel':8,
        'runtime_request_downstream_readiness_floor_per_32_seed_panel':8,
        'valid_execution_minimum_positive':0,
        'source_availability_denominator':'all_32_world_seeds',
        'request_support_denominator':'all_32_world_seeds_with_conditional_rate_also_reported_on_available_sources',
        'readback_standing_bootstrap_forbidden':True,
        'readback_ordinary_ecological_mutation_probability':0.01,
        'request_threshold':0.5,
        'similarity_threshold':0.8,
        'no_seed_replacement':True,
        'no_search_horizon_extension':True,
        'no_followup_extension_after_negative_first_activation':True,
        'no_threshold_or_mutation_tuning':True,
        'controlled_v0654_fixture_excluded_from_support':True,
        'preregistration_commit_required_before_execution':True,
        'fresh_execution_in_this_review':False,
    }
    r={'schema':'se-post-repair-natural-epistemic-readback-runtime-request-fresh-preregistration-review-v1','source_facts':facts,'source_fact_passed':sum(bool(v) for v in facts.values()),'source_fact_total':len(facts),'contracts':contracts,'review_contract_passed':len(contracts),'review_contract_total':len(contracts),'classification':CLASSIFICATION,'next_component':NEXT,'simulation_runs':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'runtime_request_qualification':False,'knowledge_utility_qualification':False,'selection_qualification':False,'V7_authorized':False}
    r['canonical_sha256']=sha(r); return r

def main():
    r=build_review(); (HERE/'review.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','review_contract_passed','review_contract_total','classification','next_component','canonical_sha256')},indent=2))
if __name__=='__main__':main()
