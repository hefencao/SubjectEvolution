from pathlib import Path
import argparse, concurrent.futures, json, subprocess, sys
p=argparse.ArgumentParser(); p.add_argument('--project',default='.'); p.add_argument('--lq0-report',required=True); p.add_argument('--output-root',required=True); p.add_argument('--max-workers',type=int,required=True); p.add_argument('--overwrite',action='store_true'); a=p.parse_args()
project=Path(a.project).resolve(); report=Path(a.lq0_report).resolve(); root=Path(a.output_root).resolve(); raw=root/'raw'; runtime=root/'runtime'; raw.mkdir(parents=True,exist_ok=True); runtime.mkdir(parents=True,exist_ok=True)
doc=json.loads(report.read_text()); jobs=[]
for src in doc['sources']:
  seed=int(src['seed'])
  for rec in ('rest-contained','signal-contained'):
    if not bool(src['gates'][f'{rec}|paired_physical_reweight_positive']):
      for world in ('exposure-causal','defense-causal'): jobs.append((seed,world,rec))
def one(job):
  seed,world,rec=job; out=raw/f'{seed}__{world}__{rec}.json'; rd=runtime/f'{seed}__{world}__{rec}'
  if out.exists() and not a.overwrite: return str(out)
  cmd=[sys.executable,str(project/'studies/d1z_subject_vm_layered_attribution_action_mapping_abm0_v1/run_record.py'),'--seed',str(seed),'--world',world,'--recoding',rec,'--runtime-dir',str(rd),'--output',str(out)]
  subprocess.run(cmd,cwd=project,check=True); return str(out)
with concurrent.futures.ThreadPoolExecutor(max_workers=max(1,a.max_workers)) as ex:
  list(ex.map(one,jobs))
out=root/'action_mapping_audit.json'; subprocess.run([sys.executable,str(project/'studies/d1z_subject_vm_layered_attribution_action_mapping_abm0_v1/assemble_audit.py'),'--lq0-report',str(report),'--raw-root',str(raw),'--output',str(out)],cwd=project,check=True); print(out)
