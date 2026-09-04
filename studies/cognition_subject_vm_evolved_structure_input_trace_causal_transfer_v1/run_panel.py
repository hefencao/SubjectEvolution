from __future__ import annotations
import json,os,tempfile
from pathlib import Path
import contract

def atomic_json(path:Path,data:dict):
 path.parent.mkdir(parents=True,exist_ok=True);fd,tmp=tempfile.mkstemp(prefix=path.name+'.',suffix='.partial',dir=path.parent)
 try:
  with os.fdopen(fd,'w',encoding='utf-8') as f:json.dump(data,f,ensure_ascii=False,indent=2,sort_keys=True);f.write('\n');f.flush();os.fsync(f.fileno())
  os.replace(tmp,path)
 finally:
  if os.path.exists(tmp):os.unlink(tmp)
def main():
 target=contract.STUDY/'target.json';contract.verify_target(target=target)
 if contract.RESULT_ROOT.exists():raise RuntimeError(f'single-use result root exists: {contract.RESULT_ROOT}')
 snapdir=contract.RESULT_ROOT/'snapshots';snapdir.mkdir(parents=True,exist_ok=False);sources=[]
 for seed in contract.SOURCE_SEEDS:
  rec,blob,_=contract.execute_source(seed);p=contract.RESULT_ROOT/rec['snapshot_file'];p.write_bytes(blob);sources.append(rec)
 unsigned={'schema':contract.RAW_SCHEMA,'study_id':contract.STUDY_ID,'target_identity':json.loads(target.read_text())['canonical_sha256'],'source_count':contract.SOURCE_COUNT,'total_fixed_births':contract.TOTAL_BIRTHS,'endpoint_count':contract.ENDPOINT_COUNT,'sources':sources,'all_sources_executed':len(sources)==contract.SOURCE_COUNT,'simulation_runs':0,'simulation_step_calls':0,'scientific_assessment_performed':False,'selection_qualification':False,'V7_authorized':False};raw={**unsigned,'canonical_sha256':contract.canonical_sha256(unsigned)};atomic_json(contract.RESULT_ROOT/'raw.json',raw)
if __name__=='__main__':main()
