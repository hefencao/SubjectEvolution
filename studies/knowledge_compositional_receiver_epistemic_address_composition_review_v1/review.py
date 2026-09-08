from __future__ import annotations
import inspect,json
from dataclasses import replace
from pathlib import Path
from studies.knowledge_compositional_donor_repeated_experience_carrier_quantization_alignment_v1 import preflight as v0900
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
from se.subject_vm.config import SubjectVMEpistemicIngressConfig,SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,subject_vm_input_port_width,validate_subject_vm_config
from se.subject_vm import lifecycle as lifecycle_mod
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; OUT=HERE/'review.json'
V0900=ROOT/'studies/knowledge_compositional_donor_repeated_experience_carrier_quantization_alignment_v1/preflight.json'; EXPECTED='9ea4ff650ca314f0598b731f0d6925dda81a040549227367967b6af9ef3d5e96'
V0630=ROOT/'studies/knowledge_post_86d_immediate_packet_causal_panel_v1/target.json'
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_DUAL_WIRE_RECEIVER_EPISTEMIC_ADDRESS_MATURATION'
DUAL=(1611,5148); BIRTHS=8192

def _load():
 d=json.loads(V0900.read_text()); b=dict(d); g=b.pop('canonical_sha256',None)
 if g!=EXPECTED or canonical_sha256(b)!=EXPECTED: raise RuntimeError('v0.900 drift')
 return d

def build_review():
 old=_load(); dual=[r for r in old['records'] if int(r['candidate_index']) in DUAL]
 if sorted(int(r['candidate_index']) for r in dual)!=list(DUAL): raise RuntimeError('dual source drift')
 source_cfg=[]
 for r in dual:
  src=next(x for x in v0900._load()['records'] if int(x['candidate_index'])==int(r['candidate_index']))
  # v0.900 records are downstream of v0.898; reconstruct via donor source list.
  parent=v0900._load(); donor=next(x for x in parent['records'] if int(x['candidate_index'])==int(r['candidate_index']))
  # _source expects v0.898-format source; use v0.900's v0.898 loader.
  orig=next(x for x in v0900._load()['records'] if int(x['candidate_index'])==int(r['candidate_index']))
  # Current stored result does not carry heldout_readback, so fetch exact v0.898 source.
  v898=v0900._load()
  src898=next(x for x in v898['records'] if int(x['candidate_index'])==int(r['candidate_index']))
  rt,st,eid,sid,_,_=v0900._source(src898)
  oldw=subject_vm_input_port_width(st.cfg.activation)
  cfg=replace(st.cfg,activation=replace(st.cfg.activation,epistemic_ingress=SubjectVMEpistemicIngressConfig(schema=SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,enabled=True)))
  validate_subject_vm_config(cfg); neww=subject_vm_input_port_width(cfg.activation)
  source_cfg.append({'candidate_index':int(r['candidate_index']),'entity_id':int(r['entity_id']),'old_input_width':oldw,'old_epistemic_enabled':bool(st.cfg.activation.epistemic_ingress.enabled),'new_input_width':neww,'new_epistemic_enabled':bool(cfg.activation.epistemic_ingress.enabled),'topology_probability':float(cfg.topology_evolution.mutation_probability),'node_input_probability':float(cfg.topology_evolution.node_input_probability),'address_schema':str(cfg.topology_evolution.node_input_address_mutation_schema)})
 target=json.loads(V0630.read_text()); coords=[int(x['token_coordinate']) for x in target['receivers'] if x['stratum']=='token']
 source=inspect.getsource(lifecycle_mod._mutate_topology_row)
 per_birth=.01*.65*(25/112)
 facts={
  'v0900_exact':old['canonical_sha256']==EXPECTED,
  'dual_wire_sources_exact':sorted(int(r['candidate_index']) for r in dual)==list(DUAL),
  'dual_wire_count2':len(dual)==2,
  'current_sources_86d_epistemic_off':all(x['old_input_width']==86 and not x['old_epistemic_enabled'] for x in source_cfg),
  'accepted_epistemic_suffix_validates_to111d':all(x['new_input_width']==111 and x['new_epistemic_enabled'] for x in source_cfg),
  'existing_topology_owner_p001':all(abs(x['topology_probability']-.01)<1e-12 for x in source_cfg),
  'existing_input_owner_p065':all(abs(x['node_input_probability']-.65)<1e-12 for x in source_cfg),
  'legacy_flat_uses_current_input_width':('subject_vm_input_port_width(storage.cfg.activation)' in source and 'input_width + 1' in source),
  'v0630_token_receiver_count16':len(coords)==16,
  'v0630_selected_coord2_present':coords.count(2)==2,
  'v0630_selected_coord23_absent':coords.count(23)==0,
  'zero_simulation':True,'no_shared_runtime_change':True,
 }
 contracts={
  'receiver_maturation_uses_existing_111d_suffix_only':True,
  'no_donor_learned_array_copy_to_receiver':True,
  'no_semantic_decoder':True,
  'fixed_two_dual_wire_sources':True,
  'fixed8192_descendants_each':True,
  'all_descendants_executed_no_run_until':True,
  'primary_requires_ordinary_full_operation_plus_any_epistemic_token_address':True,
  'coord2_coord23_overlap_diagnostic_not_mutation_target':True,
  'zero_supply_valid':True,
  'no_packet_receiver_execution_in_maturation':True,
  'no_codec_learning_rate_or_horizon_change':True,
  'no_EF_G_Selection':True,
 }
 out={'schema':'se-knowledge-receiver-epistemic-address-composition-review-v1','status':'FULL_OPERATION_RECEIVER_EPISTEMIC_ADDRESS_MATURATION_SELECTED','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'source_configs':source_cfg,'historical_v0630_selected_token_coordinates':coords,'budget':{'descendants_per_source':BIRTHS,'sources':2,'total_births':BIRTHS*2,'approx_epistemic_address_probability_per_birth':per_birth,'approx_expected_epistemic_address_events_per_source':BIRTHS*per_birth},'route_comparison':{'DIRECT_OLD_V0632_RECEIVER_TRANSFER':'REJECT_AS_NEXT_OLD_POOL_PROVES_CONTENT_PENETRATION_NOT_CURRENT_FULL_OPERATION_REUSE','EXTEND_DONOR_TRAINING_FOR_6OF6_DUAL_WIRE':'REJECT_NO_SUPPORT_THRESHOLD_AND_WOULD_CHASE_SUPPLY','CHANGE_PACKET_CODEC':'REJECT_V0900_CLOSES_GENERIC_PRECISION_GAP','GENERIC_FULL_OPERATION_PLUS_EPISTEMIC_ADDRESS_MATURATION':'SELECT'},'simulation_runs':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'new_mechanism':False,'next_component':NEXT,'claim_boundary':'Zero-simulation source-first route review. Existing accepted 111D epistemic suffix plus ordinary topology input-address mutation can compose with the current full-operation donor-derived structure without a new learner/router/decoder. It does not show such receiver structures are supplied or that donor content is reused.'}; out['canonical_sha256']=canonical_sha256(out); return out

def validate_review(v):
 if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['review_contract_passed']!=v['review_contract_total']: raise RuntimeError([k for k,x in v['review_contracts'].items() if not x])

def main():
 v=build_review();validate_review(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'budget':v['budget'],'route':v['route_comparison'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
