from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.checkpointing import read_checkpoint_bundle
from se.evolution.recombination import (
    FIXED_LOCUS_RECOMBINATION_SCHEMA,
    FixedLocusRecombinationConfig,
    recombine_entity_scalar_loci,
)
from se.policy import ParametricPolicy
from se.subject_vm.runtime import SubjectVMRuntime
from se.subject_vm.storage import SubjectVMStorage

ROOT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
RAW = Path('/home/unkloser/projects/SubjectEvolution-results/heredity_local_reciprocal_pairing_ancestry_fitness_v2')

EXPECTED = {
    'target': '4307f5788308897ba68eedd9311823f181b2a14caf4765a37397d9c300146a06',
    'execution': 'b4d5c277a6bf548fefaaa5e2082864dfcd5eb944e91168a675782a53c6151a4e',
    'assessment': '9addb3c0c925e628f9f2504f5986b8951390fa810865fc0c0fffc78a7269816b',
    'artifact_manifest': '97e6f86ec4465909ab1d27f5686fc8fece536f8c2d4967bb6aebb2a9e9683436',
    'result_summary': '0b3a51902538dc60b9c2d2a4f65719f7ac8b6016a50783eefb260a83a7a3ae1b',
}
SOURCES: dict[str, tuple[str, ...]] = {
    'src/se/runtime/reproduction_pairing.py': (
        'return replace(requests, genetic_parentage=parentage)',
        'for birth_request_index in (first_request, second_request):',
    ),
    'src/se/runtime/state.py': (
        'inherited_genotype = self.genotype[parents].copy()',
        'recombine_entity_scalar_loci(',
        'offspring_energy_endowment(',
    ),
    'src/se/subject_vm/storage.py': (
        'def structural_array_names(cls)',
        'return cls.node_structural_array_names() + cls.edge_structural_array_names()',
    ),
    'src/se/subject_vm/runtime.py': (
        'def inherit_births(',
        'def inherit_recombined_births(',
    ),
    'src/se/subject_vm/lifecycle.py': (
        'def mutate_birth_rows(',
        '``mutation_identity_seeds`` is used only by the E2 recombinant path',
    ),
    'src/se/evolution/recombination.py': (
        'def recombine_entity_scalar_loci(',
        'child[~from_second] = canonical[0][~from_second]',
        'child[from_second] = canonical[1][from_second]',
    ),
}


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def _assert_inputs() -> tuple[dict[str, Any], dict[str, Any]]:
    paths = {
        'target': ROOT / 'studies/heredity_local_reciprocal_pairing_ancestry_fitness_v2/target.json',
        'execution': RAW / 'execution.json',
        'assessment': RAW / 'assessment.json',
        'artifact_manifest': RAW / 'artifact_manifest.json',
        'result_summary': ROOT / 'studies/heredity_local_reciprocal_pairing_ancestry_fitness_v2/result_summary.json',
    }
    for key, path in paths.items():
        actual = _sha(path)
        if actual != EXPECTED[key]:
            raise AssertionError(f'{key} identity drift: {actual} != {EXPECTED[key]}')
    assessment = json.loads(paths['assessment'].read_text())
    summary = json.loads(paths['result_summary'].read_text())
    if assessment['assessment_sha256'] != '307faa8cb9cf7697eed7af7517261615c3fbc23c791da863d17d66843496b55c':
        raise AssertionError('assessment canonical identity drift')
    if summary['summary_sha256'] != 'f57b3d852e4beaddbcd8be58f911fba7a9295219f40968c996f0f92a21f856ed':
        raise AssertionError('tracked result summary canonical identity drift')
    return assessment, summary


def _source_audit() -> dict[str, Any]:
    result = {}
    for rel, tokens in SOURCES.items():
        path = ROOT / rel
        text = path.read_text()
        missing = [token for token in tokens if token not in text]
        if missing:
            raise AssertionError(f'{rel} missing tokens: {missing}')
        result[rel] = {'sha256': _sha(path), 'required_token_count': len(tokens), 'missing_tokens': missing}
    return result


def _structural_parent_diff(storage_payload: dict[str, Any], row_a: int, row_b: int) -> tuple[int, int]:
    arrays = storage_payload['arrays']
    total = 0
    diff = 0
    for name in SubjectVMStorage.structural_array_names():
        value = np.asarray(arrays[name])
        a = np.asarray(value[row_a])
        b = np.asarray(value[row_b])
        total += int(a.size)
        diff += int(np.count_nonzero(a != b))
    return diff, total


def _scratch_child_structural_diff(
    *, bundle: dict[str, Any], record: dict[str, Any], physical_order: tuple[int, int]
) -> int:
    sim = bundle['simulation']
    cfg = bundle['config']
    ent = sim['entities']
    parentage = record['prospective_parentage']
    request_rows = [int(v) for v in parentage['request_rows']]
    child_rows = np.asarray([ent.free_slots[-1 - row] for row in request_rows], dtype=np.int32)
    child_entities = np.asarray(record['landmark_founder_entity_ids'], dtype=np.uint64)
    next_subject = int(sim['subjects']._next_subject_id)
    child_subjects = np.asarray([next_subject + row for row in request_rows], dtype=np.uint64)
    entity_ids = np.asarray(ent.entity_id).copy()
    subject_ids = np.asarray(ent.primary_subject_id).copy()
    entity_ids[child_rows] = child_entities
    subject_ids[child_rows] = child_subjects
    parent_a = int(parentage['parent_a_indices'][0])
    parent_b = int(parentage['parent_b_indices'][0])
    recombinant_a = np.asarray([parent_a, parent_a], dtype=np.int32)
    recombinant_b = np.asarray([parent_b, parent_b], dtype=np.int32)
    single = SubjectVMRuntime.restore(
        cfg.subject_vm, entity_capacity=ent.alive.size, payload=sim['subject_vm'],
        alive=ent.alive, entity_ids=ent.entity_id, subject_ids=ent.primary_subject_id,
    )
    recombinant = SubjectVMRuntime.restore(
        cfg.subject_vm, entity_capacity=ent.alive.size, payload=sim['subject_vm'],
        alive=ent.alive, entity_ids=ent.entity_id, subject_ids=ent.primary_subject_id,
    )
    single.inherit_births(np.asarray(physical_order, dtype=np.int32), child_rows, entity_ids, subject_ids)
    recombinant.inherit_recombined_births(
        recombinant_a, recombinant_b, child_rows, entity_ids, subject_ids, run_seed=int(cfg.run.seed)
    )
    total = 0
    for name in single.storage.structural_array_names():
        left = np.asarray(getattr(single.storage, name)[child_rows])
        right = np.asarray(getattr(recombinant.storage, name)[child_rows])
        total += int(np.count_nonzero(left != right))
    return total


def _body_exchange(bundle: dict[str, Any], record: dict[str, Any]) -> dict[str, Any]:
    cfg = bundle['config']
    ent = bundle['simulation']['entities']
    p = record['prospective_parentage']
    a = int(p['parent_a_indices'][0])
    b = int(p['parent_b_indices'][0])
    ga = np.asarray(ent.genotype[a])
    gb = np.asarray(ent.genotype[b])
    different = np.flatnonzero(ga != gb)
    children = []
    for child_id in record['landmark_founder_entity_ids']:
        recombinant = recombine_entity_scalar_loci(
            cfg=FixedLocusRecombinationConfig(schema=FIXED_LOCUS_RECOMBINATION_SCHEMA, enabled=True),
            parent_a_alleles=ga, parent_b_alleles=gb,
            parent_a_entity_id=int(p['parent_a_entity_ids'][0]),
            parent_a_subject_id=int(p['parent_a_subject_ids'][0]),
            parent_b_entity_id=int(p['parent_b_entity_ids'][0]),
            parent_b_subject_id=int(p['parent_b_subject_ids'][0]),
            run_seed=int(cfg.run.seed), child_entity_id=int(child_id),
        )
        origins = np.asarray(recombinant.origin_parent_index)[different]
        children.append({
            'child_entity_id': int(child_id),
            'different_loci_from_a': int(np.count_nonzero(origins == 1)),
            'different_loci_from_b': int(np.count_nonzero(origins == 0)),
        })
    ab = children[0]['different_loci_from_a'] + children[1]['different_loci_from_b']
    ba = children[0]['different_loci_from_b'] + children[1]['different_loci_from_a']
    coords = []
    for locus in different.tolist():
        strategy_offset = int(locus) - int(ParametricPolicy.STRATEGY_START)
        coords.append({
            'locus': int(locus),
            'strategy_locus': bool(ParametricPolicy.STRATEGY_START <= locus < ParametricPolicy.STRATEGY_STOP),
            'action_index': strategy_offset // int(ParametricPolicy.STRATEGY_FEATURES),
            'feature_index': strategy_offset % int(ParametricPolicy.STRATEGY_FEATURES),
            'abs_parent_delta': float(abs(ga[locus] - gb[locus])),
        })
    return {
        'parent_diff_locus_count': int(different.size),
        'parent_diff_fraction': float(different.size / ga.size),
        'parent_mean_abs_diff': float(np.mean(np.abs(ga - gb))),
        'parent_max_abs_diff': float(np.max(np.abs(ga - gb))),
        'all_parent_differences_are_strategy': all(row['strategy_locus'] for row in coords),
        'different_coordinates': coords,
        'children': children,
        'changed_loci_total_min_over_physical_request_order': int(min(ab, ba)),
        'changed_loci_total_max_over_physical_request_order': int(max(ab, ba)),
    }


def build_review() -> dict[str, Any]:
    assessment, summary = _assert_inputs()
    exposed = [int(v) for v in assessment['common_exposure_seeds']]
    per_seed = []
    for seed in exposed:
        seed_dir = RAW / f'seed_{seed}'
        record = json.loads((seed_dir / 'seed_result.json').read_text())
        checkpoint = seed_dir / 'tick_start.sechk'
        _, bundle = read_checkpoint_bundle(checkpoint)
        ent = bundle['simulation']['entities']
        p = record['prospective_parentage']
        a = int(p['parent_a_indices'][0])
        b = int(p['parent_b_indices'][0])
        svm_parent_diff, svm_structural_width = _structural_parent_diff(bundle['simulation']['subject_vm']['storage'], a, b)
        body = _body_exchange(bundle, record)
        ab_diff = _scratch_child_structural_diff(bundle=bundle, record=record, physical_order=(a, b))
        ba_diff = _scratch_child_structural_diff(bundle=bundle, record=record, physical_order=(b, a))
        disabled = record['arms']['pairing-disabled']
        enabled = record['arms']['local-reciprocal-pairing-enabled']
        per_seed.append({
            'seed': seed,
            'checkpoint_sha256': _sha(checkpoint),
            'first_opportunity_tick': int(record['first_opportunity_tick']),
            'same_legacy_lineage_descriptive': int(ent.lineage_id[a]) == int(ent.lineage_id[b]),
            'parent_generations': [int(ent.generation[a]), int(ent.generation[b])],
            'body': body,
            'subject_vm_parent_structural_diff_count': int(svm_parent_diff),
            'subject_vm_parent_structural_width': int(svm_structural_width),
            'subject_vm_child_structural_diff_if_physical_order_ab': int(ab_diff),
            'subject_vm_child_structural_diff_if_physical_order_ba': int(ba_diff),
            'primary_delta': float(record['primary_delta']),
            'secondary_mediation_delta': float(record['secondary_mediation_delta']),
            'disabled_founder_attributed_birth_mass': float(disabled['post_landmark_cumulative_ancestry_weighted_birth_mass_per_founder']),
            'enabled_founder_attributed_birth_mass': float(enabled['post_landmark_cumulative_ancestry_weighted_birth_mass_per_founder']),
            'disabled_subsequent_two_parent_birth_count': int(disabled['subsequent_two_parent_birth_count']),
            'enabled_subsequent_two_parent_birth_count': int(enabled['subsequent_two_parent_birth_count']),
        })
    body_diff_total = sum(row['body']['parent_diff_locus_count'] for row in per_seed)
    body_changed_min = sum(row['body']['changed_loci_total_min_over_physical_request_order'] for row in per_seed)
    body_changed_max = sum(row['body']['changed_loci_total_max_over_physical_request_order'] for row in per_seed)
    founder_birth_sources = sum(row['disabled_founder_attributed_birth_mass'] > 0.0 or row['enabled_founder_attributed_birth_mass'] > 0.0 for row in per_seed)
    review: dict[str, Any] = {
        'schema': 'subjectevolution-reciprocal-treatment-descendant-leverage-source-review-v1',
        'simulation_runs': 0,
        'simulation_step_calls': 0,
        'fresh_sources_executed': 0,
        'result_root_writes': 0,
        'source_audit': _source_audit(),
        'frozen_result_identity': {
            'target_file_sha256': EXPECTED['target'],
            'execution_file_sha256': EXPECTED['execution'],
            'assessment_file_sha256': EXPECTED['assessment'],
            'artifact_manifest_file_sha256': EXPECTED['artifact_manifest'],
            'result_summary_file_sha256': EXPECTED['result_summary'],
            'assessment_canonical_sha256': assessment['assessment_sha256'],
            'summary_canonical_sha256': summary['summary_sha256'],
        },
        'frozen_result_facts': {
            'source_count': int(assessment['source_count']),
            'common_exposure_source_count': int(assessment['common_exposure_source_count']),
            'minimum_common_exposure_sources': int(assessment['direction_assessment']['minimum_common_exposure_sources']),
            'positive_primary_delta_source_count': int(assessment['direction_assessment']['positive_primary_delta_source_count']),
            'required_positive_primary_delta_source_count': int(assessment['direction_assessment']['required_positive_primary_delta_source_count']),
            'primary_delta_median': float(assessment['direction_assessment']['primary_delta_median']),
            'status': assessment['direction_assessment']['status'],
        },
        'per_exposed_source': per_seed,
        'aggregate_treatment_expression': {
            'exposed_source_count': len(per_seed),
            'same_legacy_lineage_descriptive_count': sum(row['same_legacy_lineage_descriptive'] for row in per_seed),
            'body_parent_genome_width': 136,
            'body_parent_diff_loci_total': body_diff_total,
            'body_parent_diff_loci_per_pair_min': min(row['body']['parent_diff_locus_count'] for row in per_seed),
            'body_parent_diff_loci_per_pair_max': max(row['body']['parent_diff_locus_count'] for row in per_seed),
            'all_body_parent_differences_strategy_only': all(row['body']['all_parent_differences_are_strategy'] for row in per_seed),
            'body_recombinant_changed_loci_across_16_children_min': body_changed_min,
            'body_recombinant_changed_loci_across_16_children_max': body_changed_max,
            'subject_vm_structural_width_per_parent': per_seed[0]['subject_vm_parent_structural_width'],
            'subject_vm_parent_structural_diff_total': sum(row['subject_vm_parent_structural_diff_count'] for row in per_seed),
            'subject_vm_child_structural_diff_nonzero_assignment_count': sum(
                row['subject_vm_child_structural_diff_if_physical_order_ab'] > 0 or row['subject_vm_child_structural_diff_if_physical_order_ba'] > 0
                for row in per_seed
            ),
            'reproduction_capacity_functional_physiology_parent_diff_count': 0,
        },
        'aggregate_descendant_leverage': {
            'sources_with_founder_attributed_post_landmark_birth_mass': int(founder_birth_sources),
            'sources_without_founder_attributed_post_landmark_birth_mass': int(len(per_seed) - founder_birth_sources),
            'sources_with_nonzero_secondary_mediation_delta': sum(row['secondary_mediation_delta'] != 0.0 for row in per_seed),
            'enabled_sources_with_later_two_parent_births': sum(row['enabled_subsequent_two_parent_birth_count'] > 0 for row in per_seed),
            'positive_primary_delta_sources': sum(row['primary_delta'] > 0.0 for row in per_seed),
            'zero_primary_delta_sources': sum(row['primary_delta'] == 0.0 for row in per_seed),
            'negative_primary_delta_sources': sum(row['primary_delta'] < 0.0 for row in per_seed),
            'exposure_tick_median': float(np.median([row['first_opportunity_tick'] for row in per_seed])),
        },
        'explanation_comparison': [
            {
                'id': 'pair-opportunity-absent',
                'decision': 'REJECT_AS_PRIMARY',
                'reason': 'Eight common-prehistory sources reached the preregistered support floor, so absolute pair absence is not the explanation for the null direction.',
            },
            {
                'id': 'followup-too-short-or-founder-never-reproduces',
                'decision': 'REJECT_AS_SOLE_EXPLANATION',
                'reason': 'Exposure tick median is early (81), and three exposed sources have founder-attributed post-landmark births, yet enabled-minus-disabled mediation remains exact zero.',
            },
            {
                'id': 'descendant-selection-leverage-insufficient',
                'decision': 'NOT_IDENTIFIABLE_YET',
                'reason': 'The panel contains real descendant reproduction in some sources, but the upstream heritable treatment contrast is almost absent, so downstream selection leverage cannot be cleanly separated from treatment starvation.',
            },
            {
                'id': 'local-heritable-treatment-contrast-starved',
                'decision': 'PRIMARY_SUPPORTED_BOTTLENECK',
                'reason': 'All exposed pairs are same legacy-lineage descriptively; BODY parents differ at only 1-3/136 loci and all differences are strategy-only; SubjectVM heritable structures are exact-identical and recombinant child structures are exact-identical to ordinary inheritance under either possible physical request order.',
            },
        ],
        'decision': {
            'classification': 'LOCAL_RECIPROCAL_HERITABLE_TREATMENT_CONTRAST_STARVED_DESCENDANT_LEVERAGE_UNRESOLVED',
            'positive_recombination_effect_qualified': False,
            'general_negative_recombination_effect_claim': False,
            'selection_qualification': False,
            'V7_authorized': False,
            'rerun_406_panel': False,
            'increase_pairing_radius_now': False,
            'increase_population_density_now': False,
            'global_or_passive_donor_now': False,
            'increase_mutation_rate_now': False,
            'mate_preference_now': False,
            'next_component': 'REVIEW_HERITABLE_DIVERSITY_GENERATION_AND_LOCAL_MIXING_SOURCE_FIRST',
            'next_component_type': 'SOURCE_FIRST_REVIEW',
            'next_question': 'Determine whether the project should create more endogenous heritable variation, create more cross-lineage/local genetic mixing, or alter spatial/developmental ownership before running another reciprocal-recombination fitness panel.',
        },
    }
    review['canonical_sha256'] = _canonical(review)
    return review


def main() -> None:
    review = build_review()
    path = STUDY / 'review.json'
    path.write_text(json.dumps(review, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({
        'canonical_sha256': review['canonical_sha256'],
        'classification': review['decision']['classification'],
        'body_parent_diff_loci_total': review['aggregate_treatment_expression']['body_parent_diff_loci_total'],
        'subject_vm_parent_structural_diff_total': review['aggregate_treatment_expression']['subject_vm_parent_structural_diff_total'],
        'next_component': review['decision']['next_component'],
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
