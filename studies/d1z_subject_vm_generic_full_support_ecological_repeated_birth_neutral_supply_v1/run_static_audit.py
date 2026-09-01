from __future__ import annotations
import argparse,json,os,tempfile
from pathlib import Path
import contract

def _write_atomic(path:Path,data:dict):
    path.parent.mkdir(parents=True,exist_ok=True); fd,tmp=tempfile.mkstemp(prefix=path.name+'.',suffix='.partial',dir=path.parent)
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as f:
            json.dump(data,f,ensure_ascii=False,indent=2,sort_keys=True); f.write('\n'); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def main()->int:
    ap=argparse.ArgumentParser(); ap.add_argument('--target',type=Path,default=contract.STUDY/'target.json'); args=ap.parse_args()
    contract.verify_target(target=args.target)
    if contract.RESULT_ROOT.exists(): raise RuntimeError(f'single-use result root already exists: {contract.RESULT_ROOT}')
    p1=contract.audit_panel('P1'); p2=contract.audit_panel('P2')
    unsigned={'schema':contract.RESULT_SCHEMA,'study_id':contract.STUDY_ID,'target_identity':json.loads(args.target.read_text())['canonical_sha256'],'fresh_founder_count':contract.FOUNDER_COUNT,'trajectory_count':contract.TRAJECTORY_COUNT,'replacement_generations':contract.REPLACEMENT_GENERATIONS,'fixed_births':contract.FIXED_BIRTHS,'panels':{'P1':p1,'P2':p2},'simulation_runs':0,'simulation_step_calls':0,'fitness_or_selection_parent_choice':False,'selection_qualification':False,'V7_authorized':False,'claim_boundary':'Fresh exact ecological 0.01 repeated-birth neutral structural supply audit only.'}
    result={**unsigned,'canonical_sha256':contract.canonical_sha256(unsigned)}; _write_atomic(contract.RESULT_ROOT/'result.json',result); return 0
if __name__=='__main__': raise SystemExit(main())
