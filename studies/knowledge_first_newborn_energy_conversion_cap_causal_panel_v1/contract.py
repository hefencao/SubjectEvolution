from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
TARGET_PATH = STUDY / 'target.json'
RESULT_ROOT = Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_energy_conversion_cap_causal_panel_v1')
PANEL_SEEDS = {
    'P1': tuple(range(66100101, 66100133)),
    'P2': tuple(range(66100201, 66100233)),
}
MAX_WORKERS = 16
TARGET_SCHEMA = 'se-first-newborn-energy-conversion-cap-causal-panel-target-v1'


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_target(path: Path = TARGET_PATH, *, require_result_root_absent: bool = True) -> dict[str, Any]:
    if not path.is_file():
        raise RuntimeError('conversion-cap causal target is not frozen')
    target = json.loads(path.read_text())
    if target.get('schema') != TARGET_SCHEMA:
        raise RuntimeError('target schema drift')
    unsigned = {k:v for k,v in target.items() if k != 'canonical_sha256'}
    if canonical_sha256(unsigned) != target.get('canonical_sha256'):
        raise RuntimeError('target canonical drift')
    expected = {name:list(seeds) for name,seeds in PANEL_SEEDS.items()}
    if target.get('panels') != expected:
        raise RuntimeError('panel seed drift')
    d=target.get('dynamic_regime_contract',{})
    if (d.get('pre_source_search') != 64 or d.get('post_birth_exposure_search') != 64 or d.get('paired_followup') != 24):
        raise RuntimeError('dynamic-regime horizon drift')
    if target.get('formal_jobs_fixture_offsets_all_none') is not True:
        raise RuntimeError('formal fixture contract drift')
    for item in target.get('source_identity',[]):
        pth=PROJECT/item['path']
        if not pth.is_file() or file_sha256(pth) != item['sha256']:
            raise RuntimeError(f"source drift: {item['path']}")
    if require_result_root_absent and RESULT_ROOT.exists():
        raise RuntimeError('single-use conversion-cap result root already exists')
    return {
        'target_sha256':target['canonical_sha256'],
        'independent_source_count':sum(len(v) for v in PANEL_SEEDS.values()),
        'source_identity_count':len(target.get('source_identity',[])),
        'result_root_absent':not RESULT_ROOT.exists(),
    }

__all__=['MAX_WORKERS','PANEL_SEEDS','PROJECT','RESULT_ROOT','STUDY','TARGET_PATH','TARGET_SCHEMA','canonical_sha256','file_sha256','verify_target']
