from __future__ import annotations
import argparse,json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from se.experiments.subject_vm_prediction_intermediate_thought_event import DEVELOPMENT_SEEDS,run_record,assemble,verify_target
from se.experiments.subject_vm_short_paired_study import _write_json
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--project',default='.');ap.add_argument('--target',required=True);ap.add_argument('--output-root',required=True);ap.add_argument('--max-workers',type=int,required=True);ap.add_argument('--overwrite',action='store_true');a=ap.parse_args();project=Path(a.project).resolve();target=Path(a.target);target=target if target.is_absolute() else project/target;out=Path(a.output_root);out=out if out.is_absolute() else project/out
 if out.exists() and not a.overwrite:raise FileExistsError(out)
 out.mkdir(parents=True,exist_ok=True);raw=out/'raw';raw.mkdir(exist_ok=True);v=verify_target(project=project,target=target)
 def one(seed):
  r=run_record(project=project,seed=seed,target_sha256=v['target_sha256'],output_root=out);_write_json(raw/f'seed_{seed}.json',r);return seed,r['assessment']['status']
 with ThreadPoolExecutor(max_workers=max(1,a.max_workers)) as ex:res=list(ex.map(one,DEVELOPMENT_SEEDS))
 rep=assemble(project=project,target=target,raw_root=raw,output=out/'development_report.json');print(json.dumps({'results':res,'all_supported':rep['all_supported']},ensure_ascii=False))
if __name__=='__main__':main()
