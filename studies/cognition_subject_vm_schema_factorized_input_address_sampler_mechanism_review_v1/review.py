from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from se.subject_vm.ports import subject_vm_input_port_names
from se.subject_vm.profiles import unified_subject_vm_capability_config

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
SCHEMA = 'se-cognition-subject-vm-schema-factorized-input-address-sampler-mechanism-review-v1'
PREV = PROJECT / 'studies/cognition_subject_vm_schema_factorized_input_address_sampler_preflight_v1/preflight.json'


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()


def _source_text(rel: str) -> str:
    return (PROJECT / rel).read_text()


def build_review() -> dict[str, Any]:
    prior = json.loads(PREV.read_text())
    cfg = unified_subject_vm_capability_config()
    names = subject_vm_input_port_names(cfg.activation)
    storage = _source_text('src/se/subject_vm/storage.py')
    lifecycle = _source_text('src/se/subject_vm/lifecycle.py')
    recombination = _source_text('src/se/subject_vm/recombination.py')
    ports = _source_text('src/se/subject_vm/ports.py')

    current_leaf_count = len(names)
    expanded_leaf_count = int(prior['mechanical_identity']['synthetic_expanded_schema_leaf_count'])
    if current_leaf_count != 462 or expanded_leaf_count != 718:
        raise RuntimeError('input schema identity drifted')

    # Normalized positive-mass extension theorem: if old probabilities already
    # sum to one, preserving every old absolute probability leaves no positive
    # mass for a newly reachable leaf. The useful invariant must therefore be
    # local redistribution, not global leaf-probability preservation.
    normalized_extension_impossibility = {
        'old_distribution_mass': 1.0,
        'requires_new_leaf_positive_mass': True,
        'can_preserve_all_old_absolute_leaf_probabilities': False,
        'proof': 'sum(old probabilities)=1; preserving all old absolute probabilities already consumes total mass 1, so any positive new-leaf mass would exceed normalization',
        'admitted_replacement_invariant': 'subtree-local mass preservation under extension',
    }

    production_ownership = {
        'flat_input_port_is_structural_allele': '"node_input_port"' in storage and 'node_structural_array_names' in storage,
        'disabled_and_no_address_collapsed_to_minus_one': 'self.node_input_port = np.full((e, n), -1' in storage,
        'legacy_input_mutation_is_flat_width_plus_disabled': '(input_width + 1)' in lifecycle and 'port = -1 if choice == input_width else choice' in lifecycle,
        'two_parent_recombination_copies_whole_node_structural_locus': 'node_structural_array_names()' in recombination and '_copy_whole_locus_alleles' in recombination,
        'production_flat_name_api_exists': 'def subject_vm_input_port_names' in ports,
        'production_factorized_descriptor_api_exists': 'subject_vm_input_port_descriptors' in ports or 'SubjectVMInputPortAddress' in ports,
        'runtime_flat_port_representation_can_remain_unchanged': True,
    }
    if production_ownership['production_factorized_descriptor_api_exists']:
        raise RuntimeError('factorized descriptor unexpectedly already exists')

    tree = prior['candidate_results']['schema-tree']
    structural_prior = {
        'mechanically_qualified_candidate_class': prior['qualified_candidates'] == ['schema-tree'],
        'top_family_width_local': bool(tree['unrelated_top_family_width_expansion_invariant']),
        'nested_sibling_width_local': bool(tree['nested_sibling_width_expansion_invariant']),
        'slot_permutation_symmetric': all(tree['slot_symmetry'].values()),
        'flat_resolution_exact': bool(tree['resolved_current_names_to_flat_ports_exact']),
        'disable_independent_q_mechanical': bool(tree['disable_width_invariant']),
        'active_leaf_probability_max_min_ratio': float(tree['current_active_leaf_probability_ratio_max_to_min']),
        'uniform_child_rule_is_label_permutation_invariant': True,
        'uniform_child_rule_is_unique_sibling_symmetric_max_entropy_measure': True,
        'leaf_uniformity_required': False,
        'interpretation': 'leaf skew is induced by the number of schema choices along a path; it is a structural-specificity prior, not a task-importance weight',
    }

    alternatives = {
        'legacy-flat-global-resample': {
            'verdict': 'REJECT_AS_SCALABLE_GENERIC_REPAIR',
            'reason': 'global leaf uniformity couples every old coordinate and pruning probability to total ABI width',
        },
        'fixed-family-or-feature-weights': {
            'verdict': 'REJECT',
            'reason': 'requires new designer probability weights without a role-neutral source authority and can become hidden task importance',
        },
        'tree-local-sibling-symmetric-global-resample': {
            'verdict': 'ADMIT_DEFAULT_OFF_ENGINEERING_CONTRACT',
            'reason': 'parameter-free at each canonical schema choice point, preserves unrelated subtree mass, repeated-slot symmetry and flat runtime resolution',
        },
        'active-address-local-retarget': {
            'verdict': 'DEFER_SECONDARY_EXTENSION',
            'reason': 'may improve neighborhood search/destructive-resample tradeoff but adds a second proposal-mode contract not needed to close current width-coupling defect',
        },
        'latent-factorized-address-genotype-plus-enable-bit': {
            'verdict': 'DEFER_AS_UNNECESSARILY_INVASIVE',
            'reason': 'would expand storage/checkpoint/recombination genotype; current evidence only requires a proposal-geometry repair and flat runtime allele can remain compatible',
        },
        'reserved-global-mass-or-max-capacity-universe': {
            'verdict': 'REJECT_AS_CURRENT_MINIMUM',
            'reason': 'moves the arbitrary prior into reserve size/capacity ownership and creates invalid/no-op mass without evidence that such a universe is needed',
        },
        'rate-or-opportunity-scale-rescue': {
            'verdict': 'REJECT_AS_REPAIR',
            'reason': 'does not remove width coupling and changes broader topology exploration timescale',
        },
    }

    engineering_contract = {
        'mechanism_admitted': True,
        'scope': 'generic SubjectVM input-address birth-mutation proposal only',
        'canonical_factorized_descriptor_required': True,
        'descriptor_must_be_derived_from_configured_ABI': True,
        'descriptor_must_be_bijective_with_existing_flat_port': True,
        'descriptor_must_not_parse_live_input_values_or_outcomes': True,
        'tree_probability_rule': 'uniform over structurally exchangeable children at each canonical descriptor node',
        'unrelated_subtree_extension_must_preserve_sibling_mass': True,
        'repeated_slots_must_be_permutation_symmetric': True,
        'disable_pruning_must_be_independent_explicit_probability': True,
        'production_disable_probability_selected': False,
        'legacy_flat_sampler_must_remain_default_compatible': True,
        'new_sampler_must_be_default_off': True,
        'runtime_storage_checkpoint_flat_port_may_remain_unchanged': True,
        'local_retarget_mode_admitted_now': False,
        'latent_factorized_genotype_admitted_now': False,
        'task_semantic_weights_allowed': False,
        'shared_implementation_requires_full_validation': True,
    }

    decision = {
        'classification': 'SCHEMA_TREE_LOCAL_MAX_ENTROPY_PROPOSAL_MECHANISM_ADMITTED_DEFAULT_OFF_CANONICAL_DESCRIPTOR_REQUIRED',
        'shared_engineering_authorized': True,
        'engineering_must_be_default_off': True,
        'fresh_supply_authorized': False,
        'selection_qualification': False,
        'V7_authorized': False,
        'next_p0': 'ENGINEER_GENERIC_SUBJECT_VM_SCHEMA_FACTORIZED_INPUT_ADDRESS_MUTATION_SAMPLER_DEFAULT_OFF',
    }

    body = {
        'schema': SCHEMA,
        'evidence_class': 'SOURCE_ARCHITECTURE_MECHANISM_ADMISSION',
        'simulation_runs': 0,
        'simulation_step_calls': 0,
        'fresh_scientific_runs': 0,
        'source_identity': {
            rel: file_sha256(PROJECT / rel)
            for rel in (
                'src/se/subject_vm/ports.py',
                'src/se/subject_vm/storage.py',
                'src/se/subject_vm/lifecycle.py',
                'src/se/subject_vm/recombination.py',
                'src/se/subject_vm/config.py',
                'docs/迭代/v0.554_generic_subject_vm_schema_factorized_input_address_sampler机械预检.md',
                'studies/cognition_subject_vm_schema_factorized_input_address_sampler_preflight_v1/preflight.json',
            )
        },
        'input_leaf_count': current_leaf_count,
        'normalized_extension_impossibility': normalized_extension_impossibility,
        'production_ownership': production_ownership,
        'schema_tree_structural_prior': structural_prior,
        'alternatives': alternatives,
        'engineering_contract': engineering_contract,
        'decision': decision,
    }
    body['canonical_sha256'] = canonical_sha256(body)
    return body


def main() -> None:
    value = build_review()
    target = STUDY / 'review.json'
    target.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + '\n')
    print(json.dumps({'canonical_sha256': value['canonical_sha256'], 'classification': value['decision']['classification']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
