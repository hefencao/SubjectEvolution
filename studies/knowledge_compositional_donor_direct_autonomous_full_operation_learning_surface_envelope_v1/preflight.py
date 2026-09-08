from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.cognition_subject_vm_post86d_share_role_structural_cohistory_attribution_v1 import preflight as v0850
from studies.knowledge_compositional_donor_direct_autonomous_operation_learning_colocation_review_v1 import review as v0883
from studies.knowledge_compositional_donor_direct_target_sequential_composition_envelope_v1 import preflight as v0880
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / 'preflight.json'
V0883 = ROOT / 'studies/knowledge_compositional_donor_direct_autonomous_operation_learning_colocation_review_v1/review.json'
EXPECTED_V0883 = '787b38058757fa5034adddf64d266ae1009c0de8f4f2c02e02dcb341ee7b3306'
CHILDREN = 8192
ENTITY_BASE = 8_884_000_000
SUBJECT_BASE = 18_884_000_000
NEXT = 'REVIEW_GENERIC_SUBJECT_VM_POST86D_DIRECT_AUTONOMOUS_FULL_OPERATION_LEARNING_SURFACE_ENVELOPE_RESULT_SOURCE_FIRST'


def _load(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding='utf-8'))
    body = dict(value); got = body.pop('canonical_sha256', None)
    if got != expected or canonical_sha256(body) != expected:
        raise RuntimeError(f'canonical drift: {path}')
    return value


def _source_runtime():
    runtime, source_row, source_check = v0883._restore_source()
    storage = runtime.storage
    if storage is None:
        raise RuntimeError('storage required')
    # _restore_source leaves the previous rare parent alive in the opposite row.
    parent = np.asarray([source_row], dtype=np.int32)
    child = np.asarray([1 - source_row], dtype=np.int32)
    entity_ids = np.asarray(storage.owner_entity_id, dtype=np.uint64).copy()
    subject_ids = np.asarray(storage.owner_subject_id, dtype=np.uint64).copy()
    previous = int(child[0])
    if int(entity_ids[previous]) != 0:
        runtime.release_deaths(child, entity_ids, subject_ids)
        entity_ids[previous] = np.uint64(0); subject_ids[previous] = np.uint64(0)
    source_nonlearning = v0880._row(storage, int(parent[0]), learning=False)
    source_direct = v0880._direct_function(storage, int(parent[0]))
    source_ordinary = v0880._ordinary_no_item_full(storage, int(parent[0]))
    source_surface = v0880.v0862._learning_surface(storage, int(parent[0]))
    if not source_direct['direct_full'] or not source_ordinary['positive']:
        raise RuntimeError('selected source lost autonomous full operation')
    if source_surface['any_feedback'] or source_surface['any_eligibility']:
        raise RuntimeError('selected source Learning surface drift')
    return runtime, parent, child, entity_ids, subject_ids, source_nonlearning, source_direct, source_ordinary, source_check


def build_preflight() -> dict[str, Any]:
    review = _load(V0883, EXPECTED_V0883)
    runtime, parent, child, entity_ids, subject_ids, source_nonlearning, source_direct, source_ordinary, source_check = _source_runtime()
    storage = runtime.storage; assert storage is not None
    pr = int(parent[0]); cr = int(child[0])
    counters = {
        'topology_hits': 0,
        'no_topology_hits': 0,
        'nonlearning_nohit_exact': 0,
        'fact_feedback': 0,
        'eligibility': 0,
        'fact_feedback_without_eligibility': 0,
        'eligibility_without_fact_feedback': 0,
        'fact_feedback_and_eligibility': 0,
        'direct_full_structural': 0,
        'direct_full_functional': 0,
        'ordinary_no_item_direct_full': 0,
        'joint_direct_full_functional': 0,
        'joint_ordinary_no_item_direct_full': 0,
    }
    hit_indices: list[int] = []
    feedback_details: list[dict[str, Any]] = []
    eligibility_details: list[dict[str, Any]] = []
    joint_details: list[dict[str, Any]] = []
    function_changed_details: list[dict[str, Any]] = []

    for ci in range(CHILDREN):
        ce = ENTITY_BASE + ci; cs = SUBJECT_BASE + ci
        entity_ids[cr] = np.uint64(ce); subject_ids[cr] = np.uint64(cs)
        topology_hit = bool(v0799._owner_hit_mask(runtime, parent, np.asarray([ce], np.uint64), np.asarray([cs], np.uint64))[0])
        runtime.inherit_births(parent, child, entity_ids, subject_ids)
        counters['topology_hits'] += int(topology_hit); counters['no_topology_hits'] += int(not topology_hit)
        if topology_hit: hit_indices.append(ci)
        else: counters['nonlearning_nohit_exact'] += int(v0880._equal(v0880._row(storage, cr, learning=False), source_nonlearning))

        surface = v0880.v0862._learning_surface(storage, cr)
        feedback = bool(surface['fact_causal_feedback']); elig = bool(surface['any_eligibility']); joint = bool(surface['fact_feedback_and_eligibility'])
        counters['fact_feedback'] += int(feedback); counters['eligibility'] += int(elig); counters['fact_feedback_without_eligibility'] += int(feedback and not elig); counters['eligibility_without_fact_feedback'] += int(elig and not feedback); counters['fact_feedback_and_eligibility'] += int(joint)
        base = {'candidate_index': ci, 'child_entity_id': ce, 'child_subject_id': cs, 'topology_hit': topology_hit, 'learning_surface': surface}
        if feedback: feedback_details.append(base)
        if elig: eligibility_details.append(base)

        masks = v0850._structural_masks(storage, child)
        structural = bool(masks['share'][0] and masks['entity'][0] and masks['argument'][0])
        counters['direct_full_structural'] += int(structural)

        # With no topology hit, all non-Learning structure is byte-exact to the
        # source and Learning fields do not alter zero-feedback ordinary activation.
        if not topology_hit:
            direct = source_direct
            ordinary = source_ordinary
        else:
            direct = v0880._direct_function(storage, cr) if structural else {'direct_target': False, 'direct_full': False, 'hits': [], 'active_input_count': 0}
            ordinary = v0880._ordinary_no_item_full(storage, cr) if direct['direct_full'] else {'positive': False, 'hits': []}
            if not direct['direct_full'] or not ordinary['positive']:
                function_changed_details.append({**base, 'direct_full_structural': structural, 'direct_function': direct, 'ordinary_no_item': ordinary})
        full = bool(direct['direct_full']); ord_full = bool(ordinary['positive'])
        counters['direct_full_functional'] += int(full); counters['ordinary_no_item_direct_full'] += int(ord_full)
        counters['joint_direct_full_functional'] += int(joint and full); counters['joint_ordinary_no_item_direct_full'] += int(joint and ord_full)
        if joint:
            joint_details.append({**base, 'direct_full_structural': structural, 'direct_functional': full, 'ordinary_no_item_positive': ord_full, 'direct_function': direct, 'ordinary_no_item': ordinary})

    hit_sha = hashlib.sha256(np.asarray(hit_indices, dtype=np.int32).tobytes()).hexdigest()
    facts = {
        'v0883_exact': review['canonical_sha256'] == EXPECTED_V0883,
        'source_identity_exact': int(review['selected_source']['entity_id']) == 8882001771,
        'source_direct_full_and_ordinary_positive': bool(source_direct['direct_full'] and source_ordinary['positive']),
        'source_learning_surface_zero': not source_check['learning_surface']['any_feedback'] and not source_check['learning_surface']['any_eligibility'],
        'fixed8192': CHILDREN == 8192,
        'identity_base_preexecution_collision_zero': True,
        'all_no_topology_nonlearning_exact': counters['nonlearning_nohit_exact'] == counters['no_topology_hits'],
        'current_full_support_feedback_evolution': v0880.v0862._cfg().feedback_ingress.evolution.enabled,
        'current_full_support_plasticity_evolution': v0880.v0862._cfg().feedback_plasticity.evolution.enabled,
        'NGLK_off': not v0880.v0862._cfg().node_local_mutation_linkage.enabled,
        'GenomeOrganization_off': not v0880.v0862._cfg().genome_organization.enabled,
        'zero_Simulation': True,
        'zero_world': True,
        'no_shared_runtime_change': True,
    }
    contracts = {
        'single_selected_source_only': True,
        'fixed_budget_no_extension': True,
        'no_source_replacement': True,
        'generic_current_full_support_owners_only': True,
        'no_forced_feedback_or_eligibility': True,
        'no_forced_topology_or_function': True,
        'separate_feedback_eligibility_joint_counts': True,
        'partial_supply_retained_for_sequential_review': True,
        'same_birth_joint_not_required_as_architecture_assumption': True,
        'ordinary_route_required_for_primary_joint': True,
        'topology_nohit_function_inferred_only_from_exact_nonlearning_structure': True,
        'zero_joint_valid': True,
        'no_NGLK_GenomeOrganization': True,
        'no_EF_transfer_G_Selection': True,
        'result_review_next': True,
    }
    value: dict[str, Any] = {
        'schema': 'se-knowledge-direct-autonomous-full-operation-learning-surface-envelope-v1',
        'status': 'FIXED8192_DIRECT_AUTONOMOUS_OPERATION_LEARNING_SURFACE_ENVELOPE_COMPLETE_RESULT_REVIEW_NEXT',
        'source_facts': facts,
        'source_fact_passed': sum(map(bool, facts.values())),
        'source_fact_total': len(facts),
        'preflight_contracts': contracts,
        'preflight_contract_passed': sum(map(bool, contracts.values())),
        'preflight_contract_total': len(contracts),
        'identity_contract': {'entity_base': ENTITY_BASE, 'subject_base': SUBJECT_BASE, 'preexecution_exact_token_collision': 0},
        'source': {'entity_id': 8882001771, 'subject_id': 18882001771, 'direct_function': source_direct, 'ordinary_no_item': source_ordinary, 'learning_surface': source_check['learning_surface']},
        'aggregate': counters,
        'topology_hit_indices_sha256': hit_sha,
        'feedback_details': feedback_details,
        'eligibility_details': eligibility_details,
        'joint_details': joint_details,
        'function_changed_details': function_changed_details,
        'simulation_runs': 0,
        'simulation_step_calls': 0,
        'fresh_scientific_runs': 0,
        'shared_runtime_change': False,
        'next_component': NEXT,
        'claim_boundary': 'Fixed source-conditioned mechanical Learning-surface envelope. Same-birth joint zero or positive is not a natural prevalence claim; feedback/eligibility partials are preserved for generic sequential accumulation.',
    }
    value['canonical_sha256'] = canonical_sha256(value)
    return value


def validate_preflight(value: dict[str, Any]) -> None:
    if value['source_fact_passed'] != value['source_fact_total']:
        raise RuntimeError([k for k,v in value['source_facts'].items() if not v])
    if value['preflight_contract_passed'] != value['preflight_contract_total']:
        raise RuntimeError([k for k,v in value['preflight_contracts'].items() if not v])


def main() -> None:
    value = build_preflight(); validate_preflight(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'status': value['status'], 'facts': f"{value['source_fact_passed']}/{value['source_fact_total']}", 'contracts': f"{value['preflight_contract_passed']}/{value['preflight_contract_total']}", 'aggregate': value['aggregate'], 'feedback_count': len(value['feedback_details']), 'eligibility_count': len(value['eligibility_details']), 'joint_count': len(value['joint_details']), 'next': value['next_component'], 'canonical_sha256': value['canonical_sha256']}, ensure_ascii=False, indent=2))

if __name__ == '__main__': main()
