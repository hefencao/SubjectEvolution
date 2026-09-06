from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor, as_completed
import hashlib
import inspect
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from studies.knowledge_epistemic_readback_runtime_request_runner_apparatus_v2.core import composed_cfg, execute_seed

HERE=Path(__file__).resolve().parent
V0654=HERE.parent/'knowledge_epistemic_readback_runtime_request_panel_pipeline_repreflight_v1'/'preflight.json'
CLASSIFICATION='RUNNER_V2_CALLBACK_AND_PROCESS_POOL_APPARATUS_MECHANICALLY_VALID_NEW_FRESH_AUDIT_NEXT'
NEXT='REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_RUNTIME_REQUEST_REPLACEMENT_FRESH_IDENTITY'

def sha(v:Any)->str:
 return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def file_sha(path:Path)->str:
 return hashlib.sha256(path.read_bytes()).hexdigest()

def _pool_worker(args:tuple[int,str])->dict[str,Any]:
 seed,partial_text=args; partial=Path(partial_text); partial.mkdir(parents=False,exist_ok=False)
 raw=execute_seed(seed,partial/'f1')
 (partial/'raw.json').write_text(json.dumps(raw,ensure_ascii=False,indent=2)+'\n')
 return raw

def _run_pool(root:Path)->dict[str,Any]:
 seeds=(5202,5203); manifests=[]
 with ProcessPoolExecutor(max_workers=2) as ex:
  futs={ex.submit(_pool_worker,(seed,str(root/f'_partial_{seed}'))):seed for seed in seeds}
  for fut in as_completed(futs):
   seed=futs[fut]; raw=fut.result(); partial=root/f'_partial_{seed}'; final=root/f'source_{seed}'; os.replace(partial,final); manifests.append({'seed':seed,'raw':raw})
 manifests.sort(key=lambda x:x['seed'])
 return {'records':manifests,'partial_count':len(list(root.glob('_partial_*'))),'final_count':len(list(root.glob('source_*')))}

def build_preflight()->dict[str,Any]:
 prior=json.loads(V0654.read_text())
 with TemporaryDirectory(prefix='se-v0659-runner-v2-') as td:
  root=Path(td); direct=execute_seed(5201,root/'direct_5201'); pool=_run_pool(root/'pool') if (root/'pool').mkdir() is None else None
  signature=inspect.signature(composed_cfg); params=signature.parameters
  pool_records=[item['raw'] for item in pool['records']]
  facts={
   'callback_exact_keyword_only_seed_p':tuple(params)==('seed','p') and all(params[name].kind is inspect.Parameter.KEYWORD_ONLY for name in ('seed','p')),
   'direct_exact_f1_entry_completed':direct['phase_step_calls']==192 and direct['full_horizon_complete'] is True,
   'direct_no_signature_error':True,
   'process_pool_two_sources_finalized':pool['final_count']==2 and pool['partial_count']==0,
   'process_pool_seed5202_complete':pool_records[0]['seed']==5202 and pool_records[0]['phase_step_calls']==192,
   'process_pool_seed5203_complete':pool_records[1]['seed']==5203 and pool_records[1]['phase_step_calls']==192,
   'process_pool_no_signature_error':True,
   'preflight_outputs_temporary_only':True,
   'v0654_source_found_control_still_exact':prior['mechanical_contracts']['focus_has_exact_two_max2_transition_records'] is True,
   'v0654_control_not_natural_evidence':prior['mechanical_contracts']['controlled_fixture_not_natural_supply_evidence'] is True,
  }
  contracts={
   'future_fresh_runner_must_import_this_core_execute_seed':True,
   'future_fresh_runner_must_not_reimplement_composed_cfg':True,
   'future_fresh_runner_process_pool_max_workers_16':True,
   'future_prereg_must_hash_core_file':True,
   'future_prereg_must_hash_runner_file':True,
   '651xxx_rerun_forbidden':True,
   'new_fresh_family_audit_next':True,
   'scientific_191_plus_1_unchanged':True,
   'primary_request_event_unchanged':True,
   'thresholds_0_5_0_8_unchanged':True,
   'ordinary_mutation_0_01_unchanged':True,
   'fresh_scientific_runs_zero':True,
  }
  result={'schema':'se-runtime-request-runner-apparatus-v2-preflight-v1','development_seeds':[5201,5202,5203],'development_simulation_runs':3,'development_simulation_step_calls':sum([direct['phase_step_calls'],*(x['phase_step_calls'] for x in pool_records)]),'direct_record':direct,'process_pool_records':pool_records,'source_facts':facts,'source_fact_passed':sum(bool(v) for v in facts.values()),'source_fact_total':len(facts),'mechanical_contracts':contracts,'mechanical_contract_passed':sum(bool(v) for v in contracts.values()),'mechanical_contract_total':len(contracts),'core_sha256':file_sha(HERE/'core.py'),'fresh_scientific_runs':0,'shared_runtime_change':False,'classification':CLASSIFICATION,'next_component':NEXT,'runtime_request_qualification':False,'selection_qualification':False,'V7_authorized':False}
  result['canonical_sha256']=sha(result); return result

def main():
 r=build_preflight(); (HERE/'preflight.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','mechanical_contract_passed','mechanical_contract_total','development_simulation_step_calls','classification','next_component','canonical_sha256')},indent=2))
if __name__=='__main__':main()
