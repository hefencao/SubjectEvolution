from __future__ import annotations
import json,os,tempfile
from pathlib import Path
import contract as C

def main()->None:
    target=C.verify_target(target=C.STUDY/'target.json')
    if C.RESULT_ROOT.exists(): raise RuntimeError('single-use result root already exists')
    C.RESULT_ROOT.mkdir(parents=True,exist_ok=False)
    reports=[]
    for ss,osrc,budget in zip(C.STANDING_SOURCES,C.OPPORTUNITY_SOURCES,C.SOURCE_BUDGETS,strict=True): reports.append(C.run_source(int(ss),int(osrc),int(budget)))
    births={k:sum(int(r['birth_counts'][k]) for r in reports) for k in ('query','downstream','joint','de_novo_joint')}
    final={k:sum(int(r['final_physical_lineages'][k]) for r in reports) for k in ('query','downstream','joint')}
    source_joint=sum(int(r['birth_counts']['joint']>0) for r in reports)
    payload={'schema':C.RESULT_SCHEMA,'target_identity':target['target_sha256'],'source_count':8,'total_fixed_ecological_birth_opportunities':C.TOTAL_OPPORTUNITIES,'all_fixed_opportunities_executed':sum(int(r['budget']) for r in reports)==C.TOTAL_OPPORTUNITIES,'sources':reports,'birth_counts':births,'sources_with_joint_birth':source_joint,'any_ecological_bridge_joint':bool(births['joint']>0),'final_physical_lineages':final,'simulation_runs':0,'simulation_step_calls':0,'fitness_or_selection_parent_choice':False,'selection_qualification':False,'V7_authorized':False}
    unsigned=dict(payload);payload['canonical_sha256']=C.canonical_sha256(unsigned)
    fd,tmp=tempfile.mkstemp(prefix='.result.',suffix='.json',dir=C.RESULT_ROOT);os.close(fd);Path(tmp).write_text(json.dumps(payload,ensure_ascii=False,sort_keys=True,indent=2)+'\n');os.replace(tmp,C.RESULT_ROOT/'result.json')
    print(json.dumps({'canonical_sha256':payload['canonical_sha256'],'birth_counts':births,'sources_with_joint_birth':source_joint,'final':final},ensure_ascii=False))
if __name__=='__main__': main()
