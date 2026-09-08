from __future__ import annotations
import json
from pathlib import Path
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
HERE=Path(__file__).resolve().parent; OUT=HERE/'assessment.json'
def _load(name): return json.loads((HERE/name).read_text())
def _arm(cal,name): return next(x for x in cal['arms'] if x['arm']==name)
def _depth(arm,g): return next(x for x in arm['depth_records'] if x['generation']==g)
def _world(probe,name): return next(x for x in probe['records'] if x['arm']==name)['observed']
def build():
 c=_load('calibration.json'); s=_load('stability.json'); w=_load('world_probe.json'); u=_load('world_upper_bound.json'); i=_load('interpolation32.json')
 a16=_arm(c,'UNIFORM_16X'); a64=_arm(c,'UNIFORM_64X_DIAGNOSTIC'); top=_arm(c,'TOPOLOGY_16X_ONLY'); learn=_arm(c,'LEARNING_16X_ONLY')
 st16=next(x for x in s['arms'] if x['arm']=='UNIFORM_16X'); st64=next(x for x in s['arms'] if x['arm']=='UNIFORM_64X_DIAGNOSTIC')
 d16=_depth(a16,8)['surface']; d64=_depth(a64,8)['surface']; dtop=_depth(top,8)['surface']; dlearn=_depth(learn,8)['surface']; d32=_depth(i['supply'],8)['surface']
 w4=_world(w,'UNIFORM_4X'); w8=_world(w,'UNIFORM_8X'); w16=_world(w,'UNIFORM_16X'); w32=i['world']['observed']; w64=u['record']['observed']
 facts={
  'current_g8_learning_ready_zero':_depth(_arm(c,'CURRENT_1X'),8)['surface']['with_learning_ready']==0,
  'uniform16_g2_learning_ready17':_depth(a16,2)['surface']['with_learning_ready']==17,
  'uniform16_g8_integrated125':d16['with_integrated_generic_carrier']==125,
  'uniform16_integrated_retention_above96pct':st16['aggregate_retention']['integrated']['retention_fraction']>0.96,
  'uniform16_structural_change_below17pct':st16['structural_change_fraction']<0.17,
  'factorized16_integrated_far_below_uniform':dtop['with_integrated_generic_carrier']+dlearn['with_integrated_generic_carrier'] < d16['with_integrated_generic_carrier']/10,
  'uniform32_g8_integrated752':d32['with_integrated_generic_carrier']==752,
  'uniform32_integrated_retention_above93pct':i['stability']['aggregate_retention']['integrated']['retention_fraction']>=0.93,
  'uniform32_structural_change_above39pct':i['stability']['structural_change_fraction']>0.39,
  'uniform64_world_actual_learned_state_positive':w64['learned_node_l1']>0 and w64['observer']['stage_counts']['ACTIVE_LEARNED_STATE']>0,
  'uniform64_world_joint_positive':w64['observer']['stage_counts']['ACTIVE_FACT_FEEDBACK_AND_ELIGIBILITY']>0,
  'uniform64_structural_change_above74pct':st64['structural_change_fraction']>0.74,
  'uniform4_nonzero_packet_without_learning':w4['observer']['stage_counts']['PACKET_FREEZE_QUANTIZED_NONZERO']>0 and w4['learned_node_l1']==0 and w4['learned_edge_l1']==0,
  'uniform16_world_joint_zero':w16['observer']['stage_counts']['ACTIVE_FACT_FEEDBACK_AND_ELIGIBILITY']==0,
  'uniform32_world_joint_zero':w32['observer']['stage_counts']['ACTIVE_FACT_FEEDBACK_AND_ELIGIBILITY']==0,
 }
 conclusions={
  'hard_learning_runtime_gap':'REFUTED_BY_UNIFORM64_WORLD_ACTUAL_WRITE',
  'nonzero_carrier_requires_learning':'REFUTED_BY_UNIFORM4_NONLEARNED_PACKET_CONTENT',
  'single_learning_owner_rate_is_primary_fix':'REFUTED_BY_FACTORIAL_16X_COMPARISON',
  'static_uniform_rate_has_supply_churn_tradeoff':'SUPPORTED',
  'production_rate_selected':'NO',
  'further_rate_interpolation':'STOP_LOW_INFORMATION_VALUE',
  'next_architecture_question':'SEPARATE_U0_EMPTY_FOUNDER_SCIENCE_BASELINE_FROM_PRACTICAL_ROLE_NEUTRAL_SUBJECTVM_FOUNDER_GENOTYPE_DEVELOPMENT_SUPPLY',
 }
 out={'schema':'se-subjectvm-natural-depth-supply-calibration-assessment-v1','status':'PARAM_EXPLORATION_COMPLETE_NO_RATE_PROMOTION_FOUNDER_DEVELOPMENT_ARCHITECTURE_REVIEW_NEXT','source_artifacts':{'calibration':c['canonical_sha256'],'stability':s['canonical_sha256'],'world_probe':w['canonical_sha256'],'world_upper':u['canonical_sha256'],'interpolation32':i['canonical_sha256']},'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'key_comparison':{'uniform16_g8':d16,'uniform32_g8':d32,'uniform64_g8':d64,'uniform16_stability':st16['aggregate_retention'],'uniform32_stability':i['stability']['aggregate_retention'],'uniform64_stability':st64['aggregate_retention'],'world4_stages':w4['observer']['stage_counts'],'world8_stages':w8['observer']['stage_counts'],'world16_stages':w16['observer']['stage_counts'],'world32_stages':w32['observer']['stage_counts'],'world64_stages':w64['observer']['stage_counts']},'conclusions':conclusions,'claim_boundary':'Branch-local task-neutral parameter exploration. It shows that higher generic outer mutation intensity can close de-novo supply and actual Learning mechanically, but a static global rate strong enough to make a 44-birth generation2 world reliable creates substantial ongoing structural churn. No rate is promoted. The next mainline question is founder/development supply architecture while retaining empty-founder U0 as the unassisted science baseline.'};out['canonical_sha256']=canonical_sha256(out);return out
def validate(v):
 if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['conclusions']['production_rate_selected']!='NO':raise RuntimeError('rate promotion forbidden')
def main():
 v=build();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'conclusions':v['conclusions'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
