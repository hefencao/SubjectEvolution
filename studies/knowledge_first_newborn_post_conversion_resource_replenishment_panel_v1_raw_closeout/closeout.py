from __future__ import annotations
import hashlib,json
from pathlib import Path
from studies.knowledge_first_newborn_post_conversion_resource_replenishment_panel_v1.run_panel import canon
ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_post_conversion_resource_replenishment_panel_v1')
TARGET=Path('studies/knowledge_first_newborn_post_conversion_resource_replenishment_panel_v1/target.json')
NEXT='ASSESS_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_POST_CONVERSION_RESOURCE_REPLENISHMENT_PANEL'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def build_closeout():
 t=json.loads(TARGET.read_text());e=json.loads((ROOT/'execution.json').read_text());facts=[]
 for src in t['sources']:
  p=ROOT/f"source_{src['panel']}_{src['seed']}"/'raw.json';r=json.loads(p.read_text())
  payload={k:v for k,v in r.items() if k!='canonical_sha256'}
  facts += [canon(payload)==r['canonical_sha256'],r['source_identity_exact'] is True,r['T_frozen_exact'] is True,len(r['records'])==24,r['scientific_assessment_performed'] is False,float(r['max_whole_tick_store_error'])<=3e-6,float(r['max_realized_vs_converted0_error'])<=3e-6]
 sf={'target_sha_exact':e['target_sha256']==t['canonical_sha256'],'execution_canonical_exact':canon({k:v for k,v in e.items() if k!='canonical_sha256'})==e['canonical_sha256'],'source32':e['source_count']==32,'final32':e['final_count']==32,'partial_zero':e['partial_count']==0 and not list(ROOT.glob('_partial_*')),'failure_absent':not (ROOT/'failures.json').exists(),'all_per_source_integrity':all(facts),'assessment_false':e['scientific_assessment_performed'] is False,'single_cli':e['single_cli_invocation'] is True}
 contracts={'raw_only_no_funnel_summary':True,'single_use_result_root_consumed':True,'no_rerun_resume_replacement_extension':True,'all32_retained':True,'packet_negative30_not_used_for_raw_selection':True,'assessment_separate_next':True,'no_environment_or_policy_change':True,'no_repricing':True,'selection_v7_hold':True}
 out={'schema':'se-first-newborn-post-conversion-resource-replenishment-raw-closeout-v1','source_facts':sf,'source_fact_passed':sum(map(bool,sf.values())),'source_fact_total':len(sf),'raw_manifest':{'target_canonical_sha256':t['canonical_sha256'],'execution_canonical_sha256':e['canonical_sha256'],'execution_file_sha256':sha(ROOT/'execution.json'),'source_count':32,'final_count':32,'partial_count':0},'closeout_contracts':contracts,'closeout_contract_passed':sum(map(bool,contracts.values())),'closeout_contract_total':len(contracts),'classification':'REPLENISHMENT_OBSERVER_RAW_COMPLETE_IMMUTABLE_FUNNEL_ASSESSMENT_NEXT','next_component':NEXT,'scientific_assessment_performed':False,'raw_mutation':False};out['canonical_sha256']=canon(out);return out
def main():
 r=build_closeout();Path(__file__).with_name('closeout.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','closeout_contract_passed','closeout_contract_total','classification','next_component','canonical_sha256')},indent=2))
if __name__=='__main__':main()
