from __future__ import annotations
import argparse, json
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from se.experiments import subject_vm_prediction_physical_closure_psv4 as psv4
from se.experiments.subject_vm_short_paired_study import _write_json

def _one(project_s, target_s, out_s, i, seed):
    project=Path(project_s); target=Path(target_s); out=Path(out_s)
    ver=psv4.verify_target(project=project,target=target)
    rec=psv4._build_record(project=project,source_index=i,seed=seed,runtime_root=out/'runtime'/f'seed_{seed}',target_sha256=ver['target_sha256'])
    (out/'raw').mkdir(parents=True,exist_ok=True); _write_json(out/'raw'/f'seed_{seed}.json',rec); return seed,rec['supported']

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--project',type=Path,required=True); ap.add_argument('--target',type=Path,required=True); ap.add_argument('--output-root',type=Path,required=True); ap.add_argument('--max-workers',type=int,required=True); a=ap.parse_args()
    a.output_root.mkdir(parents=True,exist_ok=True); psv4.verify_target(project=a.project,target=a.target)
    done=[]
    with ProcessPoolExecutor(max_workers=a.max_workers) as ex:
        futs=[ex.submit(_one,str(a.project),str(a.target),str(a.output_root),i,seed) for i,seed in enumerate(psv4.DEVELOPMENT_SEEDS)]
        for f in as_completed(futs): done.append(f.result())
    report=psv4.assemble(project=a.project,target=a.target,raw_root=a.output_root/'raw',output=a.output_root/'development_report.json')
    print(json.dumps({'records':sorted(done),'report':report},ensure_ascii=False))
if __name__=='__main__': main()
