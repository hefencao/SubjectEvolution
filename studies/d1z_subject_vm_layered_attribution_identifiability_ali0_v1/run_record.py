#!/usr/bin/env python3
from __future__ import annotations
import argparse,json
from pathlib import Path
from se.experiments import subject_vm_layered_attribution_identifiability as exp

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--project',type=Path,default=Path('.'))
    ap.add_argument('--target',type=Path,required=True)
    ap.add_argument('--output-root',type=Path,required=True)
    ap.add_argument('--seed',type=int,required=True)
    ap.add_argument('--world',choices=exp.WORLDS,required=True)
    ap.add_argument('--recoding',choices=exp.RECODINGS,required=True)
    ap.add_argument('--arm',choices=exp.ARMS,required=True)
    ap.add_argument('--overwrite',action='store_true')
    a=ap.parse_args()
    v=exp.verify_target(project=a.project,target=a.target)
    if a.seed not in exp.DEVELOPMENT_SEEDS: raise ValueError('ATTR-LI0 non-frozen formal seed')
    raw=a.output_root/'raw'; raw.mkdir(parents=True,exist_ok=True)
    out=raw/f'{a.seed}__{a.world}__{a.recoding}__{a.arm}.json'
    if out.exists() and not a.overwrite: raise FileExistsError(out)
    rec=exp.run_record(seed=a.seed,world=a.world,recoding=a.recoding,arm=a.arm,runtime_dir=a.output_root/'runtime'/out.stem,p=exp.Parameters(),target_sha256=v['target_sha256'])
    out.write_text(json.dumps(rec,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':'OK','record':out.name,'record_sha256':rec['record_sha256']},ensure_ascii=False))
if __name__=='__main__': main()
