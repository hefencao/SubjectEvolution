from __future__ import annotations
import argparse, json, os, tempfile
from pathlib import Path
import contract


def atomic_json(path: Path, data: dict) -> None:
    fd,tmp=tempfile.mkstemp(prefix=path.name+'.',suffix='.partial',dir=path.parent)
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as f:
            json.dump(data,f,ensure_ascii=False,indent=2,sort_keys=True); f.write('\n'); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)


def main() -> int:
    ap=argparse.ArgumentParser(); ap.add_argument('--target',type=Path,default=contract.STUDY/'target.json'); args=ap.parse_args()
    target=contract.verify_target(target=args.target)
    raw_path=contract.RESULT_ROOT/'raw.json'
    if not raw_path.is_file(): raise RuntimeError('raw result missing')
    out_path=contract.RESULT_ROOT/'assessment.json'
    if out_path.exists(): raise RuntimeError('assessment already exists')
    raw=json.loads(raw_path.read_text())
    if raw['target_identity']!=target['canonical_sha256'] or raw['source_count']!=contract.SOURCE_COUNT or raw['total_fixed_births']!=contract.TOTAL_BIRTHS:
        raise RuntimeError('raw identity drift')
    support=[]; totals={k:0 for k in (
        'operation_gate_hit_births','node_input_presence_mutations','node_input_address_mutations',
        'node_input_address_suppressed_by_presence','node_input_address_unbound_noops','node_input_address_same_noops',
        'node_input_mutations','external_current_input_change','matching_trace_motif_after_birth','direct_same_birth_matching_trace')}
    per_source=[]
    for src in raw['sources']:
        records=src['records']
        op=sum(int(r['input_operation_gate_activity']) for r in records)
        has=op>0
        if has: support.append(int(src['source_seed']))
        row={'source_seed':int(src['source_seed']),'opportunity_budget':int(src['opportunity_budget']),'operation_gate_hit_births':op,'source_support':has}
        per_source.append(row); totals['operation_gate_hit_births']+=op
        for r in records:
            for k in ('node_input_presence_mutations','node_input_address_mutations','node_input_address_suppressed_by_presence','node_input_address_unbound_noops','node_input_address_same_noops','node_input_mutations'):
                totals[k]+=int(r[k])
            for k in ('external_current_input_change','matching_trace_motif_after_birth','direct_same_birth_matching_trace'):
                totals[k]+=int(bool(r[k]))
    n=len(support)
    if n==0: cls='NO_OBSERVED_GENERIC_INPUT_OPERATION_SOURCE_SUPPORT'
    elif n<contract.PROFILE_REFERENCE_SOURCE_SUPPORT_5PCT_FLOOR: cls='GENERIC_INPUT_OPERATION_SOURCE_SUPPORT_BELOW_PROFILE_REFERENCE_5PCT_TAIL'
    else: cls='GENERIC_INPUT_OPERATION_SOURCE_HEALTH_WITHIN_OR_ABOVE_PROFILE_REFERENCE'
    unsigned={
        'schema':contract.ASSESSMENT_SCHEMA,'study_id':contract.STUDY_ID,'target_identity':target['canonical_sha256'],'raw_identity':raw['canonical_sha256'],
        'classification':cls,'primary':{'source_support_count':n,'source_count':contract.SOURCE_COUNT,'support_seeds':support,'per_source':per_source,'profile_reference_5pct_floor':contract.PROFILE_REFERENCE_SOURCE_SUPPORT_5PCT_FLOOR},
        'secondary_totals':totals,'rare_task_motifs_used_for_classification':False,'budget_expanded':False,'rate_tuned':False,
        'simulation_runs':0,'simulation_step_calls':0,'selection_qualification':False,'V7_authorized':False,
        'claim_boundary':'Fresh generic ecological input-operation source-health only; task-adjacent motif counts are secondary non-gating.',
    }
    assessment={**unsigned,'canonical_sha256':contract.canonical_sha256(unsigned)}
    atomic_json(out_path,assessment); return 0

if __name__=='__main__': raise SystemExit(main())
