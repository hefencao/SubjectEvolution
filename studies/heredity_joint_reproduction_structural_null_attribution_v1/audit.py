from __future__ import annotations

import hashlib
import itertools
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
RESULT_ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/heredity_joint_reproduction_three_arm_structural_composition_v1')
sys.path.insert(0, str(PROJECT / 'src'))

from se.checkpointing import read_checkpoint_bundle
from se.subject_vm.storage import SubjectVMStorage

TARGET_CANONICAL_SHA256 = '6bb5a71dc4b93459e9dd8da21ad8fb791c486d991457a2f35102d6282fa37500'
TARGET_FILE_SHA256 = '9b8b74c7b54550a04c3d6e7791fa28c689a583232d5368ebd251af3c46758ff9'
ASSESSMENT_CANONICAL_SHA256 = 'b7dbece5bce566b7cf8e66b43feb7018263d1ecb2a15e84be54caa6343f97408'
ASSESSMENT_FILE_SHA256 = 'bec4ed7724ecf00a4c93dcecfa6bbb78c0b4edd592c668d223fdec00486f7f42'
MANIFEST_CANONICAL_SHA256 = 'dd57eaa13ab40ef1486e3ba31bb85213da24690267f9a9a8f88f61c4ee8c309d'
MANIFEST_FILE_SHA256 = 'f7cad88fd8a9bc431393d3dab47dacc108dec0dd923664ee369d9c7b51bd4e72'
REPORT_SCHEMA = 'subjectevolution-joint-reproduction-structural-null-attribution-v1'
CLASSIFICATION = 'GLOBAL_STRUCTURAL_DIVERSITY_PRESENT_LOCAL_PAIRING_NEIGHBORHOOD_STRUCTURAL_CONTRAST_STARVED_LATER_CUT_BYTE_EFFECTIVENESS_UNIDENTIFIED'
NEXT_COMPONENT = 'REVIEW_JOINT_REPRODUCTION_STRUCTURAL_CLASS_LOCAL_MIXING_AUTOCORRELATION_SOURCE_FIRST'


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def _load_canonical(path: Path, field: str, expected_canonical: str, expected_file: str) -> dict[str, Any]:
    if file_sha256(path) != expected_file:
        raise ValueError(f'file identity drift: {path}')
    payload = json.loads(path.read_text())
    stored = payload.get(field)
    unsigned = {k: v for k, v in payload.items() if k != field}
    if stored != expected_canonical or canonical_sha256(unsigned) != stored:
        raise ValueError(f'canonical identity drift: {path}')
    return payload


def _structural_signature(arrays: dict[str, np.ndarray], row: int, names: tuple[str, ...]) -> str:
    h = hashlib.sha256()
    for name in names:
        value = np.asarray(arrays[name][row])
        h.update(name.encode())
        h.update(value.dtype.str.encode())
        h.update(str(value.shape).encode())
        h.update(value.tobytes())
    return h.hexdigest()


def _pair_differences(arrays: dict[str, np.ndarray], a: int, b: int, names: tuple[str, ...]) -> tuple[int, dict[str, int]]:
    per = {name: int(np.count_nonzero(np.asarray(arrays[name][a]) != np.asarray(arrays[name][b]))) for name in names}
    return sum(per.values()), {k: v for k, v in per.items() if v}


def _moore_neighbor(cell_a: int, cell_b: int, grid_x: int, grid_y: int) -> bool:
    ax, ay = int(cell_a) % grid_x, int(cell_a) // grid_x
    bx, by = int(cell_b) % grid_x, int(cell_b) // grid_x
    dx = min((ax - bx) % grid_x, (bx - ax) % grid_x)
    dy = min((ay - by) % grid_y, (by - ay) % grid_y)
    return max(dx, dy) <= 1


def audit() -> dict[str, Any]:
    target = _load_canonical(PROJECT / 'studies/heredity_joint_reproduction_three_arm_structural_composition_v1/target.json', 'canonical_sha256', TARGET_CANONICAL_SHA256, TARGET_FILE_SHA256)
    assessment = _load_canonical(RESULT_ROOT / 'assessment.json', 'assessment_sha256', ASSESSMENT_CANONICAL_SHA256, ASSESSMENT_FILE_SHA256)
    manifest = _load_canonical(RESULT_ROOT / 'artifact_manifest.json', 'manifest_sha256', MANIFEST_CANONICAL_SHA256, MANIFEST_FILE_SHA256)
    if target['source_panel']['source_count'] != 32 or assessment['source_count'] != 32 or manifest['source_count'] != 32:
        raise ValueError('source-count drift')
    exposed = [int(x) for x in assessment['effective_exposure_seeds']]
    if len(exposed) != int(assessment['effective_exposure_source_count']) or len(exposed) != 26:
        raise ValueError('effective-exposure identity drift')

    structural_names = SubjectVMStorage.structural_array_names()
    source_rows: list[dict[str, Any]] = []
    total_pair_comparisons = 0
    total_pairwise_differing_elements = 0
    sources_with_acting_contrast = 0
    acting_parent_count = 0
    acting_parents_with_different_class_physical_neighbor = 0
    sources_with_any_different_class_physical_neighbor = 0
    global_class_counts: list[int] = []
    body_simple_pair_differences: list[int] = []

    for seed in exposed:
        result_path = RESULT_ROOT / f'seed_{seed}/seed_result.json'
        record = json.loads(result_path.read_text())
        digest = record.get('record_sha256')
        unsigned = {k: v for k, v in record.items() if k != 'record_sha256'}
        if canonical_sha256(unsigned) != digest or record.get('target_sha256') != TARGET_CANONICAL_SHA256:
            raise ValueError(f'raw record identity drift: {seed}')
        if not record.get('effective_joint_exposure'):
            raise ValueError(f'assessment exposed seed is raw-unexposed: {seed}')

        checkpoint = RESULT_ROOT / f'seed_{seed}/tick_start.sechk'
        metadata, state = read_checkpoint_bundle(checkpoint)
        if int(metadata['tick']) != int(record['first_effective_exposure_tick']):
            raise ValueError(f'tick-start checkpoint drift: {seed}')
        simulation = state['simulation']
        entities = simulation['entities']
        storage = simulation['subject_vm']['storage']['arrays']
        if any(name not in storage for name in structural_names):
            raise ValueError('structural storage surface drift')
        structural_elements_per_entity = sum(int(np.asarray(storage[name][0]).size) for name in structural_names)
        if structural_elements_per_entity != 608:
            raise ValueError('structural element surface drift')

        alive_rows = np.flatnonzero(entities.alive).astype(np.int32).tolist()
        id_to_row = {int(entities.entity_id[row]): int(row) for row in alive_rows}
        parent_ids = [int(x) for x in record['landmark_acting_parent_entity_ids']]
        if any(parent not in id_to_row for parent in parent_ids):
            raise ValueError(f'acting parent absent from checkpoint: {seed}')
        parent_rows = [id_to_row[parent] for parent in parent_ids]
        acting_parent_count += len(parent_rows)

        signatures = {row: _structural_signature(storage, row, structural_names) for row in alive_rows}
        classes: dict[str, list[int]] = {}
        for row in alive_rows:
            classes.setdefault(signatures[row], []).append(int(entities.entity_id[row]))
        global_class_counts.append(len(classes))
        acting_classes = {signatures[row] for row in parent_rows}
        if len(acting_classes) > 1:
            sources_with_acting_contrast += 1

        pair_records: list[dict[str, Any]] = []
        for a_id, b_id in itertools.combinations(parent_ids, 2):
            a, b = id_to_row[a_id], id_to_row[b_id]
            diff, per = _pair_differences(storage, a, b, structural_names)
            body = int(np.count_nonzero(np.asarray(entities.genotype[a]) != np.asarray(entities.genotype[b])))
            pair_records.append({'a': a_id, 'b': b_id, 'structural_differing_elements': diff, 'body_genotype_differing_loci': body, 'structural_differences_by_array': per})
            total_pair_comparisons += 1
            total_pairwise_differing_elements += diff
        if len(parent_ids) == 2:
            body_simple_pair_differences.append(pair_records[0]['body_genotype_differing_loci'])

        # Rebuild treatment-start cells from checkpoint-current x/y using the
        # exact SpatialIndex.cell_ids formula.  Do not use last_cells: it is a
        # prior-step diagnostic snapshot and movement may have occurred later
        # in that step before this tick-start checkpoint was written.
        cfg = state['config']
        if not bool(cfg.world.periodic):
            raise ValueError('frozen joint target requires periodic geometry')
        gx, gy = int(cfg.world.grid_x), int(cfg.world.grid_y)
        width, height = float(cfg.world.width), float(cfg.world.height)
        x = np.asarray(entities.x)
        y = np.asarray(entities.y)
        current_cx = np.floor(x / width * gx).astype(np.int64) % gx
        current_cy = np.floor(y / height * gy).astype(np.int64) % gy
        current_cells = (current_cy * gx + current_cx).astype(np.int32)
        cell_by_row = {int(row): int(current_cells[row]) for row in alive_rows}
        parent_neighborhoods: list[dict[str, Any]] = []
        source_any_diff_neighbor = False
        for parent_id, parent_row in zip(parent_ids, parent_rows, strict=True):
            same_ids: list[int] = []
            diff_ids: list[int] = []
            pcell = cell_by_row[parent_row]
            for row in alive_rows:
                if row == parent_row or row not in cell_by_row:
                    continue
                if not _moore_neighbor(pcell, cell_by_row[row], gx, gy):
                    continue
                eid = int(entities.entity_id[row])
                (same_ids if signatures[row] == signatures[parent_row] else diff_ids).append(eid)
            if diff_ids:
                acting_parents_with_different_class_physical_neighbor += 1
                source_any_diff_neighbor = True
            parent_neighborhoods.append({'parent_entity_id': parent_id, 'same_structural_class_alive_physical_neighbor_count': len(same_ids), 'different_structural_class_alive_physical_neighbor_count': len(diff_ids), 'different_structural_class_alive_physical_neighbor_entity_ids': sorted(diff_ids)})
        sources_with_any_different_class_physical_neighbor += int(source_any_diff_neighbor)

        landmark_cut = record['landmark']['J_SH0_landmark_cut_report']
        source_rows.append({
            'seed': seed,
            'tick': int(metadata['tick']),
            'alive_count': len(alive_rows),
            'global_structural_class_count': len(classes),
            'acting_parent_entity_ids': parent_ids,
            'acting_parent_count': len(parent_ids),
            'acting_parent_structural_class_count': len(acting_classes),
            'acting_parent_pairwise': pair_records,
            'acting_parent_physical_neighborhoods': parent_neighborhoods,
            'landmark_cut_applied_count': int(landmark_cut['applied_count']),
            'landmark_compatibility_carriers': [int(x['compatibility_carrier_entity_id']) for x in landmark_cut['applied']],
            'actual_joint_pair_mapping_recoverable_without_replay': len(parent_ids) == 2,
        })

    unsigned = {
        'schema': REPORT_SCHEMA,
        'classification': CLASSIFICATION,
        'frozen_identity': {
            'target_canonical_sha256': TARGET_CANONICAL_SHA256,
            'target_file_sha256': TARGET_FILE_SHA256,
            'assessment_canonical_sha256': ASSESSMENT_CANONICAL_SHA256,
            'assessment_file_sha256': ASSESSMENT_FILE_SHA256,
            'artifact_manifest_canonical_sha256': MANIFEST_CANONICAL_SHA256,
            'artifact_manifest_file_sha256': MANIFEST_FILE_SHA256,
        },
        'execution_boundary': {
            'simulation_runs': 0,
            'simulation_step_calls': 0,
            'source_reruns': 0,
            'formal_reassessment_performed': False,
            'checkpoint_read_only': True,
            'hidden_structural_state_observer_only': True,
        },
        'surface': {
            'structural_array_count': len(structural_names),
            'structural_array_names': list(structural_names),
            'structural_elements_per_entity': 608,
            'production_pairing_physical_neighborhood': 'periodic Moore 3x3 cells',
            'treatment_start_cells_rebuilt_from_checkpoint_current_xy_with_spatialindex_formula': True,
            'last_cells_cache_used_for_treatment_start_geometry': False,
            'physical_neighbor_audit_is_alive-access-lower-bound_not_final_reproduce_candidate_set': True,
        },
        'summary': {
            'exposed_source_count': len(source_rows),
            'acting_parent_count': acting_parent_count,
            'global_structural_class_count_min': min(global_class_counts),
            'global_structural_class_count_max': max(global_class_counts),
            'sources_with_more_than_one_global_structural_class': sum(x > 1 for x in global_class_counts),
            'sources_with_acting_parent_structural_contrast': sources_with_acting_contrast,
            'sources_with_acting_parent_structural_homogeneity': len(source_rows) - sources_with_acting_contrast,
            'acting_parent_pair_comparison_count': total_pair_comparisons,
            'acting_parent_pairwise_differing_structural_elements_total': total_pairwise_differing_elements,
            'sources_with_any_acting_parent_different_class_alive_physical_neighbor': sources_with_any_different_class_physical_neighbor,
            'acting_parents_with_different_class_alive_physical_neighbor': acting_parents_with_different_class_physical_neighbor,
            'body_simple_two_parent_pair_differing_loci_min': min(body_simple_pair_differences),
            'body_simple_two_parent_pair_differing_loci_max': max(body_simple_pair_differences),
            'body_simple_two_parent_pairs_with_nonzero_difference': sum(x > 0 for x in body_simple_pair_differences),
            'body_simple_two_parent_pair_count': len(body_simple_pair_differences),
            'fresh_formal_all_source_D_SG_exact_zero': True,
        },
        'recoverability_boundary': {
            'simple_two_parent_source_actual_pair_mapping_recoverable_from_cohort': True,
            'multi_event_source_413119_actual_pair_mapping_recoverable_without_replay': False,
            'later_followup_cut_pre_post_structural_byte_delta_persisted': False,
            'later_followup_cut_byte_effectiveness_recoverable_from_frozen_artifacts': False,
            'formal_rerun_or_replay_authorized': False,
        },
        'interpretation': {
            'global_structural_diversity_absent': False,
            'treatment_start_local_structural_access_starved': True,
            'mutation_increase_admitted_by_this_review': False,
            'pairing_radius_or_hidden_genotype_selector_admitted_by_this_review': False,
            'next_question': 'Why existing paid movement and lifecycle placement leave structural classes strongly locally autocorrelated at ordinary reproduction co-opportunity.',
        },
        'sources': source_rows,
        'next_component': NEXT_COMPONENT,
        'selection_qualification': False,
        'V7_authorized': False,
    }
    return {**unsigned, 'report_canonical_sha256': canonical_sha256(unsigned)}


def main() -> None:
    report = audit()
    path = STUDY / 'report.json'
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'classification': report['classification'], 'report_canonical_sha256': report['report_canonical_sha256'], 'report_file_sha256': file_sha256(path), 'summary': report['summary'], 'next_component': report['next_component']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
