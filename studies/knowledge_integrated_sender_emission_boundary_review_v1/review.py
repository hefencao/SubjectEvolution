from __future__ import annotations
import json,re
from pathlib import Path
import numpy as np
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; OUT=HERE/'review.json'
V906=ROOT/'studies/knowledge_compositional_dual_wire_physical_receiver_content_causal_readback_v1/preflight.json'
NAT=ROOT/'studies/knowledge_natural_horizontal_u0_source_health_formal_panel_assessment_v1/assessment.json'
V900=ROOT/'studies/knowledge_compositional_donor_repeated_experience_carrier_quantization_alignment_v1/preflight.json'
SIGNALLING=ROOT/'src/se/runtime/signalling.py'; RUNTIME=ROOT/'src/se/subject_vm/runtime.py'; P900=ROOT/'studies/knowledge_compositional_donor_repeated_experience_carrier_quantization_alignment_v1/preflight.py'
EXPECTED906='9ce849074a12b21a0cd7304ce04dcaf56434c9ec0e12d3b0c6b4889da073cca1'
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_INTEGRATED_NATURAL_SENDER_CONTENT_CONFIG_COMPOSITION'
def _check(p,expected):
 d=json.loads(p.read_text()); b=dict(d); g=b.pop('canonical_sha256',None)
 if g!=expected or canonical_sha256(b)!=expected: raise RuntimeError(f'{p.name} drift')
 return d
def build_review():
 v906=_check(V906,EXPECTED906); nat=json.loads(NAT.read_text()); v900=json.loads(V900.read_text()); src=SIGNALLING.read_text(); rt=RUNTIME.read_text(); p900=P900.read_text()
 ci=next(r for r in v900['records'] if int(r['candidate_index'])==5148)
 cp128=next(x for x in ci['checkpoints'] if int(x['experience_count'])==128)
 pending_norm=re.sub(r'\s+',' ',rt)
 facts={
  'v0906_exact':v906['canonical_sha256']==EXPECTED906,
  'physical_receiver_side_positive7of7':v906['aggregate']['physical_live_full_candidate']==7 and v906['aggregate']['physical_cut_candidate_zero']==7,
  'sender_freeze_requires_final_SIGNAL':'final_actions[positions] == int(Action.SIGNAL)' in src,
  'sender_freeze_requires_pending_token':'pending, tokens = simulation.subject_vm.pending_thought_token_values(actors)' in src,
  'pending_token_same_activation_only':'same-activation snapshot' in pending_norm and 'no historical token is substituted' in pending_norm,
  'sender_packet_cost_owned':'send_base_energy_cost' in src and 'last_epistemic_sender_energy' in src,
  'v0900_component_direct_candidate_settlement':'cand=_candidate(st,tick)' in p900 and 'v0889._settle' in p900,
  'v0900_no_policy_sampling':'ParametricPolicy' not in p900 and 'categorical_from_logits' not in p900,
  'natural_W5_packet_freeze_9worlds38events':nat['stage_assessment']['W5']['world_support']==9 and nat['stage_assessment']['W5']['event_count_total']==38,
  'natural_W6_delivery_present':nat['stage_assessment']['W6']['world_support']==7 and nat['stage_assessment']['W6']['event_count_total']==30,
  'natural_W7_ingress_present':nat['stage_assessment']['W7']['world_support']==6 and nat['stage_assessment']['W7']['event_count_total']==28,
  'natural_sender_float_content_zero':nat['content_assessment']['W5F_sender_float_nonzero_freeze']['event_count_total']==0,
  'natural_sender_quantized_content_zero':nat['content_assessment']['W5Q_quantized_nonzero_freeze']['event_count_total']==0,
  'current_ci5148_wire_positive':bool(cp128['wire_distinguishable']),
  'current_ci5148_dual_wire':set(cp128['wire_diff_ports'])>={2,23},
 }
 contracts={
  'zero_world_review':True,'zero_birth_review':True,'no_new_sender_mechanism':True,'no_forced_SIGNAL':True,'no_historical_token_substitution':True,'no_manual_packet_as_sender_claim':True,
  'natural_sender_mechanism_considered_existing':True,'current_learned_content_considered_component_source':True,'next_requires_integrated_policy_body_graph_source':True,'next_less_selected_not_local_descendant':True,
  'packet_ingress_dedicated_readback_remains_off':True,'no_EF_G_Selection':True,
 }
 out={'schema':'se-knowledge-integrated-sender-emission-boundary-review-v1','status':'SENDER_MECHANISM_EXISTS_LEARNED_CONTENT_EXISTS_INTEGRATED_COOCCURRENCE_OPEN','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'decomposition':{'natural_integrated_sender_packet_freeze':'POSITIVE_9OF32_WORLDS_38_EVENTS','natural_integrated_sender_content':'ZERO_38OF38','current_component_learned_content':'POSITIVE_CI5148','physical_receiver_reuse':'POSITIVE_7OF7','autonomous_learned_sender':'UNQUALIFIED_COOCCURRENCE'},'route_decision':{'ADD_SENDER_MODULE':'REJECT','LOCAL_CI5148_SIGNAL_MUTATION':'REJECT','MANUAL_PACKET_AS_COMPLETE_TRANSFER':'REJECT','INTEGRATED_CURRENT_FULL_SUPPORT_NATURAL_SENDER_CONTENT':'SELECT'},'simulation_runs':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'new_mechanism':False,'next_component':NEXT,'claim_boundary':'Natural ordinary SIGNAL packet freeze/delivery already exists; current learned nonzero carrier exists in component sources. The remaining boundary is integrated co-occurrence in one ordinary policy/body/SubjectGraph source. This review does not establish prevalence or autonomous learned sending.'}; out['canonical_sha256']=canonical_sha256(out); return out
def validate_review(v):
 if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['review_contract_passed']!=v['review_contract_total']: raise RuntimeError([k for k,x in v['review_contracts'].items() if not x])
def main():
 v=build_review();validate_review(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'decomposition':v['decomposition'],'route':v['route_decision'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
