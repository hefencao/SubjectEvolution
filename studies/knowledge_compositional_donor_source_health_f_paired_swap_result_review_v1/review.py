from __future__ import annotations

import hashlib
import inspect
import json
from pathlib import Path
from typing import Any

from studies.knowledge_compositional_donor_source_health_apparatus_preflight_v1.preflight import build_preflight as build_v0824
from studies.knowledge_compositional_donor_source_health_f_balanced_paired_swap_preflight_v1.preflight import build_preflight as build_v0828
from studies.knowledge_compositional_donor_source_health_world_training_runner_preflight_v1.preflight import build_preflight as build_v0826
from studies.knowledge_compositional_donor_source_health_design_v1.design import build_design as build_v0823

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
OUT=HERE/'review.json'
SCHEMA='se-knowledge-compositional-donor-source-health-f-paired-swap-result-review-v1'
NEXT='PREFLIGHT_UNIFIED_SUBJECT_GRAPH_COMPOSITIONAL_KNOWLEDGE_DONOR_SOURCE_HEALTH_END_TO_END_NONFRESH_TRAINING_SMOKE'
V0304=ROOT/'studies/d1z_subject_vm_general_lifetime_learning_qualification_v1/run_probe.py'


def sha(v:Any)->str:
    return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def build_review()->dict[str,Any]:
    d23=build_v0823(); d24=build_v0824(); d26=build_v0826(); d28=build_v0828(); s304=V0304.read_text()
    facts={
      'v0823_requires_unassisted_U0_all_donor': d23['u0_starting_structure']['candidate_positive_screen'] is False and d23['u0_starting_structure']['fixed_or_random_founder_scaffold'] is False,
      'v0823_training_requires_actual_executed_world_history': 'actually executed' in d23['experience_identifiability']['rule'],
      'v0823_readout_requires_one_world_action': d23['heldout_readout']['max_world_actions_per_readout_clone']==1,
      'v0824_clone_cut_token_apparatus_qualified': d24['source_fact_passed']==d24['source_fact_total']==32,
      'v0824_did_not_run_Simulation': d24['simulation_runs']==0 and d24['simulation_step_calls']==0,
      'v0826_full_training_runner_not_implemented': d26['full_training_runner_implemented'] is False,
      'v0826_training_loop_not_executed': d26['training_loop_executed'] is False,
      'v0826_resource_v11_U0_fixture_available': d26['v11_capacity_migration']['u0_input_width']==86 and d26['v11_capacity_migration']['resource_metabolism_enabled'],
      'v0828_paired_swap_mechanics_qualified': d28['source_fact_passed']==d28['source_fact_total']==20,
      'v0828_common_mask_support_nontrivial_reference': d28['actual_common_mask_audit']['empirical_detection_adjusted_common_mask_percent']>20.0,
      'v0828_hidden_capacity_nonleakage_closed': d28['hidden_capacity_nonleakage_audit']['pre_mask_residual_exact_alias'] and d28['hidden_capacity_nonleakage_audit']['private_capacity_changes_settlement_only'],
      'v0304_runner_calls_real_Simulation_step': 'simulation.step()' in s304,
      'v0304_runner_randomizes_graph_structure': 'randomize_graph_structure' in s304,
      'v0304_cannot_be_U0_source_authority': 'randomize_graph_structure' in s304 and d23['u0_starting_structure']['fixed_or_random_founder_scaffold'] is False,
      'no_existing_node_composes_U0_training_and_new_paired_swap': d26['full_training_runner_implemented'] is False and d28['simulation_step_calls']==0,
      'formal_fresh_family_unselected': True,
      'formal_H_unselected': True,
      'formal_support_floor_unselected': True,
    }
    routes={
      'DIRECT_FORMAL_D_PREREGISTRATION':{
        'decision':'REJECT_NOW',
        'reason':'The readout and local apparatus are individually qualified, but no runner has yet composed unassisted U0 formation, actual ordinary training settlements/feedback writes, paired-swap heldout, clone/cut and pre-world token capture in one production trajectory. A fresh negative would remain confounded with study plumbing.'},
      'MORE_READOUT_CARDINALITY_TUNING':{
        'decision':'REJECT',
        'reason':'v0.828 already closes the dominant readout exposure and hidden-capacity leakage questions. More cardinality tuning would be observer drift rather than addressing the remaining runner-composition gap.'},
      'REUSE_V0304_AS_FORMAL_D_RUNNER':{
        'decision':'REJECT_AS_SOURCE_AUTHORITY',
        'reason':'v0.304 is useful implementation precedent for real Simulation.step and feedback cut, but its explicit randomized_graph_structure assistance violates the v0.823 U0 denominator.'},
      'BOUNDED_NONFRESH_END_TO_END_TRAINING_SMOKE':{
        'decision':'SELECT',
        'reason':'This is the minimum layer that can prove the already-qualified components coexist on one U0 production trajectory before fresh freeze. It must use a fixed development identity/budget, retain all donors, run ordinary action arbitration and settlement, serialize actual experience/feedback writes, then exercise pre/post/cut paired-swap readout. It is plumbing evidence, not a Learning prevalence estimate.'}
    }
    value={
      'schema':SCHEMA,'status':'SELECT_BOUNDED_NONFRESH_END_TO_END_TRAINING_SMOKE_BEFORE_FORMAL_D',
      'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),
      'route_review':routes,'selected_route':'BOUNDED_NONFRESH_END_TO_END_TRAINING_SMOKE',
      'next_contract':{
        'development_only':True,
        'fixed_predeclared_development_identity_and_budget':True,
        'unassisted_U0_empty_graph_birth_topology_p_0_01':True,
        'all_prospective_donors_retained_no_candidate_screen':True,
        'real_Simulation_step_training_required':True,
        'no_forced_Action_candidate_reference_or_correct_answer':True,
        'training_history_only_actual_candidate_route_SHARE_settlements':True,
        'ordinary_feedback_plasticity_writes_only':True,
        'paired_swap_readout_from_v0828_exact':True,
        'pretraining_and_posttraining_intact_cut_common_random':True,
        'D0R_and_experience_identifiability_serialized':True,
        'pre_world_pending_24D_token_capture':True,
        'smoke_success_does_not_qualify_Learning_prevalence':True,
        'stop_if_runner_needs_task_specific_runtime_or_source_screen':True,
        'fresh_family_H_support_remain_unselected':True,
      },
      'fresh_scientific_runs':0,'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'formal_target_frozen':False,
      'claim_boundary':'Zero-Simulation source-first information-value review. Selects one bounded nonfresh end-to-end D training smoke because the U0 world-training and new paired-swap readout have not yet been composed on one production trajectory. It does not qualify donor Learning/competence/carrier prevalence, transfer, G composition, fitness, Selection/V7, choose fresh H/support, or admit a mechanism.',
      'next_component':NEXT
    }
    value['canonical_sha256']=sha(value); return value


def validate(v):
    if v['source_fact_passed']!=v['source_fact_total'] or v['source_fact_total']!=18: raise ValueError('v0.829 facts failed')
    if v['selected_route']!='BOUNDED_NONFRESH_END_TO_END_TRAINING_SMOKE': raise ValueError('v0.829 route drift')
    if v['fresh_scientific_runs'] or v['formal_target_frozen'] or v['shared_runtime_change']: raise ValueError('v0.829 must stay pre-formal')


def main():
    v=build_review(); validate(v); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'selected':v['selected_route'],'canonical_sha256':v['canonical_sha256'],'next':v['next_component']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
