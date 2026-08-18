from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np
from se.experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json

TARGETS=(('harvest_resource0',1),('share_resource0',-1),('reproduce_energy_cost',1))

def assess(target:Path,raw_root:Path)->dict:
    td=json.loads(target.read_text(encoding='utf-8')); target_sha=td['canonical_sha256']
    target_body={k:v for k,v in td.items() if k!='canonical_sha256'}
    target_sha_ok=_canonical_sha256(target_body)==target_sha
    founders=int(td['parameters']['founders']); rows=[]
    for seed in td['development_seeds']:
        r=json.loads((raw_root/f'seed_{seed}.json').read_text(encoding='utf-8')); digest=r.pop('record_sha256'); record_sha_ok=_canonical_sha256(r)==digest
        i=r['intact']; c=r['binding_write_cut']
        exposure={name:int(i['target_nonzero_founder_rows'][name])>=founders for name,_ in TARGETS}
        mse={name:bool(i['late_mse'][name] is not None and c['late_mse'][name] is not None and float(i['late_mse'][name])<float(c['late_mse'][name])) for name,_ in TARGETS}
        signs={name:float(i['projection_means'][name])*sign>0.0 for name,sign in TARGETS}
        gates={
          'record_sha_ok':record_sha_ok,'target_identity_ok':r['target_sha256']==target_sha,'target_sha_ok':target_sha_ok,
          'schedule_exact':bool(i['resource_schedule_exact_every_tick'] and c['resource_schedule_exact_every_tick']),
          'all_eight_actions_compete':bool(np.all(np.asarray(i['action_counts'],dtype=np.int64)>0)),
          'all_founders_survive':int(i['founder_survivors'])==founders,
          'target_effective_exposure':all(exposure.values()),'target_late_mse_improves_vs_write_cut':all(mse.values()),'learned_surface_target_signs':all(signs.values()),
          'write_cut_projection_exact_zero':all(abs(float(c['projection_means'][name]))<=1e-12 for name,_ in TARGETS),
          'paired_action_stream_exact':i['action_stream_sha256']==c['action_stream_sha256'],
          'paired_realized_fact_stream_exact':i['realized_fact_stream_sha256']==c['realized_fact_stream_sha256'],
          'paired_world_tick_stream_exact':i['ordinary_world_tick_stream_sha256']==c['ordinary_world_tick_stream_sha256'],
          'paired_final_world_exact':i['final_world_state_sha256']==c['final_world_state_sha256'],
        }
        ratios={name:float(i['late_mse'][name])/float(c['late_mse'][name]) for name,_ in TARGETS}
        rows.append({'seed':int(seed),'gates':gates,'exposure_by_target':exposure,'mse_improved_by_target':mse,'late_mse_ratio_intact_over_cut':ratios,'projection_sign_by_target':signs,'supported':bool(all(gates.values()))})
    return {'schema':'se-subject-vm-pred-oe0-postfreeze-independent-raw-assessment-v1','stage':'PRED-OE0','target_sha256':target_sha,'source_count':len(rows),'supported_source_count':sum(x['supported'] for x in rows),'all_gates':all(x['supported'] for x in rows),'rows':rows,'independence_note':'Does not import PRED-OE0 experiment or target-bound assessor; recomputes gates from frozen target/raw fields only.'}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--target',type=Path,required=True); ap.add_argument('--raw-root',type=Path,required=True); ap.add_argument('--output',type=Path,required=True); a=ap.parse_args(); result=assess(a.target,a.raw_root); _write_json(a.output,result); print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__': main()
