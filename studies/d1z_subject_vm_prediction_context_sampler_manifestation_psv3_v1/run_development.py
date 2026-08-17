from __future__ import annotations
import argparse, json, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from se.experiments import subject_vm_prediction_context_sampler_manifestation_psv3 as exp
from se.experiments.subject_vm_short_paired_study import _write_json

def worker(job):
    project, seed, target = job
    return exp.run_record(project=Path(project), seed=int(seed), target=target)

def main():
    p=argparse.ArgumentParser(); p.add_argument('--project',default='.'); p.add_argument('--target',required=True); p.add_argument('--output-root',required=True); p.add_argument('--max-workers',type=int,required=True); p.add_argument('--overwrite',action='store_true'); a=p.parse_args()
    project=Path(a.project).resolve(); target_path=Path(a.target).resolve(); out=Path(a.output_root).resolve(); exp.verify_target(project=project,target=target_path); target=json.loads(target_path.read_text(encoding='utf-8'))
    if not 1<=a.max_workers<=len(target['development_seeds']): raise ValueError('PRED-SV3 --max-workers out of range')
    raw=out/'raw'
    if out.exists() and a.overwrite:
        import shutil; shutil.rmtree(out)
    out.mkdir(parents=True,exist_ok=True); raw.mkdir(parents=True,exist_ok=True)
    jobs=[(str(project),int(seed),target) for seed in target['development_seeds']]
    if a.max_workers==1: records=[worker(j) for j in jobs]
    else:
        with ProcessPoolExecutor(max_workers=a.max_workers,mp_context=mp.get_context('spawn')) as pool: records=list(pool.map(worker,jobs))
    for rec in records: _write_json(raw/f"seed_{rec['seed']}.json",rec)
    report=exp.assemble(target=target_path,input_root=raw,output=out/'development_report.json')
    print(json.dumps({'supported_sources':report['supported_sources'],'all_supported':report['all_supported']},indent=2))
if __name__=='__main__': main()
