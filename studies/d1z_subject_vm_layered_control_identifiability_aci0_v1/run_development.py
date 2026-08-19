from __future__ import annotations
import argparse, subprocess, sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from se.experiments import subject_vm_layered_control_identifiability as exp
p=argparse.ArgumentParser(); p.add_argument('--project',type=Path,default=Path('.')); p.add_argument('--target',type=Path,required=True); p.add_argument('--output-root',type=Path,required=True); p.add_argument('--max-workers',type=int,required=True); p.add_argument('--overwrite',action='store_true')
a=p.parse_args(); exp.verify_target(project=a.project,target=a.target); raw=a.output_root/'raw'; raw.mkdir(parents=True,exist_ok=True)
jobs=[(s,w,r,arm) for s in exp.DEVELOPMENT_SEEDS for w in exp.WORLDS for r in exp.RECODINGS for arm in exp.ARMS]
def run(j):
 s,w,r,arm=j; out=raw/f'{s}__{w}__{r}__{arm}.json'; runtime=a.output_root/'runtime'/f'{s}__{w}__{r}__{arm}'
 if out.exists() and not a.overwrite: return out
 cmd=[sys.executable,str(a.project/'studies/d1z_subject_vm_layered_control_identifiability_aci0_v1/run_record.py'),'--project',str(a.project),'--target',str(a.target),'--seed',str(s),'--world',w,'--recoding',r,'--arm',arm,'--runtime-dir',str(runtime),'--output',str(out)]
 subprocess.run(cmd,check=True,cwd=a.project); return out
with ThreadPoolExecutor(max_workers=a.max_workers) as ex:
 for f in as_completed([ex.submit(run,j) for j in jobs]): print(f.result(),flush=True)
report=exp.assemble(project=a.project,target=a.target,raw_root=raw,output=a.output_root/'development_report.json'); print(report)
