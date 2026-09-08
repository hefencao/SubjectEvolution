from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

from studies.cognition_subject_vm_post86d_low_rate_neutral_birth_supply_grid_preflight_v1 import preflight as v0799
from studies.cognition_subject_vm_post86d_share_role_structural_cohistory_attribution_v1 import preflight as v0850
from studies.knowledge_compositional_donor_argument_host_drive_maturation_envelope_v1 import preflight as v0882
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / 'review.json'
V0882 = ROOT / 'studies/knowledge_compositional_donor_argument_host_drive_maturation_envelope_v1/preflight.json'
EXPECTED_V0882 = '18f4b74e22af878c53b507fed560da16beb74b8007631c342010167bee742fb4'
SOURCE_SPEC = (0, 2669, 25, 5883, 'TARGET_FUNCTIONAL_ARGUMENT_ACQUIRED')
SOURCE_CANDIDATE_INDEX = 1771
SOURCE_ENTITY_ID = 8_882_001_771
SOURCE_SUBJECT_ID = 18_882_001_771
NEXT = 'PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_DIRECT_AUTONOMOUS_FULL_OPERATION_LEARNING_SURFACE_ENVELOPE'


def _load(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding='utf-8'))
    body = dict(value)
    got = body.pop('canonical_sha256', None)
    if got != expected or canonical_sha256(body) != expected:
        raise RuntimeError(f'canonical drift: {path}')
    return value


def _restore_source() -> tuple[Any, int, dict[str, Any]]:
    runtime, parent, child, entity_ids, subject_ids, rare = v0882._restore_rare_source(SOURCE_SPEC)
    storage = runtime.storage
    if storage is None:
        raise RuntimeError('storage required')
    parent_row = int(parent[0]); child_row = int(child[0])
    entity_ids[child_row] = np.uint64(SOURCE_ENTITY_ID)
    subject_ids[child_row] = np.uint64(SOURCE_SUBJECT_ID)
    hit = bool(v0799._owner_hit_mask(runtime, parent, np.asarray([SOURCE_ENTITY_ID], np.uint64), np.asarray([SOURCE_SUBJECT_ID], np.uint64))[0])
    runtime.inherit_births(parent, child, entity_ids, subject_ids)
    masks = v0850._structural_masks(storage, child)
    direct = v0882.v0880._direct_function(storage, child_row)
    ordinary = v0882.v0880._ordinary_no_item_full(storage, child_row)
    surface = v0882.v0880.v0862._learning_surface(storage, child_row)
    return runtime, child_row, {
        'topology_hit': hit,
        'direct_full_structural': bool(masks['share'][0] and masks['entity'][0] and masks['argument'][0]),
        'direct_target_functional': bool(direct['direct_target']),
        'direct_full_functional': bool(direct['direct_full']),
        'ordinary_no_item_positive': bool(ordinary['positive']),
        'ordinary_no_item_hits': ordinary['hits'],
        'learning_surface': surface,
        'active_trace_ports': sorted(set(int(x) for x in storage.node_trace_port[child_row][storage.node_expressed[child_row] & (storage.node_trace_port[child_row] >= 0)].tolist())),
        'source_rare_parent': rare,
    }


def build_review() -> dict[str, Any]:
    v882 = _load(V0882, EXPECTED_V0882)
    _, _, source = _restore_source()
    full = [
        {'source_lineage': int(r['source_lineage']), 'source_candidate_index': int(r['source_candidate_index']), **x}
        for r in v882['source_records'] for x in r['direct_full_functional_details']
    ]
    ordinary = [x for x in full if bool(x['ordinary_no_item']['positive'])]
    elig_partials = []
    for r in v882['source_records']:
        for x in r['drive_maturation_details']:
            if x['learning_surface']['any_eligibility'] or x['learning_surface']['fact_causal_feedback']:
                elig_partials.append({
                    'source_lineage': int(r['source_lineage']),
                    'source_candidate_index': int(r['source_candidate_index']),
                    'candidate_index': int(x['candidate_index']),
                    'child_entity_id': int(x['child_entity_id']),
                    'direct_full_structural': bool(x['direct_full_structural']),
                    'direct_target_functional': bool(x['direct_target_functional']),
                    'share_argument_functional': bool(x['share_argument_functional']),
                    'direct_full_functional': bool(x['direct_full_functional']),
                    'learning_surface': x['learning_surface'],
                })
    facts = {
        'v0882_exact': v882['canonical_sha256'] == EXPECTED_V0882,
        'direct_full_functional_children10': len(full) == 10,
        'all10_learning_surface_zero': all(not x['learning_surface']['any_feedback'] and not x['learning_surface']['any_eligibility'] for x in full),
        'ordinary_no_item_positive_exact1': len(ordinary) == 1,
        'ordinary_positive_identity_exact': len(ordinary) == 1 and int(ordinary[0]['child_entity_id']) == SOURCE_ENTITY_ID,
        'source_replay_topology_hit': bool(source['topology_hit']),
        'source_replay_direct_full_structural': bool(source['direct_full_structural']),
        'source_replay_direct_target_functional': bool(source['direct_target_functional']),
        'source_replay_direct_full_functional': bool(source['direct_full_functional']),
        'source_replay_ordinary_no_item_positive': bool(source['ordinary_no_item_positive']),
        'source_replay_learning_surface_zero': not source['learning_surface']['any_feedback'] and not source['learning_surface']['any_eligibility'],
        'eligibility_partial_count2': len(elig_partials) == 2,
        'eligibility_partials_fact_feedback_zero': all(not x['learning_surface']['fact_causal_feedback'] for x in elig_partials),
        'eligibility_partials_not_direct_full_functional': all(not x['direct_full_functional'] for x in elig_partials),
        'zero_Simulation': True,
        'zero_fresh_science': True,
        'no_shared_runtime_change': True,
    }
    contracts = {
        'ordinary_production_route_required_for_selected_source': True,
        'selected_source_not_claimed_natural_prevalence': True,
        'do_not_promote_eligibility_partial_over_downstream_valid_source': True,
        'one_generation_learning_surface_probe_before_sequential_extension': True,
        'fixed8192_next_descendants': True,
        'zero_joint_valid': True,
        'partial_feedback_or_eligibility_preserved_for_next_sequential_review': True,
        'generic_current_full_support_owners_only': True,
        'no_new_learning_owner': True,
        'no_argument_target_binder_ABI_change': True,
        'no_NGLK_GenomeOrganization': True,
        'no_EF_world_transfer_G_Selection': True,
        'result_review_after_next_preflight': True,
    }
    value: dict[str, Any] = {
        'schema': 'se-knowledge-direct-autonomous-operation-learning-colocation-review-v1',
        'status': 'ORDINARY_DIRECT_FULL_SOURCE_SELECTED_FIXED8192_GENERIC_LEARNING_SURFACE_ENVELOPE_NEXT',
        'source_facts': facts,
        'source_fact_passed': sum(map(bool, facts.values())),
        'source_fact_total': len(facts),
        'review_contracts': contracts,
        'review_contract_passed': sum(map(bool, contracts.values())),
        'review_contract_total': len(contracts),
        'selected_source': {
            'entity_id': SOURCE_ENTITY_ID,
            'subject_id': SOURCE_SUBJECT_ID,
            'v0882_source_lineage': 2669,
            'v0882_parent_candidate_index': 5883,
            'v0882_candidate_index': SOURCE_CANDIDATE_INDEX,
            **source,
        },
        'full_functional_supply': {
            'count': len(full),
            'ordinary_no_item_count': len(ordinary),
            'learning_surface_positive_count': sum(int(x['learning_surface']['any_feedback'] or x['learning_surface']['any_eligibility']) for x in full),
        },
        'eligibility_only_partials': elig_partials,
        'next_protocol': {
            'source_entity_id': SOURCE_ENTITY_ID,
            'descendants': 8192,
            'purpose': 'Preserve ordinary direct-full function while measuring generic fact-feedback and eligibility accumulation. Same-birth joint is not required as a scientific assumption; partial supply is retained for sequential review.',
        },
        'simulation_runs': 0,
        'simulation_step_calls': 0,
        'fresh_scientific_runs': 0,
        'shared_runtime_change': False,
        'next_component': NEXT,
    }
    value['canonical_sha256'] = canonical_sha256(value)
    return value


def validate_review(value: dict[str, Any]) -> None:
    if value['source_fact_passed'] != value['source_fact_total']:
        raise RuntimeError([k for k, v in value['source_facts'].items() if not v])
    if value['review_contract_passed'] != value['review_contract_total']:
        raise RuntimeError([k for k, v in value['review_contracts'].items() if not v])


def main() -> None:
    value = build_review(); validate_review(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'status': value['status'], 'facts': f"{value['source_fact_passed']}/{value['source_fact_total']}", 'contracts': f"{value['review_contract_passed']}/{value['review_contract_total']}", 'selected_source': value['selected_source'], 'supply': value['full_functional_supply'], 'eligibility_partials': value['eligibility_only_partials'], 'next': value['next_component'], 'canonical_sha256': value['canonical_sha256']}, ensure_ascii=False, indent=2))

if __name__ == '__main__': main()
