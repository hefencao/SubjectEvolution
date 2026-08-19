from pathlib import Path
import argparse

from se.experiments import subject_vm_layered_attribution_qualification_lq1 as lq1
from se.experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from contract import FORMAL_SEEDS, RECORD_SCHEMA, STAGE, verify_target

p = argparse.ArgumentParser()
p.add_argument('--project', type=Path, default=Path('.'))
p.add_argument('--seed', type=int, required=True)
p.add_argument('--world', choices=lq1.WORLDS, required=True)
p.add_argument('--recoding', choices=lq1.RECODINGS, required=True)
p.add_argument('--arm', choices=lq1.ARMS, required=True)
p.add_argument('--target', type=Path, required=True)
p.add_argument('--output', type=Path, required=True)
p.add_argument('--runtime-dir', type=Path, required=True)
a = p.parse_args()
project = a.project.resolve(); target = a.target.resolve()
verified = verify_target(project=project, target=target)
if a.seed not in FORMAL_SEEDS:
    raise ValueError(f'ATTR-LQ1F unauthorized seed: {a.seed}')
record = lq1.run_record(seed=a.seed, world=a.world, recoding=a.recoding, arm=a.arm, runtime_dir=a.runtime_dir.resolve(), target_sha256=verified['target_sha256'])
record['schema'] = RECORD_SCHEMA
record['stage'] = STAGE
record['evidence_class'] = 'FORMAL'
record['record_sha256'] = _canonical_sha256({k: v for k, v in record.items() if k != 'record_sha256'})
_write_json(a.output.resolve(), record)
