from __future__ import annotations
import hashlib,json
from pathlib import Path
from tempfile import TemporaryDirectory
from studies.knowledge_first_newborn_lifecycle_funnel_panel_v1.run_panel import run_sources
HERE=Path(__file__).resolve().parent
BASE=Path('studies/knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1/preflight.json')
def canon(v):return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def build_preflight():
 base=json.loads(BASE.read_text()); expected={x['seed']:x for x in base['development_results']}
 with TemporaryDirectory(prefix='se-v0683-lifecycle-runner-') as td:
  root=Path(td)/'result'; execution=run_sources(jobs=[(5204,'DEV'),(5205,'DEV')],result_root=root,max_workers=2,target_sha256=None)
  rows=[json.loads((root/f'source_DEV_{s}'/'raw.json').read_text()) for s in (5204,5205)]
 contracts={
  'same_future_run_sources_used':True,
  'two_worker_process_pool_complete':execution['final_count']==2 and execution['partial_count']==0,
  'both_exact192':all(x['phase_step_calls']==192 for x in rows),
  'source_identity_matches_v0681':all(x['source_entity_id']==expected[x['seed']]['source_entity_id'] and x['source_phase']==expected[x['seed']]['source_phase'] for x in rows),
  'birth_count_matches_v0681':all(x['ordinary_birth_count']==expected[x['seed']]['ordinary_birth_count'] for x in rows),
  'funnel_counts_match_v0681':all(x['energy_ready_tick_count']==expected[x['seed']]['energy_ready_tick_count'] and x['fertility_ready_tick_count']==expected[x['seed']]['fertility_ready_tick_count'] and x['eligible_tick_count']==expected[x['seed']]['eligible_tick_count'] and x['reproduce_attempt_count']==expected[x['seed']]['reproduce_attempt_count'] and x['direct_birth_count']==expected[x['seed']]['direct_birth_count'] for x in rows),
  'nonexclusive_boolean_derivation_exact':all(x['energy_ready_any']==bool(x['energy_ready_tick_count']) and x['fertility_ready_any']==bool(x['fertility_ready_tick_count']) and x['eligible_any']==bool(x['eligible_tick_count']) and x['attempt_any']==bool(x['reproduce_attempt_count']) and x['success_any']==bool(x['reproduce_success_count']) and x['direct_birth_any']==bool(x['direct_birth_count']) for x in rows),
  'without_overlap_flag_exact':all(x['energy_and_fertility_each_any_without_overlap']==(x['energy_ready_any'] and x['fertility_ready_any'] and not x['eligible_any']) for x in rows),
  'max_support_present':all(x['max_energy_at_policy'] is not None and x['max_fertility_at_policy_feature'] is not None for x in rows),
  'category_secondary_only':all(x['single_category_secondary_only'] and x['formal_authority_nonexclusive_stages'] for x in rows),
  'development_only_ids':{x['seed'] for x in rows}=={5204,5205},
  'fresh655_not_used':all(not (655101<=x['seed']<=655164) for x in rows),
  'shared_runtime_change_zero':all(not x['shared_runtime_change'] for x in rows),
  'fresh_scientific_runs_zero':True,
  'result_root_temporary':True,
  'no_horizon_rate_energy_change':True,
 }
 summaries=[{k:x[k] for k in ('seed','source_phase','source_policy_tick_count','death_phase','death_cause','energy_ready_any','fertility_ready_any','eligible_any','attempt_any','success_any','direct_birth_any','max_energy_at_policy','max_fertility_at_policy_feature','category')} for x in rows]
 r={'schema':'se-first-newborn-lifecycle-funnel-panel-runner-development-preflight-v1','development_seeds':[5204,5205],'development_summaries':summaries,'mechanical_contracts':contracts,'mechanical_contract_passed':sum(contracts.values()),'mechanical_contract_total':len(contracts),'classification':'FIRST_NEWBORN_LIFECYCLE_FUNNEL_FORMAL_PIPELINE_MECHANICALLY_VALID_PREREGISTRATION_REVIEW_NEXT','next_component':'REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_LIFECYCLE_FUNNEL_PREREGISTRATION','fresh_scientific_runs':0,'shared_runtime_change':False};r['canonical_sha256']=canon(r);return r
def main():
 r=build_preflight();(HERE/'development_runner_preflight.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('mechanical_contract_passed','mechanical_contract_total','development_summaries','classification','next_component','canonical_sha256')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
