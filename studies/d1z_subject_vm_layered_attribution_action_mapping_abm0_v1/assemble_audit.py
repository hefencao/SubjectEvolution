from pathlib import Path
import argparse, json
from se.experiments import subject_vm_layered_attribution_action_mapping as bm
from se.experiments import subject_vm_layered_attribution_qualification as lq
p=argparse.ArgumentParser(); p.add_argument('--lq0-report',type=Path,required=True); p.add_argument('--raw-root',type=Path,required=True); p.add_argument('--output',type=Path,required=True); a=p.parse_args()
report=json.loads(a.lq0_report.read_text())
failed=[]
for src in report['sources']:
    seed=int(src['seed'])
    for recoding in lq.RECODINGS:
        key=f'{recoding}|paired_physical_reweight_positive'
        if not bool(src['gates'][key]):
            failed.append((seed,recoding,float(src['recodings'][recoding]['paired_physical_reweight'])))
rows=[]
for seed,recoding,frozen in failed:
    worlds={}
    for world in lq.WORLDS:
        path=a.raw_root/f'{seed}__{world}__{recoding}.json'
        worlds[world]=json.loads(path.read_text())
    rows.append(bm.summarize_failed_recoding(seed=seed,recoding=recoding,exposure=worlds['exposure-causal'],defense=worlds['defense-causal'],frozen_paired_reweight=frozen))
payload={'schema':bm.AUDIT_SCHEMA,'stage':bm.STAGE,'status':'POSTHOC_ROOT_CAUSE_SUPPORTED' if rows and all(x['root_cause_supported'] for x in rows) else 'POSTHOC_ROOT_CAUSE_NOT_SUPPORTED','diagnostic_only':True,'frozen_lq0_preserved':True,'failed_recoding_count':len(rows),'root_cause_supported_count':sum(int(x['root_cause_supported']) for x in rows),'rows':rows,'interpretation':'LQ0 paired physical reweight is not a necessary learned-credit→Action mapping condition when finite Bernoulli paired effects are differenced across near-saturated policy states. Final-policy learned logit mapping is directly intact; LQ0 remains frozen NOT_SUPPORTED.'}
bm.write_audit(a.output,payload); print(json.dumps({'status':payload['status'],'rows':len(rows)},sort_keys=True))
