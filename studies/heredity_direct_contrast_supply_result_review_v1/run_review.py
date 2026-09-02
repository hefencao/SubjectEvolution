from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.checkpointing import read_checkpoint_bundle

ROOT = Path(__file__).resolve().parents[2]
RAW406 = Path('/home/unkloser/projects/SubjectEvolution-results/heredity_local_reciprocal_pairing_ancestry_fitness_v2')
PARENT482 = ROOT / 'studies/heredity_diversity_generation_local_mixing_review_v1/review.json'
RESULT407 = ROOT / 'studies/heredity_local_reciprocal_heritable_contrast_supply_v1/result_summary.json'
EXPECTED_482_FILE = 'f3d16a3cd511b0baa90b3a08646fd298e4be34868eb89bb6157dbe7b7eb921f8'
EXPECTED_482_CANON = '30c5ac3fb1ed5242cd79dab62c02081e2a9d794f9c5f84b38501a5f84babda68'
EXPECTED_407_FILE = '058bfc394639d2e5de0f8df053fd1e2a35ea9f4b06cff536bd0d261286e46c80'
EXPECTED_407_CANON = '471dfc61b337d7762c4a850d6a172134b19599ad1d97742d6007c261e5c9b312'
SEEDS406 = (406102, 406112, 406114, 406116, 406117, 406121, 406122, 406123)
SOURCE_PATHS = (
    'src/se/runtime/state.py',
    'src/se/runtime/sim.py',
    'src/se/runtime/reproduction_pairing.py',
    'src/se/subject_vm/lifecycle.py',
    'src/se/subject_vm/runtime.py',
    'studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py',
    'studies/heredity_local_reciprocal_heritable_contrast_supply_v1/run_audit.py',
)


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding='utf-8'))


def _load_frozen() -> tuple[dict[str, Any], dict[str, Any]]:
    if file_sha256(PARENT482) != EXPECTED_482_FILE:
        raise AssertionError('v0.482 review file identity drift')
    if file_sha256(RESULT407) != EXPECTED_407_FILE:
        raise AssertionError('407 result summary file identity drift')
    r482 = _load_json(PARENT482)
    r407 = _load_json(RESULT407)
    if r482['review_canonical_sha256'] != EXPECTED_482_CANON:
        raise AssertionError('v0.482 review canonical drift')
    if r407['summary_sha256'] != EXPECTED_407_CANON:
        raise AssertionError('407 result summary canonical drift')
    return r482, r407


def _resolved_config() -> dict[str, Any]:
    path = ROOT / 'studies/heredity_local_reciprocal_heritable_contrast_supply_v1/run_audit.py'
    spec = importlib.util.spec_from_file_location('contrast_result_review_config', path)
    if spec is None or spec.loader is None:
        raise RuntimeError('cannot load frozen 407 runner source')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    cfg = module._build_config(407101)
    subject = cfg.subject_vm
    return {
        'world': {
            'width': float(cfg.world.width), 'height': float(cfg.world.height),
            'grid_x': int(cfg.world.grid_x), 'grid_y': int(cfg.world.grid_y),
            'cell_width': float(cfg.world.width) / int(cfg.world.grid_x),
            'cell_height': float(cfg.world.height) / int(cfg.world.grid_y),
            'periodic': bool(cfg.world.periodic),
            'initial_entities': int(cfg.world.initial_entities),
            'max_entities': int(cfg.world.max_entities),
        },
        'body': {
            'policy_mutation_probability': float(cfg.policy.mutation_probability),
            'policy_mutation_std': float(cfg.policy.mutation_std),
            'movement_cost': float(cfg.entities.movement_cost),
            'functional_modules_enabled': bool(cfg.functional_modules.enabled),
            'physiology_enabled': bool(cfg.physiology.enabled),
            'functional_movement_speed_fraction': float(cfg.functional_modules.max_movement_speed_fraction),
            'physiology_movement_speed_fraction': float(cfg.physiology.max_movement_speed_fraction),
        },
        'subject_vm': {
            'inherit_structure_on_birth': bool(subject.inherit_structure_on_birth),
            'topology_evolution_enabled': bool(subject.topology_evolution.enabled),
            'topology_mutation_probability': float(subject.topology_evolution.mutation_probability),
            'recall_structure_evolution_enabled': bool(subject.thought_event.recall.structure_evolution.enabled),
            'recall_structure_mutation_probability': float(subject.thought_event.recall.structure_evolution.mutation_probability),
            'feedback_ingress_route_enabled': bool(subject.feedback_ingress.enabled),
            'feedback_ingress_evolution_enabled': bool(subject.feedback_ingress.evolution.enabled),
            'feedback_ingress_mutation_probability': float(subject.feedback_ingress.evolution.mutation_probability),
            'feedback_plasticity_route_enabled': bool(subject.feedback_plasticity.enabled),
            'feedback_plasticity_evolution_enabled': bool(subject.feedback_plasticity.evolution.enabled),
            'feedback_plasticity_mutation_probability': float(subject.feedback_plasticity.evolution.mutation_probability),
            'node_local_mutation_linkage_enabled': bool(subject.node_local_mutation_linkage.enabled),
            'signal_projection_evolution_enabled': bool(subject.signal_projection.evolution.enabled),
            'signal_target_projection_evolution_enabled': bool(subject.signal_target_projection.evolution.enabled),
        },
        'runtime_exchange_schema': str(cfg.entities.reproduction_genetic_exchange_schema),
        'source_constants': {
            'offspring_position_jitter_std_per_axis': 0.35,
            'ordinary_move_base_speed_min': 0.25,
            'ordinary_move_base_speed_max': 0.45,
            'pairing_chebyshev_radius_cells': 1,
        },
    }


def _cell(x: float, y: float, width: float, height: float, gx: int, gy: int) -> int:
    cx = int(np.floor(float(x) / (float(width) / gx))) % gx
    cy = int(np.floor(float(y) / (float(height) / gy))) % gy
    return cy * gx + cx


def _cheb(a: int, b: int, gx: int, gy: int) -> int:
    ax, ay = a % gx, a // gx
    bx, by = b % gx, b // gx
    dx = min(abs(ax - bx), gx - abs(ax - bx))
    dy = min(abs(ay - by), gy - abs(ay - by))
    return max(dx, dy)


def _checkpoint_spatial_assortativity(r482: dict[str, Any]) -> dict[str, Any]:
    expected = {int(row['seed']): row['checkpoint_sha256'] for row in r482['per_exposed_source']}
    rows: list[dict[str, Any]] = []
    aggregate = {'global_same': 0, 'global_cross': 0, 'local_same': 0, 'local_cross': 0}
    pooled_same_dist: list[int] = []
    pooled_cross_dist: list[int] = []
    for seed in SEEDS406:
        path = RAW406 / f'seed_{seed}' / 'tick_start.sechk'
        if file_sha256(path) != expected[seed]:
            raise AssertionError(f'406 checkpoint identity drift: {seed}')
        _, bundle = read_checkpoint_bundle(path)
        ent = bundle['simulation']['entities']
        alive = np.flatnonzero(ent.alive).astype(np.int32)
        cfg = bundle['config']
        gx, gy = int(cfg.world.grid_x), int(cfg.world.grid_y)
        cells = [_cell(float(ent.x[row]), float(ent.y[row]), float(cfg.world.width), float(cfg.world.height), gx, gy) for row in alive.tolist()]
        gs = gc = ls = lc = 0
        same_dist: list[int] = []
        cross_dist: list[int] = []
        for i in range(len(alive)):
            for j in range(i + 1, len(alive)):
                distance = _cheb(cells[i], cells[j], gx, gy)
                same = int(ent.lineage_id[alive[i]]) == int(ent.lineage_id[alive[j]])
                if same:
                    gs += 1; same_dist.append(distance); pooled_same_dist.append(distance)
                    if distance <= 1: ls += 1
                else:
                    gc += 1; cross_dist.append(distance); pooled_cross_dist.append(distance)
                    if distance <= 1: lc += 1
        for key, value in [('global_same', gs), ('global_cross', gc), ('local_same', ls), ('local_cross', lc)]:
            aggregate[key] += value
        rows.append({
            'seed': seed, 'alive': int(alive.size),
            'global_same_lineage_pair_count': gs, 'global_cross_lineage_pair_count': gc,
            'radius1_same_lineage_pair_count': ls, 'radius1_cross_lineage_pair_count': lc,
            'global_same_lineage_fraction': gs / (gs + gc),
            'radius1_same_lineage_fraction': ls / (ls + lc) if ls + lc else None,
            'same_lineage_cell_distance_median': float(np.median(same_dist)) if same_dist else None,
            'cross_lineage_cell_distance_median': float(np.median(cross_dist)) if cross_dist else None,
        })
    global_same_fraction = aggregate['global_same'] / (aggregate['global_same'] + aggregate['global_cross'])
    local_same_fraction = aggregate['local_same'] / (aggregate['local_same'] + aggregate['local_cross'])
    return {
        'per_checkpoint': rows,
        'aggregate': {
            **aggregate,
            'global_same_lineage_fraction': global_same_fraction,
            'radius1_same_lineage_fraction': local_same_fraction,
            'radius1_same_lineage_enrichment_vs_global': local_same_fraction / global_same_fraction,
            'same_lineage_cell_distance_median': float(np.median(pooled_same_dist)),
            'cross_lineage_cell_distance_median': float(np.median(pooled_cross_dist)),
        },
    }


def build_review() -> dict[str, Any]:
    r482, r407 = _load_frozen()
    config = _resolved_config()
    spatial = _checkpoint_spatial_assortativity(r482)
    a482 = r482['aggregate_diversity_and_mixing']
    body407 = r407['body_differing_locus_distribution']
    subject407 = r407['subject_vm_structural_differing_element_distribution']
    unsigned: dict[str, Any] = {
        'schema': 'subjectevolution-direct-heritable-contrast-supply-result-review-v1',
        'simulation_runs': 0,
        'simulation_step_calls': 0,
        'fresh_sources_executed': 0,
        'result_root_writes': 0,
        'frozen_identity': {
            'v0482_review_file_sha256': EXPECTED_482_FILE,
            'v0482_review_canonical_sha256': EXPECTED_482_CANON,
            'v0483_result_summary_file_sha256': EXPECTED_407_FILE,
            'v0483_result_summary_canonical_sha256': EXPECTED_407_CANON,
            'v0483_assessment_canonical_sha256': r407['assessment_canonical_sha256'],
        },
        'source_audit': {path: file_sha256(ROOT / path) for path in SOURCE_PATHS},
        'resolved_baseline': config,
        'repeated_direct_contrast_evidence': {
            'v0482_observed_pair_count': int(a482['exposed_source_count']),
            'v0482_body_diff_loci': a482['observed_body_diff_loci'],
            'v0482_subject_vm_structural_diff': a482['observed_subject_vm_structural_diff'],
            'v0483_canonical_pair_event_count': int(r407['canonical_pair_event_count']),
            'v0483_body_nonzero_pair_count': int(r407['body_nonzero_pair_count']),
            'v0483_body_diff_distribution': body407,
            'v0483_subject_vm_nonzero_pair_count': int(r407['subject_vm_nonzero_pair_count']),
            'v0483_subject_vm_diff_distribution': subject407,
            'combined_observed_pair_count': int(a482['exposed_source_count']) + int(r407['canonical_pair_event_count']),
            'combined_subject_vm_structural_nonzero_pair_count': int(sum(value > 0 for value in a482['observed_subject_vm_structural_diff'])) + int(r407['subject_vm_nonzero_pair_count']),
            'combined_same_legacy_lineage_pair_count_descriptive': int(a482['observed_same_legacy_lineage_descriptive_count']) + int(r407['same_legacy_lineage_pair_count_descriptive']),
            'legacy_lineage_role': 'DESCRIPTIVE_ONLY',
        },
        'global_standing_variation': {
            'cross_lineage_body_diff_distribution_descriptive': a482['cross_lineage_body_diff_distribution_descriptive'],
            'cross_lineage_subject_vm_diff_distribution_descriptive': a482['cross_lineage_subject_vm_structural_diff_distribution_descriptive'],
            'same_lineage_subject_vm_diff_distribution_descriptive': a482['same_lineage_subject_vm_structural_diff_distribution_descriptive'],
            'standing_subject_vm_owner': r482['variation_ownership']['scientific_baseline_subject_vm_standing_variation_owner'],
            'production_initializer_provides_same_variation': False,
        },
        'spatial_assortativity_existing_checkpoints': spatial,
        'mechanism_owner_diagnosis': {
            'body_endogenous_birth_variation_present': True,
            'body_policy_locus_mutation_probability': config['body']['policy_mutation_probability'],
            'subject_vm_structure_inherited_on_birth': config['subject_vm']['inherit_structure_on_birth'],
            'subject_vm_structural_birth_evolution_enabled_any': any([
                config['subject_vm']['topology_evolution_enabled'],
                config['subject_vm']['recall_structure_evolution_enabled'],
                config['subject_vm']['feedback_ingress_evolution_enabled'],
                config['subject_vm']['feedback_plasticity_evolution_enabled'],
                config['subject_vm']['node_local_mutation_linkage_enabled'],
                config['subject_vm']['signal_projection_evolution_enabled'],
                config['subject_vm']['signal_target_projection_evolution_enabled'],
            ]),
            'subject_vm_endogenous_structural_variation_generation_in_baseline': False,
            'founder_positions_initialized_uniform_over_world': True,
            'offspring_placement_is_parent_local': True,
            'ordinary_action_controlled_movement_exists': True,
            'ordinary_move_realized_transport_measured_by_parent_panels': False,
            'pairing_reads_lineage_or_genotype': False,
        },
        'explanation_comparison': [
            {'explanation': 'GLOBAL_STANDING_SUBJECTVM_VARIATION_ABSENT', 'status': 'NOT_SUPPORTED', 'reason': 'v0.482 cross-lineage SubjectVM structural difference is broad (median 172/608) while same-lineage structural difference is 0.'},
            {'explanation': 'BODY_ENDOGENOUS_BIRTH_VARIATION_ABSENT', 'status': 'NOT_SUPPORTED', 'reason': 'BODY policy loci mutate at birth with p=0.01 and fresh reciprocal pairs show 6/7 nonzero BODY contrast.'},
            {'explanation': 'SUBJECTVM_ENDOGENOUS_STRUCTURAL_VARIATION_ABSENT_IN_THIS_BASELINE', 'status': 'SUPPORTED_AS_SEPARATE_PRODUCTION_GENERALITY_GAP', 'reason': 'Structure is inherited, while topology/recall/feedback/signal/linkage structural evolution switches are disabled. This explains zero within-lineage SubjectVM novelty but does not explain failure to mix already-present cross-lineage standing variants.'},
            {'explanation': 'STRONG_LOCAL_HERITABLE_PATCHING_LIMITS_STANDING_VARIANT_TRANSPORT', 'status': 'SUPPORTED', 'reason': 'Across frozen 406 checkpoints, only 4.0% of all living pairs are same-lineage globally but 96.7% of radius-1 living pairs are same-lineage (~24.2x enrichment); all 15 observed reciprocal pairs across 406+407 are same-lineage and 0/608 SubjectVM contrast.'},
            {'explanation': 'PAIRING_SELECTOR_EXPLICITLY_PREFERS_KIN_OR_LOW_GENETIC_DISTANCE', 'status': 'NOT_SUPPORTED', 'reason': 'Production prospective pairing uses accepted actor geometry/stable identity and hash order only; lineage/genotype/SubjectVM are read only after pair selection.'},
            {'explanation': 'BIRTH_PLACEMENT_ALONE_IS_THE_CAUSE', 'status': 'UNRESOLVED', 'reason': 'Birth placement is parent-local (sigma 0.35 vs 4-unit cells), but ordinary Action-controlled movement exists and its realized movement/contact funnel was not recorded by the frozen panels.'},
        ],
        'remedy_comparison': [
            {'remedy': 'enable_or_increase_subject_vm_structural_birth_mutation_now', 'admitted_now': False, 'reason': 'Important production-generality gap, but it would create new local variants and confound the separate observed failure to transport already-present standing variants.'},
            {'remedy': 'increase_birth_jitter_or_add_passive_offspring_dispersal_now', 'admitted_now': False, 'reason': 'Plausible transport intervention, but birth-locality versus realized ordinary movement contribution is not yet identified and physical cost semantics are not frozen.'},
            {'remedy': 'increase_pairing_radius_density_or_change_world_geometry_now', 'admitted_now': False, 'reason': 'Would directly tune encounter ecology after the result rather than diagnose the existing transport funnel.'},
            {'remedy': 'global_passive_donor_or_active_mate_search', 'admitted_now': False, 'reason': 'Changes heredity/coordination/cost ownership and bypasses the local physical transport question.'},
            {'remedy': 'lineage_avoidance_or_genetic_distance_preference', 'admitted_now': False, 'reason': 'Would convert descriptive/genetic labels into designer mating semantics.'},
            {'remedy': 'heritable_latent_ownership', 'admitted_now': False, 'reason': 'Does not explain why already-existing distinct founder structures fail to enter local accepted reciprocal neighborhoods.'},
            {'remedy': 'fresh_unchanged_baseline_spatial_transport_funnel_observer', 'admitted_now': True, 'reason': 'Minimum discriminator: measure actual successful movement displacement, parent-child birth displacement, radius-1 same/cross branch contacts, accepted-reproducer local edges and canonical pair progression without changing runtime/ecology or using lineage as eligibility.'},
        ],
        'decision': {
            'classification': 'GLOBAL_STANDING_SUBJECTVM_VARIATION_PRESENT_STRONG_LOCAL_PATCHING_SUPPORTED_REALIZED_TRANSPORT_OWNER_UNRESOLVED',
            'strongest_supported_bottleneck': 'STANDING_HERITABLE_VARIANT_SPATIAL_TRANSPORT_INTO_LOCAL_ACCEPTED_REPRODUCTION_NEIGHBORHOODS',
            'subject_vm_endogenous_structural_variation_generation_gap_separate': True,
            'admit_subject_vm_mutation_change_now': False,
            'admit_birth_or_adult_dispersal_change_now': False,
            'admit_radius_density_ecology_change_now': False,
            'admit_donor_search_preference_now': False,
            'admit_latent_ownership_now': False,
            'rerun_407_panel': False,
            'next_component': 'PREREGISTER_FRESH_HERITABLE_SPATIAL_TRANSPORT_FUNNEL_AUDIT',
            'next_runtime_or_ecology_change': False,
            'next_required_observer_stages': [
                'SUCCESSFUL_ORDINARY_MOVE_DISPLACEMENT',
                'PARENT_CHILD_BIRTH_DISPLACEMENT',
                'RADIUS1_LIVING_SAME_CROSS_BRANCH_CONTACTS',
                'LOCAL_ACCEPTED_REPRODUCER_SAME_CROSS_BRANCH_EDGES',
                'CANONICAL_PAIR_SAME_CROSS_BRANCH_AND_DIRECT_CONTRAST',
            ],
            'legacy_lineage_role': 'DESCRIPTIVE_SIDECAR_ONLY',
            'adequacy_threshold': None,
            'fitness_effect_test_next': False,
            'selection_qualification': False,
            'V7_authorized': False,
            'knowledge_propagation_priority_changed': False,
        },
        'claim_boundary': 'Zero-Simulation existing-raw/source review. It supports strong local heritable patching as the main current explanation for failure of abundant founder SubjectVM standing variation to reach observed reciprocal pairs, while separately recording that the baseline has no endogenous SubjectVM structural birth variation. It does not identify birth placement alone versus realized adult movement, define mixing adequacy, or authorize mutation/dispersal/ecology/donor/search/preference/ownership changes, fitness rerun, Selection or V7.',
    }
    return {**unsigned, 'review_canonical_sha256': canonical_sha256(unsigned)}


def main() -> None:
    review = build_review()
    path = Path(__file__).with_name('review.json')
    path.write_text(json.dumps(review, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'classification': review['decision']['classification'], 'next_component': review['decision']['next_component'], 'review_canonical_sha256': review['review_canonical_sha256'], 'review_file_sha256': file_sha256(path)}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
