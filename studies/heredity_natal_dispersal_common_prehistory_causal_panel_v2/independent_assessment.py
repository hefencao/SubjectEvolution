from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from pathlib import Path
from typing import Any

STUDY = Path(__file__).resolve().parent
sys.path.insert(0, str(STUDY))
from contract import (
    ARTIFACT_MANIFEST_SCHEMA, ASSESSMENT_SCHEMA, MAXIMUM_TOTAL_WORLD_STEPS,
    PRIMARY_ENDPOINT, RESULT_ROOT, SEEDS, SEED_RESULT_SCHEMA,
    canonical_sha256, classify_primary, file_sha256, verify_target,
)


def _load(path: Path, seed: int, target_sha: str) -> dict[str, Any]:
    data = json.loads(path.read_text())
    digest = data.get('record_sha256')
    unsigned = {k: v for k, v in data.items() if k != 'record_sha256'}
    if data.get('schema') != SEED_RESULT_SCHEMA or data.get('seed') != seed or data.get('target_sha256') != target_sha or canonical_sha256(unsigned) != digest:
        raise ValueError(f'seed result identity/checksum mismatch: {path}')
    if data.get('scientific_assessment_performed') is not False or data.get('selection_qualification') is not False or data.get('V7_authorized') is not False:
        raise ValueError('runner exceeded claim boundary')
    primary = float(data.get('primary_delta'))
    if not math.isfinite(primary) or primary != float(data.get('deltas', {}).get('D_mix')):
        raise ValueError('primary D_mix invalid')
    validity = data.get('validity', {})
    if validity.get('same_enabled_common_prehistory') is not True or validity.get('hidden_state_used_for_anchor') is not False:
        raise ValueError('common-prehistory/anchor validity drift')
    if data['effective_birth_exposure']:
        required = (
            'rolling_tick_start_checkpoint_exact', 'same_enabled_branch_config', 'branch_configs_equal_expected_replay_config',
            'branch_prestate_semantic_exact', 'landmark_allocation_exact',
            'control_landmark_exact_to_discarded_common_scout', 'landmark_newborn_genotype_exact',
            'landmark_preexisting_entity_rows_exact', 'landmark_two_parent_observer_exact',
        )
        if not all(validity.get(key) is True for key in required):
            raise ValueError('exposed source validity gate failed')
        if validity.get('structural_class_used_only_as_outcome_or_secondary_observer') is not True:
            raise ValueError('structural observer boundary drift')
        if validity.get('post_treatment_realized_dispersal_used_as_censor_or_gate') is not False:
            raise ValueError('post-treatment support incorrectly used as gate')
        if data['arms'] is None or data['landmark_acting_parent_count'] <= 0:
            raise ValueError('exposed source missing arms/landmark parent cohort')
        endpoint_t = float(data['arms']['T'][PRIMARY_ENDPOINT])
        endpoint_c = float(data['arms']['C'][PRIMARY_ENDPOINT])
        if abs((endpoint_t - endpoint_c) - primary) > 1e-12:
            raise ValueError('primary endpoint identity drift')
    else:
        if primary != 0.0 or data.get('arms') is not None or data.get('landmark_acting_parent_count') != 0:
            raise ValueError('unexposed all-source zero rule drift')
        if validity.get('all_source_zero_rule_applied') is not True:
            raise ValueError('unexposed zero rule missing')
    return data


def _summary(values: list[float]) -> dict[str, float]:
    if not values:
        return {'mean': 0.0, 'median': 0.0}
    return {'mean': float(statistics.mean(values)), 'median': float(statistics.median(values))}


def assess(*, target: Path, result_root: Path) -> dict[str, Any]:
    info = verify_target(target)
    if result_root.resolve() != RESULT_ROOT.resolve():
        raise ValueError('assessment requires frozen result root')
    if list(result_root.glob('_partial_seed_*')):
        raise RuntimeError('partial source exists')
    assessment_path = result_root / 'assessment.json'
    manifest_path = result_root / 'artifact_manifest.json'
    if assessment_path.exists() or manifest_path.exists():
        raise FileExistsError('independent assessment is single-use')
    records: list[dict[str, Any]] = []
    artifacts: list[dict[str, Any]] = []
    for seed in SEEDS:
        path = result_root / f'seed_{seed}' / 'seed_result.json'
        if not path.is_file():
            raise FileNotFoundError(path)
        record = _load(path, seed, info['target_sha256'])
        records.append(record)
        artifacts.append({'seed': seed, 'path': str(path.relative_to(result_root)), 'sha256': file_sha256(path), 'record_sha256': record['record_sha256']})
    execution_path = result_root / 'execution.json'
    if not execution_path.is_file():
        raise FileNotFoundError(execution_path)
    execution = json.loads(execution_path.read_text())
    if execution.get('target_sha256') != info['target_sha256'] or execution.get('completed_source_count') != len(SEEDS) or execution.get('partial_source_count') != 0 or execution.get('scientific_assessment_performed') is not False:
        raise ValueError('execution manifest gate failed')
    artifacts.append({'kind': 'execution', 'path': 'execution.json', 'sha256': file_sha256(execution_path)})
    manifest = {'schema': ARTIFACT_MANIFEST_SCHEMA, 'target_sha256': info['target_sha256'], 'source_count': len(records), 'artifacts': artifacts}
    manifest['manifest_sha256'] = canonical_sha256(manifest)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')

    exposed = [r for r in records if r['effective_birth_exposure']]
    primary = [float(r['deltas']['D_mix']) for r in records]
    direction = classify_primary(primary, effective_exposure_source_count=len(exposed))
    world_steps = sum(int(r['world_steps']) for r in records)
    secondary_names = (
        'final_alive', 'births_from_landmark', 'deaths_from_landmark',
        'reproduction_accepted_from_landmark', 'harvested_energy_from_landmark',
        'two_parent_birth_count_from_landmark', 'cross_structural_two_parent_birth_count_from_landmark',
        'landmark_parent_living_descendant_ancestry_mass_per_parent',
    )
    secondary = {
        name: _summary([float(r['deltas'].get(name, 0.0)) for r in records])
        for name in secondary_names
    }
    treatment_expression_rows = sum(int((r.get('arms') or {}).get('T', {}).get('expression_support', {}).get('rows', 0)) for r in records)
    treatment_nonzero_rows = sum(int((r.get('arms') or {}).get('T', {}).get('expression_support', {}).get('nonzero_realized_rows', 0)) for r in records)
    treatment_realized_sum = sum(float((r.get('arms') or {}).get('T', {}).get('expression_support', {}).get('realized_distance_sum', 0.0)) for r in records)
    treatment_energy_debit_sum = sum(float((r.get('arms') or {}).get('T', {}).get('expression_support', {}).get('energy_debit_sum', 0.0)) for r in records)
    control_cut_rows = sum(int((r.get('arms') or {}).get('C', {}).get('expression_support', {}).get('cut_rows', 0)) for r in records)
    assessment = {
        'schema': ASSESSMENT_SCHEMA,
        'target_sha256': info['target_sha256'],
        'artifact_manifest_sha256': manifest['manifest_sha256'],
        'source_count': len(records),
        'panel_complete': len(records) == len(SEEDS),
        'world_steps_observed': world_steps,
        'world_step_budget_respected': world_steps <= MAXIMUM_TOTAL_WORLD_STEPS,
        'effective_birth_exposure_source_count': len(exposed),
        'effective_birth_exposure_seeds': [int(r['seed']) for r in exposed],
        'primary_all_source_D_mix_values': primary,
        'primary_direction_assessment': direction,
        'secondary_all_source_deltas': secondary,
        'expression_support': {
            'treatment_settlement_rows': treatment_expression_rows,
            'treatment_nonzero_realized_rows': treatment_nonzero_rows,
            'treatment_realized_distance_sum': treatment_realized_sum,
            'treatment_energy_debit_sum': treatment_energy_debit_sum,
            'control_expression_cut_rows': control_cut_rows,
            'post_treatment_expression_used_as_censor_or_gate': False,
        },
        'hidden_structural_genotype_lineage_fitness_used_for_source_anchor_or_treatment_selection': False,
        'selection_qualification': False,
        'V7_authorized': False,
        'claim_boundary': 'Assessment may qualify only the preregistered all-source causal effect of natal-dispersal expression on the local structural-mixing endpoint. Ecology, two-parent/cross-structural reproduction and ancestry are secondary consequence layers and cannot rescue a failed primary. Selection and V7 remain unqualified.',
        'source_summaries': [
            {
                'seed': int(r['seed']), 'effective_birth_exposure': bool(r['effective_birth_exposure']),
                'first_effective_exposure_tick': r['first_effective_exposure_tick'],
                'D_mix': float(r['deltas']['D_mix']), 'record_sha256': r['record_sha256'],
            }
            for r in records
        ],
    }
    assessment['assessment_sha256'] = canonical_sha256(assessment)
    assessment_path.write_text(json.dumps(assessment, ensure_ascii=False, indent=2) + '\n')
    return assessment


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--target', required=True, type=Path)
    ap.add_argument('--result-root', type=Path, default=RESULT_ROOT)
    args = ap.parse_args()
    result = assess(target=args.target.resolve(), result_root=args.result_root.resolve())
    print(json.dumps({
        'status': result['primary_direction_assessment']['status'],
        'effective_birth_exposure_source_count': result['effective_birth_exposure_source_count'],
        'assessment_sha256': result['assessment_sha256'],
        'selection_qualification': False, 'V7_authorized': False,
    }))


if __name__ == '__main__':
    main()
