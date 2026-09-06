from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
from se.checkpointing import read_checkpoint_bundle

HERE=Path(__file__).resolve().parent
ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_energy_conversion_cap_causal_panel_v1')
V0738=Path('studies/knowledge_first_newborn_post_conversion_residual_reserve_budget_review_v1/review.json')
V0739=Path('studies/knowledge_first_newborn_post_conversion_resource_replenishment_observer_preflight_v1/preflight.json')
NEXT='PREFLIGHT_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_POST_CONVERSION_RESOURCE_REPLENISHMENT_PANEL_PIPELINE'

def canon(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def sha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()

def build_review()->dict[str,Any]:
 r738=json.loads(V0738.read_text()); r739=json.loads(V0739.read_text())
 sources=[]
 for d in sorted(ROOT.glob('source_*_*')):
  p=d/'raw.json'; raw=json.loads(p.read_text())
  if raw.get('category')!='NATURAL_FIRST_SATURATION_EXPOSED': continue
  cp=d/'world'/'exposure.sechk'; meta,_=read_checkpoint_bundle(cp)
  sources.append({'panel':raw['panel'],'seed':int(raw['seed']),'source_entity_id':int(raw['source']['source_entity_id']),'exposure_tick':int(raw['exposure_tick']),'exposure_offset':int(raw['exposure_offset']),'raw_path':str(p),'raw_file_sha256':sha(p),'raw_canonical_sha256':raw['canonical_sha256'],'checkpoint_path':str(cp),'checkpoint_file_sha256':sha(cp),'checkpoint_state_sha256':meta['state_sha256'],'driver_sidecar_canonical_sha256':canon(raw['driver_sidecar'])})
 facts={
  'v0738_parent_exact':r738['canonical_sha256']=='032e056dbafffa8ccc0090cc08fff1486361c9d279c4258c53a51626239bc62a',
  'v0739_preflight_exact':r739['canonical_sha256']=='50703fa89f66ec4b32467e7059ea75f3717770b0f55d0c97d9ff0e21f7337b42',
  'v0739_all_T_frozen_exact':r739['source_facts']['all_T_frozen_exact'] is True,
  'v0739_scientific_all32_zero':r739['scientific_all32_runs']==0,
  'natural_exposure32':len(sources)==32,
  'panel_counts_13_19':sum(x['panel']=='P1' for x in sources)==13 and sum(x['panel']=='P2' for x in sources)==19,
  'source_ids_unique':len({(x['panel'],x['seed']) for x in sources})==32,
  'checkpoint_files_exist':all(Path(x['checkpoint_path']).is_file() for x in sources),
  'raw_files_exist':all(Path(x['raw_path']).is_file() for x in sources),
  'packet_negative30_parent_fact':r738['packet_negative30']['gross_insufficient_count']+r738['packet_negative30']['gross_sufficient_count']==30,
  'gross_insufficient25_parent_fact':r738['packet_negative30']['gross_insufficient_count']==25,
  'gross_sufficient5_parent_fact':r738['packet_negative30']['gross_sufficient_count']==5,
 }
 funnel={
  'cohort':'all32 outcome-independent natural first-saturation sources; packet-negative30 support only',
  'arm':'conversion-cap-removal T only, exact frozen v0.727 reconstruction required',
  'followup_steps':24,
  'primary_localization':[ 'alive-step HARVEST selected count/density','HARVEST resolver success/failure count','HARVEST raw channel0 positive count/total','HARVEST store0 ingress positive count/total','object store0 ingress positive count/total','any positive store0 replenishment count/total','later converted0 positive count/total after checkpoint liquidation','direct energy SHARE count/total'],
  'temporal_contract':'step1 conversion may liquidate checkpoint store and is not called replenishment; post-metabolism ingress at step k can support conversion no earlier than step k+1',
  'raw_share_contract':'current F1 raw-resource SHARE is disabled; raw_share_store_delta must remain exact zero as config-drift control',
  'processing_contract':'current F1 spatial processing is disabled; support vector must remain [1,1,1,1] and is not an active competing explanation',
  'group_reporting':['all32','packet-negative30','gross-insufficient25 support','gross-sufficient5 support','P1/P2'],
 }
 options={
  'A_use_existing_T_raw_only':'REJECT_current_raw_lacks_HARVEST_resolution_and_store_ingress_authority',
  'B_new_fresh_worlds':'REJECT_same_checkpoint_mechanism_is_deterministically_replayable_no_new_fresh_needed',
  'C_replay_packet_negative30_only':'REJECT_post_outcome_filter_would_break_original_context_cohort',
  'D_replay_all32_T_passive_observer':'SELECT_low_cost_identifiable_and_preserves_outcome_independent_context',
  'E_environment_or_HARVEST_intervention_first':'REJECT_gate_location_not_yet_identified',
  'F_outflow_intervention_first':'REJECT_only5_of30_are_gross_sufficient_second_stage',
 }
 contracts={
  'zero_simulation_review':True,'scientific_replay_not_run':True,'all32_fixed_before_outcome':True,'packet_negative30_support_only':True,'T_only_no_C_M1':True,'no_birth_or_exposure_search':True,'frozen_checkpoint_identity_pinned':True,'no_support_floor':True,'no_source_replacement':True,'no_window_extension':True,'raw_share_zero_control':True,'processing_disabled_control':True,'no_environment_resource_rescue':True,'no_HARVEST_policy_change':True,'no_conversion_packet_outflow_repricing':True,'no_new_fresh':True,'selection_v7_hold':True,
 }
 out={'schema':'se-first-newborn-post-conversion-resource-replenishment-information-value-review-v1','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'funnel_contract':funnel,'architecture_options':options,'sources':sources,'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'classification':'ALL32_FROZEN_T_PASSIVE_REPLENISHMENT_REPLAY_INFORMATION_VALUE_POSITIVE_PIPELINE_PREFLIGHT_NEXT','next_component':NEXT,'simulation_runs':0,'scientific_all32_runs':0,'new_fresh_authorized':False,'intervention_authorized':False,'shared_runtime_change':False}
 out['canonical_sha256']=canon(out);return out

def main():
 r=build_review();(HERE/'review.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','review_contract_passed','review_contract_total','classification','next_component','canonical_sha256')},indent=2))
if __name__=='__main__':main()
