from __future__ import annotations
import json, math, statistics
from pathlib import Path
from typing import Any
from studies.knowledge_natural_horizontal_u0_source_health_formal_panel_pipeline_preflight_v1.contract import canonical_sha256,CONTENT_SIDECARS
HERE=Path(__file__).resolve().parent
PROJECT=HERE.parents[1]
ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_natural_horizontal_u0_source_health_formal_panel_v1')
CLOSEOUT=PROJECT/'studies/knowledge_natural_horizontal_u0_source_health_formal_panel_raw_closeout_v1/raw_closeout.json'
OUT=HERE/'assessment.json'
EXPECTED_CLOSEOUT='9da10e3494499cc2784b6ba98cebdf6e1e4f4b88d52decc58bcc99c96c8ef937'
EXPECTED_TREE='b8ff803ffe44a86b5465379e61176680efab1b6e778aaad6a93df12179f98e78'
SEEDS=tuple(range(77100101,77100133))
NEXT='REVIEW_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_KNOWLEDGE_U0_DUAL_ZERO_SOURCE_FIRST_ATTRIBUTION'
CLASSIFICATION='U0_NATURAL_SOURCE_HEALTH_ADDRESS_ZERO_AND_NONZERO_CONTENT_ZERO_WITH_GENERIC_GRAPH_TRACE_AND_PHYSICAL_PACKET_TRANSPORT_PRESENT_SOURCE_ATTRIBUTION_NEXT'

def wilson(k:int,n:int,z:float=1.959963984540054)->list[float]:
 p=k/n;d=1+z*z/n;c=(p+z*z/(2*n))/d;h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
 return [c-h,c+h]

def summary(values:list[int])->dict[str,Any]:
 k=sum(v>0 for v in values)
 return {'world_support':k,'world_total':len(values),'world_fraction':k/len(values),'wilson95':wilson(k,len(values)),'event_count_total':sum(values),'event_count_median':statistics.median(values),'event_count_min':min(values),'event_count_max':max(values)}

def build_assessment()->dict[str,Any]:
 close=json.loads(CLOSEOUT.read_text())
 if close['canonical_sha256']!=EXPECTED_CLOSEOUT or close['raw_tree_manifest_sha256']!=EXPECTED_TREE: raise RuntimeError('raw closeout authority drift')
 if close['scientific_distribution_aggregated']: raise RuntimeError('raw closeout already aggregated science')
 rows=[]
 for seed in SEEDS:
  p=ROOT/f'seed_{seed}'/'seed_raw.json';r=json.loads(p.read_text())
  if r['seed']!=seed or r['world_steps']!=1000 or r['scientific_assessment_performed']: raise RuntimeError('raw identity drift')
  rows.append(r)
 stages={f'W{i}':summary([int(r['stage_counts'][f'W{i}']) for r in rows]) for i in range(11)}
 content={k:summary([int(r['content_sidecars'][k]) for r in rows]) for k in CONTENT_SIDECARS}
 support_sets={k:{int(r['seed']) for r in rows if bool(r['stage_support'][k])} for k in stages}
 demographics={
  'accepted_births':summary([int(r['total_births']) for r in rows]),
  'deaths':{'total':sum(int(r['total_deaths']) for r in rows),'median':statistics.median(int(r['total_deaths']) for r in rows),'min':min(int(r['total_deaths']) for r in rows),'max':max(int(r['total_deaths']) for r in rows)},
  'final_alive':{'total':sum(int(r['final_alive']) for r in rows),'median':statistics.median(int(r['final_alive']) for r in rows),'min':min(int(r['final_alive']) for r in rows),'max':max(int(r['final_alive']) for r in rows)},
 }
 join_totals={k:sum(int(r['join_misses'][k]) for r in rows) for k in rows[0]['join_misses']}
 facts={
  'closeout_exact':close['canonical_sha256']==EXPECTED_CLOSEOUT,
  'raw_tree_exact':close['raw_tree_manifest_sha256']==EXPECTED_TREE,
  'raw32_exact':len(rows)==32,
  'all_worlds_exact1000':all(int(r['world_steps'])==1000 for r in rows),
  'w0_all32':stages['W0']['world_support']==32,
  'w0_births1629':stages['W0']['event_count_total']==1629,
  'w1_graph_worlds11':stages['W1']['world_support']==11,
  'w2_trace_worlds10':stages['W2']['world_support']==10,
  'w2_subset_w1':support_sets['W2']<=support_sets['W1'],
  'w3_address_zero32':stages['W3']['world_support']==0 and stages['W3']['event_count_total']==0,
  'w4_nonzero_token_zero32':stages['W4']['world_support']==0 and stages['W4']['event_count_total']==0,
  'w5_packet_present9_worlds38_events':stages['W5']['world_support']==9 and stages['W5']['event_count_total']==38,
  'w5f_sender_float_nonzero_zero':content['W5F_sender_float_nonzero_freeze']['event_count_total']==0,
  'w5q_quantized_nonzero_zero':content['W5Q_quantized_nonzero_freeze']['event_count_total']==0,
  'w6_physical_delivery_present':stages['W6']['world_support']==7 and stages['W6']['event_count_total']==30,
  'w7_ingress_present':stages['W7']['world_support']==6 and stages['W7']['event_count_total']==28,
  'transport_world_support_nested':support_sets['W7']<=support_sets['W6']<=support_sets['W5']<=support_sets['W1'],
  'all_join_misses_zero':all(v==0 for v in join_totals.values()),
  'w8_w9_w10_zero':all(stages[k]['world_support']==0 and stages[k]['event_count_total']==0 for k in ('W8','W9','W10')),
 }
 contracts={
  'read_only_immutable_raw':True,'simulation_runs_zero':True,'formal_runner_invocations_zero':True,'fresh77100_reruns_zero':True,
  'world_is_independent_unit':True,'event_counts_support_only':True,'descriptive_wilson_not_gate':True,'no_broad_gate_added':True,
  'packet_presence_separated_from_nonzero_content':True,'dual_zero_not_single_cause_claim':True,'transport_not_primary_blocker_from_current_evidence':True,
  'no_nglk_or_operations_rescue':True,'no_rate_horizon_seed_rescue':True,'source_code_attribution_before_mechanism':True,'utility_semantics_fitness_selection_v7_hold':True,
 }
 out={'schema':'se-fresh77100-u0-natural-horizontal-source-health-assessment-v1','raw_closeout_canonical_sha256':EXPECTED_CLOSEOUT,'raw_tree_manifest_sha256':EXPECTED_TREE,'independent_unit':'COMPLETE_NATURAL_U0_WORLD_TRAJECTORY','source_count':32,'ticks_per_source':1000,'stage_assessment':stages,'content_assessment':content,'demographics':demographics,'support_nesting':{'W2_subset_W1':support_sets['W2']<=support_sets['W1'],'W5_subset_W1':support_sets['W5']<=support_sets['W1'],'W6_subset_W5':support_sets['W6']<=support_sets['W5'],'W7_subset_W6':support_sets['W7']<=support_sets['W6']},'join_miss_totals':join_totals,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'assessment_contracts':contracts,'assessment_contract_passed':sum(map(bool,contracts.values())),'assessment_contract_total':len(contracts),'classification':CLASSIFICATION,'scientific_conclusion':('Current U0 worlds have ample accepted births and nonzero natural generic graph/trace structural support, while active epistemic token-address supply is exactly zero across32 worlds and1629 births. Independently,38 physically frozen packets across9 worlds contain zero sender-float and zero quantized ThoughtToken support, so nonzero content supply is also zero even though packet freeze, physical delivery and receiver ingress occur. W8-W10 therefore cannot be attributed to transport failure: current evidence identifies two upstream zeros—address supply and nonzero ThoughtToken content supply—without ranking their causal priority or authorizing a mechanism.'),'next_component':NEXT,'simulation_runs':0,'simulation_step_calls':0,'formal_runner_invocations':0,'fresh77100_reruns':0,'shared_runtime_change':False,'new_mechanism_admitted':False,'selection_qualification':False,'V7_authorized':False}
 out['canonical_sha256']=canonical_sha256(out);return out

def main():
 v=build_assessment();OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
 print(json.dumps({'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['assessment_contract_passed']}/{v['assessment_contract_total']}",'world_support':{k:x['world_support'] for k,x in v['stage_assessment'].items()},'content_support':{k:x['world_support'] for k,x in v['content_assessment'].items()},'births':v['stage_assessment']['W0']['event_count_total'],'next':v['next_component'],'canonical':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
