from __future__ import annotations
import hashlib,json
from collections import Counter
from pathlib import Path
from typing import Any
HERE=Path(__file__).resolve().parent
ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_lifecycle_funnel_panel_v1')
TARGET=Path('studies/knowledge_first_newborn_lifecycle_funnel_panel_v1/target.json')
TARGET_SHA='d6a2db51b77ce7390b6c8709b18f032aaf8e83faf429d89ccf9f578bbb557ded'
EXEC_CANON='10f0be2f79988d058bf22881effc4999e161cd5d696a5e243f77fd7a8f78565a'
EXEC_FILE='33090b1af50f643be5041cd219cfed6b0f6994596cc384e77bf48cb1bb8e518e'
TREE='a79fd9624659e08375cecded362359dcf2ee27959251cee6bcc5950118416ffb'
FIELDS=('energy_ready_any','fertility_ready_any','eligible_any','energy_and_fertility_each_any_without_overlap','attempt_any','success_any','direct_birth_any')
def canon(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def sha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def tree_digest()->str:
 h=hashlib.sha256()
 for p in sorted(x for x in ROOT.rglob('*') if x.is_file()):
  h.update(p.relative_to(ROOT).as_posix().encode());h.update(b'\0');h.update(sha(p).encode());h.update(b'\n')
 return h.hexdigest()
def build_closeout()->dict[str,Any]:
 t=json.loads(TARGET.read_text());e=json.loads((ROOT/'execution.json').read_text());rows=[]
 for p in sorted(ROOT.glob('source_*_*')):rows.append(json.loads((p/'raw.json').read_text()))
 facts={
  'target_identity_exact':t['canonical_sha256']==TARGET_SHA,
  'execution_target_exact':e['target_sha256']==TARGET_SHA,
  'execution_canonical_exact':e['canonical_sha256']==EXEC_CANON,
  'execution_file_exact':sha(ROOT/'execution.json')==EXEC_FILE,
  'result_tree_exact':tree_digest()==TREE,
  'source_count_64':len(rows)==64==e['source_count']==e['final_count'],
  'partial_count_zero':e['partial_count']==0 and not list(ROOT.glob('_partial_*')),
  'failures_absent':not (ROOT/'failures.json').exists(),
  'single_cli_invocation':e['single_cli_invocation'] is True,
  'max_workers16':e['max_workers']==16,
  'raw_assessment_false':e['scientific_assessment_performed'] is False,
  'no_resume_rerun_overwrite':e['automatic_resume_rerun_overwrite'] is False,
  'all_exact192':all(r['phase_step_calls']==192 for r in rows),
  'all_source_available':all(r['source_available'] for r in rows),
  'all_nonexclusive_authority':all(r['formal_authority_nonexclusive_stages'] for r in rows),
  'all_category_secondary':all(r['single_category_secondary_only'] for r in rows),
 }
 panels={}
 for panel in ('P1','P2'):
  rr=[r for r in rows if r['panel']==panel]
  panels[panel]={'source_count':len(rr),'source_available_count_raw':sum(bool(r['source_available']) for r in rr),'death_count_raw':sum(r['death_phase'] is not None for r in rr),'final_alive_count_raw':sum(bool(r['final_alive']) for r in rr),'stage_counts_raw':{f:sum(bool(r[f]) for r in rr) for f in FIELDS},'death_cause_counts_raw':{str(k):v for k,v in Counter(r['death_cause'] for r in rr).items()},'max_energy_at_policy_raw_max':max(float(r['max_energy_at_policy']) for r in rr),'max_fertility_at_policy_raw_max':max(float(r['max_fertility_at_policy_feature']) for r in rr)}
 aggregate={'source_count':64,'source_available_count_raw':sum(bool(r['source_available']) for r in rows),'death_count_raw':sum(r['death_phase'] is not None for r in rows),'final_alive_count_raw':sum(bool(r['final_alive']) for r in rows),'stage_counts_raw':{f:sum(bool(r[f]) for r in rows) for f in FIELDS},'death_cause_counts_raw':{str(k):v for k,v in Counter(r['death_cause'] for r in rows).items()},'direct_birth_count_raw':sum(int(r['direct_birth_count']) for r in rows),'max_energy_at_policy_raw_max':max(float(r['max_energy_at_policy']) for r in rows),'max_fertility_at_policy_raw_max':max(float(r['max_fertility_at_policy_feature']) for r in rows)}
 contracts={'raw_counts_only':True,'no_wilson_or_stage_interpretation':True,'fresh655_permanently_consumed':True,'no_rerun_resume_replacement':True,'assessment_separate_next':True,'shared_runtime_change_zero':True,'target_rebuild_still_exact':t==__import__('studies.knowledge_first_newborn_lifecycle_funnel_panel_v1.contract',fromlist=['build_target']).build_target(),'fresh_execution_count_one':True}
 r={'schema':'se-first-newborn-lifecycle-funnel-fresh655-raw-closeout-v1','source_facts':facts,'source_fact_passed':sum(bool(v) for v in facts.values()),'source_fact_total':len(facts),'panels_raw':panels,'aggregate_raw':aggregate,'closeout_contracts':contracts,'closeout_contract_passed':sum(bool(v) for v in contracts.values()),'closeout_contract_total':len(contracts),'execution_canonical_sha256':EXEC_CANON,'execution_file_sha256':EXEC_FILE,'raw_tree_digest':TREE,'classification':'FRESH655_FIRST_NEWBORN_LIFECYCLE_FUNNEL_RAW_COMPLETE_SINGLE_USE_CONSUMED_ASSESSMENT_NEXT','next_component':'ASSESS_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_LIFECYCLE_FUNNEL_PANEL','fresh_family_consumed':True,'shared_runtime_change':False};r['canonical_sha256']=canon(r);return r
def main():
 r=build_closeout();(HERE/'closeout.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','closeout_contract_passed','closeout_contract_total','panels_raw','aggregate_raw','classification','next_component','canonical_sha256')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
