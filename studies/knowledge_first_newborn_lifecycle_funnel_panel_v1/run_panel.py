from __future__ import annotations
import json,os
from concurrent.futures import ProcessPoolExecutor,as_completed
from pathlib import Path
from typing import Any
from studies.knowledge_first_newborn_lifecycle_funnel_panel_v1.core import execute_seed

def canonical_sha256(v:Any)->str:
 import hashlib
 return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def _write(path:Path,v:dict[str,Any])->None:path.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
def _worker(args:tuple[int,str,str])->dict[str,Any]:
 seed,panel,partial_text=args;partial=Path(partial_text);partial.mkdir(parents=False,exist_ok=False)
 raw=execute_seed(seed,partial/'f1');payload={'schema':'se-first-newborn-lifecycle-funnel-raw-source-v1','panel':panel,**raw};payload['canonical_sha256']=canonical_sha256(payload);_write(partial/'raw.json',payload);return {'panel':panel,'seed':seed,'raw_canonical_sha256':payload['canonical_sha256']}
def run_sources(*,jobs:list[tuple[int,str]],result_root:Path,max_workers:int,target_sha256:str|None)->dict[str,Any]:
 if result_root.exists():raise RuntimeError('result root already exists; resume/rerun/overwrite forbidden')
 result_root.mkdir(parents=True,exist_ok=False);manifests={};failures=[]
 with ProcessPoolExecutor(max_workers=max_workers) as ex:
  futs={ex.submit(_worker,(seed,panel,str(result_root/f'_partial_{panel}_{seed}'))):(seed,panel) for seed,panel in jobs}
  for fut in as_completed(futs):
   seed,panel=futs[fut]
   try:
    m=fut.result();os.replace(result_root/f'_partial_{panel}_{seed}',result_root/f'source_{panel}_{seed}');manifests[(panel,seed)]=m
   except BaseException as exc:failures.append({'panel':panel,'seed':seed,'error':repr(exc)})
 if failures:
  _write(result_root/'failures.json',{'failures':failures});raise RuntimeError(f'execution failed for {len(failures)} sources; rerun forbidden')
 ordered=[manifests[(panel,seed)] for seed,panel in jobs]
 execution={'schema':'se-first-newborn-lifecycle-funnel-raw-execution-v1','target_sha256':target_sha256,'source_count':len(ordered),'final_count':len(ordered),'partial_count':len(list(result_root.glob('_partial_*'))),'max_workers':max_workers,'single_cli_invocation':target_sha256 is not None,'automatic_resume_rerun_overwrite':False,'scientific_assessment_performed':False,'sources':ordered};execution['canonical_sha256']=canonical_sha256(execution);_write(result_root/'execution.json',execution);return execution
