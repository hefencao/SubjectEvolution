from pathlib import Path
import argparse, concurrent.futures, json, subprocess, sys
from se.experiments import subject_vm_layered_attribution_qualification_lq1 as exp
p=argparse.ArgumentParser(); p.add_argument('--project',default='.'); p.add_argument('--target',required=True); p.add_argument('--output-root',required=True); p.add_argument('--max-workers',type=int,required=True); p.add_argument('--overwrite',action='store_true'); a=p.parse_args()
project=Path(a.project).resolve(); target=Path(a.target).resolve(); root=Path(a.output_root).resolve(); raw=root/'raw'; runtime=root/'runtime'; raw.mkdir(parents=True,exist_ok=True); runtime.mkdir(parents=True,exist_ok=True); exp.verify_target(project=project,target=target)
jobs=[(s,w,r,arm) for s in exp.DEVELOPMENT_SEEDS for w in exp.WORLDS for r in exp.RECODINGS for arm in exp.ARMS]
def one(job):
 s,w,r,arm=job; out=raw/f'{s}__{w}__{r}__{arm}.json'; rd=runtime/f'{s}__{w}__{r}__{arm}'
 if out.exists() and not a.overwrite: return str(out)
 cmd=[sys.executable,str(project/'studies/d1z_subject_vm_layered_attribution_qualification_alq1_v1/run_record.py'),'--project',str(project),'--seed',str(s),'--world',w,'--recoding',r,'--arm',arm,'--target',str(target),'--output',str(out),'--runtime-dir',str(rd)]
 subprocess.run(cmd,cwd=project,check=True); return str(out)
with concurrent.futures.ThreadPoolExecutor(max_workers=max(1,a.max_workers)) as ex:
 for _ in ex.map(one,jobs): pass
report=exp.assemble(project=project,target=target,raw_root=raw,output=root/'development_report.json'); print(json.dumps({'supported':report['supported'],'supported_source_count':report['supported_source_count'],'source_count':report['source_count']},sort_keys=True))
