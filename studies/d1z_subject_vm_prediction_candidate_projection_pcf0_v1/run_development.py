from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
from pathlib import Path

from se.experiments.subject_vm_prediction_candidate_projection_pcf0 import DEVELOPMENT_SEEDS, assemble, run_record, verify_target
from se.experiments.subject_vm_short_paired_study import _write_json


def _one(seed: int, target_doc: dict) -> tuple[int, dict]:
    return seed, run_record(seed=seed, target=target_doc)


def main() -> None:
    p=argparse.ArgumentParser(); p.add_argument('--project',default='.'); p.add_argument('--target',required=True); p.add_argument('--output',required=True); p.add_argument('--max-workers',type=int,required=True); a=p.parse_args()
    if a.max_workers <= 0: raise SystemExit('--max-workers must be positive')
    project=Path(a.project).resolve(); target=Path(a.target).resolve(); output=Path(a.output).resolve()
    verify_target(project=project,target=target); target_doc=json.loads(target.read_text(encoding='utf-8'))
    output.mkdir(parents=True,exist_ok=True); raw=output/'raw'; raw.mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=a.max_workers) as pool:
        futures={pool.submit(_one,seed,target_doc):seed for seed in DEVELOPMENT_SEEDS}
        for f in as_completed(futures):
            seed,record=f.result(); _write_json(raw/f'seed_{seed}.json',record)
    report=assemble(target=target,input_root=raw,output=output/'development_report.json')
    print(json.dumps({'status':'OK','supported_seeds':report['supported_seeds'],'record_count':report['record_count'],'report_sha256':report['report_sha256']},ensure_ascii=False))

if __name__=='__main__': main()
