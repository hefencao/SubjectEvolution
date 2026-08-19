#!/usr/bin/env python3
from __future__ import annotations
import argparse,json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from se.experiments import subject_vm_internal_cognitive_eligibility_attr_ie0 as exp


def main():
 ap=argparse.ArgumentParser();ap.add_argument('--project',type=Path,default=Path('.'));ap.add_argument('--target',type=Path,required=True);ap.add_argument('--output-root',type=Path,required=True);ap.add_argument('--max-workers',type=int,required=True);ap.add_argument('--overwrite',action='store_true');a=ap.parse_args()
 v=exp.verify_target(project=a.project,target=a.target); raw=a.output_root/'raw'; raw.mkdir(parents=True,exist_ok=True)
 def one(seed):
  p=raw/f'seed_{seed}.json'
  if p.exists() and not a.overwrite: raise FileExistsError(p)
  r=exp.run_record(project=a.project,seed=seed,target_sha256=v['target_sha256'],output_root=a.output_root); p.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n'); return seed
 with ThreadPoolExecutor(max_workers=a.max_workers) as pool: list(pool.map(one,exp.DEVELOPMENT_SEEDS))
 rep=exp.assemble(project=a.project,target=a.target,raw_root=raw,output=a.output_root/'development_report.json'); print(json.dumps(rep,ensure_ascii=False))
if __name__=='__main__':main()
