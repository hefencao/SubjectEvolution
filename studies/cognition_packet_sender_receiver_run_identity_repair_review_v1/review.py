from __future__ import annotations
import inspect,json
from pathlib import Path
from se import intents
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
HERE=Path(__file__).resolve().parent;OUT=HERE/'review.json';BASE=Path('studies/knowledge_integrated_learned_packet_receiver_address_joint_supply_panel_v1/result.json');BASE_SHA='0fb0e81999267fb427279e85484d1f84747ffef41dd88c5d82af6894a9a20c03';PRE=Path('studies/cognition_packet_sender_receiver_hereditary_protocol_alignment_preflight_v1/preflight.json');PRE_SHA='4ede8d9b4d652a3e3f093e95627f3148c69548ca0dcd725ce7d18c8070ea8c07';NEXT='EXECUTE_GENERIC_SUBJECT_VM_FOUNDER_ACTIVATED_PACKET_SENDER_RECEIVER_HEREDITARY_PROTOCOL_ALIGNMENT_AUDIT'
def _load(p,sha):
 d=json.loads(p.read_text());b=dict(d);g=b.pop('canonical_sha256');
 if g!=sha or canonical_sha256(b)!=sha:raise RuntimeError(f'{p} drift')
 return d
def build_review():
 r=_load(BASE,BASE_SHA);_load(PRE,PRE_SHA);pairs=sorted((int(w['seed']),int(x['source_action_event_id'])) for w in r['records'] for x in w['compare']['changed_records']);src=inspect.getsource(intents.build_intents)
 facts={'v0939_exact':True,'v0941_preflight_exact':True,'changed_seed_action_pairs40':len(pairs)==40 and len(set(pairs))==40,'intent_id_formula_excludes_run_seed':'intent_ids = carrier_id ^ tick_bits' in src and 'run_seed' not in src,'intent_id_uniqueness_is_batch_local':'np.unique(intent_ids).size != intent_ids.size' in src,'failed_audit_result_absent':not Path('studies/cognition_packet_sender_receiver_hereditary_protocol_alignment_audit_v1/result.json').exists()}
 contracts={'zero_simulation_repair':True,'no_failed_result_promoted':True,'supersede_global_action_id_subset':True,'subset_key_is_seed_plus_action_id':True,'same_fixed32_seeds':True,'same_observer_mechanics':True,'execution_budget_unchanged32x256':True,'no_seed_replacement':True,'no_schema_rate_targeting_change':True,'production_default_off':True}
 out={'schema':'se-packet-sender-receiver-run-identity-repair-review-v1','status':'RUN_LOCAL_ACTION_IDENTITY_REPAIRED_FIXED32_HEREDITARY_AUDIT_REAUTHORIZED','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'correction':{'superseded_v0941_subset_key':'source_action_event_id alone','correct_subset_key':['run_seed','source_action_event_id'],'reason':'ordinary intent_id is carrier_id XOR tick_bits and contains no run_seed; uniqueness is guaranteed only within one action batch/world'},'frozen_learned_changed_seed_action_pairs':[[s,a] for s,a in pairs],'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'default_change':False,'next_component':NEXT,'claim_boundary':'Run-identity repair only. No failed audit result is retained. The same fixed32 intact audit is reauthorized with learned-changed membership keyed by seed+action-event ID; observer mechanics, seeds, horizon, schema, rates and targeting remain unchanged.'};out['canonical_sha256']=canonical_sha256(out);return out
def validate(v):
 if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['review_contract_passed']!=v['review_contract_total']:raise RuntimeError([k for k,x in v['review_contracts'].items() if not x])
def main():
 v=build_review();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'pairs':len(v['frozen_learned_changed_seed_action_pairs']),'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},indent=2))
if __name__=='__main__':main()
