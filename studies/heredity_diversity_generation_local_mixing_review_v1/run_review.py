from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.checkpointing import read_checkpoint_bundle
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
    'v0481_review': 'a69779f6d7b26aab8760eb3263d29cbbbc4ebb5393e1c4f459f153c6cbe2b46c',
    'v0471_summary': 'f5c14cb30692dcbfc64498fc8b2a2fb58b82beb19505303026fa2ac1a1e87b3e',
}
ASSESSMENT_CANONICAL = '307faa8cb9cf7697eed7af7517261615c3fbc23c791da863d17d66843496b55c'
V0481_REVIEW_CANONICAL = '13d5d5856bbffc55a4cc3ec8f855e522431a91801ce428910ed202ab9d1d14a4'

SOURCES: dict[str, tuple[str, ...]] = {
    'studies/heredity_local_reciprocal_pairing_ancestry_fitness_v2/run_panel.py': (
        'graph_sha = natural.randomize_graph_structure(source.subject_vm, initial, seed=int(seed))',
        'source = Simulation(cfg, partial / "common_source", backend="cpu")',
    ),
    'studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py': (
        'def randomize_graph_structure(',
        'Install a deterministic finite random graph substrate and return a hash.',
        'expressed = rng.random(node_capacity) < 0.55',
    ),
    'src/se/subject_vm/runtime.py': (
        'storage = SubjectVMStorage(cfg, entity_capacity)',
        'storage.initialize_rows(rows, entity_ids[rows], subject_ids[rows])',
    ),
    'src/se/subject_vm/storage.py': (
        'def structural_array_names(cls)',
        'return cls.node_structural_array_names() + cls.edge_structural_array_names()',
    ),
    'src/se/subject_vm/lifecycle.py': (
        'storage.inherit_structure(parents, children, child_entities, child_subjects)',
        'if storage.cfg.topology_evolution.enabled:',
        'if storage.cfg.feedback_plasticity.enabled:',
    ),
    'src/se/runtime/state.py': (
        'self.x[slots] = self.x[parents] + normal(ctx, ids, 0.0, 0.35, 0).astype(np.float32)',
        'self.y[slots] = self.y[parents] + normal(ctx, ids, 0.0, 0.35, 2).astype(np.float32)',
    ),
    'src/se/runtime/sim.py': (
        '0.35 + 0.10 * np.clip(ent.genotype[movers, 5], -1.0, 1.0)',
        'movement_speed_multiplier[movers]',
    ),
    'src/se/env/spatial.py': (
        'cx = xp.floor(x_values / self.width * self.grid_x).astype(xp.int64)',
        'cy = xp.floor(y_values / self.height * self.grid_y).astype(xp.int64)',
    ),
    'src/se/runtime/reproduction_pairing.py': (
        'periodic',
        'genetic_parentage=parentage',
    ),
}


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical(value: Any) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    return hashlib.sha256(payload).hexdigest()


def _assert_inputs() -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any]]:
    paths = {
        'target': ROOT / 'studies/heredity_local_reciprocal_pairing_ancestry_fitness_v2/target.json',
        'execution': RAW / 'execution.json',
        'assessment': RAW / 'assessment.json',
        'artifact_manifest': RAW / 'artifact_manifest.json',
        'result_summary': ROOT / 'studies/heredity_local_reciprocal_pairing_ancestry_fitness_v2/result_summary.json',
        'v0481_review': ROOT / 'studies/heredity_reciprocal_treatment_descendant_leverage_review_v1/review.json',
        'v0471_summary': ROOT / 'studies/heredity_local_reciprocal_reproduction_opportunity_v1/result_summary.json',
    }
    for key, path in paths.items():
        actual = _sha(path)
        if actual != EXPECTED[key]:
            raise AssertionError(f'{key} identity drift: {actual} != {EXPECTED[key]}')
    assessment = json.loads(paths['assessment'].read_text())
    result_summary = json.loads(paths['result_summary'].read_text())
    prior_review = json.loads(paths['v0481_review'].read_text())
    opportunity = json.loads(paths['v0471_summary'].read_text())
    if assessment['assessment_sha256'] != ASSESSMENT_CANONICAL:
        raise AssertionError('assessment canonical identity drift')
    if prior_review['canonical_sha256'] != V0481_REVIEW_CANONICAL:
        raise AssertionError('v0.481 review canonical identity drift')
    return assessment, result_summary, prior_review, opportunity


def _source_audit() -> dict[str, Any]:
    result: dict[str, Any] = {}
    for rel, tokens in SOURCES.items():
        path = ROOT / rel
        text = path.read_text()
        missing = [token for token in tokens if token not in text]
        if missing:
            raise AssertionError(f'{rel} missing source-review tokens: {missing}')
        result[rel] = {
            'sha256': _sha(path),
            'required_token_count': len(tokens),
            'missing_tokens': missing,
        }
    return result


def _current_cells(ent: Any, cfg: Any) -> np.ndarray:
    # Rebuild the tick-start spatial owner directly from current x/y.  The
    # checkpointed last_cells surface is a diagnostic snapshot from the prior
    # completed step and must not be used as current geometry after movement.
    cx = np.floor(np.asarray(ent.x) / float(cfg.world.width) * int(cfg.world.grid_x)).astype(np.int64)
    cy = np.floor(np.asarray(ent.y) / float(cfg.world.height) * int(cfg.world.grid_y)).astype(np.int64)
    if bool(cfg.world.periodic):
        cx %= int(cfg.world.grid_x)
        cy %= int(cfg.world.grid_y)
    else:
        cx = np.clip(cx, 0, int(cfg.world.grid_x) - 1)
        cy = np.clip(cy, 0, int(cfg.world.grid_y) - 1)
    return (cy * int(cfg.world.grid_x) + cx).astype(np.int32)


def _cell_distance(a: int, b: int, *, grid_x: int, grid_y: int, periodic: bool) -> int:
    ax, ay = int(a) % grid_x, int(a) // grid_x
    bx, by = int(b) % grid_x, int(b) // grid_x
    dx, dy = abs(ax - bx), abs(ay - by)
    if periodic:
        dx, dy = min(dx, grid_x - dx), min(dy, grid_y - dy)
    return int(max(dx, dy))


def _structural_arrays(payload: dict[str, Any]) -> dict[str, np.ndarray]:
    arrays = payload['arrays']
    return {name: np.asarray(arrays[name]) for name in SubjectVMStorage.structural_array_names()}


def _structural_diff(arrays: dict[str, np.ndarray], a: int, b: int) -> tuple[int, int]:
    diff = 0
    width = 0
    for value in arrays.values():
        left = np.asarray(value[a])
        right = np.asarray(value[b])
        diff += int(np.count_nonzero(left != right))
        width += int(left.size)
    return diff, width


def _stats(values: list[int]) -> dict[str, Any]:
    a = np.asarray(values, dtype=np.int64)
    if a.size == 0:
        raise AssertionError('review distribution unexpectedly empty')
    return {
        'count': int(a.size),
        'min': int(a.min()),
        'q25': float(np.quantile(a, 0.25)),
        'median': float(np.median(a)),
        'q75': float(np.quantile(a, 0.75)),
        'max': int(a.max()),
    }


def _evolution_config(cfg: Any) -> dict[str, Any]:
    svm = cfg.subject_vm
    owners = {
        'topology_evolution': svm.topology_evolution,
        'recall_structure_evolution': svm.thought_event.recall.structure_evolution,
        'feedback_ingress_evolution': svm.feedback_ingress.evolution,
        'feedback_plasticity_evolution': svm.feedback_plasticity.evolution,
        'node_local_mutation_linkage': svm.node_local_mutation_linkage,
        'signal_projection_evolution': svm.signal_projection.evolution,
        'signal_target_projection_evolution': svm.signal_target_projection.evolution,
    }
    subject = {}
    for name, owner in owners.items():
        subject[name] = {
            'enabled': bool(owner.enabled),
            'schema': str(owner.schema),
            'mutation_probability': (
                None if not hasattr(owner, 'mutation_probability') else float(owner.mutation_probability)
            ),
        }
    body = {
        'policy_mutation_probability': float(cfg.policy.mutation_probability),
        'policy_mutation_std': float(cfg.policy.mutation_std),
        'differentiation_enabled': bool(cfg.differentiation.enabled),
        'differentiation_mutation_probability': float(cfg.differentiation.mutation_probability),
        'functional_modules_enabled': bool(cfg.functional_modules.enabled),
        'functional_module_mutation_probability': float(cfg.functional_modules.mutation_probability),
        'physiology_enabled': bool(cfg.physiology.enabled),
        'physiology_gene_mutation_probability': float(cfg.physiology.gene_mutation_probability),
    }
    return {'body': body, 'subject_vm': subject}


def build_review() -> dict[str, Any]:
    assessment, result_summary, prior_review, opportunity = _assert_inputs()
    exposed = [int(v) for v in assessment['common_exposure_seeds']]
    if len(exposed) != 8:
        raise AssertionError('expected the frozen eight exposed v2 sources')

    per_source: list[dict[str, Any]] = []
    cross_body: list[int] = []
    cross_svm: list[int] = []
    same_body: list[int] = []
    same_svm: list[int] = []
    current_config: dict[str, Any] | None = None
    total_local_cross_lineage_living_pairs = 0
    observed_endpoint_cross_lineage_neighbors_r1_total = 0

    for seed in exposed:
        seed_dir = RAW / f'seed_{seed}'
        record = json.loads((seed_dir / 'seed_result.json').read_text())
        checkpoint = seed_dir / 'tick_start.sechk'
        _, bundle = read_checkpoint_bundle(checkpoint)
        cfg = bundle['config']
        sim = bundle['simulation']
        ent = sim['entities']
        arrays = _structural_arrays(sim['subject_vm']['storage'])
        active = np.flatnonzero(ent.alive).astype(np.int32)
        cells = _current_cells(ent, cfg)
        grid_x, grid_y = int(cfg.world.grid_x), int(cfg.world.grid_y)
        periodic = bool(cfg.world.periodic)

        if current_config is None:
            current_config = _evolution_config(cfg)
        elif current_config != _evolution_config(cfg):
            raise AssertionError('frozen exposed sources disagree on heredity/mutation configuration')

        parentage = record['prospective_parentage']
        parent_a = int(parentage['parent_a_indices'][0])
        parent_b = int(parentage['parent_b_indices'][0])
        observed_body_diff = int(
            np.count_nonzero(np.asarray(ent.genotype[parent_a]) != np.asarray(ent.genotype[parent_b]))
        )
        observed_svm_diff, structural_width = _structural_diff(arrays, parent_a, parent_b)

        local_cross_lineage_pairs = 0
        for offset, left in enumerate(active.tolist()):
            for right in active[offset + 1:].tolist():
                body_diff = int(
                    np.count_nonzero(np.asarray(ent.genotype[left]) != np.asarray(ent.genotype[right]))
                )
                svm_diff, width = _structural_diff(arrays, left, right)
                if width != structural_width:
                    raise AssertionError('SubjectVM structural width changed within checkpoint')
                # legacy lineage_id is deliberately descriptive only.  It is
                # never used by the pairing runtime or admitted next selector.
                if int(ent.lineage_id[left]) != int(ent.lineage_id[right]):
                    cross_body.append(body_diff)
                    cross_svm.append(svm_diff)
                    if _cell_distance(
                        int(cells[left]), int(cells[right]),
                        grid_x=grid_x, grid_y=grid_y, periodic=periodic,
                    ) <= 1:
                        local_cross_lineage_pairs += 1
                else:
                    same_body.append(body_diff)
                    same_svm.append(svm_diff)

        nearest_by_endpoint: list[int] = []
        endpoint_neighbors = 0
        for parent in (parent_a, parent_b):
            distances = [
                _cell_distance(
                    int(cells[parent]), int(cells[other]),
                    grid_x=grid_x, grid_y=grid_y, periodic=periodic,
                )
                for other in active.tolist()
                if int(ent.lineage_id[other]) != int(ent.lineage_id[parent])
            ]
            if not distances:
                raise AssertionError('exposed parent has no descriptive cross-lineage comparison entity')
            nearest_by_endpoint.append(int(min(distances)))
            endpoint_neighbors += int(sum(value <= 1 for value in distances))

        total_local_cross_lineage_living_pairs += local_cross_lineage_pairs
        observed_endpoint_cross_lineage_neighbors_r1_total += endpoint_neighbors
        per_source.append({
            'seed': seed,
            'checkpoint_sha256': _sha(checkpoint),
            'first_opportunity_tick': int(record['first_opportunity_tick']),
            'alive_count': int(active.size),
            'descriptive_living_lineage_count': len({int(ent.lineage_id[row]) for row in active.tolist()}),
            'observed_pair': {
                'same_legacy_lineage_descriptive': bool(
                    int(ent.lineage_id[parent_a]) == int(ent.lineage_id[parent_b])
                ),
                'body_diff_loci': observed_body_diff,
                'body_width': int(np.asarray(ent.genotype[parent_a]).size),
                'subject_vm_structural_diff': int(observed_svm_diff),
                'subject_vm_structural_width': int(structural_width),
                'cross_lineage_radius1_neighbor_count_for_two_endpoints': int(endpoint_neighbors),
                'nearest_cross_lineage_cell_distance_by_endpoint': nearest_by_endpoint,
            },
            'population_descriptive': {
                'local_cross_lineage_living_pair_count': int(local_cross_lineage_pairs),
            },
        })

    assert current_config is not None
    if any(row['observed_pair']['subject_vm_structural_width'] != 608 for row in per_source):
        raise AssertionError('canonical SubjectVM structural heredity surface is not 608 elements')

    natural = opportunity['contexts']['natural-subjectvm-inheritance-baseline']
    dense = opportunity['contexts']['ordinary-dense-replay-encounter-scale']
    review: dict[str, Any] = {
        'schema': 'subjectevolution-heritable-diversity-generation-local-mixing-source-review-v1',
        'simulation_runs': 0,
        'simulation_step_calls': 0,
        'fresh_sources_executed': 0,
        'result_root_writes': 0,
        'legacy_lineage_role': 'DESCRIPTIVE_ONLY_NOT_GENETIC_ANCESTRY_OR_MATING_ELIGIBILITY',
        'source_audit': _source_audit(),
        'frozen_identity': {
            'v2_target_file_sha256': EXPECTED['target'],
            'v2_execution_file_sha256': EXPECTED['execution'],
            'v2_assessment_file_sha256': EXPECTED['assessment'],
            'v2_artifact_manifest_file_sha256': EXPECTED['artifact_manifest'],
            'v2_result_summary_file_sha256': EXPECTED['result_summary'],
            'v2_assessment_canonical_sha256': ASSESSMENT_CANONICAL,
            'v0481_review_file_sha256': EXPECTED['v0481_review'],
            'v0481_review_canonical_sha256': V0481_REVIEW_CANONICAL,
            'v0471_opportunity_summary_file_sha256': EXPECTED['v0471_summary'],
        },
        'variation_ownership': {
            'scientific_baseline_subject_vm_standing_variation_owner': (
                'studies/d1z_subject_vm_natural_trajectory_observation_v1/'
                'run_observation.py::randomize_graph_structure'
            ),
            'standing_variation_installed_after_simulation_initialization': True,
            'standing_variation_outcome_independent_generic_graph_bootstrap': True,
            'production_subject_vm_initialize_randomizes_topology': False,
            'subject_vm_structural_inheritance_on_birth': True,
            'frozen_birth_evolution_config': current_config,
            'interpretation': (
                'The formal natural scientific baseline contains abundant founder standing graph variation, '
                'but this is a study-owned outcome-independent bootstrap and does not establish that canonical '
                'production SubjectVM initialization or birth mutation creates the same diversity.'
            ),
        },
        'spatial_ownership': {
            'world_width': 256.0,
            'world_height': 256.0,
            'grid_x': 64,
            'grid_y': 64,
            'cell_width': 4.0,
            'cell_height': 4.0,
            'pairing_chebyshev_radius_cells': 1,
            'offspring_position_jitter_std_per_axis': 0.35,
            'nominal_move_base_min': 0.25,
            'nominal_move_base_max': 0.45,
            'functional_movement_multiplier_enabled_in_frozen_baseline': False,
            'physiology_enabled_in_frozen_baseline': False,
            'tick_start_cells_rebuilt_from_current_xy_not_last_cells': True,
            'interpretation': (
                'Birth placement is strongly parent-local relative to the 4-unit cell scale; ordinary movement '
                'can disperse entities over time, but the frozen exposed neighborhoods show strong local '
                'heritable assortment. This is evidence to measure mixing, not permission to tune ecology.'
            ),
        },
        'per_exposed_source': per_source,
        'aggregate_diversity_and_mixing': {
            'exposed_source_count': len(per_source),
            'descriptive_living_lineage_counts': [row['descriptive_living_lineage_count'] for row in per_source],
            'observed_body_diff_loci': [row['observed_pair']['body_diff_loci'] for row in per_source],
            'observed_subject_vm_structural_diff': [row['observed_pair']['subject_vm_structural_diff'] for row in per_source],
            'observed_subject_vm_structural_width': 608,
            'observed_same_legacy_lineage_descriptive_count': sum(
                bool(row['observed_pair']['same_legacy_lineage_descriptive']) for row in per_source
            ),
            'cross_lineage_body_diff_distribution_descriptive': _stats(cross_body),
            'cross_lineage_subject_vm_structural_diff_distribution_descriptive': _stats(cross_svm),
            'same_lineage_body_diff_distribution_descriptive': _stats(same_body),
            'same_lineage_subject_vm_structural_diff_distribution_descriptive': _stats(same_svm),
            'cross_lineage_living_pair_count_descriptive': len(cross_body),
            'same_lineage_living_pair_count_descriptive': len(same_body),
            'local_cross_lineage_living_pair_count_across_tick_start_checkpoints_descriptive': int(
                total_local_cross_lineage_living_pairs
            ),
            'observed_parent_endpoint_cross_lineage_radius1_neighbors_total_descriptive': int(
                observed_endpoint_cross_lineage_neighbors_r1_total
            ),
            'nearest_cross_lineage_cell_distance_min_by_observed_pair_descriptive': [
                min(row['observed_pair']['nearest_cross_lineage_cell_distance_by_endpoint'])
                for row in per_source
            ],
        },
        'historical_opportunity_context': {
            'v0471_natural_canonical_pair_count': int(natural['canonical_one_to_one_pair_count']),
            'v0471_natural_same_lineage_edges_descriptive': int(natural['same_legacy_lineage_edges_descriptive']),
            'v0471_natural_different_lineage_edges_descriptive': int(natural['different_legacy_lineage_edges_descriptive']),
            'v0471_dense_aux_canonical_pair_count': int(dense['canonical_one_to_one_pair_count']),
            'v0471_dense_aux_same_lineage_edges_descriptive': int(dense['same_legacy_lineage_edges_descriptive']),
            'v0471_dense_aux_different_lineage_edges_descriptive': int(dense['different_legacy_lineage_edges_descriptive']),
            'dense_auxiliary_is_qualification_owner': False,
            'interpretation': (
                'The dense auxiliary shows that encounter regime can change descriptive branch mixing, but its '
                'frozen contract is descriptive only and cannot authorize density/radius rescue.'
            ),
        },
        'explanation_comparison': [
            {
                'explanation': 'GLOBAL_HERITABLE_DIVERSITY_ABSENT_IN_FORMAL_BASELINE',
                'status': 'NOT_SUPPORTED',
                'reason': 'Cross-lineage living comparisons show maximal BODY separation and broad SubjectVM structural separation in all exposed checkpoints.',
            },
            {
                'explanation': 'ENDOGENOUS_BIRTH_VARIATION_GENERATION_IS_THE_FIRST_CURRENT_BOTTLENECK',
                'status': 'NOT_IDENTIFIED_AS_FIRST_BOTTLENECK',
                'reason': 'The formal baseline already contains abundant outcome-independent standing variation; raising mutation would conflate diversity generation with the observed local mixing deficit.',
            },
            {
                'explanation': 'LOCAL_HERITABLE_VARIANT_MIXING_IS_STARVED_AROUND_OBSERVED_RECIPROCAL_PAIRS',
                'status': 'SUPPORTED_FOR_OBSERVED_NEIGHBORHOODS',
                'reason': 'Observed reciprocal parents are near-clonal while no different-lineage entity lies within radius 1 of any of their 16 endpoints, despite broad standing variation elsewhere.',
            },
            {
                'explanation': 'ACCEPTED_REPRODUCTION_HERITABLE_CONTRAST_SUPPLY_IS_GLOBALLY_INADEQUATE',
                'status': 'UNRESOLVED_REQUIRES_FRESH_PROSPECTIVE_AUDIT',
                'reason': 'The frozen eight exposed checkpoints diagnose selected opportunity neighborhoods; they do not prospectively quantify direct genotype/structural contrast over all accepted reciprocal pairs in a fresh unchanged panel.',
            },
            {
                'explanation': 'HERITABLE_LATENT_OWNERSHIP_IS_NOW_REQUIRED',
                'status': 'NOT_ADMITTED',
                'reason': 'Standing structural diversity already exists in the scientific baseline, so this review does not establish a missing ownership organization as the cause of local genetic mixing starvation.',
            },
        ],
        'remedy_comparison': [
            {
                'remedy': 'increase_endogenous_mutation_or_enable_subject_vm_birth_structure_mutation',
                'admitted_now': False,
                'reason': 'Changes search geometry and confounds variation generation with mixing before accepted-pair contrast supply is measured.',
            },
            {
                'remedy': 'increase_pairing_radius_population_density_or_other_encounter_ecology',
                'admitted_now': False,
                'reason': 'Changes ecology after a null effect result; dense historical context is descriptive only and cannot authorize rescue.',
            },
            {
                'remedy': 'global_or_passive_donor',
                'admitted_now': False,
                'reason': 'Creates effectively free non-reciprocal genetic access and changes the physical heredity contract.',
            },
            {
                'remedy': 'legacy_lineage_avoidance_or_genetic_distance_mate_preference',
                'admitted_now': False,
                'reason': 'Would convert observer/genetic labels into designer mating semantics and force treatment contrast by selection rule.',
            },
            {
                'remedy': 'active_mate_search',
                'admitted_now': False,
                'reason': 'Adds a new behavior/coordination owner and physical cost domain before the existing local mechanism is fully diagnosed.',
            },
            {
                'remedy': 'offspring_or_adult_dispersal_change',
                'admitted_now': False,
                'reason': 'Plausible general mixing mechanism, but it changes spatial lifecycle semantics and requires independent mechanism/cost admission after unchanged-baseline supply is quantified.',
            },
            {
                'remedy': 'heritable_latent_ownership_or_birth_compiler',
                'admitted_now': False,
                'reason': 'Long-term architecture hypothesis; current evidence does not establish it as necessary for the local mixing observation.',
            },
            {
                'remedy': 'fresh_observer_only_local_reciprocal_heritable_contrast_supply_preregistration',
                'admitted_now': True,
                'reason': 'Cheapest direct discriminator: preserve natural ecology/runtime and measure BODY genotype plus SubjectVM structural contrast on canonical accepted reciprocal pairs without using lineage as eligibility.',
            },
        ],
        'decision': {
            'classification': 'GLOBAL_STANDING_HERITABLE_DIVERSITY_PRESENT_OBSERVED_RECIPROCAL_NEIGHBORHOODS_CONTRAST_STARVED_ACCEPTED_MIXING_SUPPLY_UNRESOLVED',
            'strongest_supported_bottleneck': 'LOCAL_HERITABLE_VARIANT_MIXING_AROUND_OBSERVED_RECIPROCAL_NEIGHBORHOODS',
            'global_standing_diversity_absent': False,
            'increase_mutation_now': False,
            'increase_pairing_radius_now': False,
            'increase_population_density_now': False,
            'global_or_passive_donor_now': False,
            'mate_preference_now': False,
            'active_mate_search_now': False,
            'dispersal_change_now': False,
            'latent_ownership_now': False,
            'rerun_406_panel': False,
            'next_component': 'PREREGISTER_FRESH_LOCAL_RECIPROCAL_HERITABLE_CONTRAST_SUPPLY_AUDIT',
            'next_protocol_must_preserve_runtime_and_ecology': True,
            'next_primary_pair_metrics': [
                'BODY_DIRECT_GENOTYPE_DIFFERING_LOCUS_COUNT',
                'SUBJECT_VM_DIRECT_STRUCTURAL_DIFFERING_ELEMENT_COUNT',
            ],
            'legacy_lineage_next_role': 'DESCRIPTIVE_SIDECAR_ONLY',
            'posthoc_adequacy_threshold': False,
            'fitness_effect_test_next': False,
            'selection_qualification': False,
            'V7_authorized': False,
            'knowledge_propagation_priority_changed': False,
        },
        'claim_boundary': (
            'Zero-Simulation source/frozen-checkpoint review. It establishes that the formal natural scientific '
            'baseline contains abundant outcome-independent standing heritable diversity while the eight observed '
            'reciprocal neighborhoods are near-clonal and locally isolated from descriptive cross-lineage variants. '
            'It does not establish global accepted-reproduction mixing inadequacy, a production diversity-generation '
            'capability, a need for latent ownership, or permission to alter mutation, ecology, donor/search/preference, '
            'dispersal, Selection or V7.'
        ),
    }
    review['review_canonical_sha256'] = _canonical(review)
    return review


def main() -> None:
    review = build_review()
    output = STUDY / 'review.json'
    output.write_text(json.dumps(review, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({
        'status': review['decision']['classification'],
        'review_canonical_sha256': review['review_canonical_sha256'],
        'review_file_sha256': _sha(output),
        'next_component': review['decision']['next_component'],
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
