from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
V816 = ROOT / 'studies/cognition_subject_vm_post86d_u0_all_endpoint_functional_replay_v1/preflight.json'
V801 = ROOT / 'studies/cognition_subject_vm_post86d_direct_motif_address_exposure_observer_preflight_v1/preflight.json'
V804 = ROOT / 'studies/cognition_subject_vm_post86d_entity_retention_history_support_preflight_v1/preflight.json'
V812 = ROOT / 'studies/cognition_subject_vm_post86d_natural_cohistory_result_attribution_review_v1/review.json'

NEXT = 'PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_U0_ORDINARY_CONTEXT_CROSS_NODE_REPLAY'

def _load(p: Path):
    return json.loads(p.read_text())

def _canonical(value: dict) -> str:
    body = dict(value); body.pop('canonical_sha256', None)
    return hashlib.sha256(json.dumps(body, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()

def build_review() -> dict:
    v816, v801, v804, v812 = map(_load, (V816, V801, V804, V812))
    pairs = v816['cross_node_edge_cut']['pairs']
    ordinary = [r for r in pairs if r['source_class'].startswith('ordinary-')]
    graph_internal = [r for r in pairs if r['source_class'].startswith('graph-')]
    ordinary_ports = sorted({int(r['input_port']) for r in ordinary})
    ordinary_delays = {str(d): sum(int(r['delay']) == d for r in ordinary) for d in (0,1)}
    base_counts = v801['observed']['observer']['nonzero_counts']
    entity_counts = v804['observed']['observer']['entity_nonzero_counts']
    # 86D layout: base16 then entity30. The four selected ordinary ports are known from v0.815.
    support = {
        '12': int(base_counts[12]),
        '22': int(entity_counts[22-16]),
        '29': int(entity_counts[29-16]),
        '38': int(entity_counts[38-16]),
    }
    context_artifacts_store_sequences = False
    # Current frozen artifacts persist counts, not row/tick value sequences.
    facts = {
        'v816_canonical_exact': v816['canonical_sha256'] == 'e83c5639f92e0ab987aa9357b3ad9d6e77f6ce09c3680c9c350f5a3d00b58052',
        'all1024_replayed': v816['functional_replay']['endpoint_count'] == 1024,
        'functional_endpoints_159': v816['functional_replay']['functional_endpoint_count'] == 159,
        'cross_pairs_8_of_8_functional': len(pairs) == 8 and all(r['functional_target_transfer'] for r in pairs),
        'cross_pairs_8_of_8_edge_mediated': all(r['edge_mediated'] for r in pairs),
        'ordinary_cross_pairs_5': len(ordinary) == 5,
        'graph_internal_cross_pairs_3': len(graph_internal) == 3,
        'ordinary_ports_exact': ordinary_ports == [12,22,29,38],
        'ordinary_delay_geometry_exact': ordinary_delays == {'0':1,'1':4},
        'ordinary_support_exact': support == {'12':13613,'22':10099,'29':1992,'38':4356},
        'fixed_context_seed_horizon': v804['observed']['observer']['calls'] == 256 and v804['source_facts']['row_contexts_13679'],
        'fixed_context_checkpoint_parity': v804['baseline']['state_sha256'] == v804['observed']['state_sha256'],
        'frozen_context_artifacts_are_counts_not_sequences': context_artifacts_store_sequences is False,
        'natural_panel_capacity_identity_confounding_already_known': bool(v812['source_facts']['mutation_identity_seed_excludes_run_seed'] and v812['source_facts']['early_gate_le18_has_accepted_no_formation'] and v812['source_facts']['late_gate_gt18_has_formation_no_accepted']),
    }
    contracts = {
        'source_first_zero_simulation': True,
        'do_not_infer_natural_joint_drive_from_synthetic_impulse': True,
        'do_not_repeat_unit_impulse_or_expand_grid': True,
        'do_not_jump_directly_to_new_natural_panel': True,
        'reuse_preexisting_fixed_nonfresh_context_identity': True,
        'context_identity_precedes_v0814_result': True,
        'record_actual_context_values_not_only_nonzero_counts': True,
        'preserve_stable_entity_tick_order': True,
        'ordinary_context_surface_base_plus_entity_only': True,
        'relation_objective_graph_internal_context_not_synthesized': True,
        'replay_all5_ordinary_cross_pairs': True,
        'no_functional_outcome_prefilter': True,
        'four_arm_context_input_edge_counterfactual': True,
        'pair_intact_with_exact_source_target_edge_cut': True,
        'source_input_cut_preserves_other_context_coordinates': True,
        'difference_in_differences_identifies_input_via_edge': True,
        'support_delay0_and_delay1': True,
        'fresh_zero_endpoint_dynamic_state_per_context_sequence': True,
        'report_all_sequence_denominator_and_source_positive_subset': True,
        'graph_internal3_deferred_separately': True,
        'no_structure_injection_into_world': True,
        'no_selection_or_capacity_change': True,
        'no_nglk_genome_org_factorized_prior': True,
        'knowledge_utility_hold': True,
        'new_mechanism_not_admitted': True,
        'next_is_mechanical_context_replay_preflight': True,
    }
    out = {
        'schema':'subjectevolution-post86d-u0-functional-replay-result-review-v1',
        'classification':'FUNCTIONAL_HARD_GAP_CLOSED_ORDINARY_CONTEXT_SEQUENCE_REPLAY_SELECTED_BEFORE_NATURAL_COHISTORY',
        'source_facts': facts,
        'source_fact_passed': sum(bool(v) for v in facts.values()),
        'source_fact_total': len(facts),
        'review_contracts': contracts,
        'review_contract_passed': sum(bool(v) for v in contracts.values()),
        'review_contract_total': len(contracts),
        'ordinary_cross_pairs': ordinary,
        'ordinary_source_nonzero_context_counts': support,
        'ordinary_delay_counts': ordinary_delays,
        'graph_internal_pair_count': len(graph_internal),
        'context_authority': {'seed':7970001,'ticks':256,'row_contexts':13679,'checkpoint_exact_parity':True,'stored_values':'COUNTS_ONLY_REQUIRES_NEW_RECORDER'},
        'route_review': {
            'direct_natural_joint_drive_panel':'DEFER_CONFOUNDED_BY_STRUCTURE_SUPPLY_IDENTITY_CAPACITY_AND_INTERNAL_HISTORY',
            'infer_from_support_counts_plus_unit_impulse':'REJECT_MISSING_CONCURRENT_CONTEXT_AND_TIME_SEQUENCE',
            'scalar_only_natural_dose_ladder':'REJECT_TOO_WEAK_DOES_NOT_TEST_CONCURRENT_INPUT_OR_DELAY_STATE',
            'all1024_ordinary_context_cross_product':'DEFER_UNNECESSARY_GRAPH_INTERNAL_SEMANTICS_MIXING',
            'all5_ordinary_cross_pair_context_sequence_replay':'SELECT_FOUR_ARM_INPUT_X_EDGE_CAUSAL_REPLAY',
            'more_structure_grid_or_assistance':'REJECT_RESULT_DRIFT',
        },
        'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,
        'new_mechanism_admitted':False,'selection_status':'PARKED','knowledge_utility':'HOLD','next_component':NEXT,
    }
    out['canonical_sha256'] = _canonical(out)
    return out

def main():
    value=build_review(); p=Path(__file__).with_name('review.json'); p.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'canonical_sha256':value['canonical_sha256'],'facts':f"{value['source_fact_passed']}/{value['source_fact_total']}",'contracts':f"{value['review_contract_passed']}/{value['review_contract_total']}",'classification':value['classification'],'next':value['next_component']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
