from __future__ import annotations

import hashlib
import json
from math import ceil
from pathlib import Path
from statistics import median
from typing import Any
import sys

ROOT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
RAW_409 = Path('/home/unkloser/projects/SubjectEvolution-results/heredity_local_reproduction_acceptance_cooccurrence_funnel_v1')
sys.path.insert(0, str(ROOT / 'src'))

from se.cfg import REPRODUCTION_TRANSACTION_LOCAL_RECIPROCAL_JOINT_SCHEMA
from se.runtime.reproduction_pairing import _edge_key

PARENT_ENGINEERING_COMMIT = '9a266ac5d1258371c293d12958ba55d19ef589bd'
PARENT_FULL_FINGERPRINT = 'd9e1c3d459aa32b173b42547207f2d14cf59ae15f9cd78fc22444de6d7952a5b'
PARENT_FULL_REPORT_SHA256 = '648aa769a3f9ad943efa829fb9d66bf137a5e1ffbed327a643b9852a91fae339'
PARENT_ADMISSION_REVIEW = ROOT / 'studies/heredity_joint_reproduction_transaction_admission_v1/review.json'
EXPECTED_PARENT_ADMISSION_FILE_SHA256 = '789f817560a29ccf7f60d9ea0e24392d97b05ccdd53137b90dcd1edaa3af6ad7'
RESULT_409 = ROOT / 'studies/heredity_local_reproduction_acceptance_cooccurrence_funnel_v1/result_summary.json'
EXPECTED_409_RESULT_FILE_SHA256 = '66a43ddd02afccd060257bead11064dbf69c440c021521474ebdcbe340b9dd09'
EXPECTED_409_EXECUTION_FILE_SHA256 = '9ec37a43dff5a343d34ff82354add0bd5391d469f5bb437e5d2c4b232da802aa'
EXPECTED_409_ASSESSMENT_FILE_SHA256 = '3ecf051f8e783db26a26ef76b7c0f0742fe8f659b03abd154bf1bcb3808235f1'
EXPECTED_409_SEED_RESULT_SET_SHA256 = 'fe1ef21be23d74c19af4153b415ed0a93f852760dad325d412fe3009023e793b'
CLASSIFICATION = 'COMMON_PREHISTORY_FIRST_EFFECTIVE_JOINT_EVENT_ACTING_PARENT_DESCENDANT_ANCESTRY_PREREGISTRATION_ADMITTED'
NEXT = 'PREREGISTER_FRESH_LOCAL_RECIPROCAL_JOINT_REPRODUCTION_DESCENDANT_ANCESTRY_FITNESS_PANEL'

SOURCE_SHA256 = {
    'configs/mvp_small.json': '89bba7e45ab9d33390aa5e38f795282b2fcce60ec06c7d3b157b10b606e236a0',
    'studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py': 'ee9843e8b19ab3e0a28a9e82edc5cb68b8e5a409f0d0310496b0ce3c39fe4b20',
    'src/se/cfg.py': '3a876a4492365e5241a445ea88e0e88d3d40ec31a388160d26b2a33bed8daabd',
    'src/se/config_identity.py': '5f77c2814e3d7b51dba961dd43e9e2bb4ff9dec0f53983bdaba1be60a5a11e97',
    'src/se/execution.py': '6e2dff1a697efefa44ed94b04f8a322bd63d67ad833fec26ecf6e3f9715d652c',
    'src/se/runtime/reproduction_transaction.py': '5b6321db9946c22b3aebc520d4d9ae5c2b5ecb3de6ceadc6054b16222012e464',
    'src/se/runtime/reproduction_pairing.py': 'b8fbc1d6d19d945c51de244a9e8b6b9f8fac23058bcd9ff7bfb4023f4b470300',
    'src/se/runtime/birth_ancestry.py': '1eba5ed8c287f292c23cb2184247176da4c791bfc4624063cdcb51f644ef9103',
    'src/se/runtime/state.py': 'd1b9ebeabef221d980f7f32ecd6539db7fb073f8d20430494eed9cdf7694c190',
    'src/se/evolution/progress.py': '1d0529df18fb646ec956b63d1370b54089ba77e922a2bcbcc634b65ac052a95d',
}
SOURCE_TOKENS = {
    'src/se/execution.py': (
        'order_reproduction_candidates(',
        'transaction_schema = self.cfg.entities.reproduction_transaction_schema',
        'plan_joint_reproduction_birth_requests(',
    ),
    'src/se/runtime/reproduction_transaction.py': (
        'def plan_joint_reproduction_birth_requests(',
        'accepted_events = events[:free_slots]',
        'resolutions.energy_cost[a_source] = np.float32(0.5 * float(costs[0]))',
        'resolutions.energy_cost[b_source] = np.float32(0.5 * float(costs[1]))',
        'compatibility_carrier_entity_ids=np.asarray(joint_carriers, dtype=np.uint64)',
    ),
    'src/se/runtime/birth_ancestry.py': (
        'def materialize_birth_ancestry_events(',
        'parent_count[recombinant_rows] = np.uint8(2)',
    ),
    'src/se/config_identity.py': (
        'reproduction_transaction_schema',
        '== "independent-birth-v1"',
    ),
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8')
    ).hexdigest()


def source_audit() -> dict[str, Any]:
    rows: dict[str, Any] = {}
    for relative, expected in SOURCE_SHA256.items():
        path = ROOT / relative
        actual = sha256_file(path)
        if actual != expected:
            raise AssertionError(f'source identity drift: {relative}: {actual} != {expected}')
        text = path.read_text(encoding='utf-8')
        missing = [token for token in SOURCE_TOKENS.get(relative, ()) if token not in text]
        if missing:
            raise AssertionError(f'source token drift: {relative}: {missing}')
        rows[relative] = {'sha256': actual, 'missing_tokens': missing}
    if sha256_file(PARENT_ADMISSION_REVIEW) != EXPECTED_PARENT_ADMISSION_FILE_SHA256:
        raise AssertionError('v0.489 parent admission review drift')
    if sha256_file(RESULT_409) != EXPECTED_409_RESULT_FILE_SHA256:
        raise AssertionError('409 tracked result summary drift')
    if sha256_file(RAW_409 / 'execution.json') != EXPECTED_409_EXECUTION_FILE_SHA256:
        raise AssertionError('409 execution manifest drift')
    if sha256_file(RAW_409 / 'assessment.json') != EXPECTED_409_ASSESSMENT_FILE_SHA256:
        raise AssertionError('409 assessment drift')
    return rows


def _seed_result_identity() -> tuple[list[dict[str, Any]], str]:
    rows: list[dict[str, Any]] = []
    for path in sorted(RAW_409.glob('seed_409*/seed_result.json')):
        payload = json.loads(path.read_text(encoding='utf-8'))
        rows.append({
            'seed': int(payload['seed']),
            'file_sha256': sha256_file(path),
            'record_sha256': str(payload['record_sha256']),
        })
    digest = canonical_sha256(rows)
    if len(rows) != 32 or digest != EXPECTED_409_SEED_RESULT_SET_SHA256:
        raise AssertionError(f'409 seed-result set drift: count={len(rows)} sha={digest}')
    return rows, digest


def reconstruct_409_joint_effective_exposure_prior() -> dict[str, Any]:
    identities, identity_sha = _seed_result_identity()
    seed_rows: list[dict[str, Any]] = []
    all_accepted: list[dict[str, Any]] = []
    total_matched = 0
    for identity in identities:
        seed = int(identity['seed'])
        path = RAW_409 / f'seed_{seed}' / 'seed_result.json'
        payload = json.loads(path.read_text(encoding='utf-8'))
        by_tick: dict[int, dict[str, Any]] = {}
        for row in payload['both_final_intent_pair_details']:
            if not all(bool(x) for x in row['candidate_flags']):
                continue
            ranks = row['production_capacity_ranks_zero_based']
            if any(value is None for value in ranks):
                continue
            tick = int(row['tick'])
            rec = by_tick.setdefault(tick, {
                'edges': {}, 'rank': {},
                'free_slot_count': int(row['free_slot_count']),
                'candidate_count': int(row['candidate_count']),
            })
            a, b = (int(x) for x in row['endpoint_entity_ids'])
            ra, rb = (int(x) for x in ranks)
            rec['rank'][a] = ra
            rec['rank'][b] = rb
            rec['edges'][tuple(sorted((a, b)))] = row
        accepted: list[dict[str, Any]] = []
        matched_count = 0
        for tick, rec in sorted(by_tick.items()):
            edges = []
            for (a, b), row in rec['edges'].items():
                edges.append((
                    _edge_key(seed, tick, a, b, namespace=REPRODUCTION_TRANSACTION_LOCAL_RECIPROCAL_JOINT_SCHEMA),
                    a, b, row,
                ))
            used: set[int] = set()
            matched: list[tuple[int, int, dict[str, Any]]] = []
            for _, a, b, row in sorted(edges):
                if a in used or b in used:
                    continue
                used.update((a, b))
                matched.append((a, b, row))
            matched_count += len(matched)
            deleted_ranks: set[int] = set()
            pair_by_leader_rank: dict[int, tuple[int, int, dict[str, Any]]] = {}
            for a, b, row in matched:
                ra, rb = int(rec['rank'][a]), int(rec['rank'][b])
                leader, late = (a, b) if ra < rb else (b, a)
                deleted_ranks.add(int(rec['rank'][late]))
                pair_by_leader_rank[int(rec['rank'][leader])] = (a, b, row)
            event_ranks = [rank for rank in range(int(rec['candidate_count'])) if rank not in deleted_ranks]
            accepted_event_ranks = set(event_ranks[: int(rec['free_slot_count'])])
            for leader_rank, (a, b, row) in pair_by_leader_rank.items():
                if leader_rank not in accepted_event_ranks:
                    continue
                item = {
                    'seed': seed,
                    'tick': tick,
                    'parent_entity_ids': sorted((a, b)),
                    'leader_capacity_rank_zero_based': leader_rank,
                    'free_slot_count': int(rec['free_slot_count']),
                    'candidate_count': int(rec['candidate_count']),
                    'body_differing_locus_count': int(row['body_differing_locus_count']),
                    'subject_vm_structural_differing_element_count': int(row['subject_vm_structural_differing_element_count']),
                    'same_legacy_lineage_descriptive': bool(row['same_legacy_lineage_descriptive']),
                }
                accepted.append(item)
                all_accepted.append(item)
        total_matched += matched_count
        first = min(accepted, key=lambda x: x['tick']) if accepted else None
        seed_rows.append({
            'seed': seed,
            'effective_joint_event_count': len(accepted),
            'first_effective_joint_event': first,
        })
    exposed = [row for row in seed_rows if row['effective_joint_event_count'] > 0]
    ticks = [int(row['first_effective_joint_event']['tick']) for row in exposed]
    body = [int(row['body_differing_locus_count']) for row in all_accepted]
    svm = [int(row['subject_vm_structural_differing_element_count']) for row in all_accepted]
    first_body = [int(row['first_effective_joint_event']['body_differing_locus_count']) for row in exposed]
    first_svm = [int(row['first_effective_joint_event']['subject_vm_structural_differing_element_count']) for row in exposed]
    result = {
        'seed_result_set_sha256': identity_sha,
        'source_count': len(seed_rows),
        'effective_exposure_source_count': len(exposed),
        'matched_joint_pair_count_before_event_capacity': total_matched,
        'accepted_joint_event_count': len(all_accepted),
        'first_effective_exposure_tick': {
            'min': min(ticks), 'median': float(median(ticks)), 'max': max(ticks),
        },
        'first_effective_parent_contrast': {
            'body_nonzero_sources': sum(value > 0 for value in first_body),
            'subject_vm_structural_nonzero_sources': sum(value > 0 for value in first_svm),
        },
        'accepted_event_parent_contrast': {
            'body_nonzero_events': sum(value > 0 for value in body),
            'body_event_count': len(body),
            'body_median_differing_loci': float(median(body)),
            'subject_vm_structural_nonzero_events': sum(value > 0 for value in svm),
            'subject_vm_structural_event_count': len(svm),
            'subject_vm_structural_median_differing_elements': float(median(svm)),
        },
        'seed_rows': seed_rows,
        'interpretation': (
            'Existing 409 raw predicts effective joint exposure is common under the frozen natural context, '
            'but SubjectVM structural contrast among accepted joint events remains sparse. This is prior design evidence only: '
            'future pairing may not select or skip events by lineage/genotype/contrast.'
        ),
    }
    expected = (30, 71, 33, 144.5, 989, 61, 3)
    observed = (
        result['effective_exposure_source_count'], result['accepted_joint_event_count'],
        result['first_effective_exposure_tick']['min'], result['first_effective_exposure_tick']['median'],
        result['first_effective_exposure_tick']['max'],
        result['accepted_event_parent_contrast']['body_nonzero_events'],
        result['accepted_event_parent_contrast']['subject_vm_structural_nonzero_events'],
    )
    if observed != expected:
        raise AssertionError(f'409 joint-exposure reconstruction drift: {observed} != {expected}')
    return result


def build_blueprint() -> dict[str, Any]:
    blueprint: dict[str, Any] = {
        'schema': 'subjectevolution-local-reciprocal-joint-reproduction-activation-prereg-blueprint-v1',
        'evidence_class': 'PREREGISTRATION_BLUEPRINT_NOT_EXECUTABLE_TARGET',
        'parent_engineering_commit': PARENT_ENGINEERING_COMMIT,
        'runtime_version': '0.277.0',
        'baseline_context': {
            'config': 'configs/mvp_small.json',
            'world_override': {'initial_entities': 24, 'max_entities': 64},
            'grid': [64, 64], 'periodic': True,
            'subject_vm_source': 'studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py',
            'thought_event_capacity_per_subject': 64,
            'thought_event_retention_ticks': 48,
            'standing_graph_bootstrap_same_both_arms': True,
            'environment_or_density_retuning': False,
        },
        'source_panel': {
            'fresh_source_count': 32,
            'exact_seeds_frozen_only_in_next_preregistration': True,
            'outcome_independent_freshness_audit_required': True,
            'replacement_after_no_exposure': False,
            'adaptive_extension': False,
            'run_until_k_exposures': False,
        },
        'common_prehistory_contract': {
            'runtime_transaction_schema': 'independent-birth-v1',
            'runtime_genetic_exchange_schema': 'disabled',
            'exposure_window_steps': 1024,
            'one_shared_independent_prehistory_per_source': True,
            'observer_captures_exact_production_valid_candidate_order': True,
            'prospective_joint_plan_function': 'se.runtime.reproduction_transaction.plan_joint_reproduction_birth_requests',
            'prospective_joint_schema': 'local-reciprocal-joint-birth-v1',
            'prospective_resolutions_are_scratch_only': True,
            'observer_returns_original_independent_runtime_plan': True,
            'effective_exposure_definition': 'prospective joint plan contains at least one accepted two-participant joint event',
            'pair_formed_but_no_joint_event_accepted_is_not_effective_exposure': True,
            'no_effective_exposure_scout_requires_causal_resolution_and_accepted-birth parity': True,
            'tick_start_checkpoint_saved_before_scout_step': True,
            'no_effective_exposure_scout_step_becomes_next_common_state': True,
            'first_effective_exposure_scout_step_discarded_before_branching': True,
            'no_exposure_by_1024_is_structural_zero_effective_treatment': True,
        },
        'branch_contract': {
            'arms': ['independent-birth-v1', 'local-reciprocal-joint-birth-v1'],
            'only_scientific_config_difference': 'entities.reproduction_transaction_schema',
            'runtime_genetic_exchange_schema_both_arms': 'disabled',
            'same_tick_start_checkpoint': True,
            'landmark_step_reexecuted_in_both_arms': True,
            'post_landmark_followup_steps_excluding_landmark': 1024,
            'pre_resolver_snapshot_and_policy_intents_exact': True,
            'valid_reproduce_candidate_set_and_order_exact_before_transaction': True,
            'disabled_landmark_replay_exact_to_discarded_scout': True,
            'enabled_landmark_joint_plan_exact_to_prospective_scratch_plan': True,
            'physical_birth_allocation_exact_between_arms_required': False,
            'birth_count_exact_between_arms_required': False,
            'acting_success_and_energy_cost_exact_between_arms_required': False,
            'compatibility_carrier_exact_between_arms_required': False,
            'reason_differences_allowed': 'These fields are part of the admitted joint transaction treatment itself.',
            'observer_may_not_write_runtime': True,
            'worker_count_scientific_identity': False,
        },
        'landmark_parent_cohort_contract': {
            'cohort_members': 'all distinct acting parent identities in every accepted joint event on the first effective exposure tick',
            'cohort_is_defined_at_tick_start_before_treatment': True,
            'do_not_choose_one_event_if_multiple_are_accepted_same_tick': True,
            'do_not_filter_by_lineage_body_or_subject_vm_contrast': True,
            'minimum_participant_count': 2,
            'each_landmark_participant_ancestry_credit': 1.0,
            'all_other_entities_credit_at_landmark': 0.0,
            'normalize_by_landmark_participant_count': True,
            'exclude_original_landmark_parent_entity_ids_from_final_descendant_mass': True,
        },
        'ancestry_observer_contract': {
            'runtime_history_owner_added': False,
            'materializer': 'se.runtime.birth_ancestry.materialize_birth_ancestry_events',
            'same_materializer_both_arms': True,
            'legacy_lineage_id_used_for_primary': False,
            'single_parent_rule': 'child_credit = parent_credit',
            'two_parent_rule': 'child_credit = 0.5 * parent_a_credit + 0.5 * parent_b_credit',
            'credit_map_study_local': True,
            'dead_parent_credit_retained_for_audit_only': True,
        },
        'estimands': {
            'primary_conditional_causal': {
                'name': 'final_living_descendant_ancestry_mass_per_landmark_acting_parent',
                'delta': 'joint - independent',
                'endpoint': 'after landmark step plus 1024 additional steps',
                'definition': (
                    'Sum landmark-parent genetic ancestry credit over alive entities excluding the original landmark parent entity IDs, '
                    'then divide by the number of landmark acting parents.'
                ),
                'interprets_full_joint_transaction': True,
                'does_not_isolate_recombination_from_capacity_cost_or_carrier': True,
                'designer_reward': False,
            },
            'secondary_descendant_birth_mediation': {
                'name': 'cumulative_ancestry_weighted_descendant_birth_mass_per_landmark_acting_parent',
                'delta': 'joint - independent',
                'landmark_births_included': True,
            },
            'secondary_all_source_itt': {
                'fields': ['cumulative_births_per_initial', 'final_alive', 'reproduction_accepted_participant_count', 'ordinary_deaths'],
                'unexposed_source_delta': 0.0,
                'qualification_gate': False,
            },
            'descriptive_treatment_mediation': [
                'first_effective_exposure_tick', 'accepted_joint_event_count_at_landmark', 'landmark_participant_count',
                'landmark_parent_BODY_differing_loci', 'landmark_parent_SubjectVM_structural_differing_elements',
                'same_legacy_lineage_descriptive_only', 'landmark_birth_count_by_arm',
                'landmark_successful_reproduction_participant_count_by_arm', 'landmark_energy_and_fertility_debit_by_arm',
                'ancestry_mass_at_post_landmark_steps_256_512_1024', 'subsequent_joint_birth_count_enabled_arm',
            ],
        },
        'support_and_direction_contract': {
            'minimum_effective_exposure_sources': 8,
            'insufficient_support_status': 'INSUFFICIENT_EFFECTIVE_JOINT_EXPOSURE_SUPPORT_NO_EFFECT_SIGN_CLAIM',
            'direction_evaluated_only_if_support_floor_met': True,
            'positive_source_fraction_required': 0.75,
            'required_positive_source_count_formula': 'ceil(0.75 * effective_exposure_source_count)',
            'positive_median_primary_delta_required': True,
            'effect_size_floor': None,
            'precedent': 'Reuse the existing replicated direction convention (6/8 positive plus positive median; no result-tuned effect floor).',
            'positive_status': 'DEVELOPMENT_GRADE_POSITIVE_JOINT_PARENT_DESCENDANT_ANCESTRY_EFFECT',
            'nonpositive_status': 'COMMON_EXPOSURE_SUPPORTED_POSITIVE_JOINT_PARENT_DESCENDANT_ANCESTRY_EFFECT_NOT_QUALIFIED',
            'selection_qualification': False,
            'V7_authorized': False,
        },
        'validity_and_stop_contract': {
            'initial_checkpoint_semantic_state_exact': True,
            'pre_resolver_snapshot_and_intents_exact_at_landmark': True,
            'disabled_landmark_replay_exact': True,
            'prospective_vs_enabled_joint_plan_exact': True,
            'malformed_participant_or_ancestry_identity': 'FAIL_CLOSED',
            'runtime_exception_or_partial_source': 'HALT_PANEL_NO_AUTOMATIC_RERUN',
            'no_seed_replacement': True,
            'no_window_extension': True,
            'no_run_until_k': True,
            'no_population_proposal_movement_mutation_radius_density_retuning': True,
            'no_lineage_genotype_fitness_mate_selection': True,
            'no_old_post_acceptance_exchange': True,
            'scientific_assessment_independent_raw_only': True,
        },
        'maximum_execution_budget': {
            'common_prehistory_steps': 32 * 1024,
            'branch_steps_if_all_sources_exposed': 32 * 2 * (1 + 1024),
            'maximum_total_world_steps': 32 * 1024 + 32 * 2 * (1 + 1024),
            'simulation_runs_in_this_review': 0,
        },
        'claim_boundary': (
            'A future fresh panel may qualify only a development-grade causal effect of the full default-off joint reproduction transaction '
            'on the realized living descendant genetic contribution of a prospectively defined acting-parent cohort. A positive result does not '
            'separate recombination, event-capacity grouping, contribution-weighted settlement, or carrier placement; it does not establish generic '
            'sexual reproduction superiority, alter ecology/mate semantics, or qualify Selection/V7.'
        ),
    }
    blueprint['example_required_positive_counts'] = {str(n): ceil(0.75 * n) for n in (8, 12, 16, 24, 30, 32)}
    blueprint['canonical_sha256'] = canonical_sha256(blueprint)
    return blueprint


def build_review() -> dict[str, Any]:
    audit = source_audit()
    prior = reconstruct_409_joint_effective_exposure_prior()
    review: dict[str, Any] = {
        'schema': 'subjectevolution-local-reciprocal-joint-reproduction-scientific-activation-estimand-review-v1',
        'evidence_class': 'SOURCE_FIRST_SCIENTIFIC_ACTIVATION_REVIEW',
        'simulation_runs': 0, 'simulation_step_calls': 0, 'fresh_supply_runs': 0, 'runtime_changes': 0,
        'parent_engineering': {
            'commit': PARENT_ENGINEERING_COMMIT,
            'runtime_version': '0.277.0',
            'full_source_fingerprint': PARENT_FULL_FINGERPRINT,
            'full_report_sha256': PARENT_FULL_REPORT_SHA256,
            'default_transaction_schema': 'independent-birth-v1',
            'enabled_transaction_schema': 'local-reciprocal-joint-birth-v1',
            'scientific_activation_in_parent': False,
        },
        'source_audit': audit,
        'frozen_409_joint_effective_exposure_prior': prior,
        'design_comparison': [
            {
                'id': 'reuse-v0.476-newborn-physical-parity-contract', 'decision': 'REJECT',
                'reason': 'Joint mode intentionally changes event-capacity grouping, acting success/cost, birth count in some states and compatibility carrier; requiring physical birth allocation parity would delete the treatment.'
            },
            {
                'id': 'tick0-enabled-vs-disabled-all-seed-only', 'decision': 'ADMIT_SECONDARY_NOT_PRIMARY',
                'reason': 'Unbiased policy ITT, but it cannot isolate the first effective joint transaction from later compounded divergence and gives no matched pre-treatment parent cohort.'
            },
            {
                'id': 'posthoc-select-cross-lineage-or-structurally-different-joint-events', 'decision': 'REJECT',
                'reason': 'Lineage/genotype/SubjectVM contrast may be recorded only after production pairing; using it to skip earlier effective joint events would condition the treatment definition on observer labels and no longer estimate the production mechanism.'
            },
            {
                'id': 'common-independent-prehistory-first-effective-joint-event-parent-cohort-branch', 'decision': 'ADMIT_PREREGISTRATION',
                'reason': 'Before the first accepted joint event, the common trajectory uses canonical independent runtime while a scratch production planner prospectively detects the first causal divergence. The acting parents already exist identically in both arms at tick-start, so descendant genetic contribution can be compared even when landmark births/carrier/success differ by treatment.'
            },
        ],
        'measurement_decisions': {
            'newborn_row_cohort_primary': 'REJECT_FOR_JOINT_TRANSACTION',
            'pre_treatment_acting_parent_cohort': 'ADMIT_PRIMARY_COHORT',
            'legacy_lineage_as_ancestry': 'REJECT',
            'physical_compatibility_carrier_as_complete_parent_credit': 'REJECT',
            'study_local_recursive_birth_ancestry': 'ADMIT',
            'final_living_descendant_ancestry_mass_per_acting_parent': 'ADMIT_PRIMARY',
            'ordinary_birth_alive_participant_metrics': 'ADMIT_SECONDARY_ITT_ONLY',
            'parent_BODY_SubjectVM_contrast': 'DESCRIPTIVE_MEDIATION_ONLY_NOT_SELECTOR',
        },
        'decision': {
            'classification': CLASSIFICATION,
            'preregistration_admitted': True,
            'scientific_activation_executed': False,
            'selection_qualification': False,
            'V7_authorized': False,
            'next_component': NEXT,
        },
        'preregistration_blueprint': build_blueprint(),
    }
    review['review_canonical_sha256'] = canonical_sha256(review)
    return review


def main() -> None:
    review = build_review()
    blueprint = review['preregistration_blueprint']
    (STUDY / 'review.json').write_text(json.dumps(review, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (STUDY / 'preregistration_blueprint.json').write_text(json.dumps(blueprint, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({
        'classification': review['decision']['classification'],
        'review_canonical_sha256': review['review_canonical_sha256'],
        'review_file_sha256': sha256_file(STUDY / 'review.json'),
        'blueprint_canonical_sha256': blueprint['canonical_sha256'],
        'blueprint_file_sha256': sha256_file(STUDY / 'preregistration_blueprint.json'),
        'next_component': NEXT,
        'simulation_runs': 0,
    }, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
