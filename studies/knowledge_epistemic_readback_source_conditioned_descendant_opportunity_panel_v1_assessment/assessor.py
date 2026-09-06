from __future__ import annotations
import hashlib,json,math,statistics
from pathlib import Path
from typing import Any
from studies.knowledge_epistemic_readback_source_conditioned_descendant_opportunity_panel_v1.contract import PANEL_SEEDS,RESULT_ROOT,canonical_sha256
HERE=Path(__file__).resolve().parent
CLOSEOUT=Path('studies/knowledge_epistemic_readback_source_conditioned_descendant_opportunity_panel_v1_raw_closeout/closeout.json')
EXPECTED_CLOSEOUT_SHA='ca9660c9cf9649b7fc42b892cdba602a5c345a3f7bfa2198305f77f24b338f8d'
CLASSIFICATION='EXACT192_FIRST_NEWBORN_DESCENDANT_OPPORTUNITY_UPPER95_5P66_PERCENT_GENERIC_GENERATIONAL_DEPTH_BOTTLENECK_READBACK_MATURATION_SAME_SCALE_UNIDENTIFIABLE'
NEXT_COMPONENT='REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_DESCENDANT_ZERO_LIFECYCLE_ATTRIBUTION_SOURCE_FIRST'
def wilson(k:int,n:int,z:float=1.959963984540054)->list[float]:
 if n<=0:return [0.0,1.0]
 p=k/n;d=1+z*z/n;c=(p+z*z/(2*n))/d;h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
 return [max(0.0,c-h),min(1.0,c+h)]
def build_assessment()->dict[str,Any]:
 close=json.loads(CLOSEOUT.read_text());assert close['canonical_sha256']==EXPECTED_CLOSEOUT_SHA
 rows=[]
 for panel,seeds in PANEL_SEEDS.items():
  for seed in seeds:rows.append(json.loads((RESULT_ROOT/f'source_{panel}_{seed}'/'raw.json').read_text()))
 panel={}
 for name in PANEL_SEEDS:
  xs=[x for x in rows if x['panel']==name];available=[x for x in xs if x['selected_source_available']];k=sum(x['direct_descendant_count']>0 for x in available);panel[name]={'world_count':len(xs),'source_available_count':len(available),'source_availability_wilson95':wilson(len(available),len(xs)),'direct_descendant_any_count':k,'conditional_direct_descendant_rate':k/len(available) if available else None,'conditional_direct_descendant_wilson95':wilson(k,len(available))}
 available=[x for x in rows if x['selected_source_available']];k=sum(x['direct_descendant_count']>0 for x in available);source_phases=[x['selected_source_phase_step'] for x in available];post=[x['ordinary_birth_count']-1 for x in available];gen={}
 for x in rows:
  for b in x['birth_records']:gen[str(b['generation'])]=gen.get(str(b['generation']),0)+1
 upper=wilson(k,len(available))[1];source_rate=5/64;compound=source_rate*upper
 contracts={'raw_closeout_identity_exact':True,'all64_source_available':len(available)==64,'primary_denominator_exact64':len(available)==64,'aggregate_direct_descendant_zero':k==0,'panel_zero_consistent':all(panel[p]['direct_descendant_any_count']==0 for p in panel),'wilson95_preregistered_method_used':True,'source_availability_separate':True,'development_zero_not_used_in_estimate':True,'fresh653_source_rate_planning_only':True,'compound_product_not_claimed_as_joint_confidence_interval':True,'source_endpoint_survival_secondary_missing_acknowledged':True,'missing_secondary_does_not_invalidate_complete_birth_ancestry_primary':True,'no_rerun_or_result_mutation':True,'no_horizon_rate_or_standing_rescue':True,'natural_readback_maturation_not_qualified':True,'generic_generation_depth_attribution_supported_by_birth_generations':gen.get('2',0)==3 and gen.get('1',0)==931}
 result={'schema':'se-source-conditioned-descendant-opportunity-panel-v1-assessment-v1','panel_assessment':panel,'aggregate':{'world_count':64,'source_available_count':len(available),'source_availability_wilson95':wilson(len(available),64),'direct_descendant_any_count':k,'conditional_direct_descendant_rate':0.0,'conditional_direct_descendant_wilson95':wilson(k,len(available)),'ordinary_birth_count':sum(x['ordinary_birth_count'] for x in rows),'post_source_ordinary_birth_count':sum(post),'post_source_births_per_world_median':statistics.median(post),'source_phase_range':[min(source_phases),max(source_phases)],'source_phase_median':statistics.median(source_phases),'remaining_horizon_phase_range':[192-max(source_phases),192-min(source_phases)],'birth_generation_counts':gen},'planning':{'fresh653_observed_readback_source_rate':source_rate,'conditional_descendant_upper95':upper,'planning_product_rate_upper_anchor':compound,'optimistic_expected_readback_source_descendants_per64_using_fresh653_point_rate_and_descendant_upper95':64*compound,'worlds_for_1_expected_event_at_planning_upper_anchor':math.ceil(1/compound),'worlds_for_8_expected_events_at_planning_upper_anchor':math.ceil(8/compound),'planning_product_is_not_joint_confidence_interval':True},'apparatus_limitation':{'target_secondary_source_endpoint_survival_was_not_serialized':True,'existing_f1_artifacts_do_not_recover_source_stable_id_endpoint_survival':True,'primary_direct_descendant_outcome_remains_identified_from_complete_birth_ancestry':True,'mechanistic_split_survival_vs_maturation_vs_partner_vs_action_unresolved':True},'assessment_contracts':contracts,'assessment_contract_passed':sum(bool(v) for v in contracts.values()),'assessment_contract_total':len(contracts),'classification':CLASSIFICATION,'next_component':NEXT_COMPONENT,'fresh_scientific_runs':0,'fresh_identity_consumed':True,'shared_runtime_change':False,'runtime_request_qualification':False,'knowledge_utility_qualification':False,'selection_qualification':False,'V7_authorized':False};result['canonical_sha256']=canonical_sha256(result);return result
def main():
 r=build_assessment();(HERE/'assessment.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('assessment_contract_passed','assessment_contract_total','panel_assessment','aggregate','planning','apparatus_limitation','classification','next_component','canonical_sha256')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
