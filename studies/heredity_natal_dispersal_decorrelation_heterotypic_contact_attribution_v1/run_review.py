from __future__ import annotations

import argparse
import hashlib
import json
import statistics
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
RESULT_ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/heredity_natal_dispersal_common_prehistory_causal_panel_v2')
TARGET_PATH = PROJECT / 'studies/heredity_natal_dispersal_common_prehistory_causal_panel_v2/target.json'
TARGET_CANONICAL = '5d2a47c310a5961a916e262b79697cfa1ac6fc06bc80fdabff52a1153fd304c5'
TARGET_FILE_SHA = '3cb46974c8723c6ed8b7e09449f73f1dd82d347c4ba7a576999c94b6f5795115'
EXECUTION_FILE_SHA = 'af18f6825cebc56d5e5fd1baadcbb47fcda3f729e1ac0f89d96163180bbbc7ce'
ASSESSMENT_CANONICAL = '688486e5d4d7973938eadf42668a9bed802c95368a18aeaea65536031539b6ca'
ASSESSMENT_FILE_SHA = 'bf5fff45fb78cdbf06d1173d429e9387cd91bc96682401ce769a40edb0b0c13b'
MANIFEST_CANONICAL = '3455c24269b87ed6054d36c0c9f9449b633932d7dc2e4aed3f300f31d6f5063f'
MANIFEST_FILE_SHA = '9a3659e74b6871a8c1a08595c8e19cd5ee66a58bf3e85044b1955768a6517231'
RAW_IDENTITY_DIGEST = '0ba0c10ee33bd6679d8629de1e52ca541a7b2bdf37345c5826c7bf5bf3517c0d'
SEEDS = tuple(range(418101, 418133))
NEXT = 'REVIEW_ROLE_NEUTRAL_HETEROTYPIC_CONTACT_OWNER_ADMISSION_SOURCE_FIRST'
CLASSIFICATION = 'EARLY_DECORRELATION_PRIMARILY_SAME_CLASS_CONTACT_DILUTION_HETEROTYPIC_CONTACT_NOT_INCREASED_JOINT_TRANSACTION_ACTIVE_CANDIDACY_FUNNEL_UNRESOLVED'

SOURCE_PATHS = (
    'studies/heredity_natal_dispersal_common_prehistory_causal_panel_v2/observer.py',
    'studies/heredity_natal_dispersal_common_prehistory_causal_panel_v2/run_panel.py',
    'src/se/runtime/sim.py',
    'src/se/runtime/reproduction_transaction.py',
)


def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def summary(values: list[float]) -> dict[str, Any]:
    vals = [float(x) for x in values]
    return {
        'positive': sum(x > 0.0 for x in vals),
        'zero': sum(x == 0.0 for x in vals),
        'negative': sum(x < 0.0 for x in vals),
        'mean': float(statistics.mean(vals)),
        'median': float(statistics.median(vals)),
        'min': float(min(vals)),
        'max': float(max(vals)),
    }


def heterotypic_edges(spatial: dict[str, Any]) -> float:
    return float(spatial['local_edge_count']) * (1.0 - float(spatial['same_structural_class_local_edge_fraction']))


def raw_identity_digest(rows: list[dict[str, Any]]) -> str:
    payload = []
    for row in rows:
        seed = int(row['seed'])
        path = RESULT_ROOT / f'seed_{seed}/seed_result.json'
        payload.append((seed, f'seed_{seed}/seed_result.json', file_sha(path), str(row['record_sha256'])))
    return canonical_sha(payload)


def source_contract() -> dict[str, Any]:
    texts = {p: (PROJECT / p).read_text() for p in SOURCE_PATHS}
    required = {
        SOURCE_PATHS[0]: ['local_edge_count', 'same_structural_class_local_edge_fraction', 'alive_different_structural_class_neighbor_fraction_within_one_cell'],
        SOURCE_PATHS[1]: ['reproduction_accepted_from_landmark', 'two_parent_birth_count_from_landmark', 'cross_structural_two_parent_birth_count'],
        SOURCE_PATHS[2]: ['stats.reproduction_eligible', 'stats.reproduction_proposals', 'stats.reproduction_accepted'],
        SOURCE_PATHS[3]: ['ordered_candidate_rows', '_local_pair_ids'],
    }
    for path, tokens in required.items():
        for token in tokens:
            if token not in texts[path]:
                raise ValueError(f'missing source-contract token {token!r} in {path}')
    return {
        'source_shas': {p: file_sha(PROJECT / p) for p in SOURCE_PATHS},
        'frozen_raw_has_per_tick_reproduction_eligible': False,
        'frozen_raw_has_per_tick_reproduction_proposals': False,
        'frozen_raw_has_successful_reproduce_intent_total': True,
        'frozen_raw_has_joint_two_parent_realization_total': True,
        'frozen_raw_has_cross_structural_two_parent_realization_total': True,
        'candidacy_gap': 'runtime owns reproduction_eligible/proposals, but v2 frozen raw record persists only reproduction_accepted totals; local-contact -> eligible/proposal conversion cannot be reconstructed exactly',
    }


def build_review() -> dict[str, Any]:
    if file_sha(TARGET_PATH) != TARGET_FILE_SHA:
        raise ValueError('target file drift')
    target = json.loads(TARGET_PATH.read_text())
    if target.get('canonical_sha256') != TARGET_CANONICAL:
        raise ValueError('target canonical drift')
    if file_sha(RESULT_ROOT / 'execution.json') != EXECUTION_FILE_SHA:
        raise ValueError('execution drift')
    if file_sha(RESULT_ROOT / 'assessment.json') != ASSESSMENT_FILE_SHA:
        raise ValueError('assessment file drift')
    assessment = json.loads((RESULT_ROOT / 'assessment.json').read_text())
    if assessment.get('assessment_sha256') != ASSESSMENT_CANONICAL:
        raise ValueError('assessment canonical drift')
    if file_sha(RESULT_ROOT / 'artifact_manifest.json') != MANIFEST_FILE_SHA:
        raise ValueError('manifest file drift')
    manifest = json.loads((RESULT_ROOT / 'artifact_manifest.json').read_text())
    if manifest.get('manifest_sha256') != MANIFEST_CANONICAL:
        raise ValueError('manifest canonical drift')

    rows = [json.loads((RESULT_ROOT / f'seed_{s}/seed_result.json').read_text()) for s in SEEDS]
    if [int(r['seed']) for r in rows] != list(SEEDS):
        raise ValueError('seed order drift')
    artifacts = manifest.get('artifacts', [])
    if len(artifacts) != 33:
        raise ValueError('artifact manifest size drift')
    manifest_by_seed = {int(a['seed']): a for a in artifacts if 'seed' in a}
    if set(manifest_by_seed) != set(SEEDS):
        raise ValueError('artifact manifest seed drift')
    for row in rows:
        seed = int(row['seed'])
        art = manifest_by_seed[seed]
        path = RESULT_ROOT / str(art['path'])
        if file_sha(path) != art['sha256'] or str(row['record_sha256']) != str(art['record_sha256']):
            raise ValueError(f'artifact manifest raw identity drift at {seed}')
    execution_art = next((a for a in artifacts if a.get('kind') == 'execution'), None)
    if execution_art is None or execution_art.get('sha256') != EXECUTION_FILE_SHA:
        raise ValueError('artifact manifest execution identity drift')

    checkpoints: dict[str, Any] = {}
    for cp in ('256', '512', '1024'):
        local_delta: list[float] = []
        hetero_delta: list[float] = []
        different_neighbor_delta: list[float] = []
        same_excess_delta: list[float] = []
        nearest_delta: list[float] = []
        parent_child_delta: list[float] = []
        totals = {'T_local_edges': 0.0, 'C_local_edges': 0.0, 'T_heterotypic_edges': 0.0, 'C_heterotypic_edges': 0.0}
        alive_values: set[int] = set()
        for row in rows:
            t = row['arms']['T']['observer_checkpoints'][cp]['spatial']
            c = row['arms']['C']['observer_checkpoints'][cp]['spatial']
            alive_values.update((int(t['alive_count']), int(c['alive_count'])))
            th, ch = heterotypic_edges(t), heterotypic_edges(c)
            totals['T_local_edges'] += float(t['local_edge_count'])
            totals['C_local_edges'] += float(c['local_edge_count'])
            totals['T_heterotypic_edges'] += th
            totals['C_heterotypic_edges'] += ch
            local_delta.append(float(t['local_edge_count']) - float(c['local_edge_count']))
            hetero_delta.append(th - ch)
            different_neighbor_delta.append(float(t['alive_different_structural_class_neighbor_fraction_within_one_cell']) - float(c['alive_different_structural_class_neighbor_fraction_within_one_cell']))
            same_excess_delta.append(float(t['same_structural_class_local_edge_excess']) - float(c['same_structural_class_local_edge_excess']))
            nearest_delta.append(float(t['nearest_different_structural_class_cell_distance']['mean']) - float(c['nearest_different_structural_class_cell_distance']['mean']))
            parent_child_delta.append(float(t['post_landmark_alive_physical_parent_child_distance']['mean']) - float(c['post_landmark_alive_physical_parent_child_distance']['mean']))
        if alive_values != {64}:
            raise ValueError(f'alive checkpoint population drift at {cp}: {sorted(alive_values)}')
        totals['T_same_class_edges'] = totals['T_local_edges'] - totals['T_heterotypic_edges']
        totals['C_same_class_edges'] = totals['C_local_edges'] - totals['C_heterotypic_edges']
        checkpoints[cp] = {
            'alive_count_each_arm_each_source': 64,
            'totals': totals,
            'local_edge_count_delta': summary(local_delta),
            'heterotypic_local_edge_count_delta': summary(hetero_delta),
            'different_class_neighbor_fraction_delta': summary(different_neighbor_delta),
            'same_class_local_edge_excess_delta': summary(same_excess_delta),
            'nearest_different_class_mean_cell_distance_delta': summary(nearest_delta),
            'parent_child_mean_cell_distance_delta': summary(parent_child_delta),
        }

    births_identity_sources = 0
    joint_rate_delta: list[float] = []
    totals = {k: 0 for k in ['T_reproduction_accepted','C_reproduction_accepted','T_births','C_births','T_two_parent','C_two_parent','T_cross_structural_two_parent','C_cross_structural_two_parent']}
    for row in rows:
        ok = True
        for arm in ('T', 'C'):
            a = row['arms'][arm]
            ok = ok and int(a['births_from_landmark']) == int(a['reproduction_accepted_from_landmark']) - int(a['two_parent_birth_count_from_landmark'])
        births_identity_sources += int(ok)
        t, c = row['arms']['T'], row['arms']['C']
        tr, cr = int(t['reproduction_accepted_from_landmark']), int(c['reproduction_accepted_from_landmark'])
        tt, ct = int(t['two_parent_birth_count_from_landmark']), int(c['two_parent_birth_count_from_landmark'])
        joint_rate_delta.append((2.0 * tt / tr if tr else 0.0) - (2.0 * ct / cr if cr else 0.0))
        totals['T_reproduction_accepted'] += tr; totals['C_reproduction_accepted'] += cr
        totals['T_births'] += int(t['births_from_landmark']); totals['C_births'] += int(c['births_from_landmark'])
        totals['T_two_parent'] += tt; totals['C_two_parent'] += ct
        totals['T_cross_structural_two_parent'] += int(t['two_parent_birth_count_with_structurally_different_parents_from_landmark'])
        totals['C_cross_structural_two_parent'] += int(c['two_parent_birth_count_with_structurally_different_parents_from_landmark'])

    reproduction = {
        'totals': totals,
        'births_equals_successful_reproduce_intents_minus_two_parent_events_source_exact_count': births_identity_sources,
        'aggregate_joint_acting_parent_participation_fraction_T': 2.0 * totals['T_two_parent'] / totals['T_reproduction_accepted'],
        'aggregate_joint_acting_parent_participation_fraction_C': 2.0 * totals['C_two_parent'] / totals['C_reproduction_accepted'],
        'per_source_joint_participation_fraction_delta': summary(joint_rate_delta),
        'cross_structural_fraction_of_two_parent_events_T': totals['T_cross_structural_two_parent'] / totals['T_two_parent'],
        'cross_structural_fraction_of_two_parent_events_C': totals['C_cross_structural_two_parent'] / totals['C_two_parent'],
    }

    review = {
        'schema': 'subjectevolution-natal-dispersal-decorrelation-heterotypic-contact-attribution-v1',
        'classification': CLASSIFICATION,
        'target_canonical_sha256': TARGET_CANONICAL,
        'execution_file_sha256': EXECUTION_FILE_SHA,
        'assessment_canonical_sha256': ASSESSMENT_CANONICAL,
        'assessment_file_sha256': ASSESSMENT_FILE_SHA,
        'artifact_manifest_canonical_sha256': MANIFEST_CANONICAL,
        'artifact_manifest_file_sha256': MANIFEST_FILE_SHA,
        'raw_record_identity_digest_recorded_v0519': RAW_IDENTITY_DIGEST,
        'artifact_manifest_raw_files_verified': 32,
        'source_count': len(rows),
        'simulation_runs': 0,
        'simulation_step_calls': 0,
        'source_reruns': 0,
        'formal_reassessment_performed': False,
        'parameter_changes': 0,
        'primary_assessment': {
            'effective_exposure_source_count': assessment['effective_birth_exposure_source_count'],
            'positive': assessment['primary_direction_assessment']['positive_all_source_D_mix_count'],
            'zero': sum(float(x) == 0.0 for x in assessment['primary_all_source_D_mix_values']),
            'negative': sum(float(x) < 0.0 for x in assessment['primary_all_source_D_mix_values']),
            'median': assessment['primary_direction_assessment']['all_source_D_mix_median'],
            'qualified': assessment['primary_direction_assessment']['development_grade_positive_local_structural_mixing_effect'],
        },
        'spatial_checkpoints': checkpoints,
        'reproduction_funnel': reproduction,
        'source_contract': source_contract(),
        'supported_attribution': [
            'natal settlement strongly expresses and causes early parent-child spatial decorrelation',
            'at +256 most local-contact reduction is same-class edge removal, not creation of heterotypic edges',
            'heterotypic local-edge totals do not show sustained treatment increase at +256/+512/+1024',
            'joint two-parent transaction remains active and aggregate joint participation among successful REPRODUCE intents increases, while cross-structural two-parent totals remain 3 versus 3',
        ],
        'unresolved': [
            'frozen raw does not persist per-tick reproduction_eligible or reproduction_proposals, so heterotypic local contact -> eligible/proposal -> successful REPRODUCE candidacy cannot be exactly decomposed',
            'the result does not identify a better natal distance or cost and does not establish that active mate search is required',
        ],
        'rejected_shortcuts': [
            'increase natal max distance because D_mix failed',
            'reduce or remove natal energy cost',
            'expand pairing radius/density',
            'increase mutation or structural mutation',
            'hidden structural/genotype/lineage selector',
            'directly admit reproduction-specific active mate search',
        ],
        'next_p0': NEXT,
        'selection_qualification': False,
        'V7_authorized': False,
    }
    review['review_canonical_sha256'] = canonical_sha(review)
    return review


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--write', action='store_true')
    args = ap.parse_args()
    review = build_review()
    if args.write:
        (STUDY / 'review.json').write_text(json.dumps(review, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'status':'PASS','classification':review['classification'],'canonical_sha256':review['review_canonical_sha256'],'simulation_step_calls':0,'next_p0':review['next_p0']}, ensure_ascii=False))

if __name__ == '__main__':
    main()
