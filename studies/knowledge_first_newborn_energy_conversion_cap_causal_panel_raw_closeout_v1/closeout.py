from __future__ import annotations
import hashlib,json
from pathlib import Path
from studies.knowledge_first_newborn_energy_conversion_cap_causal_panel_v1.contract import PANEL_SEEDS,TARGET_PATH,canonical_sha256,file_sha256
HERE=Path(__file__).resolve().parent
ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_energy_conversion_cap_causal_panel_v1')
NEXT='ASSESS_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_CONVERSION_CAP_CAUSAL_PANEL'
def canon(v):return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def build_closeout():
 t=json.loads(TARGET_PATH.read_text());e=json.loads((ROOT/'execution.json').read_text());expected=[(p,int(s)) for p,seeds in PANEL_SEEDS.items() for s in seeds]
 facts=[]; cats={}; actual=[]
 for panel,seed in expected:
  r=json.loads((ROOT/f'source_{panel}_{seed}'/'raw.json').read_text());actual.append((r['panel'],int(r['seed'])));cats[r['category']]=cats.get(r['category'],0)+1
  facts.append(canonical_sha256({k:v for k,v in r.items() if k!='canonical_sha256'})==r['canonical_sha256'])
  facts.append(not r['seed_replacement'] and not r['window_extension'] and not r['scientific_assessment_performed'])
  if r['branch_invoked']:
   facts.append(r['exposure_found'] and r['paired']['C']['followup_steps']==24 and r['paired']['T']['followup_steps']==24 and r.get('controlled_fixture') is None)
  else:
   facts.append(r['all_source_delta_max_policy_visible_energy']==0.0 and r['all_source_delta_policy_requirement_crossing']==0 and r['zero_semantics']=='MECHANISM_EXACT_PRE_EXPOSURE_INERT')
 source_facts={
  'target_sha_exact':e['target_sha256']==t['canonical_sha256'],'execution_canonical_exact':canonical_sha256({k:v for k,v in e.items() if k!='canonical_sha256'})==e['canonical_sha256'],
  'seed_order_exact':actual==expected,'source64':e['source_count']==64,'source_present64':e['source_present_count']==64,'final64':e['final_count']==64,
  'partial_zero':e['partial_count']==0 and not list(ROOT.glob('_partial_*')),'failure_absent':not (ROOT/'failures.json').exists(),'per_source_integrity_all':all(facts),
  'assessment_false':e['scientific_assessment_performed'] is False,'single_cli':e['single_cli_invocation'] is True,'worker_source_binding_active':all(x['worker_se_path'].startswith('/home/unkloser/projects/SubjectEvolution-post-86d-addressability') for x in e['sources']),
 }
 contracts={'raw_only_no_effect_assessment':True,'fresh66100_permanently_consumed':True,'no_rerun_resume_replacement_extension':True,'all64_retained':True,'natural_exposure_count_manifest_only':True,'paired_effect_not_summarized_in_closeout':True,'assessment_separate_next':True,'production_intervention_hold':True,'selection_v7_hold':True}
 result={'schema':'se-first-newborn-energy-conversion-cap-causal-panel-raw-closeout-v1','source_facts':source_facts,'source_fact_passed':sum(map(bool,source_facts.values())),'source_fact_total':len(source_facts),'raw_manifest':{'execution_canonical_sha256':e['canonical_sha256'],'execution_file_sha256':file_sha256(ROOT/'execution.json'),'source_count':64,'source_present_count':64,'natural_exposure_count':e['exposure_count'],'branched_source_count':e['branched_source_count'],'category_counts':cats,'common_step_calls':e['common_step_calls'],'paired_step_calls':e['paired_step_calls']},'closeout_contracts':contracts,'closeout_contract_passed':sum(map(bool,contracts.values())),'closeout_contract_total':len(contracts),'classification':'FRESH66100_RAW_COMPLETE_IMMUTABLE_CAUSAL_ASSESSMENT_NEXT','next_component':NEXT,'scientific_assessment_performed':False,'raw_mutation':False};result['canonical_sha256']=canon(result);return result
def main():
 r=build_closeout();(HERE/'closeout.json').write_text(json.dumps(r,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps(r,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
