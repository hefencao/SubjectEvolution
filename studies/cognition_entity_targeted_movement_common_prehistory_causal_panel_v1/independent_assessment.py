from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path
from typing import Any

from contract import (
    ARTIFACT_MANIFEST_SCHEMA, ASSESSMENT_SCHEMA, EXECUTION_SCHEMA, RESULT_ROOT,
    SEEDS, SEED_RESULT_SCHEMA, canonical_sha256, classify_primary, file_sha256, verify_target,
)


def _load_seed(path: Path, seed: int, target_sha: str) -> dict[str, Any]:
    data = json.loads(path.read_text())
    digest = data.get('record_sha256')
    unsigned = {k: v for k, v in data.items() if k != 'record_sha256'}
    if data.get('schema') != SEED_RESULT_SCHEMA or data.get('seed') != seed or data.get('target_sha256') != target_sha:
        raise ValueError(f'seed identity drift: {seed}')
    if canonical_sha256(unsigned) != digest:
        raise ValueError(f'seed record checksum drift: {seed}')
    return data


def _summary(values: list[float]) -> dict[str, float]:
    if not values:
        return {'mean': 0.0, 'median': 0.0, 'min': 0.0, 'max': 0.0}
    return {
        'mean': float(statistics.fmean(values)), 'median': float(statistics.median(values)),
        'min': float(min(values)), 'max': float(max(values)),
    }


def assess(*, target: Path, result_root: Path) -> dict[str, Any]:
    info = verify_target(target)
    if result_root.resolve() != RESULT_ROOT.resolve():
        raise ValueError('assessment requires frozen result root')
    if list(result_root.glob('_partial_seed_*')):
        raise RuntimeError('partial source exists; assessment forbidden')
    assessment_path = result_root / 'assessment.json'
    manifest_path = result_root / 'artifact_manifest.json'
    if assessment_path.exists() or manifest_path.exists():
        raise FileExistsError('independent assessment is single-use')

    records: list[dict[str, Any]] = []
    artifacts: list[dict[str, Any]] = []
    for seed in SEEDS:
        path = result_root / f'seed_{seed}' / 'seed_result.json'
        if not path.is_file(): raise FileNotFoundError(path)
        record = _load_seed(path, seed, info['target_sha256'])
        records.append(record)
        artifacts.append({'seed': seed, 'path': str(path.relative_to(result_root)), 'sha256': file_sha256(path), 'record_sha256': record['record_sha256']})

    execution_path = result_root / 'execution.json'
    if not execution_path.is_file(): raise FileNotFoundError(execution_path)
    execution = json.loads(execution_path.read_text())
    if execution.get('schema') != EXECUTION_SCHEMA or execution.get('target_sha256') != info['target_sha256']:
        raise ValueError('execution identity drift')
    if execution.get('completed_source_count') != len(SEEDS) or execution.get('partial_source_count') != 0 or execution.get('scientific_assessment_performed') is not False:
        raise ValueError('execution completeness/assessment boundary drift')
    artifacts.append({'path': 'execution.json', 'sha256': file_sha256(execution_path)})

    primary = [float(r['primary_delta']) for r in records]
    effective = sum(bool(r['effective_steering_exposure']) for r in records)
    classification = classify_primary(primary, effective_exposure_source_count=effective)
    exposed = [r for r in records if r['effective_steering_exposure']]
    secondary_keys = sorted({key for r in exposed for key in r.get('deltas', {}) if key != 'D_contact256'})
    secondary = {
        key: _summary([float(r['deltas'][key]) for r in exposed if key in r.get('deltas', {})])
        for key in secondary_keys
    }
    support = {
        'effective_source_count': int(effective),
        'no_exposure_source_count': int(len(SEEDS) - effective),
        'landmark_pair_count_total': int(sum(int(r.get('landmark_pair_count', 0)) for r in records)),
        'first_effective_exposure_ticks': [r.get('first_effective_exposure_tick') for r in exposed],
    }
    unsigned_manifest = {
        'schema': ARTIFACT_MANIFEST_SCHEMA, 'target_sha256': info['target_sha256'],
        'source_count': len(records), 'artifacts': artifacts,
    }
    manifest = {**unsigned_manifest, 'canonical_sha256': canonical_sha256(unsigned_manifest)}
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')

    unsigned = {
        'schema': ASSESSMENT_SCHEMA, 'target_sha256': info['target_sha256'],
        'classification': classification, 'primary_values_all_sources': primary,
        'primary_summary': _summary(primary), 'support': support,
        'secondary_exposed_source_delta_summaries': secondary,
        'artifact_manifest_canonical_sha256': manifest['canonical_sha256'],
        'secondary_can_rescue_primary': False,
        'structural_class_used_in_primary_or_anchor': False,
        'selection_qualification': False, 'V7_authorized': False,
        'claim_boundary': 'Assessment may qualify only the preregistered all-source causal effect of physical target-bearing steering on fixed 1..256 target-pair one-cell contact persistence. Heterotypic contact, reproduction and ecology are secondary and cannot rescue a failed primary. Selection/V7 remain unqualified.',
    }
    result = {**unsigned, 'canonical_sha256': canonical_sha256(unsigned)}
    assessment_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    return result


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--target', type=Path, required=True)
    ap.add_argument('--result-root', type=Path, default=RESULT_ROOT)
    args = ap.parse_args()
    result = assess(target=args.target.resolve(), result_root=args.result_root.resolve())
    print(json.dumps({'classification': result['classification']['status'], 'canonical_sha256': result['canonical_sha256']}))


if __name__ == '__main__':
    main()
