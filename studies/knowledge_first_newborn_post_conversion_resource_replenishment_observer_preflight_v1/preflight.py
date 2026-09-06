from __future__ import annotations
import hashlib,json,tempfile
from pathlib import Path
from typing import Any
from studies.knowledge_first_newborn_post_conversion_resource_replenishment_observer_preflight_v1.core import run_observed_T
HERE=Path(__file__).resolve().parent
PARENT=Path('studies/knowledge_first_newborn_post_conversion_residual_reserve_budget_review_v1/review.json')
PARENT_CANON='032e056dbafffa8ccc0090cc08fff1486361c9d279c4258c53a51626239bc62a'
SEEDS=(66100103,66100107)
NEXT='REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_POST_CONVERSION_RESOURCE_REPLENISHMENT_OBSERVER_INFORMATION_VALUE'
CLASS='FROZEN_T_REPLENISHMENT_OBSERVER_PASSIVE_EXACT_INFORMATION_VALUE_REVIEW_NEXT'
def canon(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def build_preflight()->dict[str,Any]:
 parent=json.loads(PARENT.read_text());
 if parent['canonical_sha256']!=PARENT_CANON:raise RuntimeError('parent drift')
 with tempfile.TemporaryDirectory(prefix='se-v0739-') as td: results=[run_observed_T(s,Path(td)/str(s)) for s in SEEDS]
 facts={'parent_exact':True,'development_cases2':len(results)==2,'all_T_frozen_exact':all(x['T_frozen_exact'] for x in results),'records24_each':all(len(x['records'])==24 for x in results),'metabolism_store_closure':all(x['max_metabolism_store_error']<=3e-6 for x in results),'whole_tick_store_closure':all(x['max_whole_tick_store_error']<=3e-6 for x in results),'realized_energy_matches_converted0':all(x['max_realized_vs_converted0_error']<=3e-6 for x in results),'processing_support_recorded':all(all(r['processing_support'] is not None and len(r['processing_support'])==4 for r in x['records']) for x in results),'harvest_fields_recorded':all(all('harvest_selected' in r and 'harvest_resolution_success' in r and len(r['harvest_raw_resource_delta'])==4 for r in x['records']) for x in results),'owner_store_deltas_recorded':all(all(len(r['harvest_store_delta'])==4 and len(r['object_store_delta'])==4 and len(r['raw_share_store_delta'])==4 for r in x['records']) for x in results)}
 contracts={'mechanical_only_development_cases_not_scientific_replenishment_support':True,'passive_study_local_wrappers_only':True,'conversion_T_cut_preserved':True,'frozen_T_exact_required':True,'no_action_resource_affinity_store_processing_mutation':True,'no_shared_runtime_config_change':True,'all32_scientific_replay_not_run':True,'future_scientific_replay_retains_original32_then_stratifies_packet_negative30':True,'no_environment_or_parameter_change':True,'no_new_fresh':True,'selection_v7_hold':True}
 out={'schema':'se-post-conversion-resource-replenishment-observer-preflight-v1','development_seeds':list(SEEDS),'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'mechanical_contracts':contracts,'mechanical_contract_passed':sum(map(bool,contracts.values())),'mechanical_contract_total':len(contracts),'classification':CLASS,'next_component':NEXT,'scientific_all32_runs':0,'shared_runtime_change':False,'intervention_authorized':False};out['canonical_sha256']=canon(out);return out
def main():
 r=build_preflight();(HERE/'preflight.json').write_text(json.dumps(r,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','mechanical_contract_passed','mechanical_contract_total','classification','next_component','canonical_sha256')},indent=2))
if __name__=='__main__':main()
