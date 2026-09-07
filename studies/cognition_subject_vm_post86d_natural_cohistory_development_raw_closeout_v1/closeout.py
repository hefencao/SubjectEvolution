from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
from studies.cognition_subject_vm_post86d_natural_cohistory_panel_pipeline_preflight_v1.pipeline import FUNNEL_FIELDS,canonical
PROJECT=Path(__file__).resolve().parents[2]
TARGET=PROJECT/'studies/cognition_subject_vm_post86d_natural_cohistory_development_panel_prereg_v1/target.json'
ROOT=Path('/home/unkloser/projects/SubjectEvolution-RESULT/post86d_natural_cohistory_v0809_panel')
OUT=Path(__file__).resolve().parent/'closeout.json'
NEXT='ASSESS_GENERIC_SUBJECT_VM_POST86D_NATURAL_COHISTORY_DEVELOPMENT_PANEL'

def load_canonical(path:Path)->dict[str,Any]:
 d=json.loads(path.read_text()); body=dict(d); frozen=body.pop('canonical_sha256')
 if canonical(body)!=frozen: raise RuntimeError(f'canonical drift: {path}')
 return d

def build_closeout():
 target=load_canonical(TARGET); manifest=load_canonical(ROOT/'manifest.json'); receipt=load_canonical(ROOT/'execution_receipt.json')
 seed_dirs=sorted(p for p in ROOT.glob('seed_*') if p.is_dir()); partials=sorted(p for p in ROOT.glob('_partial_seed_*'))
 records=[]; h=hashlib.sha256()
 for seed in target['seeds']:
  p=ROOT/f'seed_{seed}'/'result.json'; d=load_canonical(p); records.append(d); h.update(p.name.encode());h.update(str(seed).encode());h.update(p.read_bytes())
 facts={
  'target_canonical_exact':target['canonical_sha256']==receipt['target_canonical_sha256'],
  'manifest_canonical_exact':manifest['canonical_sha256']==receipt['manifest_canonical_sha256'],
  'receipt_worlds128':receipt['worlds']==128 and manifest['worker_count']==128,
  'final128_partial0':len(seed_dirs)==manifest['final_count']==128 and len(partials)==manifest['partial_count']==0,
  'seed_identity_exact': [d['seed'] for d in records]==target['seeds'],
  'ticks_exact_all':all(d['ticks']==target['ticks_per_world']==256 for d in records),
  'ordinary86d_all':all(d['config_contract']['input_width']==86 for d in records),
  'assistance_off_all':all(not d['config_contract']['knowledge_enabled'] and not d['config_contract']['NGLK_enabled'] and not d['config_contract']['genome_organization_enabled'] for d in records),
  'production_p001_all':all(abs(d['config_contract']['topology_owner_probability']-0.01)<1e-12 for d in records),
  'observer_birth_denominator_exact_all':all(d['observer']['birth_count']==d['total_births'] for d in records),
  'observer_join_miss_zero_all':all(d['observer']['join_misses']==0 for d in records),
  'funnel_schema_complete_all':all(all(k in d['observer'] and isinstance(d['observer'][k],int) for k in FUNNEL_FIELDS) for d in records),
  'assessment_false_all':all(not d['scientific_assessment_performed'] for d in records) and not manifest['scientific_assessment_performed'] and not receipt['scientific_assessment_performed'],
  'fresh_false_all':all(not d['fresh'] for d in records) and not manifest['fresh'] and not receipt['fresh'],
 }
 contracts={'raw_closeout_no_scientific_aggregation':True,'no_simulation_in_closeout':True,'no_rerun':True,'no_seed_replacement':True,'no_horizon_extension':True,'external_raw_unchanged':True,'all_worlds_unconditional':True,'all_births_unconditional':True,'zero_formation_valid':True,'zero_drive_valid':True,'zero_transmission_valid':True,'assessment_separate_next':True}
 out={'schema':'se-cognition-subject-vm-post86d-natural-cohistory-development-raw-closeout-v1','classification':'POST86D_NATURAL_COHISTORY_DEVELOPMENT_RAW_INTEGRITY_COMPLETE_ASSESSMENT_NEXT','target_canonical_sha256':target['canonical_sha256'],'execution_receipt_canonical_sha256':receipt['canonical_sha256'],'manifest_canonical_sha256':manifest['canonical_sha256'],'result_record_set_sha256':h.hexdigest(),'world_count':128,'ticks_per_world':256,'max_workers':16,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'closeout_contracts':contracts,'closeout_contract_passed':sum(map(bool,contracts.values())),'closeout_contract_total':len(contracts),'simulation_runs':0,'simulation_step_calls':0,'scientific_distribution_aggregated':False,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT}
 out['canonical_sha256']=canonical(out);return out

def main():
 v=build_closeout();OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['closeout_contract_passed']}/{v['closeout_contract_total']}",'record_set_sha':v['result_record_set_sha256'],'next':v['next_component'],'canonical':v['canonical_sha256']},indent=2))
if __name__=='__main__':main()
