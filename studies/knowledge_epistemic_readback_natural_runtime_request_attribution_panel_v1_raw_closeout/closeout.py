from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
from studies.knowledge_epistemic_readback_natural_runtime_request_attribution_panel_v1.contract import PANEL_SEEDS,RESULT_ROOT,TARGET_PATH,canonical_sha256,file_sha256
HERE=Path(__file__).resolve().parent
EXPECTED_TARGET_SHA='1800d1d88c120aed073cf1f0d5da2ea297824358a9ae48ca1930e058d27fd2ce'
EXPECTED_EXECUTION_CANONICAL_SHA='39292da149348b97c0f65f123409934134f9e54d2096f37aee26aab5d40a186d'
EXPECTED_EXECUTION_FILE_SHA='d798228ce1e6f70e8c521f3204b874cab74a26c7a4f22b3f6eaddde48314e305'
EXPECTED_TREE_DIGEST='176ab45ee6a8af253bb2de4854d43d8a322f91dd15237052a8ab660d4cd87627'
CLASSIFICATION='FRESH_653XXX_ATTRIBUTION_RAW_COMPLETE_SINGLE_USE_CONSUMED_ASSESSMENT_SEPARATE'
NEXT_COMPONENT='ASSESS_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_RUNTIME_REQUEST_ATTRIBUTION_PANEL'
def tree_digest(root:Path)->str:
 d=hashlib.sha256()
 for p in sorted(root.rglob('*')):
  d.update(str(p.relative_to(root)).encode());d.update(b'\0')
  if p.is_file():d.update(hashlib.sha256(p.read_bytes()).digest())
 return d.hexdigest()
def _path_any(raw:dict[str,Any],key:str)->bool:return any(bool(x['path'][key]) for x in raw['focus_records'])
def build_closeout()->dict[str,Any]:
 target=json.loads(TARGET_PATH.read_text());execution_path=RESULT_ROOT/'execution.json';execution=json.loads(execution_path.read_text());sources=[];issues=[];seen=set();expected={(p,int(s)) for p,seeds in PANEL_SEEDS.items() for s in seeds}
 for panel,seeds in PANEL_SEEDS.items():
  for seed in seeds:
   d=RESULT_ROOT/f'source_{panel}_{seed}';rp=d/'raw.json';mp=d/'manifest.json';raw=json.loads(rp.read_text());manifest=json.loads(mp.read_text());seen.add((panel,int(seed)))
   unsigned={k:v for k,v in raw.items() if k!='canonical_sha256'}
   if canonical_sha256(unsigned)!=raw['canonical_sha256']:issues.append(f'canonical:{panel}:{seed}')
   if file_sha256(rp)!=manifest['raw_sha256']:issues.append(f'raw_sha:{panel}:{seed}')
   if manifest['raw_canonical_sha256']!=raw['canonical_sha256']:issues.append(f'manifest:{panel}:{seed}')
   if raw['panel']!=panel or int(raw['seed'])!=int(seed) or raw['controlled_fixture']:issues.append(f'identity:{panel}:{seed}')
   if raw['ordinary_birth_opportunities']!=raw['readback_birth_accounting']['inherited_births']:issues.append(f'birth_accounting:{panel}:{seed}')
   if any((raw['source_selection_uses_future_request'],raw['source_selection_uses_future_hit'],raw['source_selection_uses_fitness_or_action_success'])):issues.append(f'selection:{panel}:{seed}')
   fc=raw['functional_censor']
   if raw['source_available']:
    expected_focus=max(0,min(3,192-int(raw['source_birth_phase_step'])))*2
    if fc['functional_complete'] and len(raw['focus_records'])!=6:issues.append(f'complete_focus:{panel}:{seed}')
    if not fc['functional_complete'] and not fc['functional_right_censored']:issues.append(f'censor:{panel}:{seed}')
    if len(raw['focus_records'])>expected_focus:issues.append(f'focus_overrun:{panel}:{seed}')
   else:
    if int(raw['phase_step_calls'])!=192 or not raw['full_horizon_complete'] or raw['focus_records']:issues.append(f'absent_horizon:{panel}:{seed}')
   if int(raw['project_wrapper_calls'])!=int(raw['transition_wrapper_calls']):issues.append(f'observer_calls:{panel}:{seed}')
   sources.append(raw)
 eu={k:v for k,v in execution.items() if k!='canonical_sha256'}
 panel_raw={}
 for panel in PANEL_SEEDS:
  vals=[x for x in sources if x['panel']==panel];avail=[x for x in vals if x['source_available']];complete=[x for x in avail if x['functional_censor']['functional_complete']]
  panel_raw[panel]={'source_count':len(vals),'source_available_count_raw':len(avail),'ordinary_births_at_risk_raw':sum(int(x['ordinary_birth_opportunities']) for x in vals),'first_source_events_raw':len(avail),'functional_complete_count_raw':len(complete),'functional_right_censored_count_raw':sum(bool(x['functional_censor']['functional_right_censored']) for x in avail),'runtime_request_any_count_raw':sum(bool(x['runtime_request_any']) for x in complete),'quantized_query_nonzero_any_count_raw':sum(_path_any(x,'quantized_query_nonzero') for x in complete),'threshold_requested_any_count_raw':sum(_path_any(x,'threshold_requested') for x in complete),'source_birth_phase_steps_raw':[int(x['source_birth_phase_step']) for x in avail]}
 facts={'target_identity_exact':target['canonical_sha256']==EXPECTED_TARGET_SHA,'execution_canonical_exact':execution['canonical_sha256']==EXPECTED_EXECUTION_CANONICAL_SHA and canonical_sha256(eu)==execution['canonical_sha256'],'execution_file_sha_exact':file_sha256(execution_path)==EXPECTED_EXECUTION_FILE_SHA,'result_tree_digest_exact':tree_digest(RESULT_ROOT)==EXPECTED_TREE_DIGEST,'all_64_frozen_sources_present':seen==expected and len(sources)==64,'execution_source_final_counts_64':execution['source_count']==execution['final_count']==64,'execution_partial_count_zero':execution['partial_count']==0,'no_failures_file':not (RESULT_ROOT/'failures.json').exists(),'all_source_hashes_identity_and_censor_valid':not issues,'birth_exposure_matches_readback_inherited_births':all(x['ordinary_birth_opportunities']==x['readback_birth_accounting']['inherited_births'] for x in sources),'all_fresh_rows_uncontrolled':all(not x['controlled_fixture'] for x in sources),'all_source_selections_prospective':all(not x['source_selection_uses_future_request'] and not x['source_selection_uses_future_hit'] and not x['source_selection_uses_fitness_or_action_success'] for x in sources),'observer_call_accounting_exact':all(x['project_wrapper_calls']==x['transition_wrapper_calls'] for x in sources),'single_cli_invocation_recorded':execution['single_cli_invocation'] is True,'scientific_assessment_not_performed':execution['scientific_assessment_performed'] is False,'automatic_rerun_resume_overwrite_false':execution['automatic_resume_rerun_overwrite'] is False}
 contracts={'raw_counts_are_not_assessment':True,'fresh_653xxx_is_permanently_consumed':True,'raw_rerun_resume_overwrite_forbidden':True,'births_at_risk_and_first_source_events_remain_separate_raw_fields':True,'right_censored_functional_sources_not_negative':True,'do_not_apply_v0663_8_of_32_qualification_gate':True,'zero_query_request_raw_does_not_authorize_parameter_tuning':True,'utility_selection_v7_remain_unqualified':True}
 result={'schema':'se-natural-epistemic-readback-runtime-request-attribution-panel-v1-raw-closeout-v1','target_sha256':target['canonical_sha256'],'execution_canonical_sha256':execution['canonical_sha256'],'execution_file_sha256':file_sha256(execution_path),'result_tree_digest':tree_digest(RESULT_ROOT),'runner_invocation_count':1,'requested_worker_count':int(execution['max_workers']),'source_count':len(sources),'total_phase_step_calls':sum(int(x['phase_step_calls']) for x in sources),'panel_raw':panel_raw,'aggregate_source_available_count_raw':sum(bool(x['source_available']) for x in sources),'aggregate_ordinary_births_at_risk_raw':sum(int(x['ordinary_birth_opportunities']) for x in sources),'aggregate_functional_complete_count_raw':sum(bool(x['source_available'] and x['functional_censor']['functional_complete']) for x in sources),'aggregate_functional_right_censored_count_raw':sum(bool(x['source_available'] and x['functional_censor']['functional_right_censored']) for x in sources),'aggregate_runtime_request_any_count_raw':sum(bool(x['source_available'] and x['functional_censor']['functional_complete'] and x['runtime_request_any']) for x in sources),'source_facts':facts,'source_fact_passed':sum(bool(v) for v in facts.values()),'source_fact_total':len(facts),'closeout_contracts':contracts,'closeout_contract_passed':sum(bool(v) for v in contracts.values()),'closeout_contract_total':len(contracts),'classification':CLASSIFICATION,'next_component':NEXT_COMPONENT,'fresh_identity_consumed':True,'scientific_assessment_performed':False,'runtime_request_qualification':False,'knowledge_utility_qualification':False,'selection_qualification':False,'V7_authorized':False}
 result['canonical_sha256']=canonical_sha256(result);return result
def main():
 r=build_closeout();(HERE/'closeout.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','closeout_contract_passed','closeout_contract_total','panel_raw','aggregate_source_available_count_raw','aggregate_ordinary_births_at_risk_raw','aggregate_runtime_request_any_count_raw','classification','next_component','canonical_sha256')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
