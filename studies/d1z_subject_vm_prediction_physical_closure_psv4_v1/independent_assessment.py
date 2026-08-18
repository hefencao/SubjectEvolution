from __future__ import annotations
import argparse, json, tempfile
from pathlib import Path
from se.experiments import subject_vm_prediction_physical_closure_psv4 as psv4
from se.experiments.subject_vm_short_paired_study import _write_json

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--project',type=Path,required=True); ap.add_argument('--target',type=Path,required=True); ap.add_argument('--input-root',type=Path,required=True); ap.add_argument('--output',type=Path,required=True); a=ap.parse_args()
    ver=psv4.verify_target(project=a.project,target=a.target); failed=[]; source_rows=[]
    for i,seed in enumerate(psv4.DEVELOPMENT_SEEDS):
        raw=json.loads((a.input_root/f'seed_{seed}.json').read_text(encoding='utf-8'))
        with tempfile.TemporaryDirectory(prefix=f'psv4_assess_{seed}_') as td:
            rerun=psv4._build_record(project=a.project,source_index=i,seed=seed,runtime_root=Path(td),target_sha256=ver['target_sha256'])
        # independent recomputation requires physical outcomes and all gates to match exactly.
        keys=['heldout_context','heldout_base_value','population_count','draws_per_carrier','cells','gates','supported']
        exact=all(raw.get(k)==rerun.get(k) for k in keys)
        ok=bool(exact and raw.get('supported'))
        if not ok: failed.append(seed)
        source_rows.append({'seed':seed,'source_index':i,'raw_vs_rerun_exact':exact,'supported':ok,
            'minimum_material_gain':min(c['material_retention_gain'] for c in rerun['cells'].values()),
            'minimum_contained_gain':min(c['contained_gain'] for c in rerun['cells'].values())})
    assessment={'schema':'se-subject-vm-pred-sv4-independent-assessment-v1','target_sha256':ver['target_sha256'],'source_count':8,'failed_seeds':failed,'all_gates':not failed,'sources':source_rows,
        'claim_boundary':psv4.target_payload(project=a.project)['claim_boundary']}
    _write_json(a.output,assessment); print(json.dumps(assessment,ensure_ascii=False))
if __name__=='__main__': main()
