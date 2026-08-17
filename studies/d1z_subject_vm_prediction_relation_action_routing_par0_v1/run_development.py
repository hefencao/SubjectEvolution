from __future__ import annotations
import argparse, json
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from se.experiments.subject_vm_prediction_relation_action_routing_par0 import DEVELOPMENT_SEEDS, assemble, run_record, verify_target
from se.experiments.subject_vm_short_paired_study import _write_json

def _one(seed:int,target:dict,output_root:str):
    rec=run_record(seed=seed,target=target); out=Path(output_root)/f"seed_{seed}.json"; _write_json(out,rec); return seed

def main():
    p=argparse.ArgumentParser();p.add_argument('--project',default='.');p.add_argument('--target',required=True);p.add_argument('--output-root',required=True);p.add_argument('--max-workers',type=int,required=True);a=p.parse_args()
    if a.max_workers<1: raise ValueError('--max-workers must be >=1')
    verify_target(project=Path(a.project).resolve(),target=Path(a.target).resolve()); target=json.loads(Path(a.target).read_text(encoding='utf-8')); root=Path(a.output_root);root.mkdir(parents=True,exist_ok=True)
    with ProcessPoolExecutor(max_workers=a.max_workers) as ex:
        futs=[ex.submit(_one,int(seed),target,str(root)) for seed in DEVELOPMENT_SEEDS]
        for f in as_completed(futs): f.result()
    report=assemble(target=Path(a.target),input_root=root,output=root/'development_report.json'); print(json.dumps(report,ensure_ascii=False))
if __name__=='__main__':main()
