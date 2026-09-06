from __future__ import annotations

import argparse,hashlib,json,os
from concurrent.futures import ProcessPoolExecutor,as_completed
from pathlib import Path
from typing import Any
from studies.knowledge_first_newborn_packet_sender_cost_mediation_retention_panel_v2.pipeline import assert_source_identity,execute_seed

SCHEMA='se-first-newborn-packet-sender-cost-mediation-retention-execution-v2'
HERE=Path(__file__).resolve().parent
DEFAULT_RESULT_ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_packet_sender_cost_mediation_retention_panel_v2')

def canonical(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def write(path:Path,v:dict[str,Any])->None:path.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
def worker(args:tuple[dict[str,Any],str])->dict[str,Any]:
    import se
    expected,partial_text=args;seed=int(expected['seed']);panel=str(expected['panel']);partial=Path(partial_text);partial.mkdir(parents=False,exist_ok=False)
    raw=execute_seed(seed,panel,partial/'world',expected_source_identity=expected);raw['canonical_sha256']=canonical(raw);write(partial/'raw.json',raw)
    return {'seed':seed,'panel':panel,'raw_canonical_sha256':raw['canonical_sha256'],'source_identity_exact':bool(raw['source_identity_exact']),'T_frozen_exact':bool(raw['T_frozen_exact']),'refund_count':int(raw['M1_refund_count']),'worker_run_panel_path':str(Path(__file__).resolve()),'worker_se_path':str(Path(se.__file__).resolve())}

def run_sources(*,jobs:list[dict[str,Any]],result_root:Path,max_workers:int,target_sha256:str|None)->dict[str,Any]:
    if result_root.exists():raise RuntimeError('result root already exists; rerun/resume/overwrite forbidden')
    if not jobs:raise ValueError('jobs empty')
    # Validate every frozen external checkpoint/raw identity before result-root creation or worker launch.
    for expected in jobs: assert_source_identity(expected)
    result_root.mkdir(parents=True,exist_ok=False);mans={};fail=[]
    with ProcessPoolExecutor(max_workers=max_workers) as ex:
        fut={ex.submit(worker,(expected,str(result_root/f"_partial_{expected['panel']}_{expected['seed']}"))):(int(expected['seed']),str(expected['panel'])) for expected in jobs}
        for f in as_completed(fut):
            seed,panel=fut[f]
            try:
                m=f.result();os.replace(result_root/f'_partial_{panel}_{seed}',result_root/f'source_{panel}_{seed}');mans[(panel,seed)]=m
            except BaseException as exc:fail.append({'seed':seed,'panel':panel,'error':repr(exc)})
    if fail:write(result_root/'failures.json',{'failures':fail});raise RuntimeError(f'{len(fail)} worker failures; rerun forbidden')
    ordered=[mans[(str(x['panel']),int(x['seed']))] for x in jobs]
    out={'schema':SCHEMA,'target_sha256':target_sha256,'source_count':len(ordered),'final_count':len(ordered),'partial_count':len(list(result_root.glob('_partial_*'))),'max_workers':max_workers,'single_cli_invocation':target_sha256 is not None,'automatic_resume_rerun_overwrite':False,'scientific_assessment_performed':False,'sources':ordered};out['canonical_sha256']=canonical(out);write(result_root/'execution.json',out);return out

def load_target()->dict[str,Any]:
    p=HERE/'target.json'
    if not p.exists():raise RuntimeError('target.json absent; formal target not frozen')
    return json.loads(p.read_text())
def validate_target(target:dict[str,Any])->list[dict[str,Any]]:
    if target.get('schema')!='se-first-newborn-packet-sender-cost-mediation-retention-target-v2':raise RuntimeError('target schema mismatch')
    payload={k:v for k,v in target.items() if k!='canonical_sha256'}
    if canonical(payload)!=target.get('canonical_sha256'):raise RuntimeError('target canonical mismatch')
    jobs=[dict(x) for x in target['sources']]
    if len(jobs)!=29 or len({(x['panel'],x['seed']) for x in jobs})!=29:raise RuntimeError('target must contain29 unique sources')
    for expected in jobs: assert_source_identity(expected)
    return jobs
def main(argv:list[str]|None=None)->None:
    ap=argparse.ArgumentParser();g=ap.add_mutually_exclusive_group(required=True);g.add_argument('--validate-only',action='store_true');g.add_argument('--run-panel',action='store_true');ap.add_argument('--max-workers',type=int,default=16);a=ap.parse_args(argv)
    target=load_target();jobs=validate_target(target)
    if a.validate_only:
        print(json.dumps({'valid':True,'target_sha256':target['canonical_sha256'],'source_count':len(jobs),'result_root_exists':DEFAULT_RESULT_ROOT.exists()},indent=2));return
    if DEFAULT_RESULT_ROOT.exists():raise RuntimeError('formal result root already exists')
    out=run_sources(jobs=jobs,result_root=DEFAULT_RESULT_ROOT,max_workers=a.max_workers,target_sha256=target['canonical_sha256']);print(json.dumps({'execution_canonical_sha256':out['canonical_sha256'],'source_count':out['source_count'],'final_count':out['final_count']},indent=2))
if __name__=='__main__':main()
