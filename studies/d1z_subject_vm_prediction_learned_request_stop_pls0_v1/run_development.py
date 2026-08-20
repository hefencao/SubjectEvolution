from __future__ import annotations
import argparse, json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from se.experiments.subject_vm_prediction_learned_request_stop import DEVELOPMENT_SEEDS, assemble, run_record, verify_target
from se.experiments.subject_vm_short_paired_study import _write_json

def main() -> None:
    ap=argparse.ArgumentParser()
    ap.add_argument('--project',default='.')
    ap.add_argument('--target',required=True)
    ap.add_argument('--output-root',required=True)
    ap.add_argument('--max-workers',type=int,required=True)
    a=ap.parse_args()
    project=Path(a.project).resolve(); target=Path(a.target); target=target if target.is_absolute() else project/target
    out=Path(a.output_root); out=out if out.is_absolute() else project/out
    if out.exists():
        raise FileExistsError(f'PRED-LS0 requires a fresh empty output root; no resume/overwrite: {out}')
    out.mkdir(parents=True,exist_ok=False); raw=out/'raw'; raw.mkdir()
    target_doc=json.loads(target.read_text(encoding='utf-8'))
    verified=verify_target(project=project,target=target)
    def one(seed:int):
        record=run_record(seed=seed,target=target_doc)
        _write_json(raw/f'seed_{seed}.json',record)
        return seed,record['assessment']['status']
    with ThreadPoolExecutor(max_workers=max(1,int(a.max_workers))) as ex:
        results=list(ex.map(one,DEVELOPMENT_SEEDS))
    report=assemble(target=target,input_root=raw,output=out/'development_report.json')
    print(json.dumps({'target':verified,'results':results,'development_supported':report['development_supported'],'report':str(out/'development_report.json')},ensure_ascii=False))
if __name__=='__main__': main()
