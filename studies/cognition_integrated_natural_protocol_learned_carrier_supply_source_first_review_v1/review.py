from __future__ import annotations
import hashlib,json
from pathlib import Path
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE=Path(__file__).resolve().parent;OUT=HERE/'review.json'
V954=Path('studies/cognition_natural_protocol_carrier_learned_only_trace_readback_v1/preflight.json');V954_SHA='f56a74bd107b3d824bc8f1d75dc6e4ea45a93973f25a9e57a83bde4089602b5a'
V927=Path('studies/knowledge_integrated_sender_content_value_identity_causal_panel_v1/result.json');V927_SHA='93e412949bf148f883aafcfc91fae35be9042dd18eca73182a3950a934001cea'
V939=Path('studies/knowledge_integrated_learned_packet_receiver_address_joint_supply_panel_v1/result.json');V939_SHA='0fb0e81999267fb427279e85484d1f84747ffef41dd88c5d82af6894a9a20c03'
V918=Path('studies/cognition_subjectvm_founder_activation_paired_development_panel_v1/result.json');V918_SHA='3b62b3a5725c7c1090df75c1430c25878bf16751e71021f3977d3091b2d1866d'
V951=Path('studies/cognition_hereditary_protocol_learning_joint_depth_accumulation_v1/result.json');V951_SHA='a46b7460fea5c5ec9693d78dc160e8a15a3d95a7faee3f7ddac06cb1daf5e8c6'
C8D=Path('docs/results/COMMUNICATION_C8D_ROLE_FREE_LINEAGE_FREQUENCY.md');C8DR=Path('docs/results/COMMUNICATION_C8D_INDEPENDENT_REPLICATION.md');C8E=Path('docs/results/COMMUNICATION_C8E_DIRECTIONAL_SELECTION.md')
SEEDS=tuple(range(996101,996133));NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_INTEGRATED_NATURAL_PROTOCOL_LEARNED_CARRIER_SUPPLY_OBSERVER'

def _load(path,sha):
 d=json.loads(path.read_text());b=dict(d);got=b.pop('canonical_sha256');
 if got!=sha or canonical_sha256(b)!=sha:raise RuntimeError(f'drift {path}')
 return d

def _sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def build_review():
 v954=_load(V954,V954_SHA);v927=_load(V927,V927_SHA);v939=_load(V939,V939_SHA);v918=_load(V918,V918_SHA);v951=_load(V951,V951_SHA)
 c8d=C8D.read_text();c8dr=C8DR.read_text();c8e=C8E.read_text()
 on_depth=[int(x['on']['living_max_generation']) for x in v918['pairs']]
 facts={
  'v0954_exact':True,'v0927_exact':True,'v0939_exact':True,'v0918_exact':True,'v0951_exact':True,
  'natural_wire_payload_learning_causal_positive':v927['summary']['packet_identity']['common_value_divergent']==12 and v927['summary']['packet_identity']['pairs_value_divergent']==3,
  'c8d_transport_demographic_causal_positive':'role-free transport-mediated lineage-frequency response' in c8d and '6/6' in c8d,
  'c8d_independent_replication_positive':'独立新 source panel 上复现' in c8dr and '6/6' in c8dr,
  'c8e_directional_selection_clean_negative':'DONE-NOT-QUALIFIED' in c8e and '4/8' in c8e and '7/8' in c8e,
  'integrated_small_world_depth_2_or3':set(on_depth).issubset({2,3}) and len(on_depth)==8,
  'zero_world_static_joint_first_g6':v951['generations'][5]['counts']['protocol_fact_learning_joint']==1 and all(x['counts']['protocol_fact_learning_joint']==0 for x in v951['generations'][:5]),
  'fixed32_seed_set_reused_without_selection':[x['seed'] for x in v939['records']]==list(SEEDS),
 }
 contracts={
  'zero_simulation':True,'no_new_seed_search':True,'reuse_all_fixed32_v0939_seeds':True,'founder_on_intact_only':True,'ticks_fixed256':True,
  'transport_codec_mechanics_not_rerun':True,'protocol_structure_primary_before_learned_colocation':True,'actual_learned_state_measured_not_static_flags_only':True,
  'protocol_trace_carrier_learned_bias_reported_separately':True,'pending_and_packet_sender_join_secondary':True,'generation_distribution_recorded':True,
  'no_learned_causality_inferred_from_colocation':True,'zero_supply_valid':True,'no_horizon_extension':True,'no_run_until_positive':True,
  'no_selection_gate':True,'no_rate_schema_targeting_mechanism_change':True,'production_default_unchanged':True,
 }
 decision={
  'transport_mechanics_status':'SUFFICIENT_EXISTING_EVIDENCE_NO_RERUN',
  'selection_status':'DIRECTIONAL_COMMUNICATION_CAPACITY_NOT_QUALIFIED',
  'earliest_open_boundary':'INTEGRATED_NATURAL_PROTOCOL_X_ACTUAL_LEARNED_CARRIER_SUPPLY',
  'selected_panel':'all32 previously frozen v0.939 founder-ON Learning-intact worlds,256 ticks each',
  'reason':'Natural Learning already changes real packet payload values and role-free physical transport has replicated demographic causality, while generic directional communication selection is negative. The unresolved integration question is whether functional protocol structure and actual learned state naturally co-locate on trace carriers in the same ecology; this must be measured directly before any environment/rate/architecture change.'
 }
 out={'schema':'se-integrated-natural-protocol-learned-carrier-supply-source-first-review-v1','status':'FIXED32_INTEGRATED_NATURAL_PROTOCOL_LEARNED_CARRIER_SUPPLY_OBSERVER_SELECTED_NO_TRANSPORT_RERUN','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'evidence_integration':{'v0954':v954['classification'],'v0927':{'packet_keys':v927['summary']['packet_identity']['common_keys'],'packet_value_divergent':v927['summary']['packet_identity']['common_value_divergent'],'packet_value_divergent_worlds':v927['summary']['packet_identity']['pairs_value_divergent'],'packet_keyset_divergence':v927['summary']['packet_identity']['pairs_keyset_different'],'packet_action_event_id_divergence':v927['summary']['packet_identity']['source_action_event_id_different_on_common_keys']},'v0918_on_living_max_generations':on_depth,'v0951_joint_first_generation':6,'c8d_file_sha256':_sha(C8D),'c8d_replication_file_sha256':_sha(C8DR),'c8e_file_sha256':_sha(C8E)},'next_design':{'seeds':list(SEEDS),'ticks':256,'arms':['founder-ON Learning-intact'],'world_runs':32,'world_steps':8192,'primary_entity_tick_metrics':['structural_protocol','protocol+any_actual_learned_state','protocol+learned_bias_on_protocol_trace_carrier'],'secondary_sender_metrics':['pending-token from protocol entity','pending-token from protocol+learned entity','packet from protocol entity','packet from protocol+learned entity'],'generation_metrics':['ever protocol entities by generation','ever protocol+learned entities by generation'],'replay_oracle':'v0.939 intact per-seed response/demography where available'},'decision':decision,'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'default_change':False,'next_component':NEXT,'claim_boundary':'Evidence-integration/source-first design only. Existing wire and transport evidence are reused, not upgraded to general fitness or selection. The next panel measures natural protocol/actual-learned co-location and sender supply; it does not infer learned causality from co-location or authorize horizon/rate/schema/mechanism/default changes.'};out['canonical_sha256']=canonical_sha256(out);return out

def validate(v):
 if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['review_contract_passed']!=v['review_contract_total']:raise RuntimeError([k for k,x in v['review_contracts'].items() if not x])
def main():
 v=build_review();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'integration':v['evidence_integration'],'decision':v['decision'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
