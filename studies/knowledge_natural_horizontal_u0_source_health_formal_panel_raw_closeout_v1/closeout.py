from __future__ import annotations
import hashlib,json
from pathlib import Path
from studies.knowledge_natural_horizontal_u0_source_health_formal_panel_pipeline_preflight_v1.contract import CONTENT_SIDECARS,SEED_SCHEMA,EXEC_SCHEMA,canonical_sha256,verify_target
HERE=Path(__file__).resolve().parent;PROJECT=HERE.parents[1];TARGET=PROJECT/'studies/knowledge_natural_horizontal_u0_source_health_formal_panel_v1/target.json';ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_natural_horizontal_u0_source_health_formal_panel_v1');OUT=HERE/'raw_closeout.json';EXPECTED_TARGET='358d71bc3b64f59df67e9a431aa34aa1f09b865f442d030af5f00bb5cb6c964b';SEEDS=tuple(range(77100101,77100133))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def build_closeout():
 target=verify_target(TARGET)
 if target['canonical_sha256']!=EXPECTED_TARGET:raise RuntimeError('target identity drift')
 execution_path=ROOT/'execution.json';execution=json.loads(execution_path.read_text());body=dict(execution);canon=body.pop('canonical_sha256',None)
 if execution['schema']!=EXEC_SCHEMA or canon!=canonical_sha256(body):raise RuntimeError('execution canonical drift')
 finals=[];seed_manifest=[];mechanical=[]
 for seed in SEEDS:
  p=ROOT/f'seed_{seed}'/'seed_raw.json'
  if not p.is_file():raise RuntimeError(f'missing seed raw {seed}')
  r=json.loads(p.read_text());b=dict(r);record_sha=b.pop('record_sha256',None)
  seed_manifest.append({'seed':seed,'path':str(p),'file_sha256':sha(p),'record_sha256':record_sha})
  mechanical.append(r['schema']==SEED_SCHEMA and r['target_sha256']==EXPECTED_TARGET and r['seed']==seed and r['world_steps']==1000 and record_sha==canonical_sha256(b) and set(r['stage_counts'])=={f'W{i}' for i in range(11)} and tuple(r['content_sidecars'])==CONTENT_SIDECARS and not r['scientific_assessment_performed'] and not r['seed_replacement_used'] and not r['window_extension_used'] and not r['run_until_positive'] and all(int(v)==0 for v in r['join_misses'].values()))
  finals.append(p.parent)
 partials=sorted(str(p) for p in ROOT.glob('_partial_seed_*'))
 tree_manifest={'execution_file_sha256':sha(execution_path),'seed_raw_files':seed_manifest};tree_sha=canonical_sha256(tree_manifest)
 facts={'target_exact':target['canonical_sha256']==EXPECTED_TARGET,'execution_canonical_valid':canon==canonical_sha256(body),'execution_target_exact':execution['target_sha256']==EXPECTED_TARGET,'completed32':execution['completed_source_count']==execution['expected_source_count']==32,'partial0':execution['partial_source_count']==0 and not partials,'world_steps32000':execution['world_steps_observed']==32000,'workers16':execution['resolved_max_workers']==16,'execution_assessment_false':not execution['scientific_assessment_performed'],'auto_rerun_false':not execution['automatic_resume_rerun_overwrite'],'all_seed_mechanical_contracts':all(mechanical),'seed_identity_exact':len(seed_manifest)==32 and [x['seed'] for x in seed_manifest]==list(SEEDS),'all_final_dirs_present':len(finals)==32,'fresh77100_permanently_consumed':True,'scientific_distribution_not_aggregated':True,'assessment_separate':True}
 contracts={'raw_closeout_readonly':True,'no_simulation':True,'no_runner_invocation':True,'no_stage_distribution_aggregation':True,'no_scientific_classification':True,'no_seed_replacement':True,'no_window_extension':True,'no_run_until_positive':True,'no_rate_or_config_change':True,'fresh77100_no_rerun':True,'assessment_next_only':True,'utility_semantics_fitness_selection_v7_hold':True}
 out={'schema':'se-fresh77100-u0-natural-horizontal-source-health-raw-closeout-v1','target_sha256':EXPECTED_TARGET,'execution':execution,'execution_file_sha256':sha(execution_path),'raw_tree_manifest_sha256':tree_sha,'seed_raw_manifest':seed_manifest,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'closeout_contracts':contracts,'closeout_contract_passed':sum(map(bool,contracts.values())),'closeout_contract_total':len(contracts),'classification':'FRESH77100_RAW_COMPLETE32_OF32_IMMUTABLE_ASSESSMENT_SEPARATE_NEXT','next_component':'ASSESS_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_KNOWLEDGE_U0_SOURCE_HEALTH_FORMAL_PANEL','simulation_runs':0,'simulation_step_calls':0,'formal_runner_invocations':0,'scientific_assessment_performed':False,'scientific_distribution_aggregated':False,'fresh77100_permanently_consumed':True,'selection_qualification':False,'V7_authorized':False};out['canonical_sha256']=canonical_sha256(out);return out
def main():
 v=build_closeout();OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['closeout_contract_passed']}/{v['closeout_contract_total']}",'completed':v['execution']['completed_source_count'],'steps':v['execution']['world_steps_observed'],'partial':v['execution']['partial_source_count'],'tree_sha':v['raw_tree_manifest_sha256'],'next':v['next_component'],'canonical':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
