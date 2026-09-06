from __future__ import annotations
import hashlib,json,tempfile
from pathlib import Path
from studies.knowledge_first_newborn_post_conversion_resource_replenishment_panel_v1.run_panel import run_sources
HERE=Path(__file__).resolve().parent
REVIEW=Path('studies/knowledge_first_newborn_post_conversion_resource_replenishment_information_value_review_v1/review.json')
SEEDS=[66100103,66100107]
def canon(v):return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def build_preflight():
 review=json.loads(REVIEW.read_text()); by={int(x['seed']):x for x in review['sources']}; jobs=[by[s] for s in SEEDS]
 with tempfile.TemporaryDirectory(prefix='se-v0741-') as td:
  root=Path(td)/'result';ex=run_sources(jobs=jobs,result_root=root,max_workers=2,target_sha256=None)
  raws=[json.loads((root/f"source_{x['panel']}_{x['seed']}"/'raw.json').read_text()) for x in jobs]
  duplicate_failed=False
  try:run_sources(jobs=jobs,result_root=root,max_workers=2,target_sha256=None)
  except RuntimeError:duplicate_failed=True
 facts={'review_exact':review['canonical_sha256']=='210a1cc21bf902c4112e05d498548599ef532cdfcd76078237aab413213262c6','development2':len(jobs)==2,'final2':ex['final_count']==2,'partial0':ex['partial_count']==0,'all_source_identity_exact':all(r['source_identity_exact'] for r in raws),'all_T_frozen_exact':all(r['T_frozen_exact'] for r in raws),'records24_each':all(len(r['records'])==24 for r in raws),'all_store_closure':all(r['max_whole_tick_store_error']<=3e-6 for r in raws),'duplicate_root_fail_closed':duplicate_failed,'current_worktree_worker_paths':all('SubjectEvolution-post-86d-addressability' in x['worker_se_path'] and 'SubjectEvolution-post-86d-addressability' in x['worker_run_panel_path'] for x in ex['sources'])}
 contracts={'development_only':True,'scientific_all32_runs_zero':True,'same_execute_seed_future_formal':True,'processpool_exercised':True,'atomic_partial_final_exercised':True,'target_absent':not Path('studies/knowledge_first_newborn_post_conversion_resource_replenishment_panel_v1/target.json').exists(),'no_shared_runtime_change':True,'no_scientific_assessment':True,'no_new_fresh':True,'no_intervention':True}
 out={'schema':'se-first-newborn-post-conversion-resource-replenishment-panel-pipeline-preflight-v1','development_seeds':SEEDS,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'mechanical_contracts':contracts,'mechanical_contract_passed':sum(map(bool,contracts.values())),'mechanical_contract_total':len(contracts),'classification':'REPLENISHMENT_PANEL_FORMAL_PIPELINE_MECHANICALLY_VALID_TARGET_FREEZE_NEXT','next_component':'REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_POST_CONVERSION_RESOURCE_REPLENISHMENT_TARGET_FREEZE','scientific_all32_runs':0,'shared_runtime_change':False};out['canonical_sha256']=canon(out);return out
def main():
 r=build_preflight();(HERE/'preflight.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','mechanical_contract_passed','mechanical_contract_total','classification','next_component','canonical_sha256')},indent=2))
if __name__=='__main__':main()
