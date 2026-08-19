from __future__ import annotations
import argparse, json
from pathlib import Path
from se.experiments import subject_vm_layered_control_identifiability as exp
p=argparse.ArgumentParser(); p.add_argument('--seed',type=int,required=True); p.add_argument('--world',choices=exp.WORLDS,required=True); p.add_argument('--recoding',choices=exp.RECODINGS,required=True); p.add_argument('--arm',choices=exp.ARMS,required=True); p.add_argument('--target',type=Path,required=True); p.add_argument('--project',type=Path,default=Path('.')); p.add_argument('--runtime-dir',type=Path,required=True); p.add_argument('--output',type=Path,required=True)
a=p.parse_args(); v=exp.verify_target(project=a.project,target=a.target); rec=exp.run_record(seed=a.seed,world=a.world,recoding=a.recoding,arm=a.arm,runtime_dir=a.runtime_dir,target_sha256=v['target_sha256']); a.output.parent.mkdir(parents=True,exist_ok=True); a.output.write_text(json.dumps(rec,ensure_ascii=False,indent=2)+'\n'); print(a.output)
