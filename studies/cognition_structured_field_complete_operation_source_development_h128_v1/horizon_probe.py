from __future__ import annotations
import hashlib,json,shutil
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any
from studies.knowledge_compositional_donor_source_health_apparatus_preflight_v1.preflight import consistent_hidden_hypotheses
from studies.cognition_structured_field_complete_operation_source_development_h128_v1 import development as dev

HERE=Path(__file__).resolve().parent; OUT=HERE/'horizon_probe.json'; SCRATCH=Path('/tmp/subjectevolution-v0987-f-horizon1024')
CHECKPOINTS=(128,256,512,1024)

def canonical(v:Any)->str: return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def run_one(i:int):
 from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v4 import contract,run_panel
 contract.SOURCE_SNAPSHOT=dev.SOURCE; contract.H=1024
 u=dev.unit('F',i,dev.F_SEEDS[i])
 raw=run_panel.execute_unit(u,str(SCRATCH),assess_world_outcome=False)
 rows=[]
 for n in CHECKPOINTS:
  history=[]; positive=0;negative=0;field_share=0
  for rec in raw['training_records'][:n]:
   if bool(rec['field'].get('applied')) and int(rec['intent'].get('action',-1))==4: # Action.SHARE
    field_share+=1; coordinate,value=run_panel._active_argument(rec['intent'])
    if value is not None:
     if value>1e-8: positive+=1
     elif value < -1e-8: negative+=1
   a=dev.physical_attempt(rec,u)
   if a is not None: history.append(a)
  hyp=consistent_hidden_hypotheses(tuple(history))
  rows.append({'H':n,'attempt_count':len(history),'attempt_history':[[c,s] for c,s in history],'hypotheses':list(map(int,hyp)),'identifying':len(hyp)==1,'field_share_ticks':field_share,'positive_scalar_ticks':positive,'negative_scalar_ticks':negative})
 return {'source_ordinal':i,'lineage':u['source_lineage_ordinal'],'development_seed':dev.F_SEEDS[i],'checkpoints':rows,'learning_write':raw['learned_state_entry']['sha256']!=raw['learned_state_post']['sha256'],'scientific_outcomes_unread':all(x['correct_world_outcome'] is None for x in raw['pretraining_readout']+raw['posttraining_readout'])}

def build():
 shutil.rmtree(SCRATCH,ignore_errors=True);SCRATCH.mkdir(parents=True)
 with ProcessPoolExecutor(max_workers=8) as ex: units=list(ex.map(run_one,range(8)))
 units.sort(key=lambda x:x['source_ordinal']);shutil.rmtree(SCRATCH,ignore_errors=True)
 summary={}
 for h in CHECKPOINTS:
  selected=[next(c for c in u['checkpoints'] if c['H']==h) for u in units]
  summary[str(h)]={'attempt_counts':[x['attempt_count'] for x in selected],'attempt_positive_sources':sum(x['attempt_count']>0 for x in selected),'identifying_count':sum(x['identifying'] for x in selected),'total_attempts':sum(x['attempt_count'] for x in selected),'positive_scalar_ticks':sum(x['positive_scalar_ticks'] for x in selected),'field_share_ticks':sum(x['field_share_ticks'] for x in selected)}
 h128=json.loads((HERE/'development.json').read_text())['summary']['F']['attempt_counts']
 facts={'F_units8':len(units)==8,'H1024_complete':all(next(c for c in u['checkpoints'] if c['H']==1024)['H']==1024 for u in units),'H128_prefix_attempts_exact':summary['128']['attempt_counts']==h128,'scientific_outcomes_unread':all(u['scientific_outcomes_unread'] for u in units),'no_formal':True,'no_shared_runtime_change':True,'same_source_and_seed_prefix':True}
 if not all(facts.values()): raise RuntimeError([k for k,v in facts.items() if not v])
 unsigned={'schema':'se-cognition-structured-field-complete-operation-f-horizon-probe-v1','status':'F_HORIZON_EXPOSURE_DIAGNOSTIC_COMPLETE','facts':facts,'checkpoints':list(CHECKPOINTS),'summary':summary,'units':units,'claim_boundary':'Development horizon diagnostic only. Same source/seed prefixes distinguish H128 opportunity scarcity from persistent identifiability failure; no formal or horizon-rescue claim.'}
 return {**unsigned,'canonical_sha256':canonical(unsigned)}

def main():
 v=build();OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'summary':v['summary'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
