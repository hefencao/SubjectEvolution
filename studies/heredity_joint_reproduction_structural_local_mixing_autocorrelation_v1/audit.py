from __future__ import annotations

import hashlib
import json
import statistics
import sys
from pathlib import Path
from typing import Any

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
RESULT_ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/heredity_joint_reproduction_three_arm_structural_composition_v1')
sys.path.insert(0, str(PROJECT / 'src'))

from se.checkpointing import read_checkpoint_bundle
from se.policy import Action
from se.runtime.reproduction import reproduction_energy_requirement
from se.subject_vm.storage import SubjectVMStorage

PREVIOUS_REPORT = PROJECT / 'studies/heredity_joint_reproduction_structural_null_attribution_v1/report.json'
PREVIOUS_REPORT_CANONICAL = '0afa1119143d146fe8e2b4f8bd0532e5e91e004f198108780454dbae636a7816'
PREVIOUS_REPORT_FILE_SHA = 'bc39d0c1d305e764f5e9bff03c737880622cecb11849b3a45c697e8cc72d7c1d'
ASSESSMENT = RESULT_ROOT / 'assessment.json'
ASSESSMENT_CANONICAL = 'b7dbece5bce566b7cf8e66b43feb7018263d1ecb2a15e84be54caa6343f97408'
ASSESSMENT_FILE_SHA = 'bec4ed7724ecf00a4c93dcecfa6bbb78c0b4edd592c668d223fdec00486f7f42'
SCHEMA = 'subjectevolution-joint-reproduction-structural-local-mixing-autocorrelation-v1'
CLASSIFICATION = 'GLOBAL_STRUCTURAL_DIVERSITY_PRESENT_CLONAL_PARENT_LOCAL_BIRTH_REGENERATES_PATCHES_BEFORE_ORDINARY_DISPERSAL_LOCAL_MIXING_OWNER_REVIEW_REQUIRED'
NEXT_COMPONENT = 'REVIEW_ROLE_NEUTRAL_STRUCTURAL_MIXING_OWNER_ADMISSION_SOURCE_FIRST'
SOURCE_OWNER_PATHS = (
    'src/se/runtime/state.py',
    'src/se/runtime/sim.py',
    'src/se/intents.py',
    'src/se/policy.py',
    'src/se/runtime/reproduction.py',
    'src/se/subject_vm/lifecycle.py',
)


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def _load_canonical(path: Path, field: str, expected_canonical: str, expected_file: str) -> dict[str, Any]:
    if file_sha256(path) != expected_file:
        raise ValueError(f'file identity drift: {path}')
    data = json.loads(path.read_text())
    unsigned = {k: v for k, v in data.items() if k != field}
    if data.get(field) != expected_canonical or canonical_sha256(unsigned) != expected_canonical:
        raise ValueError(f'canonical identity drift: {path}')
    return data


def _sig(arrays: dict[str, np.ndarray], row: int, names: tuple[str, ...]) -> str:
    h = hashlib.sha256()
    for name in names:
        value = np.asarray(arrays[name][row])
        h.update(name.encode())
        h.update(value.dtype.str.encode())
        h.update(str(value.shape).encode())
        h.update(value.tobytes())
    return h.hexdigest()


def _cells(entities: Any, cfg: Any) -> tuple[np.ndarray, np.ndarray]:
    gx, gy = int(cfg.world.grid_x), int(cfg.world.grid_y)
    x, y = np.asarray(entities.x), np.asarray(entities.y)
    cx = np.floor(x / float(cfg.world.width) * gx).astype(np.int64) % gx
    cy = np.floor(y / float(cfg.world.height) * gy).astype(np.int64) % gy
    return cx, cy


def _cheb(cx: np.ndarray, cy: np.ndarray, a: int, b: int, gx: int, gy: int) -> int:
    dx = min((int(cx[a]) - int(cx[b])) % gx, (int(cx[b]) - int(cx[a])) % gx)
    dy = min((int(cy[a]) - int(cy[b])) % gy, (int(cy[b]) - int(cy[a])) % gy)
    return max(dx, dy)


def _summary(values: list[float | int]) -> dict[str, float | int]:
    if not values:
        return {'count': 0}
    vals = [float(v) for v in values]
    return {
        'count': len(vals),
        'min': min(vals),
        'median': float(statistics.median(vals)),
        'mean': float(statistics.mean(vals)),
        'max': max(vals),
    }


def _source_owner_contract() -> dict[str, Any]:
    state_text = (PROJECT / 'src/se/runtime/state.py').read_text()
    sim_text = (PROJECT / 'src/se/runtime/sim.py').read_text()
    intents_text = (PROJECT / 'src/se/intents.py').read_text()
    policy_text = (PROJECT / 'src/se/policy.py').read_text()
    lifecycle_text = (PROJECT / 'src/se/subject_vm/lifecycle.py').read_text()
    required = (
        ('birth placement x sigma', 'normal(ctx, ids, 0.0, 0.35, 0)', state_text),
        ('birth placement y sigma', 'normal(ctx, ids, 0.0, 0.35, 2)', state_text),
        ('newborn fertility', 'self.fertility[slots] = 0.05', state_text),
        ('movement base speed', '0.35 + 0.10 * np.clip(ent.genotype[movers, 5], -1.0, 1.0)', sim_text),
        ('movement commit success gate', 'movable_actions & resolutions.success', sim_text),
        ('empty resolution defaults success', 'success=np.ones(intents.intent_id.size, dtype=bool)', intents_text),
        ('reproduction mask', '(energy[active] >= reproduction_requirement) & (fertility[active] >= 0.5)', policy_text),
        ('structural exact copy before mutation', 'storage.inherit_structure(parents, children, child_entities, child_subjects)', lifecycle_text),
    )
    missing = [label for label, needle, text in required if needle not in text]
    if missing:
        raise ValueError(f'source owner contract drift: {missing}')
    return {
        'source_files': [{'path': p, 'sha256': file_sha256(PROJECT / p)} for p in SOURCE_OWNER_PATHS],
        'offspring_position_owner': 'EntityState.commit_births: physical parent x/y + Gaussian sigma=0.35 per axis',
        'offspring_position_sigma_world_units': 0.35,
        'newborn_fertility': 0.05,
        'ordinary_movement_base_speed_world_units_per_successful_action_min': 0.25,
        'ordinary_movement_base_speed_world_units_per_successful_action_max': 0.45,
        'ordinary_movement_rows_default_success_unless_other_owner_marks_failure': True,
        'reproduction_has_explicit_age_gate': False,
        'reproduction_fertility_threshold': 0.5,
        'single_parent_subjectvm_birth_starts_from_exact_parent_structure': True,
    }


def audit() -> dict[str, Any]:
    previous = _load_canonical(PREVIOUS_REPORT, 'report_canonical_sha256', PREVIOUS_REPORT_CANONICAL, PREVIOUS_REPORT_FILE_SHA)
    assessment = _load_canonical(ASSESSMENT, 'assessment_sha256', ASSESSMENT_CANONICAL, ASSESSMENT_FILE_SHA)
    seeds = [int(x) for x in assessment['effective_exposure_seeds']]
    if len(seeds) != 26 or previous['summary']['exposed_source_count'] != 26:
        raise ValueError('frozen exposed-source identity drift')
    structural_names = SubjectVMStorage.structural_array_names()
    owners = _source_owner_contract()

    per_source: list[dict[str, Any]] = []
    local_homophily: list[float] = []
    random_label_expectation: list[float] = []
    homophily_ratio: list[float] = []
    acting_nearest_different_cells: list[int] = []
    movement_action_fraction: list[float] = []
    founder_edges: list[int] = []
    descendant_edges: list[int] = []
    mixed_generation_edges: list[int] = []
    parent_child_distance: list[int] = []
    parent_child_age: list[int] = []
    parent_child_same_structure: list[bool] = []
    acting_parent_ages: list[int] = []
    eligible_descendant_ages: list[int] = []
    global_class_counts: list[int] = []
    total_movement_actions = 0
    total_actions = 0
    total_births = 0

    for seed in seeds:
        record_path = RESULT_ROOT / f'seed_{seed}/seed_result.json'
        record = json.loads(record_path.read_text())
        unsigned_record = {k: v for k, v in record.items() if k != 'record_sha256'}
        if canonical_sha256(unsigned_record) != record.get('record_sha256'):
            raise ValueError(f'raw record checksum drift: {seed}')
        meta, state = read_checkpoint_bundle(RESULT_ROOT / f'seed_{seed}/tick_start.sechk')
        if int(meta['tick']) != int(record['first_effective_exposure_tick']):
            raise ValueError(f'checkpoint tick drift: {seed}')
        s = state['simulation']
        entities = s['entities']
        cfg = state['config']
        arrays = s['subject_vm']['storage']['arrays']
        if bool(cfg.subject_vm.topology_evolution.enabled):
            raise ValueError('frozen target unexpectedly enables SubjectVM topology evolution')
        if not bool(cfg.subject_vm.inherit_structure_on_birth):
            raise ValueError('frozen target lost SubjectVM birth inheritance')
        if float(cfg.world.width) / int(cfg.world.grid_x) != 4.0 or float(cfg.world.height) / int(cfg.world.grid_y) != 4.0:
            raise ValueError('frozen cell scale drift')
        if float(cfg.entities.movement_cost) != 0.01:
            raise ValueError('frozen movement cost drift')

        alive = np.flatnonzero(entities.alive).astype(int)
        entity_ids = np.asarray(entities.entity_id)
        id_to_row = {int(entity_ids[r]): int(r) for r in alive}
        signatures = {int(r): _sig(arrays, int(r), structural_names) for r in alive}
        classes: dict[str, list[int]] = {}
        for r in alive:
            classes.setdefault(signatures[int(r)], []).append(int(r))
        global_class_counts.append(len(classes))
        cx, cy = _cells(entities, cfg)
        gx, gy = int(cfg.world.grid_x), int(cfg.world.grid_y)

        same_edges = 0
        edge_count = 0
        ff = dd = fd = 0
        ff_same = dd_same = fd_same = 0
        generation = np.asarray(entities.generation)
        for i, r_raw in enumerate(alive):
            r = int(r_raw)
            for q_raw in alive[i + 1:]:
                q = int(q_raw)
                if _cheb(cx, cy, r, q, gx, gy) > 1:
                    continue
                edge_count += 1
                same = int(signatures[r] == signatures[q])
                same_edges += same
                if int(generation[r]) == 0 and int(generation[q]) == 0:
                    ff += 1; ff_same += same; founder_edges.append(same)
                elif int(generation[r]) > 0 and int(generation[q]) > 0:
                    dd += 1; dd_same += same; descendant_edges.append(same)
                else:
                    fd += 1; fd_same += same; mixed_generation_edges.append(same)
        observed = same_edges / edge_count if edge_count else 0.0
        counts = np.asarray([len(v) for v in classes.values()], dtype=np.float64)
        n = len(alive)
        expected = float(np.sum(counts * (counts - 1.0)) / (n * (n - 1.0))) if n > 1 else 0.0
        ratio = observed / expected if expected > 0.0 else 0.0
        local_homophily.append(observed)
        random_label_expectation.append(expected)
        homophily_ratio.append(ratio)

        parents = [id_to_row[int(eid)] for eid in record['landmark_acting_parent_entity_ids']]
        p_nearest: list[int] = []
        for p in parents:
            ds = [_cheb(cx, cy, p, int(q), gx, gy) for q in alive if signatures[int(q)] != signatures[p]]
            if not ds:
                raise ValueError(f'global different class absent unexpectedly: {seed}')
            p_nearest.append(min(ds))
            acting_nearest_different_cells.append(min(ds))
            acting_parent_ages.append(int(entities.age[p]))

        action_counts = np.asarray(s['action_counts'], dtype=np.int64)
        move_count = int(action_counts[int(Action.MOVE_RESOURCE)] + action_counts[int(Action.MOVE_SOCIAL)] + action_counts[int(Action.FLEE)])
        action_total = int(action_counts.sum())
        move_fraction = move_count / action_total if action_total else 0.0
        movement_action_fraction.append(move_fraction)
        total_movement_actions += move_count
        total_actions += action_total
        total_births += int(s['total_births'])

        req = np.asarray(reproduction_energy_requirement(entities.genotype[alive], cfg), dtype=np.float64)
        eligible = (np.asarray(entities.energy)[alive] >= req) & (np.asarray(entities.fertility)[alive] >= 0.5)
        eligible_rows = alive[eligible]
        eligible_descendant_ages.extend(int(entities.age[int(r)]) for r in eligible_rows if int(generation[int(r)]) > 0)

        pc_distances: list[int] = []
        pc_ages: list[int] = []
        parent_ids = np.asarray(entities.genetic_parent_entity_ids)
        for child_raw in alive:
            child = int(child_raw)
            if int(generation[child]) == 0:
                continue
            pid = int(parent_ids[child, 0])
            if not pid or pid not in id_to_row:
                continue
            parent = id_to_row[pid]
            d = _cheb(cx, cy, child, parent, gx, gy)
            a = int(entities.age[child])
            pc_distances.append(d)
            pc_ages.append(a)
            parent_child_distance.append(d)
            parent_child_age.append(a)
            parent_child_same_structure.append(signatures[child] == signatures[parent])

        per_source.append({
            'seed': seed,
            'tick': int(meta['tick']),
            'alive_count': n,
            'births_before_landmark': int(s['total_births']),
            'global_structural_class_count': len(classes),
            'local_moore_edge_count': edge_count,
            'local_same_class_edge_count': same_edges,
            'local_same_class_fraction': observed,
            'random_label_same_class_expectation': expected,
            'local_homophily_ratio': ratio,
            'founder_founder_edges': ff,
            'founder_founder_same_class_edges': ff_same,
            'descendant_descendant_edges': dd,
            'descendant_descendant_same_class_edges': dd_same,
            'founder_descendant_edges': fd,
            'founder_descendant_same_class_edges': fd_same,
            'acting_parent_nearest_different_class_cell_distances': p_nearest,
            'sampled_and_resolver-successful_movement_action_count': move_count,
            'all_action_count': action_total,
            'movement_action_fraction': move_fraction,
            'alive_direct_parent_child_pair_count': len(pc_distances),
            'alive_direct_parent_child_cell_distance_median': float(statistics.median(pc_distances)) if pc_distances else None,
            'alive_direct_parent_child_child_age_median': float(statistics.median(pc_ages)) if pc_ages else None,
            'current_reproduction_eligible_descendant_count': int(sum(int(generation[int(r)]) > 0 for r in eligible_rows)),
        })

    def age_bin(lo: int, hi: int) -> dict[str, Any]:
        vals = [d for d, age in zip(parent_child_distance, parent_child_age, strict=True) if lo <= age <= hi]
        return {
            'age_min': lo,
            'age_max': hi,
            'pair_count': len(vals),
            'distance_median_cells': float(statistics.median(vals)) if vals else None,
            'within_one_cell_fraction': float(sum(d <= 1 for d in vals) / len(vals)) if vals else None,
        }

    unsigned = {
        'schema': SCHEMA,
        'classification': CLASSIFICATION,
        'frozen_identity': {
            'previous_null_attribution_canonical_sha256': PREVIOUS_REPORT_CANONICAL,
            'previous_null_attribution_file_sha256': PREVIOUS_REPORT_FILE_SHA,
            'assessment_canonical_sha256': ASSESSMENT_CANONICAL,
            'assessment_file_sha256': ASSESSMENT_FILE_SHA,
        },
        'execution_boundary': {
            'simulation_runs': 0,
            'simulation_step_calls': 0,
            'formal_source_reruns': 0,
            'formal_reassessment_performed': False,
            'checkpoint_read_only': True,
            'hidden_structural_class_observer_only': True,
        },
        'source_owner_contract': owners,
        'frozen_runtime_scale': {
            'world_width': 256.0,
            'world_height': 256.0,
            'grid_x': 64,
            'grid_y': 64,
            'cell_width_world_units': 4.0,
            'cell_height_world_units': 4.0,
            'pairing_radius_cells_chebyshev': 1,
            'offspring_position_sigma_in_cell_widths': 0.0875,
            'movement_cost_per_successful_movement_action': 0.01,
            'subjectvm_topology_evolution_enabled': False,
            'subjectvm_inherit_structure_on_birth': True,
        },
        'summary': {
            'exposed_source_count': len(seeds),
            'global_structural_class_count': {'min': min(global_class_counts), 'max': max(global_class_counts)},
            'local_same_class_fraction': _summary(local_homophily),
            'random_label_same_class_expectation': _summary(random_label_expectation),
            'local_homophily_ratio_observed_over_random_label': _summary(homophily_ratio),
            'acting_parent_nearest_different_class_cell_distance': _summary(acting_nearest_different_cells),
            'acting_parents_with_different_class_within_pairing_radius': int(sum(d <= 1 for d in acting_nearest_different_cells)),
            'acting_parent_count': len(acting_nearest_different_cells),
            'movement_action_fraction': _summary(movement_action_fraction),
            'movement_action_count_total': total_movement_actions,
            'all_action_count_total': total_actions,
            'movement_actions_are_world_committed_when_selected_under_ordinary_resolver': True,
            'births_before_landmark_total': total_births,
            'founder_founder_local_edge_count': len(founder_edges),
            'founder_founder_same_class_fraction': float(sum(founder_edges) / len(founder_edges)) if founder_edges else None,
            'descendant_descendant_local_edge_count': len(descendant_edges),
            'descendant_descendant_same_class_fraction': float(sum(descendant_edges) / len(descendant_edges)) if descendant_edges else None,
            'founder_descendant_local_edge_count': len(mixed_generation_edges),
            'founder_descendant_same_class_fraction': float(sum(mixed_generation_edges) / len(mixed_generation_edges)) if mixed_generation_edges else None,
            'alive_direct_parent_child_pair_count': len(parent_child_distance),
            'alive_direct_parent_child_structural_identity_count': int(sum(parent_child_same_structure)),
            'alive_direct_parent_child_cell_distance': _summary(parent_child_distance),
            'alive_direct_parent_child_child_age': _summary(parent_child_age),
            'parent_child_separation_by_age': [
                age_bin(0, 25), age_bin(26, 50), age_bin(51, 100), age_bin(101, 200), age_bin(201, 500), age_bin(501, 2000),
            ],
            'current_reproduction_eligible_descendant_age': _summary(eligible_descendant_ages),
            'acting_parent_age': _summary(acting_parent_ages),
            'acting_parents_age_le_200': int(sum(a <= 200 for a in acting_parent_ages)),
        },
        'interpretation': {
            'initializer_global_homogeneity_supported': False,
            'ordinary_movement_owner_absent_supported': False,
            'descendant_local_clonal_autocorrelation_supported': True,
            'parent_local_birth_continuously_regenerates_same_class_local_supply': True,
            'ordinary_movement_eventually_separates_parent_child_pairs': True,
            'reproduction_can_become_eligible_before_local_parent_child_decorrelation': True,
            'dominant_source_first_bottleneck': 'clonal parent-local birth plus early ordinary reproduction regenerates structural patches faster than role-neutral locomotion decorrelates them',
            'fixed_birth_jitter_increase_admitted': False,
            'movement_speed_parameter_rescue_admitted': False,
            'pairing_radius_or_density_rescue_admitted': False,
            'mutation_increase_admitted': False,
            'hidden_genotype_or_lineage_mate_selection_admitted': False,
            'active_mate_search_admitted': False,
            'next_review_scope': 'Compare generic role-neutral mixing owners, especially physically costed evolvable offspring dispersal versus changing the existing locomotion capability envelope, before any implementation or fresh causal panel.',
        },
        'sources': per_source,
        'next_component': NEXT_COMPONENT,
        'selection_qualification': False,
        'V7_authorized': False,
    }
    return {**unsigned, 'report_canonical_sha256': canonical_sha256(unsigned)}


def main() -> None:
    report = audit()
    out = STUDY / 'report.json'
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({
        'classification': report['classification'],
        'report_canonical_sha256': report['report_canonical_sha256'],
        'report_file_sha256': file_sha256(out),
        'summary': report['summary'],
        'next_component': report['next_component'],
    }, ensure_ascii=False))


if __name__ == '__main__':
    main()
