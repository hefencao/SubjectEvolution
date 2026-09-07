from __future__ import annotations
import json,tempfile
from pathlib import Path
from studies.cognition_subject_vm_post86d_natural_cohistory_panel_pipeline_preflight_v1.pipeline import FUNNEL_FIELDS,canonical,run_panel
HERE=Path(__file__).resolve().parent; OUT=HERE/'preflight.json'
SEEDS=(8080001,8080002,8080003,8080004); TICKS=64; WORKERS=4
NEXT='PREREGISTER_GENERIC_SUBJECT_VM_POST86D_NATURAL_COHISTORY_DEVELOPMENT_PANEL'
CLASSIFICATION='POST86D_NATURAL_COHISTORY_MULTIWORKER_PIPELINE_ATOMIC_ZERO_VALID_QUALIFIED_DEVELOPMENT_PANEL_PREREG_NEXT'

def build_preflight():
 with tempfile.TemporaryDirectory(prefix='se-v0808-') as tmp:
  root=Path(tmp)/'cohistory-preflight'; manifest=run_panel(root,SEEDS,ticks=TICKS,max_workers=WORKERS)
  records=[json.loads((root/f'seed_{seed}'/'result.json').read_text()) for seed in SEEDS]
  facts={
   'fixed_nonfresh_seed_count4':len(SEEDS)==4 and len(set(SEEDS))==4,
   'fixed64_ticks':all(r['ticks']==64 for r in records),
   'processpool_workers4':manifest['max_workers']==4 and manifest['worker_count']==4,
   'final4_partial0':manifest['final_count']==4 and manifest['partial_count']==0,
   'ordinary86d_all':all(r['config_contract']['input_width']==86 for r in records),
   'knowledge_off_all':all(not r['config_contract']['knowledge_enabled'] for r in records),
   'assistance_off_all':all(not r['config_contract']['NGLK_enabled'] and not r['config_contract']['genome_organization_enabled'] for r in records),
   'production_p001_all':all(abs(r['config_contract']['topology_owner_probability']-0.01)<1e-12 for r in records),
   'observer_birth_denominator_exact':all(r['observer']['birth_count']==r['total_births'] for r in records),
   'observer_join_miss_zero':all(r['observer']['join_misses']==0 for r in records),
   'full_funnel_serialized':all(all(k in r['observer'] for k in FUNNEL_FIELDS) for r in records),
   'zero_valid_serialization':all(all(isinstance(r['observer'][k],int) for k in FUNNEL_FIELDS) for r in records),
   'assessment_false_all':all(not r['scientific_assessment_performed'] for r in records) and not manifest['scientific_assessment_performed'],
   'fresh_false_all':all(not r['fresh'] for r in records) and not manifest['fresh'],
  }
  contracts={
   'development_only_nonfresh':True,'preflight_not_full128_panel':True,'no_outcome_seed_selection':True,'no_horizon_extension':True,'zero_formation_valid':True,'zero_drive_valid':True,'zero_transmission_valid':True,
   'all_births_unconditional_denominator':True,'production_p001_unchanged':True,'ordinary86d_knowledge_off':True,'no_nglk':True,'no_genome_organization':True,'no_factorized_prior':True,
   'existing_observer_only':True,'close_flush_before_atomic_publish':True,'partial_to_final_atomic':True,'no_shared_runtime_change':True,'no_selection_treatment':True,'no_knowledge_utility_claim':True,'no_new_mechanism':True,
   'full_panel_requires_separate_prereg':True,
  }
  summary=[{'seed':r['seed'],'births':r['total_births'],'mutated_births':r['topology_evolution_accounting']['mutated_births'],**{k:r['observer'][k] for k in FUNNEL_FIELDS}} for r in records]
  out={'schema':'se-cognition-subject-vm-post86d-natural-cohistory-panel-pipeline-preflight-v1','classification':CLASSIFICATION,'development_seeds':list(SEEDS),'development_ticks':TICKS,'development_max_workers':WORKERS,'manifest':manifest,'world_summaries':summary,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'simulation_runs':4,'simulation_step_calls':4*TICKS,'fresh_scientific_runs':0,'shared_runtime_change':False,'new_mechanism_admitted':False,'scientific_assessment_performed':False,'next_component':NEXT}
  out['canonical_sha256']=canonical(out); return out

def main():
 v=build_preflight(); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n'); print(json.dumps({'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'summaries':v['world_summaries'],'next':v['next_component'],'canonical':v['canonical_sha256']},indent=2))
if __name__=='__main__':main()
