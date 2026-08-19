from pathlib import Path
import argparse, concurrent.futures, json, subprocess, sys

from se.experiments import subject_vm_layered_attribution_qualification_lq1 as lq1
from contract import FORMAL_SEEDS, assemble, verify_target

p=argparse.ArgumentParser(); p.add_argument('--project',type=Path,default=Path('.')); p.add_argument('--target',type=Path,required=True); p.add_argument('--output-root',type=Path,required=True); p.add_argument('--max-workers',type=int,required=True); a=p.parse_args()
project=a.project.resolve(); target=a.target.resolve(); root=a.output_root.resolve(); verify_target(project=project,target=target)
if root.exists() and any(root.iterdir()):
 raise RuntimeError(f'ATTR-LQ1F formal output root must be fresh and empty; partial resume/overwrite is forbidden: {root}')
raw=root/'raw'; runtime=root/'runtime'; raw.mkdir(parents=True,exist_ok=True); runtime.mkdir(parents=True,exist_ok=True)
jobs=[(s,w,r,arm) for s in FORMAL_SEEDS for w in lq1.WORLDS for r in lq1.RECODINGS for arm in lq1.ARMS]
def one(job):
 s,w,r,arm=job; out=raw/f'{s}__{w}__{r}__{arm}.json'; rd=runtime/f'{s}__{w}__{r}__{arm}'
 cmd=[sys.executable,str(project/'studies/d1z_subject_vm_layered_attribution_qualification_alq1f_v1/run_record.py'),'--project',str(project),'--seed',str(s),'--world',w,'--recoding',r,'--arm',arm,'--target',str(target),'--output',str(out),'--runtime-dir',str(rd)]
 subprocess.run(cmd,cwd=project,check=True); return str(out)
with concurrent.futures.ThreadPoolExecutor(max_workers=max(1,a.max_workers)) as ex:
 for _ in ex.map(one,jobs): pass
report=assemble(project=project,target=target,raw_root=raw,output=root/'formal_report.json'); print(json.dumps({'supported':report['supported'],'supported_source_count':report['supported_source_count'],'source_count':report['source_count']},sort_keys=True))
