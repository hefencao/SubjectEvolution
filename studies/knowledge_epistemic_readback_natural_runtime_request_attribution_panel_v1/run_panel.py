from __future__ import annotations
import argparse,json,os
from concurrent.futures import ProcessPoolExecutor,as_completed
from pathlib import Path
from typing import Any
from studies.knowledge_epistemic_readback_natural_runtime_request_attribution_panel_v1.core import execute_seed
from studies.knowledge_epistemic_readback_natural_runtime_request_attribution_panel_v1.contract import (
    MAX_WORKERS,PANEL_SEEDS,RAW_EXECUTION_SCHEMA,RAW_SOURCE_SCHEMA,RESULT_ROOT,TARGET_PATH,
    canonical_sha256,file_sha256,verify_target,
)

def _write(path:Path,value:dict[str,Any])->None:
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2,sort_keys=True)+'\n')

def _worker(args:tuple[int,str,str,bool])->dict[str,Any]:
    seed,panel,partial_text,controlled=args
    partial=Path(partial_text);partial.mkdir(parents=False,exist_ok=False)
    raw=execute_seed(seed,partial/'f1',controlled_fixture=controlled)
    payload={'schema':RAW_SOURCE_SCHEMA,'panel':panel,**raw};payload['canonical_sha256']=canonical_sha256(payload)
    _write(partial/'raw.json',payload)
    manifest={'panel':panel,'seed':seed,'controlled_fixture':controlled,'raw_sha256':file_sha256(partial/'raw.json'),'raw_canonical_sha256':payload['canonical_sha256']}
    _write(partial/'manifest.json',manifest);return manifest

def run_sources(*,jobs:list[tuple[int,str,bool]],result_root:Path,max_workers:int,target_sha256:str|None)->dict[str,Any]:
    if result_root.exists():raise RuntimeError('single-use result root already exists; resume/rerun/overwrite forbidden')
    result_root.mkdir(parents=True,exist_ok=False);manifests={};failures=[]
    with ProcessPoolExecutor(max_workers=max_workers) as ex:
        futs={ex.submit(_worker,(seed,panel,str(result_root/f'_partial_{panel}_{seed}'),controlled)):(seed,panel) for seed,panel,controlled in jobs}
        for fut in as_completed(futs):
            seed,panel=futs[fut]
            try:
                manifest=fut.result();os.replace(result_root/f'_partial_{panel}_{seed}',result_root/f'source_{panel}_{seed}');manifests[(panel,seed)]=manifest
            except BaseException as exc:failures.append({'panel':panel,'seed':seed,'error':repr(exc)})
    if failures:
        _write(result_root/'failures.json',{'failures':failures});raise RuntimeError(f'execution failed for {len(failures)} sources; rerun forbidden')
    ordered=[manifests[(panel,seed)] for seed,panel,_controlled in jobs]
    execution={'schema':RAW_EXECUTION_SCHEMA,'target_sha256':target_sha256,'source_count':len(ordered),'final_count':len(ordered),'partial_count':len(list(result_root.glob('_partial_*'))),'max_workers':max_workers,'single_cli_invocation':target_sha256 is not None,'scientific_assessment_performed':False,'automatic_resume_rerun_overwrite':False,'sources':ordered}
    execution['canonical_sha256']=canonical_sha256(execution);_write(result_root/'execution.json',execution);return execution

def run_panel(*,max_workers:int)->dict[str,Any]:
    verification=verify_target(TARGET_PATH)
    target=json.loads(TARGET_PATH.read_text())
    jobs=[(int(seed),panel,False) for panel,seeds in PANEL_SEEDS.items() for seed in seeds]
    result=run_sources(jobs=jobs,result_root=RESULT_ROOT,max_workers=max_workers,target_sha256=target['canonical_sha256'])
    result['target_verification']=verification;return result

def main()->None:
    parser=argparse.ArgumentParser();parser.add_argument('--run-panel',action='store_true');parser.add_argument('--max-workers',type=int,default=MAX_WORKERS);args=parser.parse_args()
    if not args.run_panel:raise SystemExit('fresh attribution runner requires explicit --run-panel')
    if not 1<=args.max_workers<=MAX_WORKERS:raise SystemExit(f'--max-workers must be within1..{MAX_WORKERS}')
    print(json.dumps(run_panel(max_workers=args.max_workers),ensure_ascii=False,sort_keys=True))
if __name__=='__main__':main()
