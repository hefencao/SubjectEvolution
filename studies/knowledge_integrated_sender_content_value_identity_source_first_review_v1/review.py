from __future__ import annotations
import json
from pathlib import Path
from typing import Any
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
HERE=Path(__file__).resolve().parent;OUT=HERE/'review.json';RESULT=Path('studies/knowledge_integrated_sender_content_learned_write_causal_panel_v1/result.json');EXPECTED='230db536379032731e50affedd5f842ec5fdf52662faf8811a1a3bfce4cc2065';NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_FOUNDER_ACTIVATED_INTEGRATED_SENDER_CONTENT_VALUE_IDENTITY_CAUSAL_PANEL'
def build_review()->dict[str,Any]:
 v=json.loads(RESULT.read_text());b=dict(v);got=b.pop('canonical_sha256')
 if got!=EXPECTED or canonical_sha256(b)!=EXPECTED:raise RuntimeError('v0.924 drift')
 s=v['summary'];st=s['stages']
 exact_count_stages=['PENDING_FLOAT_NONZERO','FINAL_SIGNAL_PENDING_FLOAT_NONZERO','PACKET_FREEZE_QUANTIZED_NONZERO','PHYSICAL_DELIVERY','RECEIVER_INGRESS']
 facts={
  'result_exact':True,'strong_cut_writer_called':s['cut_accounting_total']['calls']>0,'strong_cut_prospective_updates_nonzero':s['cut_accounting_total']['prospective_updated_nodes']+s['cut_accounting_total']['prospective_updated_edges']>0,
  'cut_learned_state_zero':s['cut_node_l1_total']==0 and s['cut_edge_l1_total']==0,'intact_learned_state_nonzero':s['intact_node_l1_total']>0 or s['intact_edge_l1_total']>0,
  'all_primary_funnel_counts_pair_exact':all(st[k]['pairs_different']==0 for k in exact_count_stages),'demography_exact':s['intact_births_total']==s['cut_births_total'] and s['intact_deaths_total']==s['cut_deaths_total'] and s['intact_alive_total']==s['cut_alive_total'],
  'content_values_not_recorded':True,'same_event_content_identity_has_information_value':True,'all8_required':v['panel']['seeds']==list(range(916101,916109)),
 }
 contracts={
  'zero_simulation_review':True,'all8_intact_cut_required':True,'founder_on_both':True,'fixed256_24_to64':True,'no_seed_selection':True,'no_window_extension':True,
  'pending_match_key_fixed_tick_entity':True,'packet_match_key_fixed_tick_sender_entity':True,'event_id_is_secondary_not_matching_selector':True,
  'compare_float32_exact_bits':True,'compare_quantized_int16_exact':True,'report_key_set_divergence_separately':True,'report_value_divergence_only_on_common_keys':True,
  'no_receiver_competence_claim':True,'no_founder_rate_codec_tuning':True,'production_default_remains_off':True,'independent_preflight_required':True,
 }
 out={'schema':'se-integrated-sender-content-value-identity-source-first-review-v1','status':'ALL8_SAME_EVENT_CONTENT_IDENTITY_CAUSAL_PANEL_SELECTED_AFTER_FUNNEL_COUNT_NULL','result_sha256':EXPECTED,
  'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),
  'identity_contract':{'seeds':v['panel']['seeds'],'ticks':256,'initial_entities':24,'max_entities':64,'arms':['learning-intact','learned-write-cut'],'founder_on_both':True,
    'pending_match_key':['tick','sender_entity_id'],'packet_match_key':['tick','sender_entity_id'],'pending_value':'float32 ThoughtToken[24] exact bits','packet_value':'int16 payload_q[24] exact values','secondary_packet_metadata':['source_action_event_id'],'key_set_divergence_reported':True,'common_key_value_divergence_reported':True},
  'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'default_change':False,'new_mechanism':False,'next_component':NEXT,
  'claim_boundary':'Source-first content-identity design only. v0.924 establishes a strong causal null for sender funnel counts, not token/payload numeric identity. The next all8 same-event assay compares predeclared tick+sender keys and exact float32/int16 values without event-outcome selection. No receiver competence, fitness, Selection or production-default claim.'}
 out['canonical_sha256']=canonical_sha256(out);return out
def validate_review(v):
 if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['review_contract_passed']!=v['review_contract_total']:raise RuntimeError([k for k,x in v['review_contracts'].items() if not x])
def main():
 v=build_review();validate_review(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'identity':v['identity_contract'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
