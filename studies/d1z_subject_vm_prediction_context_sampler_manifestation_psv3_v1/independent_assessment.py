from __future__ import annotations
import argparse, json
from pathlib import Path
from se.experiments import subject_vm_prediction_context_sampler_manifestation_psv3 as exp
from se.experiments.subject_vm_short_paired_study import _write_json

def main():
    p=argparse.ArgumentParser(); p.add_argument('--project',default='.'); p.add_argument('--target',required=True); p.add_argument('--input-root',required=True); p.add_argument('--output',required=True); a=p.parse_args()
    project=Path(a.project).resolve(); target_path=Path(a.target).resolve(); raw=Path(a.input_root).resolve(); out=Path(a.output).resolve(); exp.verify_target(project=project,target=target_path); target=json.loads(target_path.read_text(encoding='utf-8')); par=exp.Parameters(**target['parameters']); par.validate(); sources=[]; failed=[]
    for idx,seed in enumerate(target['development_seeds']):
        rec=json.loads((raw/f'seed_{seed}.json').read_text(encoding='utf-8')); digest=rec.pop('record_sha256'); sha_ok=exp._record_sha(rec)==digest; rec['record_sha256']=digest
        upstream=exp._load_upstream(project,idx)
        upstream_ok=(rec['upstream_record_sha256']==upstream['record_sha256'] and rec['carrier_entity_ids']==[int(c['entity_id']) for c in upstream['recodings'][exp.REC0]['carriers']])
        recomputed=exp._build_record(project=project,source_index=idx,seed=int(seed),target_sha256=target['canonical_sha256'])
        raw_exact=(rec['draw_audit']==recomputed['draw_audit'] and rec['arms']==recomputed['arms'] and rec['zero_reference']==recomputed['zero_reference'])
        gates=exp._gates_from_record(rec,par); all_gate=bool(sha_ok and upstream_ok and raw_exact and gates==rec['gates'] and all(gates.values()) and rec['target_sha256']==target['canonical_sha256'])
        if not all_gate: failed.append(int(seed))
        sources.append({'seed':int(seed),'source_index':idx,'sha_ok':bool(sha_ok),'upstream_identity_exact':bool(upstream_ok),'raw_resample_exact':bool(raw_exact),'gates':gates,'all_gates':all_gate})
    assessment={'schema':'se-pred-sv3-independent-assessment-v1','target_sha256':target['canonical_sha256'],'source_count':len(sources),'failed_seeds':failed,'all_gates':not failed,'sources':sources}; assessment['assessment_sha256']=exp._record_sha(assessment); _write_json(out,assessment); print(json.dumps({'all_gates':assessment['all_gates'],'failed_seeds':failed},indent=2))
if __name__=='__main__': main()
