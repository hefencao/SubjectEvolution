from __future__ import annotations
import argparse,json,hashlib
from pathlib import Path
from se.experiments.subject_vm_prediction_intermediate_thought_event import assess_record
def canon(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--target',required=True);ap.add_argument('--raw-root',required=True);ap.add_argument('--output',required=True);a=ap.parse_args();t=json.loads(Path(a.target).read_text());rows=[]
 for seed in t['development_seeds']:
  r=json.loads((Path(a.raw_root)/f'seed_{seed}.json').read_text());dig=r.pop('record_sha256');
  if canon(r)!=dig:raise ValueError(f'record sha mismatch {seed}')
  if r['target_sha256']!=t['canonical_sha256']:raise ValueError('target mismatch')
  x=assess_record(r);rows.append({'seed':seed,'gates':x['gates'],'supported':x['supported']})
 out={'schema':'se-subject-vm-pred-it0-independent-assessment-v1','target_sha256':t['canonical_sha256'],'source_count':len(rows),'supported_source_count':sum(x['supported'] for x in rows),'all_gates':all(x['supported'] for x in rows),'sources':rows};Path(a.output).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'all_gates':out['all_gates'],'supported_source_count':out['supported_source_count']}))
if __name__=='__main__':main()
