from __future__ import annotations
import argparse, json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from se.experiments import subject_vm_prediction_failure_evidence_ingress as exp

def main():
    p=argparse.ArgumentParser(); p.add_argument('--project',type=Path,default=Path('.')); p.add_argument('--target',type=Path,required=True); p.add_argument('--output-root',type=Path,required=True); p.add_argument('--max-workers',type=int,required=True); p.add_argument('--overwrite',action='store_true'); a=p.parse_args()
    v=exp.verify_target(project=a.project,target=a.target); raw=a.output_root/'raw'; raw.mkdir(parents=True,exist_ok=True)
    def run(seed):
        out=raw/f'seed_{seed}.json'
        if out.exists() and not a.overwrite: return seed
        rec=exp.run_record(project=a.project,seed=seed,target_sha256=v['target_sha256'],output_root=a.output_root); out.write_text(json.dumps(rec,ensure_ascii=False,indent=2)+'\n'); return seed
    with ThreadPoolExecutor(max_workers=a.max_workers) as pool: list(pool.map(run,exp.DEVELOPMENT_SEEDS))
    report=exp.assemble(project=a.project,target=a.target,raw_root=raw,output=a.output_root/'development_report.json'); print(json.dumps(report,ensure_ascii=False))
if __name__=='__main__': main()
