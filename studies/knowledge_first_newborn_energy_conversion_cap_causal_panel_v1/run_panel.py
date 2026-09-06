from __future__ import annotations

import hashlib
import json
import os
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Any

from studies.knowledge_first_newborn_energy_conversion_cap_causal_panel_v1.pipeline import execute_seed

RAW_EXECUTION_SCHEMA = 'se-first-newborn-energy-conversion-cap-causal-raw-execution-v1'


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    ).hexdigest()


def _write(path: Path, value: dict[str, Any]) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + '\n', encoding='utf-8')


def _worker(args: tuple[int, str, str, int | None]) -> dict[str, Any]:
    import se
    seed, panel, partial_text, fixture_offset = args
    partial = Path(partial_text)
    partial.mkdir(parents=False, exist_ok=False)
    payload = execute_seed(
        int(seed), str(panel), partial / 'world', controlled_fixture_offset=fixture_offset
    )
    payload['canonical_sha256'] = canonical_sha256(payload)
    _write(partial / 'raw.json', payload)
    return {
        'panel': str(panel), 'seed': int(seed), 'category': str(payload['category']),
        'source_available': bool(payload['source_available']),
        'exposure_found': bool(payload['exposure_found']),
        'branch_invoked': bool(payload['branch_invoked']),
        'common_step_calls': int(payload['common_step_calls']),
        'paired_step_calls': int(payload['paired_step_calls']),
        'raw_canonical_sha256': payload['canonical_sha256'],
        'controlled_fixture_used': fixture_offset is not None,
        'worker_pipeline_path': str(Path(__file__).resolve()),
        'worker_se_path': str(Path(se.__file__).resolve()),
    }


def run_sources(
    *, jobs: list[tuple[int, str, int | None]], result_root: Path,
    max_workers: int, target_sha256: str | None,
) -> dict[str, Any]:
    if result_root.exists():
        raise RuntimeError('result root already exists; resume/rerun/overwrite forbidden')
    if not jobs:
        raise ValueError('at least one source job is required')
    if max_workers < 1:
        raise ValueError('max_workers must be positive')
    result_root.mkdir(parents=True, exist_ok=False)
    manifests: dict[tuple[str, int], dict[str, Any]] = {}
    failures: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(
                _worker,
                (seed, panel, str(result_root / f'_partial_{panel}_{seed}'), fixture_offset),
            ): (seed, panel)
            for seed, panel, fixture_offset in jobs
        }
        for future in as_completed(futures):
            seed, panel = futures[future]
            try:
                manifest = future.result()
                os.replace(
                    result_root / f'_partial_{panel}_{seed}',
                    result_root / f'source_{panel}_{seed}',
                )
                manifests[(panel, seed)] = manifest
            except BaseException as exc:
                failures.append({'panel': panel, 'seed': seed, 'error': repr(exc)})
    if failures:
        _write(result_root / 'failures.json', {'failures': failures})
        raise RuntimeError(f'execution failed for {len(failures)} sources; rerun forbidden')
    ordered = [manifests[(panel, seed)] for seed, panel, _ in jobs]
    execution = {
        'schema': RAW_EXECUTION_SCHEMA,
        'target_sha256': target_sha256,
        'source_count': len(ordered),
        'source_present_count': sum(int(item['source_available']) for item in ordered),
        'exposure_count': sum(int(item['exposure_found']) for item in ordered),
        'branched_source_count': sum(int(item['branch_invoked']) for item in ordered),
        'final_count': len(ordered),
        'partial_count': len(list(result_root.glob('_partial_*'))),
        'common_step_calls': sum(int(item['common_step_calls']) for item in ordered),
        'paired_step_calls': sum(int(item['paired_step_calls']) for item in ordered),
        'max_workers': int(max_workers),
        'single_cli_invocation': target_sha256 is not None,
        'automatic_resume_rerun_overwrite': False,
        'scientific_assessment_performed': False,
        'sources': ordered,
    }
    execution['canonical_sha256'] = canonical_sha256(execution)
    _write(result_root / 'execution.json', execution)
    return execution


__all__ = ['canonical_sha256', 'run_sources']
