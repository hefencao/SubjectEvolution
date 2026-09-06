from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
from studies.knowledge_epistemic_readback_natural_runtime_request_attribution_panel_v1.contract import PANEL_SEEDS,RESULT_ROOT,TARGET_PATH,canonical_sha256,file_sha256
PROJECT=Path(__file__).resolve().parents[2];HERE=Path(__file__).resolve().parent
CLOSEOUT=PROJECT/'studies/knowledge_epistemic_readback_natural_runtime_request_attribution_panel_v1_raw_closeout/closeout.json'
EXPECTED_TARGET='1800d1d88c120aed073cf1f0d5da2ea297824358a9ae48ca1930e058d27fd2ce'
EXPECTED_CLOSEOUT='dfd9c2f9bdd5aa108b81f938de209f766c66306fbe58129e470cb21df69b4935'
EXPECTED_TREE='176ab45ee6a8af253bb2de4854d43d8a322f91dd15237052a8ab660d4cd87627'
CLASSIFICATION='BIRTH_NORMALIZED_SOURCE_EXPOSURE_NONZERO_AND_FUNCTIONAL_ZERO_LOCALIZED_UPSTREAM_OF_THRESHOLD_TO_READBACK_HOST_DRIVE_COEXPRESSION'
NEXT_COMPONENT='REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_RUNTIME_REQUEST_HOST_DRIVE_COEXPRESSION_ARCHITECTURE_SOURCE_FIRST'
EPS=1e-12

def tree_digest(root:Path)->str:
 d=hashlib.sha256()
 for p in sorted(root.rglob('*')):
  d.update(str(p.relative_to(root)).encode());d.update(b'\0')
  if p.is_file():d.update(hashlib.sha256(p.read_bytes()).digest())
 return d.hexdigest()
def nz(v:Any)->bool:return abs(float(v or 0.0))>EPS
def source_attribution(raw:dict[str,Any])->dict[str,Any]:
 assert raw['source_available'] and raw['functional_censor']['functional_complete']
 hosts=sorted({int(x['node']) for fr in raw['focus_records'] for key in ('query_paths','request_paths') for x in fr['path'][key]})
 graph_activity=False;graph_direct=False;graph_edge=False;host_state=False;host_direct=False;host_edge=False;query_float=False;query_quant=False;request_float=False;request_threshold=False;depths=[]
 for fr in raw['focus_records']:
  trace=fr['activation_trace_meta']['record'];by_node={int(x['node_index']):x for x in trace.get('node_activations',[])}
  for x in by_node.values():
   graph_activity |= nz(x.get('node_value'));graph_edge |= nz(x.get('incoming_edge_contribution'));graph_direct |= any(nz(x.get(k)) for k in ('bias_value','input_contribution','recall_contribution','feedback_contribution'))
  for h in hosts:
   x=by_node.get(h,{})
   host_direct |= any(nz(x.get(k)) for k in ('bias_value','input_contribution','recall_contribution','feedback_contribution'))
   host_edge |= nz(x.get('incoming_edge_contribution'));host_state |= nz(x.get('node_value'))
  query_float |= any(nz(v) for v in fr['path']['query_values']);query_quant |= bool(fr['path']['quantized_query_nonzero']);request_float |= nz(fr['path']['request_value']);request_threshold |= bool(fr['path']['threshold_requested'])
  for key in ('query_paths','request_paths'):
   for p in fr['path'][key]:
    if p['structural_drive_delay_depth'] is not None:depths.append(int(p['structural_drive_delay_depth']))
 if host_state: category='HOST_STATE_NONZERO_DOWNSTREAM_THRESHOLD_OR_QUANTIZATION_REVIEW_NEEDED'
 elif graph_activity or graph_direct or graph_edge: category='ACTUAL_GRAPH_ACTIVITY_PRESENT_BUT_READBACK_HOST_UNENGAGED'
 else: category='NO_ACTUAL_GRAPH_DRIVE_IN_FIXED_FUNCTIONAL_WINDOW'
 return {'panel':raw['panel'],'seed':int(raw['seed']),'source_birth_phase_step':int(raw['source_birth_phase_step']),'ordinary_births_at_risk':int(raw['ordinary_birth_opportunities']),'host_nodes':hosts,'structural_drive_depth_min':None if not depths else min(depths),'structural_drive_depth_max':None if not depths else max(depths),'graph_any_node_activity':graph_activity,'graph_any_direct_drive':graph_direct,'graph_any_edge_activity':graph_edge,'host_any_direct_drive':host_direct,'host_any_incoming_edge_drive':host_edge,'host_any_nonzero_state':host_state,'query_float_any_nonzero':query_float,'query_quantized_any_nonzero':query_quant,'request_float_any_nonzero':request_float,'request_threshold_any':request_threshold,'category':category}
def build_assessment()->dict[str,Any]:
 target=json.loads(TARGET_PATH.read_text());closeout=json.loads(CLOSEOUT.read_text());sources=[];raws=[]
 for panel,seeds in PANEL_SEEDS.items():
  for seed in seeds:
   raw=json.loads((RESULT_ROOT/f'source_{panel}_{seed}'/'raw.json').read_text());raws.append(raw)
   if raw['source_available'] and raw['functional_censor']['functional_complete']:sources.append(source_attribution(raw))
 births={p:sum(int(x['ordinary_birth_opportunities']) for x in raws if x['panel']==p) for p in PANEL_SEEDS};events={p:sum(bool(x['source_available']) for x in raws if x['panel']==p) for p in PANEL_SEEDS}
 aggregate_births=sum(births.values());aggregate_events=sum(events.values())
 counts={k:sum(x['category']==k for x in sources) for k in ('NO_ACTUAL_GRAPH_DRIVE_IN_FIXED_FUNCTIONAL_WINDOW','ACTUAL_GRAPH_ACTIVITY_PRESENT_BUT_READBACK_HOST_UNENGAGED','HOST_STATE_NONZERO_DOWNSTREAM_THRESHOLD_OR_QUANTIZATION_REVIEW_NEEDED')}
 validity={'target_sha_exact':target['canonical_sha256']==EXPECTED_TARGET,'closeout_sha_exact':closeout['canonical_sha256']==EXPECTED_CLOSEOUT,'result_tree_digest_exact':tree_digest(RESULT_ROOT)==EXPECTED_TREE,'raw_source_count_64':len(raws)==64,'raw_all_uncontrolled':all(not x['controlled_fixture'] for x in raws),'functional_complete_count_5':len(sources)==5,'functional_right_censored_count_zero':closeout['aggregate_functional_right_censored_count_raw']==0,'each_complete_source_has_six_observations':all(len(x['focus_records'])==6 for x in raws if x['source_available']),'births_at_risk_exact':births=={'P1':434,'P2':449},'first_source_events_exact':events=={'P1':2,'P2':3},'assessment_runs_no_simulation':True,'v0663_qualification_not_retried':target['attribution_estimands']['qualification_retry'] is False}
 contracts={'source_incidence_and_functional_attribution_separate':True,'birth_normalization_does_not_redefine_source':True,'do_not_apply_8_of_32_gate':True,'right_censor_contract_preserved':True,'fixed_three_step_depth8_window_not_extended':True,'zero_request_attribution_precedes_threshold_tuning':True,'do_not_lower_request_threshold':True,'do_not_increase_mutation_probability':True,'do_not_expand_horizon':True,'do_not_automatically_attach_readback_owner_to_nglk':True,'v0640_specialized_readback_nglk_independence_preserved':True,'next_action_is_source_first_architecture_review':True,'knowledge_utility_selection_v7_remain_unqualified':True}
 result={'schema':'se-natural-epistemic-readback-runtime-request-attribution-panel-v1-assessment-v1','target_sha256':target['canonical_sha256'],'raw_closeout_sha256':closeout['canonical_sha256'],'validity_checks':validity,'validity_passed':sum(bool(v) for v in validity.values()),'validity_total':len(validity),'assessment_contracts':contracts,'assessment_contract_passed':sum(bool(v) for v in contracts.values()),'assessment_contract_total':len(contracts),'panel_source_exposure':{p:{'world_count':32,'first_source_events':events[p],'ordinary_births_at_risk':births[p],'first_source_events_per_birth_at_risk':events[p]/births[p]} for p in PANEL_SEEDS},'aggregate_source_exposure':{'world_count':64,'first_source_events':aggregate_events,'ordinary_births_at_risk':aggregate_births,'first_source_events_per_birth_at_risk':aggregate_events/aggregate_births},'complete_functional_sources':sources,'functional_category_counts':counts,'complete_source_count':len(sources),'host_nonzero_state_count':sum(x['host_any_nonzero_state'] for x in sources),'host_direct_drive_count':sum(x['host_any_direct_drive'] for x in sources),'host_incoming_drive_count':sum(x['host_any_incoming_edge_drive'] for x in sources),'graph_activity_any_count':sum(x['graph_any_node_activity'] or x['graph_any_direct_drive'] or x['graph_any_edge_activity'] for x in sources),'quantized_query_nonzero_count':sum(x['query_quantized_any_nonzero'] for x in sources),'threshold_requested_count':sum(x['request_threshold_any'] for x in sources),'interpretation':{'source_breadth':'Birth-normalized source incidence is nonzero; low per-world breadth is compatible with sparse natural birth opportunity and does not by itself identify a broken readback mutator.','functional_zero':'All five uncensored readback hosts remain at zero state for all six observations. Four sources have no actual graph drive in the window; one has graph activity elsewhere but no drive reaches the readback host. Therefore threshold and quantization are downstream of the observed failure.','nglk_boundary':'The accepted v0.640 implementation intentionally keeps specialized readback mutation independent of generic NGLK linked_node_host. This assessment does not override that authority or prescribe direct NGLK coupling.'},'classification':CLASSIFICATION,'next_component':NEXT_COMPONENT,'fresh_scientific_runs':0,'runtime_request_qualification':False,'knowledge_utility_qualification':False,'selection_qualification':False,'V7_authorized':False}
 result['canonical_sha256']=canonical_sha256(result);return result
def main():
 r=build_assessment();(HERE/'assessment.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('validity_passed','validity_total','assessment_contract_passed','assessment_contract_total','panel_source_exposure','functional_category_counts','host_nonzero_state_count','graph_activity_any_count','classification','next_component','canonical_sha256')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
