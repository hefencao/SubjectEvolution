"""Execute the frozen eight-source modern-F1 standing-bootstrap supply audit."""
from __future__ import annotations
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
from pathlib import Path
from contract import SOURCES, FOUNDERS_PER_SOURCE, FIXED_BIRTHS, RESULT_ROOT, RESULT_SCHEMA, canonical_sha256, file_sha256, run_source, verify_target


def _one(source: int): return run_source(int(source), count=FOUNDERS_PER_SOURCE)


def main() -> None:
    ap=argparse.ArgumentParser(); ap.add_argument('--target',required=True); ap.add_argument('--output-root',default=str(RESULT_ROOT)); ap.add_argument('--max-workers',type=int,default=8)
    a=ap.parse_args(); target_path=Path(a.target); target=json.loads(target_path.read_text()); verify_target(target)
    out=Path(a.output_root)
    if out.exists(): raise RuntimeError('formal result root already exists; single-use audit forbids resume/rerun')
    workers=8 if int(a.max_workers)==0 else int(a.max_workers)
    if workers not in (8,16): raise ValueError('max-workers must be 0, 8, or 16')
    results=[]
    with ProcessPoolExecutor(max_workers=min(workers,len(SOURCES))) as ex:
        fut={ex.submit(_one,s):s for s in SOURCES}
        for f in as_completed(fut): results.append(f.result())
    results.sort(key=lambda r:r['source'])
    if sum(int(r['fixed_births']) for r in results)!=FIXED_BIRTHS: raise RuntimeError('fixed birth budget mismatch')
    final={"query_positive":0,"downstream_positive":0,"joint_positive":0}
    by_generation={str(g):{"query_positive":0,"downstream_positive":0,"joint_positive":0} for g in (1,2,3)}
    for r in results:
        for rec in r['generation_records']:
            dst=by_generation[str(rec['generation'])]
            for k in dst: dst[k]+=int(rec[k])
        for k in final: final[k]+=int(r['final_generation'][k])
    payload={
      'schema':RESULT_SCHEMA,'target_canonical_sha256':target['canonical_sha256'],'target_file_sha256':file_sha256(target_path),
      'source_count':len(SOURCES),'founders_per_source':FOUNDERS_PER_SOURCE,'final_founder_count':len(SOURCES)*FOUNDERS_PER_SOURCE,
      'fixed_births':FIXED_BIRTHS,'by_generation':by_generation,'final_generation_counts':final,'sources':results,
      'simulation_runs':0,'simulation_step_calls':0,'selection_parent_choice':False,'selection_qualification':False,'V7_authorized':False,
    }
    payload['canonical_sha256']=canonical_sha256(payload)
    tmp=out.with_name(out.name+'.tmp')
    if tmp.exists(): raise RuntimeError('temporary result root already exists')
    tmp.mkdir(parents=True); (tmp/'result.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n')
    tmp.replace(out)
    print(json.dumps({'canonical_sha256':payload['canonical_sha256'],'final_generation_counts':final,'fixed_births':FIXED_BIRTHS}))
if __name__=='__main__': main()
