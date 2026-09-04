from __future__ import annotations
import hashlib,importlib.util,json,sys
from dataclasses import replace
from pathlib import Path
from typing import Any
PROJECT=Path(__file__).resolve().parents[2];STUDY=Path(__file__).resolve().parent
R422=PROJECT/'studies/cognition_entity_targeted_movement_target_reference_binding_currentness_diagnostic_v1/run_panel.py'
T422=PROJECT/'studies/cognition_entity_targeted_movement_target_reference_binding_currentness_diagnostic_v1/target.json'
A422=Path('/home/unkloser/projects/SubjectEvolution-results/cognition_entity_targeted_movement_target_reference_binding_currentness_diagnostic_v1/assessment.json')
SCHEMA='se-cognition-entity-targeted-movement-basis-invariant-world-diagnostic-design-review-v1'
def csha(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def _load_runner():
 spec=importlib.util.spec_from_file_location('v585_r422_static',R422);m=importlib.util.module_from_spec(spec);sys.modules['v585_r422_static']=m;assert spec and spec.loader;spec.loader.exec_module(m);return m
def _flat(x,p=''):
 if hasattr(x,'__dataclass_fields__'):
  out={}
  for k in x.__dataclass_fields__:out.update(_flat(getattr(x,k),f'{p}.{k}' if p else k))
  return out
 return {p:repr(x)}
def build_review()->dict[str,Any]:
 from se.subject_vm.profiles import unified_subject_vm_capability_config
 from se.experiments.catalytic_feedback_network_incubation_f1 import Parameters,_subject_vm_config
 from se.subject_vm import SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,validate_subject_vm_config
 from se.subject_vm.ports import subject_vm_input_port_names
 m=_load_runner();base=m.build_config(5850003,ticks=8);modern=unified_subject_vm_capability_config()
 def top(profile):
  f=_subject_vm_config(Parameters(),plasticity_enabled=True,mutation_profile=profile)
  t=replace(f.topology_evolution,node_input_address_mutation_schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,node_input_disable_probability=0.0,node_input_presence_probability=0.65)
  return t,f.node_local_mutation_linkage,f
 et,nl,ef1=top('ecological');st,_,sf1=top('standing')
 ecological=replace(modern,topology_evolution=et,node_local_mutation_linkage=nl);standing=replace(modern,topology_evolution=st,node_local_mutation_linkage=nl);validate_subject_vm_config(ecological);validate_subject_vm_config(standing)
 candidate=replace(base,subject_vm=ecological);a=_flat(base);b=_flat(candidate);diff={k:[a.get(k),b.get(k)] for k in sorted(set(a)|set(b)) if a.get(k)!=b.get(k)}
 old=json.loads(T422.read_text());oldass=json.loads(A422.read_text())
 cut=(PROJECT/'studies/cognition_entity_targeted_movement_common_prehistory_causal_panel_v1/cut.py').read_text();intents=(PROJECT/'src/se/intents.py').read_text()
 old_cut_optional_defect='targets = np.asarray(ordinary.target_entity_id, dtype=np.uint64)' in cut and 'target_entity_id: np.ndarray | None = None' in intents
 body={'schema':SCHEMA,'evidence_class':'SOURCE_FIRST_WORLD_DIAGNOSTIC_DESIGN_REVIEW','fresh_scientific_runs':0,'shared_runtime_change':False,
 'development_mechanical_smoke':{'simulation_instances':2,'attempted_step_calls':4,'completed_step_calls':3,'fresh_identity_used':False,'first_smoke_old58_minimal_graft_failed_on_old_bearing_observer_none_target':True,'second_smoke_current462_minimal_profile_completed':True,'second_smoke_recorder_alignment_all_zero':True},
 'minimal_current_profile':{'input_width':len(subject_vm_input_port_names(ecological.activation)),'trace_width':ecological.trace.token_width,'full_config_diff_from_fresh422_count':len(diff),'outside_subject_vm_diff_count':sum(not k.startswith('subject_vm.') for k in diff),'diff':diff,'standing_owner_probability':standing.topology_evolution.mutation_probability,'ecological_owner_probability':ecological.topology_evolution.mutation_probability,'input_address_schema':ecological.topology_evolution.node_input_address_mutation_schema,'input_presence_probability':ecological.topology_evolution.node_input_presence_probability,'node_trace_probability':ecological.topology_evolution.node_trace_probability,'nglk_enabled':ecological.node_local_mutation_linkage.enabled,'wholesale_f1_feedback_ingress_evolution_imported':ecological.feedback_ingress.evolution!=modern.feedback_ingress.evolution,'wholesale_f1_plasticity_evolution_imported':ecological.feedback_plasticity.evolution!=modern.feedback_plasticity.evolution},
 'standing_entry':{'role':'outcome-free initial structural variation only','generations':3,'uses_production_role_free_bootstrap':True,'temporary_runtime_uses_same_unified_capability_as_world':True,'temporary_runtime_uses_standing_topology_only':True,'copy_only_structural_arrays_to_physical_founders':True,'dynamic_state_remains_fresh':True},
 'world_contract':{'arm_count':1,'recording_only_capability_diagnostic':True,'causal_comparison_to_fresh422':False,'historical422_descriptive_only':True,'world_steps_per_source':old['exposure_window_steps'],'reuse_world_movement_reproduction_natal_information_semantics':True,'topology_physical_cost_enabled':True,'world_birth_topology_owner_probability':0.01,'bearing_expression_restored_to_ordinary_direction':True,'movement_effect_or_fitness_primary':False},
 'primary_estimand':{'reuse_fresh422_breadth_rule_exact':old['breadth_factor_rule'],'reuse_fresh422_breadth_scope_exact':old['breadth_factor_scope'],'breadth_metrics':old['breadth_metrics'],'currentness_metrics':old['currentness_metrics'],'historical422_breadth_classification_descriptive_only':oldass['breadth_classification'],'historical422_support_descriptive_only':oldass['breadth_factor_source_support'],'no_improvement_threshold_vs422':True,'dominant_bottleneck_diagnostic_not_pass_fail':True},
 'basis_invariant_sidecar':{'prospective':True,'timing':'after fixed 1024-step world window','sampling':'up to 24 final-alive subjects per source ranked by sha256(source_seed|stable_entity_id); all if fewer','conditioned_on_request_motif_or_fitness':False,'snapshot':'all structural arrays plus owner identity','replay':'fresh-zero dynamic state, four external observed-current impulses, eight ticks, full24 trace trajectory','causal_carrier_shape':[4,192],'support':'rank>=1','rank_reported':True,'literal_diagonal_matching_used':False,'scientific_role':'substrate-availability sidecar; cannot redefine movement breadth/currentness primary'},
 'observer_compatibility':{'fresh422_target_reference_recorder_reused':True,'fresh422_recorder_current462_smoke_alignment_exact':True,'old_bearing_cut_has_optional_target_observer_defect':old_cut_optional_defect,'shared_mediator_defect_supported':False,'study_local_fail_closed_bearing_observer_repair_required':True,'repair_must_match_old_cut_when_target_array_present':True,'repair_must_treat_none_target_as_zero_for_changed-record-only_logging':True},
 'decision':{'one_arm_recording_only_selected':True,'two_arm_world_causal_panel_rejected_as_not_required_for_current_diagnostic_question':True,'fresh_execution_authorized':False,'mechanical_world_entry_preflight_next':True,'selection_qualification':False,'V7_authorized':False,'next_p0':'PREFLIGHT_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_BASIS_INVARIANT_EVOLVED_TOPOLOGY_WORLD_DIAGNOSTIC_PIPELINE'},
 'classification':'CURRENT_UNIFIED_STANDING_ECOLOGICAL_WORLD_DIAGNOSTIC_ONE_ARM_DESIGN_ADMITTED_OLD_BEARING_OBSERVER_COMPATIBILITY_PREFLIGHT_REQUIRED'}
 if body['minimal_current_profile']['input_width']!=462 or body['minimal_current_profile']['outside_subject_vm_diff_count']!=0:raise RuntimeError('minimal profile drift')
 if body['minimal_current_profile']['wholesale_f1_feedback_ingress_evolution_imported'] or body['minimal_current_profile']['wholesale_f1_plasticity_evolution_imported']:raise RuntimeError('wholesale F1 owner leaked')
 body['canonical_sha256']=csha(body);return body
def main():
 v=build_review();(STUDY/'review.json').write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'canonical_sha256':v['canonical_sha256'],'classification':v['classification'],'config_diff':v['minimal_current_profile']['full_config_diff_from_fresh422_count'],'input_width':v['minimal_current_profile']['input_width']}))
if __name__=='__main__':main()
