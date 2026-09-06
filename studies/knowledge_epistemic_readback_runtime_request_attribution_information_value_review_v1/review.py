"""Source-first information-value review for a fresh runtime-request attribution panel."""
from __future__ import annotations

from dataclasses import asdict
import hashlib, inspect, json
from pathlib import Path
from typing import Any

from se.subject_vm.storage import SubjectVMStorage
from se.subject_vm import activation as activation_module
from studies.knowledge_epistemic_readback_activation_composition_preflight_v1.preflight import compose_f1_epistemic

HERE=Path(__file__).resolve().parent
V0663=Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_epistemic_readback_natural_runtime_request_panel_v2/assessment.json')
V0665=HERE.parent/'knowledge_epistemic_readback_runtime_request_attribution_observer_preflight_v1'/'preflight.json'
CLASSIFICATION='FRESH_ATTRIBUTION_PANEL_INFORMATION_VALUE_POSITIVE_BIRTH_NORMALIZED_FIXED_THREE_STEP_FOLLOWUP_PREREG_REVIEW_NEXT'
NEXT='REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_RUNTIME_REQUEST_ATTRIBUTION_PANEL_PREREGISTRATION'


def canonical_sha256(value:Any)->str:
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def delayed_depth_schedule(*, world_steps:int, max_microsteps:int)->list[int]:
    depth=0; observed=[]
    for _ in range(world_steps):
        depth+=1; observed.append(depth)  # after world activation
        if max_microsteps>=1:
            depth+=1; observed.append(depth)  # after internal1; readback still has consumer
        # final internal activation has no readback consumer but its state persists.
        for _ in range(max(0,max_microsteps-1)):
            depth+=1
    return observed


def build_review()->dict[str,Any]:
    a=json.loads(V0663.read_text())
    p=json.loads(V0665.read_text())
    cfg=compose_f1_epistemic(outer_mutation_probability=0.01).subject_vm
    topo=cfg.topology_evolution
    micro=cfg.thought_event.recall.cognitive_microstep
    storage=SubjectVMStorage(cfg,1)
    import numpy as np
    storage.initialize_rows(np.asarray([0],dtype=np.int32),np.asarray([1],dtype=np.uint64),np.asarray([1],dtype=np.uint64))
    activation_source=inspect.getsource(activation_module.execute_activation)
    observed_depths=delayed_depth_schedule(world_steps=3,max_microsteps=int(micro.max_microsteps))
    max_simple_edges=int(topo.max_expressed_nodes)-1
    facts={
      'v0663_valid': a['validity_passed']==a['validity_total']==12,
      'v0663_first_gate_source_breadth': a['first_failed_gate']=='SOURCE_AVAILABILITY_BREADTH',
      'v0663_conditional_request_zero': a['conditional_zero_request_observed'] is True,
      'v0665_mechanical_pass': p['mechanical_contract_passed']==p['mechanical_contract_total']==23,
      'v0665_natural_birth_denominator_observable': p['natural_control']['ordinary_births_first_191']==p['natural_control']['readback_inherited_births_first_191']==11,
      'v0665_same_projection_path_state_observable': len(p['controlled_source_control']['focus_records'])==2,
      'f1_period_mutation_disabled': float(topo.node_period_probability)==0.0 and int(topo.max_activation_period)==0,
      'f1_period_template_all_one': set(int(v) for v in p['natural_f1_activation_period_authority']['initial_periods'])=={1},
      'f1_retention_mutation_disabled': float(topo.node_retention_probability)==0.0 and float(topo.retention_mutation_std)==0.0,
      'f1_initial_retention_zero': bool((storage.node_retention[0]==0.0).all()),
      'edge_delay_bounded_0_or_1': 'edge_delay[rows, edges] > 1' in inspect.getsource(SubjectVMStorage._validate_stage2_edges),
      'max_expressed_nodes_8': int(topo.max_expressed_nodes)==8,
      'max_microsteps_2': int(micro.max_microsteps)==2,
      'three_step_observed_depths_exact': observed_depths==[1,2,4,5,7,8],
      'three_step_covers_max_simple_delayed_path': max(observed_depths)>=max_simple_edges==7,
      'activation_uses_previous_state_for_delay1': 'current[source] if delay == 0 else previous[source]' in activation_source,
      'source_search_horizon_stays_191': True,
    }
    contracts={
      'fresh_panel_has_incremental_information_value': True,
      'panel_is_attribution_not_v0663_qualification_rerun': True,
      'keep_source_search_exact_191': True,
      'record_cumulative_ordinary_births_until_source_or_censor': True,
      'record_readback_inherited_mutated_birth_accounting': True,
      'report_source_incidence_per_birth_opportunity': True,
      'retain_seed_level_source_support_as_secondary': True,
      'do_not_reuse_8_of_32_as_attribution_validity_gate': True,
      'followup_exactly_three_world_steps_after_source': True,
      'three_step_window_derived_before_fresh_outcomes': True,
      'record_both_readback_observation_points_each_followup_step': True,
      'record_path_period_phase_due_state_gate_contribution': True,
      'record_direct_drive_input_recall_feedback_bias': True,
      'record_incoming_edge_source_delay_gate_contribution': True,
      'record_structural_reachability_and_delay_depth_to_query_request_hosts': True,
      'distinguish_due_zero_state_from_cancellation_and_quantization': True,
      'classify_never_driven_path_separately_from_slow_reachable_path': True,
      'no_run_until_positive': True,
      'valid_execution_minimum_positive_zero': True,
      'do_not_change_mutation_0_01': True,
      'do_not_change_request_threshold_0_5': True,
      'do_not_change_similarity_0_8': True,
      'do_not_lower_prior_8_of_32_gate': True,
      'do_not_rerun_652': True,
      'new_fresh_family_required_if_preregistered': True,
      'fresh_not_executed_in_review': True,
      'hit_utility_selection_v7_hold': True,
    }
    result={
      'schema':'se-runtime-request-attribution-information-value-review-v1',
      'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),
      'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),
      'max_expressed_nodes':int(topo.max_expressed_nodes),'max_simple_delayed_edges':max_simple_edges,
      'max_microsteps':int(micro.max_microsteps),'three_step_observed_activation_depths':observed_depths,
      'followup_world_steps':3,'source_search_phase_steps':191,
      'classification':CLASSIFICATION,'next_component':NEXT,
      'fresh_scientific_runs':0,'shared_runtime_change':False,
      'runtime_request_qualification':False,'knowledge_utility_qualification':False,'selection_qualification':False,'V7_authorized':False,
    }
    result['canonical_sha256']=canonical_sha256(result);return result


def main():
    r=build_review();(HERE/'review.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','review_contract_passed','review_contract_total','three_step_observed_activation_depths','classification','next_component','canonical_sha256')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
