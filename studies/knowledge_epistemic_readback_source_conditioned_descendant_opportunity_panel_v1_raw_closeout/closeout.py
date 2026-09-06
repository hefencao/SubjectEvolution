from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
from studies.knowledge_epistemic_readback_source_conditioned_descendant_opportunity_panel_v1.contract import PANEL_SEEDS,RESULT_ROOT,TARGET_PATH,canonical_sha256,file_sha256
HERE=Path(__file__).resolve().parent
EXPECTED_TARGET_SHA='177682901b9ad42e057de9c087ff2fe87f5c663af78d317448ba46d353594ff3'
EXPECTED_EXECUTION_CANONICAL_SHA='555275bd54c27e1aa20df07afaba4ed85e003b260dea64ab631b254b9d40d1ec'
EXPECTED_EXECUTION_FILE_SHA='8a3665ff6391b2865710540f2c441f506ca15f34fd60f3a4b0cb10b3e13ee63d'
EXPECTED_TREE_DIGEST='4365985ff538f6fdf133f3c3b224df80e0d98b77bd6e33c78f95bf243ab646b9'
CLASSIFICATION='FRESH_654XXX_DESCENDANT_OPPORTUNITY_RAW_COMPLETE_SINGLE_USE_CONSUMED_ASSESSMENT_SEPARATE'
NEXT_COMPONENT='ASSESS_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_SOURCE_CONDITIONED_DESCENDANT_OPPORTUNITY_PANEL'
def tree_digest(root:Path)->str:
 d=hashlib.sha256()
 for p in sorted(root.rglob('*')):
  d.update(str(p.relative_to(root)).encode());d.update(b'\0')
  if p.is_file():d.update(hashlib.sha256(p.read_bytes()).digest())
 return d.hexdigest()
def build_closeout()->dict[str,Any]:
 target=json.loads(TARGET_PATH.read_text());ep=RESULT_ROOT/'execution.json';execution=json.loads(ep.read_text());sources=[];issues=[];seen=set()
 expected={(panel,int(seed)) for panel,seeds in PANEL_SEEDS.items() for seed in seeds}
 for panel,seeds in PANEL_SEEDS.items():
  for seed in seeds:
   root=RESULT_ROOT/f'source_{panel}_{seed}';rawp=root/'raw.json';manp=root/'manifest.json';raw=json.loads(rawp.read_text());man=json.loads(manp.read_text());seen.add((panel,int(seed)))
   unsigned={k:v for k,v in raw.items() if k!='canonical_sha256'}
   if canonical_sha256(unsigned)!=raw['canonical_sha256']:issues.append(f'canonical:{panel}:{seed}')
   if file_sha256(rawp)!=man['raw_sha256'] or raw['canonical_sha256']!=man['raw_canonical_sha256']:issues.append(f'manifest:{panel}:{seed}')
   if raw['panel']!=panel or int(raw['seed'])!=int(seed):issues.append(f'identity:{panel}:{seed}')
   if raw['phase_step_calls']!=192 or raw['horizon_extended'] or raw['run_until_descendant']:issues.append(f'horizon:{panel}:{seed}')
   if raw['selected_source_available']:
    if not raw['birth_records'] or raw['selected_source_entity_id']!=raw['birth_records'][0]['child_entity_id'] or raw['selected_source_phase_step']!=raw['birth_records'][0]['phase_step']:issues.append(f'source:{panel}:{seed}')
   if any(r['parent_count']!=1 or r['parent_entity_ids'][0]<=0 for r in raw['birth_records']):issues.append(f'ancestry:{panel}:{seed}')
   if any(raw[k] for k in ('source_selection_uses_readback','source_selection_uses_future_survival','source_selection_uses_future_reproduction','source_selection_uses_request','source_selection_uses_hit','source_selection_uses_fitness')):issues.append(f'conditioning:{panel}:{seed}')
   sources.append(raw)
 eu={k:v for k,v in execution.items() if k!='canonical_sha256'}
 panel_raw={}
 for panel in PANEL_SEEDS:
  rows=[x for x in sources if x['panel']==panel];available=[x for x in rows if x['selected_source_available']]
  panel_raw[panel]={'source_count':len(rows),'source_available_count_raw':len(available),'direct_descendant_any_count_raw':sum(x['direct_descendant_count']>0 for x in available),'descendant_lineage_any_count_raw':sum(x['descendant_lineage_birth_count']>0 for x in available),'direct_descendant_birth_count_raw':sum(x['direct_descendant_count'] for x in available),'descendant_lineage_birth_count_raw':sum(x['descendant_lineage_birth_count'] for x in available),'ordinary_birth_count_raw':sum(x['ordinary_birth_count'] for x in rows),'source_phase_steps_raw':[int(x['selected_source_phase_step']) for x in available]}
 facts={'target_identity_exact':target['canonical_sha256']==EXPECTED_TARGET_SHA,'execution_canonical_exact':execution['canonical_sha256']==EXPECTED_EXECUTION_CANONICAL_SHA and canonical_sha256(eu)==execution['canonical_sha256'],'execution_file_sha_exact':file_sha256(ep)==EXPECTED_EXECUTION_FILE_SHA,'result_tree_digest_exact':tree_digest(RESULT_ROOT)==EXPECTED_TREE_DIGEST,'all_64_frozen_sources_present':seen==expected and len(sources)==64,'execution_source_count_64':execution['source_count']==execution['final_count']==64,'execution_partial_count_zero':execution['partial_count']==0,'no_failures_file':not (RESULT_ROOT/'failures.json').exists(),'all_source_hashes_and_ids_valid':not issues,'all_exact192':all(x['phase_step_calls']==192 for x in sources),'all_source_selection_prospective_first_birth':all((not x['selected_source_available']) or (x['selected_source_entity_id']==x['birth_records'][0]['child_entity_id']) for x in sources),'all_parent_ancestry_valid':all(all(r['parent_count']==1 and r['parent_entity_ids'][0]>0 for r in x['birth_records']) for x in sources),'all_source_selection_outcome_blind':all(not any(x[k] for k in ('source_selection_uses_readback','source_selection_uses_future_survival','source_selection_uses_future_reproduction','source_selection_uses_request','source_selection_uses_hit','source_selection_uses_fitness')) for x in sources),'single_cli_invocation_recorded':execution['single_cli_invocation'] is True,'scientific_assessment_not_performed':execution['scientific_assessment_performed'] is False,'automatic_rerun_resume_overwrite_false':execution['automatic_resume_rerun_overwrite'] is False}
 contracts={'raw_counts_are_not_assessment':True,'fresh_654xxx_is_permanently_consumed':True,'raw_rerun_resume_overwrite_forbidden':True,'zero_descendant_raw_does_not_authorize_horizon_or_rate_tuning':True,'source_absence_must_remain_separate_in_assessment':True,'wilson_intervals_deferred_to_assessment':True,'readback_maturation_not_qualified_by_control_raw':True,'runtime_request_utility_selection_v7_remain_unqualified':True}
 result={'schema':'se-source-conditioned-descendant-opportunity-panel-v1-raw-closeout-v1','target_sha256':target['canonical_sha256'],'execution_canonical_sha256':execution['canonical_sha256'],'execution_file_sha256':file_sha256(ep),'result_tree_digest':tree_digest(RESULT_ROOT),'runner_invocation_count':1,'requested_worker_count':int(execution['max_workers']),'source_count':len(sources),'total_phase_step_calls':sum(x['phase_step_calls'] for x in sources),'panel_raw':panel_raw,'aggregate_source_available_count_raw':sum(x['selected_source_available'] for x in sources),'aggregate_direct_descendant_any_count_raw':sum(x['direct_descendant_count']>0 for x in sources if x['selected_source_available']),'aggregate_ordinary_birth_count_raw':sum(x['ordinary_birth_count'] for x in sources),'source_facts':facts,'source_fact_passed':sum(bool(v) for v in facts.values()),'source_fact_total':len(facts),'closeout_contracts':contracts,'closeout_contract_passed':sum(bool(v) for v in contracts.values()),'closeout_contract_total':len(contracts),'classification':CLASSIFICATION,'next_component':NEXT_COMPONENT,'fresh_identity_consumed':True,'scientific_assessment_performed':False,'runtime_request_qualification':False,'knowledge_utility_qualification':False,'selection_qualification':False,'V7_authorized':False};result['canonical_sha256']=canonical_sha256(result);return result
def main():
 r=build_closeout();(HERE/'closeout.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','closeout_contract_passed','closeout_contract_total','panel_raw','aggregate_source_available_count_raw','aggregate_direct_descendant_any_count_raw','classification','next_component','canonical_sha256')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
