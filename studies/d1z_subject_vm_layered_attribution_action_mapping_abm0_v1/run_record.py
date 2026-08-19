from pathlib import Path
import argparse, json
from se.experiments import subject_vm_layered_attribution_action_mapping as bm
from se.experiments.subject_vm_short_paired_study import _write_json
p=argparse.ArgumentParser(); p.add_argument('--seed',type=int,required=True); p.add_argument('--world',choices=('exposure-causal','defense-causal'),required=True); p.add_argument('--recoding',choices=('rest-contained','signal-contained'),required=True); p.add_argument('--runtime-dir',type=Path,required=True); p.add_argument('--output',type=Path,required=True); a=p.parse_args()
r=bm.run_mapping_record(seed=a.seed,world=a.world,recoding=a.recoding,runtime_dir=a.runtime_dir); _write_json(a.output,r); print(json.dumps({'seed':a.seed,'world':a.world,'recoding':a.recoding},sort_keys=True))
