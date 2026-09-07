from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
OUT = HERE / 'review.json'
V797 = PROJECT / 'studies/cognition_subject_vm_post86d_formation_drive_retention_observer_preflight_v1/preflight.json'
V551 = PROJECT / 'studies/cognition_entity_targeted_movement_unassisted_unified_topology_genesis_preflight_v1/preflight.json'
EXPECTED_V797 = 'b995afad00dc93d5a4c6374724d0c2d056877e3641408c8f9adb4994dbbce6a3'
EXPECTED_V551 = 'c5790f79968d1840be7363c1d91d76b5097b2bffaddafb788e3337767427dd96'
NEXT = 'PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_LOW_RATE_NEUTRAL_BIRTH_SUPPLY_GRID'
CLASSIFICATION = (
    'FIXED_LOW_RATE_NEUTRAL_BIRTH_GRID_SELECTED_ANALYTIC_ONLY_INSUFFICIENT_'
    'ECOLOGY_PREMATURE_HIGH_RATE_STANDING_CONTROL_ONLY'
)


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    ).hexdigest()


def _verify(value: dict[str, Any], expected: str, label: str) -> None:
    if value.get('canonical_sha256') != expected:
        raise RuntimeError(f'{label} canonical drift')
    body = dict(value)
    body.pop('canonical_sha256', None)
    if canonical_sha256(body) != expected:
        raise RuntimeError(f'{label} canonical body drift')


def _binomial_ge2(generations: int, p: float) -> float:
    return 1.0 - (1.0 - p) ** generations - generations * p * (1.0 - p) ** (generations - 1)


def build_review() -> dict[str, Any]:
    v797 = json.loads(V797.read_text())
    v551 = json.loads(V551.read_text())
    _verify(v797, EXPECTED_V797, 'v0.797')
    _verify(v551, EXPECTED_V551, 'v0.551')

    p = 0.01
    lineages = 1024
    generations = 16
    births = lineages * generations
    expected_hits = births * p
    expected_ge2 = lineages * _binomial_ge2(generations, p)

    obs = v797['observed']['observer']
    acct = v797['observed']['topology_evolution_accounting']
    source_facts = {
        'v0797_exact': v797['canonical_sha256'] == EXPECTED_V797,
        'v0551_exact': v551['canonical_sha256'] == EXPECTED_V551,
        'v0797_checkpoint_exact': bool(v797['source_facts']['checkpoint_exact_parity']),
        'v0797_all_birth_denominator': obs['birth_count'] == v797['observed']['total_births'] == 42,
        'v0797_zero_topology_mutated_births': int(acct['mutated_births']) == 0,
        'v0797_downstream_not_exposed': obs['formation_birth_count'] == 0 and int(acct['mutated_births']) == 0,
        'v0797_reproduction_opportunity_present': obs['reproduce_attempt_birth_count'] == 34 and obs['accepted_parent_birth_count'] == 8,
        'v0551_standing_owner_was_0_75': abs(float(v551['standing_source_health_owner_probability']) - 0.75) < 1e-12,
        'v0551_ecological_owner_0_01_not_executed': abs(float(v551['ecological_owner_probability_not_executed']) - 0.01) < 1e-12,
        'historical_high_rate_not_natural_prevalence_authority': 'ecological supply' in v551['claim_boundary'],
    }

    options = {
        'analytic_opportunity_only': {
            'simulation_runs': 0,
            'world_steps': 0,
            'runtime_birth_mutator_executed': False,
            'identifies_outer_owner_opportunity': True,
            'identifies_conditional_structural_formation': False,
            'identifies_ecological_retention': False,
            'cost_rank': 1,
            'decision': 'INSUFFICIENT_ALONE',
        },
        'fixed_low_rate_neutral_birth_grid': {
            'simulation_runs': 0,
            'world_steps': 0,
            'runtime_birth_mutator_executed': True,
            'production_owner_probability': p,
            'fixed_lineages': lineages,
            'fixed_generations': generations,
            'all_births': births,
            'expected_owner_hits_planning': expected_hits,
            'expected_lineages_ge2_owner_hits_planning': expected_ge2,
            'zero_owner_control': True,
            'same_identity_repeatability': True,
            'identifies_outer_owner_opportunity': True,
            'identifies_conditional_structural_formation': True,
            'identifies_neutral_multigeneration_accumulation': True,
            'identifies_ecological_retention': False,
            'cost_rank': 2,
            'decision': 'SELECT',
        },
        'ordinary_ecological_panel': {
            'simulation_runs': 'MULTI_SOURCE',
            'world_steps': 'HIGH',
            'runtime_birth_mutator_executed': True,
            'identifies_outer_owner_opportunity': True,
            'identifies_conditional_structural_formation': True,
            'identifies_ecological_retention': True,
            'confounds_supply_drive_survival_selection_before_supply_is_known': True,
            'cost_rank': 4,
            'decision': 'DEFER_UNTIL_GRID_SUPPLY_IS_KNOWN',
        },
        'historical_high_rate_standing_grid': {
            'simulation_runs': 0,
            'world_steps': 0,
            'runtime_birth_mutator_executed': True,
            'owner_probability': 0.75,
            'identifies_generic_mutator_can_create_structure': True,
            'identifies_production_low_rate_supply': False,
            'cost_rank': 0,
            'decision': 'EXISTING_CONTROL_ONLY_NOT_REUSE_AS_LOW_RATE_AUTHORITY',
        },
    }

    contracts = {
        'zero_simulation_review': True,
        'no_fresh_identity': True,
        'production_p_0_01_unchanged': True,
        'all_grid_identities_fixed_before_outcome': True,
        'all_birth_denominator_preserved': True,
        'mutation_hit_conditioning_may_be_reported_but_not_replace_unconditional_denominator': True,
        'zero_owner_control_required': True,
        'same_identity_repeatability_required': True,
        'no_high_rate_standing_prevalence_claim': True,
        'no_nglk': True,
        'no_genome_organization': True,
        'no_factorized_prior': True,
        'no_selection_treatment': True,
        'no_utility_fitness_v7': True,
        'no_shared_runtime_change': True,
    }

    review: dict[str, Any] = {
        'schema': 'se-cognition-subject-vm-post86d-fdr-information-value-review-v1',
        'classification': CLASSIFICATION,
        'source_facts': source_facts,
        'source_fact_passed': sum(map(bool, source_facts.values())),
        'source_fact_total': len(source_facts),
        'options': options,
        'selected_grid': {
            'lineages': lineages,
            'generations': generations,
            'births': births,
            'production_owner_probability': p,
            'expected_owner_hits_planning': expected_hits,
            'expected_lineages_ge2_owner_hits_planning': expected_ge2,
            'planning_values_are_not_outcomes_or_qualification_thresholds': True,
        },
        'review_contracts': contracts,
        'review_contract_passed': sum(map(bool, contracts.values())),
        'review_contract_total': len(contracts),
        'decision': {
            'next_p0': NEXT,
            'fresh_science_authorized': False,
            'ecological_panel_authorized': False,
            'selection_treatment_authorized': False,
            'new_mechanism_admitted': False,
        },
        'simulation_runs': 0,
        'simulation_step_calls': 0,
        'fresh_scientific_runs': 0,
        'shared_runtime_change': False,
    }
    review['canonical_sha256'] = canonical_sha256(review)
    return review


def main() -> None:
    value = build_review()
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + '\n')
    print(json.dumps({
        'facts': f"{value['source_fact_passed']}/{value['source_fact_total']}",
        'contracts': f"{value['review_contract_passed']}/{value['review_contract_total']}",
        'selected': value['decision']['next_p0'],
        'grid': value['selected_grid'],
        'canonical': value['canonical_sha256'],
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
