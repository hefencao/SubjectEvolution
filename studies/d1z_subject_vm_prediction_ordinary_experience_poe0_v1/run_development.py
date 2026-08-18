from __future__ import annotations
import argparse, json, multiprocessing as mp, shutil
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from se.experiments import subject_vm_prediction_ordinary_experience_poe0 as exp
from se.experiments.subject_vm_short_paired_study import _write_json

def _worker(job):
    project_s,seed,target_sha,output_s=job
    return exp.run_record(project=Path(project_s),seed=int(seed),target_sha256=target_sha,output_root=Path(output_s)/"runtime")

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--project",type=Path,default=Path(".")); ap.add_argument("--target",type=Path,required=True); ap.add_argument("--output-root",type=Path,required=True); ap.add_argument("--max-workers",type=int,required=True); ap.add_argument("--overwrite",action="store_true"); args=ap.parse_args()
    project=args.project.resolve(); target=args.target.resolve(); output=args.output_root.resolve(); verify=exp.verify_target(project=project,target=target)
    if not 1 <= args.max_workers <= len(exp.DEVELOPMENT_SEEDS): raise ValueError("PRED-OE0 --max-workers out of range")
    if output.exists() and args.overwrite: shutil.rmtree(output)
    raw=output/"raw"; raw.mkdir(parents=True,exist_ok=True); jobs=[(str(project),seed,verify["target_sha256"],str(output)) for seed in exp.DEVELOPMENT_SEEDS]
    with ProcessPoolExecutor(max_workers=args.max_workers,mp_context=mp.get_context("spawn")) as pool: records=list(pool.map(_worker,jobs))
    for record in records: _write_json(raw/f"seed_{record['seed']}.json",record)
    print(json.dumps(exp.assemble(project=project,target=target,raw_root=raw,output=output/"development_report.json"),ensure_ascii=False,indent=2))
if __name__=="__main__": main()
