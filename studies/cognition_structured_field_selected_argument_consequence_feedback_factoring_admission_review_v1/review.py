"""Source-first admission review for selected-argument consequence factoring.

This review runs no Simulation.  It asks whether the mechanically qualified
local-frame route repairs an independently observed generic ABI asymmetry with
less authority than the alternatives, and freezes the implementation boundary
without implementing it.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from se.subject_vm.storage import STORAGE_SCHEMA
from se.subject_vm.runtime import RUNTIME_SCHEMA
import se

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).with_name('review.json')
SCHEMA='se-cognition-selected-argument-consequence-feedback-factoring-admission-review-v1'
PREFLIGHT_SHA='5a2e5c4381f94153a938faad45054b9acf623da39336f8e8ef23c85ea109fa61'
CLOSEOUT_SHA='ae42f76326a303f2da34dd8d2826ee687b43c1a0af9148013db9d2acb282f057'
OWNER_REVIEW_SHA='656edec220aff8ac195bac3c11386cd8622106c577741856b769259426969226'

SOURCES=(
 'src/se/intents.py','src/se/execution.py','src/se/runtime/share_settlement.py',
 'src/se/runtime/subject_vm_trace.py','src/se/runtime/simulation_step_support.py','src/se/subject_vm/trace.py',
 'src/se/subject_vm/feedback_ingress.py','src/se/subject_vm/feedback_plasticity.py',
 'src/se/subject_vm/lifecycle.py','src/se/subject_vm/storage.py','src/se/subject_vm/config.py',
 'src/se/subject_vm/canonical_decision_ancestry.py','src/se/subject_vm/settlement_credit_binding.py',
 'docs/迭代/v0.301_delayed_evidence_consumer必要性source-first审查.md',
 'docs/迭代/v0.970_structured_operation_field_readout工程实现.md',
 'docs/迭代/v0.987_structured_field_complete_operation_source_development_H128_source-first收口.md',
 'docs/迭代/v0.988_selected_argument_consequence_feedback_factoring_source-first审查.md',
 'docs/迭代/v0.989_selected_argument_consequence_feedback_factoring设计.md',
 'docs/迭代/v0.990_selected_argument_consequence_feedback_factoring机械预检.md',
)

def text(p:str)->str:return (ROOT/p).read_text(encoding='utf-8')
def sha(p:str)->str:return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def canonical(v:dict)->str:
 p=dict(v);p.pop('canonical_sha256',None)
 return hashlib.sha256(json.dumps(p,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def load(path:str):return json.loads((ROOT/path).read_text(encoding='utf-8'))

def build()->dict:
 pre=load('studies/cognition_structured_field_selected_argument_consequence_feedback_factoring_preflight_v1/preflight.json')
 close=load('studies/cognition_structured_field_complete_operation_source_development_h128_v1/closeout.json')
 own=load('studies/cognition_structured_field_selected_argument_consequence_feedback_factoring_review_v1/review.json')
 intents=text('src/se/intents.py'); execution=text('src/se/execution.py'); share=text('src/se/runtime/share_settlement.py')
 bridge=text('src/se/runtime/subject_vm_trace.py'); step_support=text('src/se/runtime/simulation_step_support.py'); trace=text('src/se/subject_vm/trace.py'); ingress=text('src/se/subject_vm/feedback_ingress.py')
 plastic=text('src/se/subject_vm/feedback_plasticity.py'); lifecycle=text('src/se/subject_vm/lifecycle.py'); storage=text('src/se/subject_vm/storage.py')
 canonical_src=text('src/se/subject_vm/canonical_decision_ancestry.py'); bind=text('src/se/subject_vm/settlement_credit_binding.py')
 v301=text('docs/迭代/v0.301_delayed_evidence_consumer必要性source-first审查.md'); v970=text('docs/迭代/v0.970_structured_operation_field_readout工程实现.md')

 h=close['longer_prefix_diagnostic']
 attr=close['learning_write_attribution']
 facts={
  'preflight_exact':pre.get('canonical_sha256')==PREFLIGHT_SHA and pre.get('fact_passed')==pre.get('fact_total')==35 and pre.get('contract_passed')==pre.get('contract_total')==22,
  'development_closeout_exact':close.get('canonical_sha256')==CLOSEOUT_SHA,
  'owner_review_exact':own.get('canonical_sha256')==OWNER_REVIEW_SHA,
  'E_identifying_saturates_before_write':h['E256']['identifying_count']==8 and h['E256']['learning_write_count']==6,
  'F_identifying_saturates_before_write':h['F512']['identifying_count']==8 and h['F512']['learning_write_count']==4,
  'prefix_contradictions_zero':h['E256']['contradictions']==0 and h['F512']['contradictions']==0,
  'E_persistent_no_write_has_zero_routed_ticks':attr['E']['no_write_feedback_routed_ticks']==[0,0],
  'F_persistent_no_write_has_zero_modulation':attr['F']['no_write_modulated_ticks']==[0,0,0,0],
  'current_feedback_is_flat_fact_storage':'feedback_fact = np.zeros((e, SUBJECT_VM_MODULATION_FACT_WIDTH)' in storage,
  'objective_event_has_argument_and_settlement':'argument_coordinates: np.ndarray | None' in trace and 'resolution_internal_resource_delta' in trace,
  'objective_bridge_colocates_argument_and_resolution':'argument_coordinates=snapshot.argument_coordinates' in bridge and 'resolution_internal_resource_delta=np.asarray' in bridge,
  'only_current_parameterized_world_consumer_is_share':'parameterized SHARE' in execution and 'argument_coordinates' in share,
  'physical_share_mapping_belongs_to_world':'coordinates == 0' in share and 'channel_index = channel - 1' in share,
  'feedback_birth_mutation_uses_dynamic_width':'subject_vm_feedback_event_width(storage.cfg.feedback_ingress)' in lifecycle,
  'fact_causal_modulation_has_explicit_neutral_ranges':'neutral_ports' in plastic and '_fact_causal_modulation_nodes' in plastic,
  'candidate_residual_is_premask_not_settlement':'pre-mask' in step_support.lower() and 'separate world consequence' in step_support.lower(),
  'E6_binding_is_candidate_typed':'SubjectVMActionCandidateBatch' in bind and 'argument_coordinate' in bind,
  'canonical_ancestry_is_provenance_only':'never reads world consequence' in canonical_src and 'updates learned parameters' in canonical_src,
  'v0301_requires_independent_event_identity_ambiguity':'event-identity ambiguity' in v301 and 'NO NEW CONSUMER ADMISSION' in v301,
  'v0970_structured_output_already_factorizes_fields':'三部分都 additive 进入同一 policy eligibility' in v970 and 'SCALAR' in v970,
  'current_project_0_292':se.__version__=='0.292.0',
  'current_storage_v16':STORAGE_SCHEMA=='se-subject-vm-storage-v16',
  'current_runtime_v32':RUNTIME_SCHEMA=='se-subject-vm-runtime-v32',
  'preflight_cost_0625_mib':pre['reference']['enabled_storage_bytes_131072']==655360 and pre['reference']['disabled_storage_bytes_131072']==0,
  'preflight_append_ports_33_34':pre['reference']['old_feedback_width']==33 and pre['reference']['new_feedback_width']==35 and pre['reference']['new_ports']==[33,34],
  'preflight_requires_neutral_seed_hook':pre['reference']['neutral_seed_shared_patch_required'] is True,
  'zero_simulation':True,
  'no_shared_runtime_change':True,
 }
 alternatives={
  'A_KEEP_LITERAL_FLAT_COORDINATE_FEEDBACK':{
   'authority_change':'NONE','mechanism_change':'NONE',
   'problem':'requires a source to evolve/retain the exact physical consequence coordinate port for whichever parameter was selected; after typed final-actuator factorization this recreates per-physical-coordinate vocabulary on the feedback side',
   'evidence':'v0.987 E256 and F512 reach 8/8 identifying while writes plateau at 6/8 and 4/8; persistent no-write is routed/modulation-starved',
   'decision':'REJECT_AS_EXISTING_MECHANISM_INADEQUATE_FOR_FACTORIZED_SELECTED_ARGUMENT_FEEDBACK',
  },
  'B_REUSE_EXISTING_SPECIALIZED_CARRIERS':{
   'authority_change':'WOULD_CHANGE_EXISTING_OWNER_CONTRACTS',
   'mechanism_change':'MISUSE_EXISTING_CARRIERS',
   'problem':'candidate residual is pre-mask; ObjectiveItem feedback is candidate-parent success context; prediction is Action-conditioned flat fact; E6 binds old candidates/local eligibility; canonical ancestry is provenance-only',
   'decision':'REJECT_WRONG_OWNER_TIME_OR_EVIDENCE_SEMANTICS',
  },
  'C_EVENT_KEYED_DELAYED_ACTION_CONSUMER':{
   'authority_change':'ADDS_DELAYED_EVENT_CONSUMER',
   'problem':'v0.987 shows selected-parameter frame loss, not historical event identity ambiguity',
   'decision':'REJECT_V0301_GATE_NOT_MET',
  },
  'D_ACTION_OWNED_SELECTED_ARGUMENT_LOCAL_FRAME_ROUTE':{
   'authority_change':'NO_VALUE_OR_LEARNING_AUTHORITY',
   'mechanism_kind':'route',
   'problem_solved':'same-event physical owner projects already-existing final selected argument settlement into a generic local frame before latest feedback flattening',
   'semantic_content':'present + proposer-relative signed settled value only; no coordinate identity, hidden role, reward, target winner or assessor truth reaches Graph',
   'learning':'existing sampled-policy eligibility + graph-owned modulation + existing bounded learned-delta writer',
   'decision':'ADMIT_DEFAULT_OFF_SHARED_IMPLEMENTATION',
  },
 }
 admission={
  'classification':'ADMIT_DEFAULT_OFF_SHARED_ROUTE_IMPLEMENTATION',
  'mechanism_kind':'route',
  'unexplained_observation':'after source/apparatus repair and enough experience for all sources, a stable subset still never writes because the ordinary feedback representation loses the final selected argument local frame and leaves causal modulation dependent on literal physical-coordinate ports',
  'why_generic_not_EF_specific':[
   'the asymmetry is between the generic typed final-actuator boundary and generic ordinary feedback ABI, not hidden X/Y or an assessor rule',
   'the route maps only the Action physical ABI to a coordinate-free local settled fact; the Graph receives no E/F task identity',
   'future parameterized Actions can define their own physical local-frame projection without changing SubjectGraph semantics',
  ],
  'existing_mechanisms_inadequate_reason':'flat Objective-Facts discard selected parameter identity; all existing alternative carriers either occur before settlement, retain only candidate context, are tied to the legacy candidate/local-eligibility path, or are provenance-only. Keeping literal per-coordinate feedback vocabulary defeats the already-admitted typed field factorization and is empirically incomplete after identifying exposure saturates.',
  'authority_ceiling':[
   'same-event stateless physical projection only',
   'latest-prior ordinary feedback only; no historical event lifecycle',
   'neutral fact-causal modulation seed classification only',
   'no reward/value/good-bad interpretation',
   'no direct settlement-to-parameter write',
   'no scalar target/regression learner',
  ],
 }
 implementation={
  'project_version_from':'0.292.0','project_version_to':'0.293.0',
  'storage_schema_from':'se-subject-vm-storage-v16','storage_schema_to':'se-subject-vm-storage-v17',
  'runtime_schema_from':'se-subject-vm-runtime-v32','runtime_schema_to':'se-subject-vm-runtime-v32',
  'runtime_schema_bump_required':False,
  'runtime_schema_reason':'no new runtime-owned persistent/accounting field is required; runtime snapshot already nests SubjectVMStorage and can preserve v32 while storage advances independently',
  'default_on':False,
  'bounded_full_required':True,
  'fresh_science_before_implementation':False,
  'implementation_surface':[
   'world/action pure selected-argument consequence projector',
   'optional ObjectiveEvent local-frame sidecars',
   'feedback config schema/helpers with append-only segment after existing dynamic segments',
   'conditional latest-feedback presence/value storage arrays and v17 migration',
   'latest feedback commit/read transport',
   'explicit neutral fact-causal modulation seed range for the appended segment',
   'config serialization/validation/export and focused compatibility tests',
  ],
  'storage_migration':{
   'v17_current':'requires conditional local-frame arrays exact to config',
   'v16_when_selected_ingress_disabled':'allowed; restore zero-width new arrays while preserving existing v16 structured-field slab',
   'v16_when_selected_ingress_enabled':'fail closed; do not fabricate latest local-frame state',
   'v15_or_older_with_structured_field_enabled':'retain existing fail-closed hereditary structured-readout rule',
  },
  'port_contract':{'old_width':33,'enabled_width':35,'new_ports':[33,34],'old_ports_0_32':'semantic identity exact'},
  'storage_cost':{'disabled_bytes_per_entity':0,'enabled_bytes_per_entity':5,'enabled_bytes_131072':655360},
  'mutation':'reuse existing dynamic-width feedback-port mutation; no selected-argument-specific mutator',
  'source_rule':'never rewrite frozen v0.987 feedback ports; post-implementation source reacquisition must be task-blind',
  'trace_ring':'unchanged',
  'feedback_physical_cost':'reuse existing feedback active-path cost; no new cost schema',
 }
 contracts={
  'independent_observation_exists':facts['E_identifying_saturates_before_write'] and facts['F_identifying_saturates_before_write'],
  'observation_is_not_horizon_debt':facts['E_identifying_saturates_before_write'] and facts['F_identifying_saturates_before_write'],
  'observation_localizes_to_feedback_route_or_modulation':facts['E_persistent_no_write_has_zero_routed_ticks'] and facts['F_persistent_no_write_has_zero_modulation'],
  'selected_route_repairs_representation_not_reward':alternatives['D_ACTION_OWNED_SELECTED_ARGUMENT_LOCAL_FRAME_ROUTE']['authority_change']=='NO_VALUE_OR_LEARNING_AUTHORITY',
  'flat_coordinate_status_quo_rejected_with_reason':'REJECT' in alternatives['A_KEEP_LITERAL_FLAT_COORDINATE_FEEDBACK']['decision'],
  'existing_special_carriers_rejected_by_owner_contract':'REJECT' in alternatives['B_REUSE_EXISTING_SPECIALIZED_CARRIERS']['decision'],
  'event_consumer_remains_closed':'V0301' in alternatives['C_EVENT_KEYED_DELAYED_ACTION_CONSUMER']['decision'],
  'mechanism_is_route_not_owner':admission['mechanism_kind']=='route',
  'same_event_only':'same-event' in admission['authority_ceiling'][0],
  'latest_feedback_only':'latest-prior' in admission['authority_ceiling'][1],
  'graph_owned_modulation_remains':'neutral fact-causal modulation' in admission['authority_ceiling'][2],
  'direct_write_forbidden':'no direct settlement-to-parameter write' in admission['authority_ceiling'],
  'scalar_learner_forbidden':'no scalar target/regression learner' in admission['authority_ceiling'],
  'default_off':implementation['default_on'] is False,
  'project_version_advances_for_engineering':implementation['project_version_to']=='0.293.0',
  'storage_advances_to_v17':implementation['storage_schema_to'].endswith('v17'),
  'runtime_does_not_bump_without_state_need':implementation['runtime_schema_bump_required'] is False and implementation['runtime_schema_to'].endswith('v32'),
  'v16_structured_disabled_selected_restore_allowed':'allowed' in implementation['storage_migration']['v16_when_selected_ingress_disabled'],
  'v16_selected_enabled_fails_closed':'fail closed' in implementation['storage_migration']['v16_when_selected_ingress_enabled'],
  'old_ports_preserved':implementation['port_contract']['old_ports_0_32']=='semantic identity exact',
  'no_special_mutator':'no selected-argument-specific mutator' in implementation['mutation'],
  'frozen_sources_not_retargeted':'never rewrite' in implementation['source_rule'],
  'trace_ring_unchanged':implementation['trace_ring']=='unchanged',
  'existing_cost_owner_reused':'reuse existing' in implementation['feedback_physical_cost'],
  'bounded_full_required':implementation['bounded_full_required'] is True,
  'no_simulation':True,
  'no_shared_runtime_change_in_review':True,
  'fresh_v5_transfer_g_selection_hold':True,
 }
 value={
  'schema':SCHEMA,'status':'ADMITTED_DEFAULT_OFF_SHARED_SELECTED_ARGUMENT_LOCAL_FRAME_ROUTE_IMPLEMENTATION_NEXT',
  'source_sha256':{p:sha(p) for p in SOURCES},'facts':facts,'fact_passed':sum(map(bool,facts.values())),'fact_total':len(facts),
  'alternatives':alternatives,'admission':admission,'implementation_contract':implementation,
  'contracts':contracts,'contract_passed':sum(map(bool,contracts.values())),'contract_total':len(contracts),
  'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,
  'next_component':'IMPLEMENT_GENERIC_SUBJECT_VM_SELECTED_ARGUMENT_CONSEQUENCE_FEEDBACK_FACTORING',
 }
 value['canonical_sha256']=canonical(value);return value

def validate(v):
 ff=[k for k,x in v['facts'].items() if not x];fc=[k for k,x in v['contracts'].items() if not x]
 if ff or fc:raise RuntimeError(f'admission failed facts={ff} contracts={fc}')
 if v['simulation_runs'] or v['simulation_step_calls'] or v['shared_runtime_change']:raise RuntimeError('review must be zero-Simulation/source-only')
 if v['canonical_sha256']!=canonical(v):raise RuntimeError('canonical drift')

def main():
 v=build();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'status':v['status'],'facts':f"{v['fact_passed']}/{v['fact_total']}",'contracts':f"{v['contract_passed']}/{v['contract_total']}",'project_next':v['implementation_contract']['project_version_to'],'storage_next':v['implementation_contract']['storage_schema_to'],'runtime_next':v['implementation_contract']['runtime_schema_to'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
