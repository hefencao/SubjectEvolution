from pathlib import Path
import argparse, json
from se.experiments import subject_vm_layered_attribution_qualification_lq1 as exp
from se.experiments.subject_vm_short_paired_study import _write_json
p=argparse.ArgumentParser(); p.add_argument('--seed',type=int,required=True); p.add_argument('--world',choices=exp.WORLDS,required=True); p.add_argument('--recoding',choices=exp.RECODINGS,required=True); p.add_argument('--arm',choices=exp.ARMS,required=True); p.add_argument('--target',type=Path,required=True); p.add_argument('--output',type=Path,required=True); p.add_argument('--runtime-dir',type=Path,required=True); p.add_argument('--project',type=Path,default=Path('.')); a=p.parse_args()
v=exp.verify_target(project=a.project.resolve(),target=a.target.resolve()); r=exp.run_record(seed=a.seed,world=a.world,recoding=a.recoding,arm=a.arm,runtime_dir=a.runtime_dir,target_sha256=v['target_sha256']); _write_json(a.output,r); print(json.dumps({'seed':a.seed,'world':a.world,'recoding':a.recoding,'arm':a.arm},sort_keys=True))
