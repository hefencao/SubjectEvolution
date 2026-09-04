from __future__ import annotations
import argparse, json, statistics
from pathlib import Path
from typing import Any
from contract import (
    ALL_STAGE_ORDER, ARTIFACT_MANIFEST_SCHEMA, ASSESSMENT_SCHEMA, EXECUTION_SCHEMA,
    RESULT_ROOT, SEEDS, SEED_RESULT_SCHEMA, STAGE_ORDER, canonical_sha256, file_sha256, verify_target,
)


def load_seed(path: Path, seed: int, target_sha: str) -> dict[str, Any]:
    data = json.loads(path.read_text()); rec = data.get('record_sha256')
    unsigned = {k: v for k, v in data.items() if k != 'record_sha256'}
    if data.get('schema') != SEED_RESULT_SCHEMA or data.get('seed') != seed or data.get('target_sha256') != target_sha:
        raise ValueError(f'seed identity drift {seed}')
    if canonical_sha256(unsigned) != rec: raise ValueError(f'seed checksum drift {seed}')
    if data.get('world_steps') != 1024 or data.get('fixed_window_complete') is not True or data.get('scientific_assessment_performed') is not False:
        raise ValueError(f'seed contract drift {seed}')
    if int(data['upstream_funnel']['stage_counts']['requested']) != int(data['bearing_cut_audit']['requested_rows']):
        raise ValueError(f'seed requested alignment drift {seed}')
    return data


def summary(values: list[int]) -> dict[str, float | int]:
    return {
        'count': len(values), 'min': min(values) if values else 0,
        'median': float(statistics.median(values)) if values else 0.0,
        'mean': float(statistics.fmean(values)) if values else 0.0,
        'max': max(values) if values else 0,
    }


def assess(*, target: Path, result_root: Path) -> dict[str, Any]:
    if result_root.resolve() != RESULT_ROOT.resolve(): raise ValueError('assessor requires frozen result root')
    assessment_path = result_root / 'assessment.json'; manifest_path = result_root / 'artifact_manifest.json'
    if assessment_path.exists() or manifest_path.exists(): raise FileExistsError('independent assessment is single-use')
    info = verify_target(target); records = []; artifacts = []
    for seed in SEEDS:
        path = result_root / f'seed_{seed}' / 'seed_result.json'
        if not path.is_file(): raise FileNotFoundError(path)
        data = load_seed(path, seed, info['target_sha256']); records.append(data)
        artifacts.append({'seed': seed, 'path': str(path.relative_to(result_root)), 'sha256': file_sha256(path), 'record_sha256': data['record_sha256']})
    ep = result_root / 'execution.json'; execution = json.loads(ep.read_text())
    if execution.get('schema') != EXECUTION_SCHEMA or execution.get('target_sha256') != info['target_sha256'] or execution.get('completed_source_count') != 32 or execution.get('partial_source_count') != 0 or execution.get('world_steps_observed') != 32768 or execution.get('scientific_assessment_performed') is not False:
        raise ValueError('execution identity/completeness drift')
    artifacts.append({'path': 'execution.json', 'sha256': file_sha256(ep)})

    support = {'all_sources': len(records)}; row_totals = {}; first_hit = {}
    for stage in STAGE_ORDER:
        counts = [int(r['upstream_funnel']['stage_counts'][stage]) for r in records]
        support[stage] = sum(v > 0 for v in counts); row_totals[stage] = sum(counts)
        ticks = [int(r['upstream_funnel']['first_hit_tick'][stage]) for r in records if r['upstream_funnel']['first_hit_tick'][stage] is not None]
        first_hit[stage] = summary(ticks)
    transitions = []
    for before, after in zip(ALL_STAGE_ORDER, ALL_STAGE_ORDER[1:]):
        loss = int(support[before] - support[after])
        transitions.append({'from': before, 'to': after, 'source_count_before': support[before], 'source_count_after': support[after], 'source_loss': loss})
    max_loss = max(row['source_loss'] for row in transitions)
    dominant = next(row for row in transitions if row['source_loss'] == max_loss)

    accounting_fields = tuple(records[0]['upstream_funnel']['accounting_totals'])
    accounting_totals = {name: sum(int(r['upstream_funnel']['accounting_totals'][name]) for r in records) for name in accounting_fields}
    candidate_route_any_rows = sum(int(r['upstream_funnel']['candidate_route_any_rows']) for r in records)
    bearing_totals = {name: sum(int(r['bearing_cut_audit'][name]) for r in records) for name in records[0]['bearing_cut_audit'] if name != 'calls'}
    bearing_calls = sum(int(r['bearing_cut_audit']['calls']) for r in records)

    unsigned_manifest = {'schema': ARTIFACT_MANIFEST_SCHEMA, 'target_sha256': info['target_sha256'], 'source_count': len(records), 'artifacts': artifacts}
    manifest = {**unsigned_manifest, 'canonical_sha256': canonical_sha256(unsigned_manifest)}
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    classification = f"DIAGNOSTIC_COMPLETE_DOMINANT_REQUEST_FORMATION_SOURCE_SUPPORT_LOSS_{dominant['from'].upper()}_TO_{dominant['to'].upper()}"
    unsigned = {
        'schema': ASSESSMENT_SCHEMA, 'target_sha256': info['target_sha256'], 'classification': classification,
        'source_support_counts': support, 'source_support_transitions': transitions,
        'dominant_source_support_loss_transition': dominant, 'row_totals': row_totals,
        'first_hit_tick_summaries': first_hit, 'candidate_route_accounting_totals': accounting_totals,
        'candidate_route_any_rows_total': candidate_route_any_rows, 'bearing_cut_calls_total': bearing_calls,
        'bearing_cut_totals': bearing_totals, 'historical_420_requested_source_count_descriptive_only': 7,
        'mechanical_5380001_is_scientific_evidence': False, 'secondary_can_redefine_primary': False,
        'contact_effect_requalification': False, 'policy_or_parameter_repair_authorized': False,
        'selection_qualification': False, 'V7_authorized': False,
        'artifact_manifest_canonical_sha256': manifest['canonical_sha256'],
    }
    result = {**unsigned, 'canonical_sha256': canonical_sha256(unsigned)}
    assessment_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    return result


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument('--target', type=Path, required=True); ap.add_argument('--result-root', type=Path, required=True)
    args = ap.parse_args(); result = assess(target=args.target.resolve(), result_root=args.result_root.resolve())
    print(json.dumps({'classification': result['classification'], 'canonical_sha256': result['canonical_sha256']}))


if __name__ == '__main__':
    main()
