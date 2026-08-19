from __future__ import annotations
import argparse, json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from se.experiments.subject_vm_prediction_cross_tick_query_carry import DEVELOPMENT_SEEDS, assemble, run_record, verify_target
from se.experiments.subject_vm_short_paired_study import _write_json


def main() -> None:
    ap=argparse.ArgumentParser()
    ap.add_argument('--project',default='.')
    ap.add_argument('--target',required=True)
    ap.add_argument('--output-root',required=True)
    ap.add_argument('--max-workers',type=int,required=True)
    ap.add_argument('--overwrite',action='store_true')
    args=ap.parse_args()
    project=Path(args.project).resolve(); target=Path(args.target); target=target if target.is_absolute() else project/target
    out=Path(args.output_root); out=out if out.is_absolute() else project/out
    if out.exists() and any(out.iterdir()) and not args.overwrite: raise FileExistsError(out)
    out.mkdir(parents=True,exist_ok=True); raw=out/'raw'; raw.mkdir(parents=True,exist_ok=True)
    verified=verify_target(project=project,target=target)
    def one(seed:int):
        record=run_record(project=project,seed=seed,target_sha256=verified['target_sha256'],output_root=out/'runs')
        _write_json(raw/f'seed_{seed}.json',record)
        return seed,record['assessment']['status']
    with ThreadPoolExecutor(max_workers=max(1,args.max_workers)) as ex:
        results=list(ex.map(one,DEVELOPMENT_SEEDS))
    report=assemble(project=project,target=target,raw_root=raw,output=out/'development_report.json')
    print(json.dumps({'results':results,'all_supported':report['all_supported'],'report':str(out/'development_report.json')},ensure_ascii=False))

if __name__=='__main__': main()
