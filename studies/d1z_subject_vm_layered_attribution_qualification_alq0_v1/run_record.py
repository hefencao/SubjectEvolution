from pathlib import Path
import argparse, json
from se.experiments import subject_vm_layered_attribution_qualification as exp
from se.experiments.subject_vm_short_paired_study import _write_json
p=argparse.ArgumentParser(); p.add_argument('--seed',type=int,required=True); p.add_argument('--world',required=True); p.add_argument('--recoding',required=True); p.add_argument('--arm',required=True); p.add_argument('--target',required=True); p.add_argument('--output',required=True); p.add_argument('--runtime-dir',required=True); a=p.parse_args()
t=json.loads(Path(a.target).read_text()); exp.verify_target(project=Path('.'),target=Path(a.target))
r=exp.run_record(seed=a.seed,world=a.world,recoding=a.recoding,arm=a.arm,runtime_dir=Path(a.runtime_dir),target_sha256=t['canonical_sha256']); _write_json(Path(a.output),r)
