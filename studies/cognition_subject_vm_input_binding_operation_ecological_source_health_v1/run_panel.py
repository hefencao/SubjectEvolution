from __future__ import annotations
import argparse, json, os, tempfile
from pathlib import Path
import contract


def atomic_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=path.name+'.', suffix='.partial', dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2, sort_keys=True); f.write('\n'); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)


def main() -> int:
    ap=argparse.ArgumentParser(); ap.add_argument('--target', type=Path, default=contract.STUDY/'target.json'); args=ap.parse_args()
    target=contract.verify_target(target=args.target)
    if contract.RESULT_ROOT.exists(): raise RuntimeError(f'single-use result root already exists: {contract.RESULT_ROOT}')
    records=[contract.execute_source(seed) for seed in contract.SOURCE_SEEDS]
    unsigned={
        'schema':contract.RAW_SCHEMA,'study_id':contract.STUDY_ID,'target_identity':target['canonical_sha256'],
        'source_count':contract.SOURCE_COUNT,'total_fixed_births':contract.TOTAL_BIRTHS,'sources':records,
        'all_sources_executed':all(x['all_opportunities_executed'] for x in records),
        'simulation_runs':0,'simulation_step_calls':0,'scientific_assessment_performed':False,
        'selection_qualification':False,'V7_authorized':False,
    }
    raw={**unsigned,'canonical_sha256':contract.canonical_sha256(unsigned)}
    atomic_json(contract.RESULT_ROOT/'raw.json', raw)
    return 0

if __name__=='__main__': raise SystemExit(main())
