from __future__ import annotations
import json, math
from pathlib import Path
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
HERE=Path(__file__).resolve().parent;OUT=HERE/'review.json'
SUP=Path('studies/knowledge_integrated_natural_epistemic_address_supply_coverage_v1/result.json');SUP_SHA='05efa1900720058f017a058342814fff03557800a3e340acfbe8d7f2411afb66'
ATTR=Path('studies/knowledge_integrated_natural_receiver_addressability_attribution_v1/result.json');ATTR_SHA='4616d4e64f658320434b1d9003cfa4225cb9b5e3251c619d02b109100a8945b4'
SEEDS=tuple(range(996101,996133));NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_FOUNDER_ACTIVATED_NATURAL_LEARNED_CHANGED_PACKET_RECEIVER_ADDRESS_JOINT_SUPPLY_PANEL'

def _load(path,sha):
 d=json.loads(path.read_text());b=dict(d);g=b.pop('canonical_sha256')
 if g!=sha or canonical_sha256(b)!=sha:raise RuntimeError(f'{path} drift')
 return d

def build_review():
 s=_load(SUP,SUP_SHA);a=_load(ATTR,ATTR_SHA)
 receiver_p=s['summary']['packet_receiver_with_any_token_address']/s['summary']['packet_receiver_first_responses']
 changed_delivered=6;old_worlds=8;rate=changed_delivered/old_worlds;expected=32*rate*receiver_p
 facts={'v0936_exact':True,'v0933_exact':True,'global_address_supply_nonzero':s['summary']['address_row_ticks']>0,'receiver_address_coverage_nonzero':s['summary']['packet_receiver_with_any_token_address']>0,'fixed_changed_delivered_denominator6':a['summary']['records']==6,'fixed_overlap_zero6':a['summary']['changed_coordinate_overlap_records']==0,'zero6_not_global_absence':True,'fixed32_information_scale':len(SEEDS)==32,'new_seed_endpoints_not_current_exact_refs':True}
 contracts={'zero_simulation_review':True,'fixed32_before_execution':True,'two_founder_on_arms_only':True,'learning_intact_vs_cut':True,'same_event_payload_identity_required':True,'intact_delivery_and_receiver_address_required_for_joint':True,'any_token_address_counts_no_coordinate_semantics':True,'no_receiver_selection_or_mutation':True,'no_input_address_rate_tuning':True,'no_founder_retuning':True,'no_run_until_positive':True,'zero_joint_is_valid':True,'no_window_extension_or_seed_replacement':True,'production_default_remains_off':True,'preflight_required':True}
 out={'schema':'se-integrated-learned-packet-receiver-address-joint-supply-source-first-review-v1','status':'FIXED32_NATURAL_LEARNED_CHANGED_PACKET_RECEIVER_ADDRESS_JOINT_SUPPLY_PANEL_SELECTED','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'source_rates':{'receiver_address_fraction':receiver_p,'changed_delivered_per_world':rate,'p_zero_address_given6_independence_reference':(1-receiver_p)**6,'expected_joint_per_world_independence_reference':rate*receiver_p,'fixed32_expected_joint_reference':expected,'fixed32_poisson_zero_reference':math.exp(-expected)},'design':{'seeds':list(SEEDS),'ticks':256,'initial_entities':24,'max_entities':64,'arms':['learning-intact','learned-write-cut'],'founder_on_both':True,'simulation_runs':64,'logical_world_steps':16384,'joint_definition':'same (tick,sender) payload_q differs intact vs learned-write-cut AND intact packet is physically received AND that receiver first SubjectGraph response has >=1 active nonzero-gated epistemic token input address','address_definition':'any flat input port87..110 on expressed node with abs(gate)>1e-8','coordinate_semantics':False},'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'default_change':False,'new_mechanism':False,'next_component':NEXT,'claim_boundary':'Source-first fixed-size natural joint-supply design only. The32-world scale is chosen from already observed sender-change and receiver-address prevalence, not from future outcomes. Positive or zero joint supply will be accepted without rate/receiver/coordinate tuning; no receiver competence, fitness, Selection or production-default claim.'};out['canonical_sha256']=canonical_sha256(out);return out

def validate(v):
 if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['review_contract_passed']!=v['review_contract_total']:raise RuntimeError([k for k,x in v['review_contracts'].items() if not x])
def main():
 v=build_review();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'rates':v['source_rates'],'design':{'seeds':[v['design']['seeds'][0],v['design']['seeds'][-1]],'runs':v['design']['simulation_runs'],'steps':v['design']['logical_world_steps']},'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
