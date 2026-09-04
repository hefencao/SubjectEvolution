from __future__ import annotations
import json,os,tempfile
from pathlib import Path
import contract

def atomic(path,data):
 path.parent.mkdir(parents=True,exist_ok=True);fd,tmp=tempfile.mkstemp(prefix=path.name+'.',suffix='.partial',dir=path.parent)
 try:
  with os.fdopen(fd,'w',encoding='utf-8') as f:json.dump(data,f,ensure_ascii=False,indent=2,sort_keys=True);f.write('\n');f.flush();os.fsync(f.fileno())
  os.replace(tmp,path)
 finally:
  if os.path.exists(tmp):os.unlink(tmp)
def main():
 target=contract.STUDY/'target.json';contract.verify_target(target)
 if contract.RESULT_ROOT.exists():raise RuntimeError('single-use result root exists')
 snap=contract.RESULT_ROOT/'snapshots';snap.mkdir(parents=True,exist_ok=False);sources=[]
 for seed in contract.SOURCE_SEEDS:
  rec,blob=contract.execute_source(seed);(contract.RESULT_ROOT/rec['snapshot_file']).write_bytes(blob);sources.append(rec)
 unsigned={'schema':contract.RAW_SCHEMA,'study_id':contract.STUDY_ID,'target_identity':json.loads(target.read_text())['canonical_sha256'],'source_count':contract.SOURCE_COUNT,'standing_births_total':contract.STANDING_BIRTHS,'ecological_births_total':contract.ECOLOGICAL_BIRTHS,'total_mutation_births':contract.TOTAL_BIRTHS,'endpoint_count':contract.ENDPOINT_COUNT,'sources':sources,'all_sources_executed':len(sources)==contract.SOURCE_COUNT,'simulation_runs':0,'simulation_step_calls':0,'scientific_assessment_performed':False,'selection_qualification':False,'V7_authorized':False};raw={**unsigned,'canonical_sha256':contract.canonical_sha256(unsigned)};atomic(contract.RESULT_ROOT/'raw.json',raw)
if __name__=='__main__':main()
