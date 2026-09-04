from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
RESULT_ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/cognition_entity_targeted_movement_target_reference_binding_currentness_diagnostic_v1')
SEEDS = tuple(range(422101, 422133))
SOURCE_COUNT = 32
INITIAL_LINEAGES_PER_SOURCE = 24
LOGGED_HORIZON = 1000
DIAGNOSTIC_HORIZON = 1024
ECOLOGICAL_OWNER_PROBABILITY = 0.01
GENERIC_FIELD_PROBABILITY = 0.65
INPUT_CHOICES_WITH_DISABLED = 463
TRACE_CHOICES_WITH_DISABLED = 25
EXTERNAL_SLOT_COUNT = 4
SCHEMA = 'se-cognition-entity-targeted-movement-unassisted-ecological-topology-supply-budget-review-v1'


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def canonical_sha256(value: Any) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()
    return hashlib.sha256(payload).hexdigest()


def _source_record(seed: int) -> dict[str, Any]:
    path = RESULT_ROOT / f'seed_{seed}' / 'common_source' / 'evolution_progress.jsonl'
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    ticks = [int(row['tick']) for row in rows]
    if ticks != [500, 1000]:
        raise RuntimeError(f'unexpected progress ticks for {seed}: {ticks}')
    births = sum(int(row['births_window']) for row in rows)
    return {
        'seed': seed,
        'progress_file_sha256': sha256_file(path),
        'logged_ticks': ticks,
        'accepted_births_through_tick1000': births,
    }


def build_review() -> dict[str, Any]:
    sources = [_source_record(seed) for seed in SEEDS]
    births = [int(row['accepted_births_through_tick1000']) for row in sources]
    total = sum(births)
    base, remainder = divmod(total, SOURCE_COUNT)
    balanced = [base + (1 if i < remainder else 0) for i in range(SOURCE_COUNT)]
    lineage_schedule = []
    for opportunities in balanced:
        per_lineage_base, per_lineage_remainder = divmod(opportunities, INITIAL_LINEAGES_PER_SOURCE)
        lineage_schedule.append({
            'source_opportunities': opportunities,
            'lineage_base_opportunities': per_lineage_base,
            'lineages_with_one_extra_opportunity': per_lineage_remainder,
            'maximum_opportunities_per_lineage': per_lineage_base + (1 if per_lineage_remainder else 0),
        })

    p_external_input = ECOLOGICAL_OWNER_PROBABILITY * GENERIC_FIELD_PROBABILITY * EXTERNAL_SLOT_COUNT / INPUT_CHOICES_WITH_DISABLED
    p_external_trace = ECOLOGICAL_OWNER_PROBABILITY * GENERIC_FIELD_PROBABILITY * EXTERNAL_SLOT_COUNT / TRACE_CHOICES_WITH_DISABLED
    p_direct = (
        ECOLOGICAL_OWNER_PROBABILITY
        * GENERIC_FIELD_PROBABILITY
        * GENERIC_FIELD_PROBABILITY
        * EXTERNAL_SLOT_COUNT
        / (INPUT_CHOICES_WITH_DISABLED * TRACE_CHOICES_WITH_DISABLED)
    )
    review: dict[str, Any] = {
        'schema': SCHEMA,
        'evidence_class': 'SOURCE_FIRST_BUDGET_IDENTIFIABILITY_REVIEW',
        'simulation_runs': 0,
        'simulation_step_calls': 0,
        'fresh_scientific_runs': 0,
        'fresh_identity_family_selected': False,
        'source_authority': {
            'frozen_family': '422xxx',
            'seeds': list(SEEDS),
            'source_count': SOURCE_COUNT,
            'diagnostic_horizon_steps': DIAGNOSTIC_HORIZON,
            'accepted_birth_log_horizon_steps': LOGGED_HORIZON,
            'unlogged_tail_steps_per_source': DIAGNOSTIC_HORIZON - LOGGED_HORIZON,
            'unlogged_tail_births_inferred': False,
            'sources': sources,
            'accepted_births_through_tick1000_total': total,
            'accepted_births_through_tick1000_min': min(births),
            'accepted_births_through_tick1000_max': max(births),
            'accepted_births_through_tick1000_mean': total / SOURCE_COUNT,
            'accepted_births_through_tick1000_sorted': sorted(births),
        },
        'candidate_realistic_neutral_schedule': {
            'budget_authority': 'frozen422 aggregate accepted births through exactly logged tick1000 only',
            'total_birth_opportunities': total,
            'source_balanced_opportunities': balanced,
            'source_budget_base': base,
            'source_budget_remainder': remainder,
            'initial_empty_lineages_per_source': INITIAL_LINEAGES_PER_SOURCE,
            'total_initial_empty_lineages': INITIAL_LINEAGES_PER_SOURCE * SOURCE_COUNT,
            'round_robin_child_replaces_parent_within_lineage': True,
            'lineage_schedule': lineage_schedule,
            'selection_or_world_demography_replayed': False,
        },
        'ecological_profile': {
            'owner_probability': ECOLOGICAL_OWNER_PROBABILITY,
            'generic_field_probability': GENERIC_FIELD_PROBABILITY,
            'nglk_enabled': False,
            'founder_graph': 'production-empty-template',
            'fixed_or_random_scaffold_allowed': False,
            'input_choices_including_disabled': INPUT_CHOICES_WITH_DISABLED,
            'trace_choices_including_disabled': TRACE_CHOICES_WITH_DISABLED,
            'external_slot_count': EXTERNAL_SLOT_COUNT,
        },
        'optimistic_identifiability_ceiling': {
            'assumption': 'every birth already has an eligible expressed host; therefore these are optimistic ceilings for the true empty-founder NGLK-off baseline',
            'expected_topology_owner_mutated_births': total * ECOLOGICAL_OWNER_PROBABILITY,
            'expected_node_expression_field_hits': total * ECOLOGICAL_OWNER_PROBABILITY * GENERIC_FIELD_PROBABILITY,
            'external_current_input_per_birth': p_external_input,
            'external_current_input_one_in': 1.0 / p_external_input,
            'external_current_input_expected_hits': total * p_external_input,
            'external_current_input_probability_at_least_one': 1.0 - (1.0 - p_external_input) ** total,
            'external_entity_trace_per_birth': p_external_trace,
            'external_entity_trace_expected_hits': total * p_external_trace,
            'direct_same_host_matching_per_birth': p_direct,
            'direct_same_host_matching_one_in': 1.0 / p_direct,
            'direct_same_host_matching_expected_hits': total * p_direct,
            'direct_same_host_matching_probability_at_least_one': 1.0 - (1.0 - p_direct) ** total,
        },
        'decision': {
            'fresh_ecological_supply_preregistration_authorized': False,
            'reason': 'At the frozen ordinary-world opportunity mass, even the optimistic every-birth-has-host ceiling gives <0.1 expected external-current input hits and <0.003 expected direct matching hits; a fresh panel would mainly re-observe predictable sparsity while consuming identities. Generic genesis health is already qualified by v0.551.',
            'million_birth_inverse_motif_budget_authorized': False,
            'standing_rate_rescue_authorized': False,
            'rate_tuning_authorized': False,
            'task_specific_address_mutation_authorized': False,
            'next_p0': 'REVIEW_GENERIC_SUBJECT_VM_INPUT_ADDRESS_ENCODING_EVOLVABILITY_SEARCH_GEOMETRY_SOURCE_FIRST',
            'selection_qualification': False,
            'V7_authorized': False,
        },
    }
    review['canonical_sha256'] = canonical_sha256(review)
    return review


def main() -> None:
    review = build_review()
    (STUDY / 'review.json').write_text(json.dumps(review, indent=2, sort_keys=True, ensure_ascii=False) + '\n')
    print(json.dumps({'canonical_sha256': review['canonical_sha256'], 'births': review['source_authority']['accepted_births_through_tick1000_total']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
