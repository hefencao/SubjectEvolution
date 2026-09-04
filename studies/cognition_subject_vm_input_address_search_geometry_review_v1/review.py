from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any

from se.subject_vm.ports import SUBJECT_VM_INPUT_PORTS, subject_vm_input_port_names
from se.subject_vm.profiles import unified_subject_vm_capability_config
from se.subject_vm.config import subject_vm_input_port_width

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
SCHEMA = 'se-cognition-subject-vm-input-address-search-geometry-review-v1'
HISTORICAL_FROZEN422_WIDTH = 58
ECOLOGICAL_OWNER_PROBABILITY = 0.01
GENERIC_FIELD_PROBABILITY = 0.65
REALISTIC_BIRTH_MASS = 1676


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def _objective_subfamily(name: str) -> str:
    if '-candidate-argument-' in name:
        return 'candidate-argument'
    if '-candidate-action-' in name:
        return 'candidate-action'
    if '-target-reference-slot-' in name:
        return 'target-address'
    if '-parent-reference-item-' in name:
        return 'parent-address'
    if '-relation-reference-slot-' in name:
        return 'relation-context'
    if '-source-recall-position-' in name:
        return 'source-recall-match'
    if '-world-feedback-' in name:
        return 'world-feedback'
    return 'core-item'


def _group_names(names: tuple[str, ...]) -> tuple[dict[str, int], dict[str, int]]:
    top = Counter()
    objective = Counter()
    base = set(SUBJECT_VM_INPUT_PORTS)
    for name in names:
        if name in base:
            top['base'] += 1
        elif name.startswith('entity-reference-'):
            top['entity-reference'] += 1
        elif name.startswith('relation-reference-'):
            top['relation-reference'] += 1
        elif name.startswith('objective-item-'):
            top['objective-item'] += 1
            objective[_objective_subfamily(name)] += 1
        else:
            raise RuntimeError(f'unclassified input port name: {name}')
    return dict(sorted(top.items())), dict(sorted(objective.items()))


def build_review() -> dict[str, Any]:
    cfg = unified_subject_vm_capability_config()
    names = subject_vm_input_port_names(cfg.activation)
    width = subject_vm_input_port_width(cfg.activation)
    if len(names) != width:
        raise RuntimeError('input name/width drift')
    top, objective = _group_names(names)
    if sum(top.values()) != width or objective.get('candidate-argument') != 288:
        raise RuntimeError('unexpected current ABI decomposition')

    choices = width + 1
    old_choices = HISTORICAL_FROZEN422_WIDTH + 1
    dilution = choices / old_choices
    per_coordinate_conditional = 1.0 / choices
    per_coordinate_birth = ECOLOGICAL_OWNER_PROBABILITY * GENERIC_FIELD_PROBABILITY / choices
    disabled_conditional = per_coordinate_conditional
    external_current_count = 4
    external_current_birth = per_coordinate_birth * external_current_count

    top_mass = {k: v / choices for k, v in top.items()}
    objective_mass = {k: v / choices for k, v in objective.items()}

    review: dict[str, Any] = {
        'schema': SCHEMA,
        'evidence_class': 'SOURCE_ARCHITECTURE_EVOLVABILITY_REVIEW',
        'simulation_runs': 0,
        'simulation_step_calls': 0,
        'fresh_scientific_runs': 0,
        'shared_runtime_changes': 0,
        'current_abi': {
            'input_width': width,
            'choices_including_disabled': choices,
            'top_level_widths': top,
            'top_level_flat_proposal_mass': top_mass,
            'objective_item_subfamily_widths': objective,
            'objective_item_subfamily_flat_proposal_mass': objective_mass,
            'objective_item_fraction_of_active_width': top['objective-item'] / width,
            'candidate_argument_fraction_of_active_width': objective['candidate-argument'] / width,
            'candidate_context_width': objective['candidate-action'] + objective['candidate-argument'],
            'candidate_context_fraction_of_active_width': (objective['candidate-action'] + objective['candidate-argument']) / width,
            'disabled_conditional_probability': disabled_conditional,
        },
        'flat_sampler_coupling': {
            'historical_frozen422_input_width': HISTORICAL_FROZEN422_WIDTH,
            'historical_choices_including_disabled': old_choices,
            'current_to_historical_choice_ratio': dilution,
            'current_per_coordinate_conditional_probability': per_coordinate_conditional,
            'historical_same_rule_per_coordinate_conditional_probability': 1.0 / old_choices,
            'current_per_coordinate_relative_to_historical': old_choices / choices,
            'external_current_four_coordinate_conditional_probability': external_current_count / choices,
            'historical_same_rule_four_coordinate_conditional_probability': external_current_count / old_choices,
            'ecological_per_coordinate_birth_probability': per_coordinate_birth,
            'ecological_external_current_birth_probability': external_current_birth,
            'realistic_birth_mass': REALISTIC_BIRTH_MASS,
            'realistic_expected_external_current_hits': REALISTIC_BIRTH_MASS * external_current_birth,
            'opportunities_to_restore_historical_per_coordinate_exposure_factor': dilution,
            'opportunities_to_restore_historical_per_coordinate_exposure_at_realistic_mass': REALISTIC_BIRTH_MASS * dilution,
            'owner_probability_needed_to_restore_historical_per_coordinate_exposure_if_field_fixed': ECOLOGICAL_OWNER_PROBABILITY * dilution,
            'field_probability_needed_to_restore_historical_per_coordinate_exposure_if_owner_fixed': GENERIC_FIELD_PROBABILITY * dilution,
            'field_probability_restore_is_valid_probability': GENERIC_FIELD_PROBABILITY * dilution <= 1.0,
            'input_disabled_conditional_probability': 1.0 / choices,
            'trace_disabled_conditional_probability_at_width24': 1.0 / 25.0,
            'output_disabled_conditional_probability_at_width8': 1.0 / 9.0,
            'trace_to_input_disable_probability_ratio': choices / 25.0,
            'finding': 'Flat categorical mutation couples unrelated module representation width to every coordinate proposal probability and to deletion/pruning probability.',
        },
        'candidate_assessment': {
            'legacy_flat_uniform': {
                'verdict': 'BASELINE_ONLY',
                'all_current_coordinates_reachable': True,
                'task_semantic_blind': True,
                'unrelated_module_width_expansion_invariant': False,
                'disable_probability_width_invariant': False,
                'preserves_flat_runtime_port': True,
            },
            'scale_or_rate_only': {
                'verdict': 'REJECT_AS_DIRECT_REPAIR',
                'reason': 'Restoring only the old per-coordinate exposure would require about 7.85x opportunity/owner mass; field probability alone would need >1. Increasing owner/rate changes all topology mutation and preservation/exploration timescales without fixing width coupling.',
            },
            'task_or_feature_importance_weighting': {
                'verdict': 'REJECT',
                'reason': 'Would encode designer knowledge of useful features such as MOVE_SOCIAL/currentness into mutation prior.',
            },
            'nglk_host_linkage': {
                'verdict': 'NOT_A_COORDINATE_REPAIR',
                'reason': 'NGLK coordinates node host identity only; it does not change the 463-way input coordinate draw and v1 also requires node-expression mutation off.',
            },
            'duplication_or_retarget_only': {
                'verdict': 'SECONDARY_NOT_SUFFICIENT',
                'reason': 'Can preserve an existing binding while another carrier explores, but the new binding still pays the same flat coordinate-selection dilution.',
            },
            'schema_factorized_address_proposal': {
                'verdict': 'ADMIT_MECHANICAL_PREFLIGHT_ONLY',
                'reason': 'The ABI already has role-neutral structural axes (family/slot/feature/subslot). A mutation proposal may derive those axes from the configured schema, mutate address components without reading values/outcomes, and resolve back to the same flat runtime port. Exact family/axis/disable sampling policy is not yet qualified and must not be engineered from this review alone.',
                'required_invariants': [
                    'all configured flat coordinates remain reachable',
                    'no world value, outcome, Action correctness, MOVE_SOCIAL or currentness importance is read',
                    'repeated slots are permutation symmetric',
                    'adding members inside one ABI family does not change proposal mass for unrelated families',
                    'disable/pruning behavior is not an accidental 1/(total_width+1) consequence',
                    'resolved runtime/checkpoint representation remains the existing flat node_input_port unless a later engineering review proves otherwise',
                    'legacy flat sampler remains default/off-path compatible until a shared mechanism is separately admitted',
                ],
            },
        },
        'mechanism_verdict': {
            'general_representation_evolvability_gap_supported': True,
            'gap': 'The mutation owner treats a structured extensible neural ABI as one flat categorical allele. Schema growth in any module silently changes mutation prior and pruning for every other module.',
            'new_semantic_owner_required': False,
            'exact_sampler_engineering_authorized': False,
            'shared_runtime_change_authorized': False,
            'fresh_supply_authorized': False,
            'next_p0': 'PREFLIGHT_GENERIC_SUBJECT_VM_SCHEMA_FACTORIZED_INPUT_ADDRESS_MUTATION_SAMPLER',
            'selection_qualification': False,
            'V7_authorized': False,
        },
        'source_identity': {
            'src/se/subject_vm/config.py': file_sha256(PROJECT / 'src/se/subject_vm/config.py'),
            'src/se/subject_vm/ports.py': file_sha256(PROJECT / 'src/se/subject_vm/ports.py'),
            'src/se/subject_vm/lifecycle.py': file_sha256(PROJECT / 'src/se/subject_vm/lifecycle.py'),
            'src/se/subject_vm/profiles.py': file_sha256(PROJECT / 'src/se/subject_vm/profiles.py'),
            'docs/迭代/v0.552_current-observed_entity_targeted_move_social_unassisted_ecological_topology_supply_budget_source-first审查.md': file_sha256(PROJECT / 'docs/迭代/v0.552_current-observed_entity_targeted_move_social_unassisted_ecological_topology_supply_budget_source-first审查.md'),
        },
    }
    review['canonical_sha256'] = canonical_sha256(review)
    return review


def main() -> None:
    value = build_review()
    (STUDY / 'review.json').write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    print(json.dumps({'canonical_sha256': value['canonical_sha256'], 'input_width': value['current_abi']['input_width']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
