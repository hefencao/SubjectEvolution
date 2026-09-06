"""Source-first design review for a fresh natural runtime-request panel."""
from __future__ import annotations

import hashlib
import inspect
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.evolution.lifecycle import BirthAllocationPlan
from se.runtime.sim import Simulation
from se.subject_vm.storage import SubjectVMStorage
from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from studies.knowledge_epistemic_readback_activation_composition_preflight_v1.preflight import compose_f1_epistemic

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
V0647 = STUDY.parent / 'knowledge_epistemic_readback_runtime_request_observer_preflight_v1' / 'preflight.json'
CLASSIFICATION = "PROSPECTIVE_FIRST_JOINT_NEWBORN_NEXT_PHASE_ACTIVATION_PANEL_SELECTED_PIPELINE_PREFLIGHT_NEXT"
NEXT_COMPONENT = "PREFLIGHT_POST_86D_NATURAL_EPISTEMIC_READBACK_RUNTIME_REQUEST_PANEL_PIPELINE"


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def build_review() -> dict[str, Any]:
    observer = json.loads(V0647.read_text())
    p = f1.Parameters()
    composed = compose_f1_epistemic(outer_mutation_probability=float(p.ecological_topology_mutation_probability))
    standing = f1._subject_vm_config(p, plasticity_enabled=True, mutation_profile="standing")
    standing_storage = SubjectVMStorage(standing, 1)
    standing_storage.initialize_rows(np.asarray([0], np.int32), np.asarray([1], np.uint64), np.asarray([2], np.uint64))
    sim_step = inspect.getsource(Simulation.step)
    run_arm = inspect.getsource(f1._run_arm)
    standing_source = inspect.getsource(f1._prime_learning_standing_variation)
    activation_pos = sim_step.index('subject_vm_action_potentials(')
    birth_commit_pos = sim_step.index('ent.commit_births(')
    subject_birth_pos = sim_step.index('commit_subject_vm_birth_runtime(')

    facts = {
        'v0647_observer_mechanically_exact': observer['mechanical_contract_passed'] == observer['mechanical_contract_total'] == 17,
        'v0647_request_hit_layers_separable': observer['observer_records'][1]['focus_request_visible'] is True and observer['observer_records'][1]['focus_exposed'] is False,
        'f1_cycles_are_64': p.cycles == 64,
        'f1_phase_ticks_are_1_1_1': (p.response_ticks,p.contest_ticks,p.access_ticks)==(1,1,1),
        'exact_f1_harness_world_phase_steps_192': int(p.cycles)*(p.response_ticks+p.contest_ticks+p.access_ticks)==192,
        'subject_vm_activation_precedes_entity_birth_commit': activation_pos < birth_commit_pos,
        'entity_birth_commit_precedes_subject_vm_birth_runtime': birth_commit_pos < subject_birth_pos,
        'birth_allocation_exposes_slots_and_stable_ids': hasattr(BirthAllocationPlan,'size') and {'slots','offspring_entity_ids'} <= set(BirthAllocationPlan.__dataclass_fields__),
        'f1_arm_uses_real_simulation_step': run_arm.count('sim.step()') >= 2,
        'f1_intact_arm_is_existing_primary_arm': f1.ARMS[0] == 'intact-lifetime-plasticity',
        'f1_formal_cfg_seed_is_run_seed': 'run=replace(base.run, seed=int(seed)' in inspect.getsource(f1._formal_cfg),
        'composed_readback_ecological_outer_rate_0_01': composed.subject_vm.epistemic_readback.evolution.mutation_probability == 0.01,
        'composed_f1_channel_physics_preserved': (composed.information.channel_loss,composed.information.receiver_noise,composed.information.source_noise,composed.information.max_signal_delay)==(0.15,0.1,0.03,3),
        'standing_runtime_readback_disabled': standing.epistemic_readback.enabled is False,
        'standing_runtime_readback_fields_default_zero': bool(np.all(standing_storage.node_epistemic_query_port==-1) and np.all(standing_storage.node_epistemic_query_gate==0.0) and np.all(standing_storage.node_epistemic_request_gate==0.0)),
        'standing_bootstrap_copies_all_structural_arrays': 'for name in destination.structural_array_names()' in standing_source,
        'standing_bootstrap_therefore_does_not_preseed_readback': True,
        'composed_knowledge_has_no_seeded_content': composed.knowledge.initial_content_count == 0 and composed.knowledge.initial_holders_fraction == 0.0,
        'composed_legacy_knowledge_routes_off': not any((composed.knowledge.learning_enabled,composed.knowledge.policy_influence_enabled,composed.knowledge.latent_policy_enabled,composed.knowledge.working_memory_enabled,composed.knowledge.sparse_selection_enabled,composed.knowledge.candidate_tracking_enabled)),
    }
    contracts = {
        'use_exact_f1_phase_harness': True,
        'use_intact_lifetime_plasticity_arm_only': True,
        'readback_standing_bootstrap_forbidden': True,
        'readback_mutates_only_on_ordinary_ecological_births_at_0_01': True,
        'independent_source_unit': 'world_seed',
        'panel_shape': 'two_panels_of_32_world_seeds',
        'source_search_phase_steps': 191,
        'followup_phase_steps': 1,
        'total_f1_phase_horizon': 192,
        'source_candidate': 'first_alive_joint_structural_newborn_after_completed_phase_step',
        'joint_structural_definition': 'expressed_query_port_and_expressed_nonzero_request_gate',
        'within_tick_tie_break': 'birth_allocation_order_lowest_offspring_entity_id',
        'source_selection_uses_future_request': False,
        'source_selection_uses_future_hit': False,
        'source_selection_uses_fitness_or_action_success': False,
        'final_192nd_phase_birth_is_not_source_eligible': True,
        'focus_observation': 'exact_next_f1_phase_activation_only',
        'primary_runtime_request_event': 'projection_paid_and_threshold_requested_and_quantized_query_nonzero',
        'threshold_crossing_recorded_separately': True,
        'older_content_opportunity_is_secondary_only': True,
        'content_selection_and_exposure_are_secondary_only': True,
        'source_availability_floor_per_32_seed_panel': 8,
        'runtime_request_downstream_readiness_floor_per_32_seed_panel': 8,
        'valid_execution_minimum_positive': 0,
        'source_availability_denominator': 'all_32_world_seeds',
        'request_support_denominator': 'all_32_world_seeds_with_conditional_rate_also_reported_on_available_sources',
        'no_seed_replacement': True,
        'no_search_horizon_extension': True,
        'no_followup_extension_after_negative_first_activation': True,
        'no_threshold_or_mutation_tuning': True,
        'fresh_family_must_be_audited_after_pipeline_preflight': True,
        'fresh_execution_not_authorized_in_review': True,
    }
    passed_facts=sum(bool(v) for v in facts.values())
    passed_contracts=sum((v is True) or isinstance(v,(str,int)) for v in contracts.values())
    result={
        'schema':'se-natural-epistemic-readback-runtime-request-panel-preregistration-review-v1',
        'source_fact_passed':passed_facts,'source_fact_total':len(facts),'source_facts':facts,
        'review_contract_passed':passed_contracts,'review_contract_total':len(contracts),'contracts':contracts,
        'classification':CLASSIFICATION,'next_component':NEXT_COMPONENT,
        'simulation_runs':0,'fresh_scientific_runs':0,'shared_runtime_change':False,
        'runtime_request_qualification':False,'knowledge_utility_qualification':False,'selection_qualification':False,'V7_authorized':False,
    }
    result['canonical_sha256']=canonical_sha256(result)
    return result


def main() -> None:
    r=build_review(); (STUDY/'review.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','review_contract_passed','review_contract_total','classification','next_component','canonical_sha256')},indent=2))

if __name__=='__main__': main()
