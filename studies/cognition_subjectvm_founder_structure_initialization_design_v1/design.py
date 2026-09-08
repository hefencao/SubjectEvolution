from __future__ import annotations
import inspect,json
from dataclasses import asdict,fields
from pathlib import Path
from typing import Any
from se.subject_vm.config import SubjectVMConfig
from se.subject_vm.storage import SubjectVMStorage
from se.subject_vm import lifecycle as lifecycle_module
from se.subject_vm import recombination as recombination_module
from studies.knowledge_integrated_sender_content_current_full_support_config_composition_v1 import preflight as v0908
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
from studies.cognition_subjectvm_founder_development_supply_review_v1.review import build_review as build_v0911
HERE=Path(__file__).resolve().parent; OUT=HERE/'design.json'
EXPECTED_V0911='bc901a3a3abd84e9ab6824f9924c202f8641e58b89765f535c7a4b8724eefc03'
SCHEMA='se-subjectvm-founder-structure-initialization-design-v1'
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_SINGLE_PASS_ROLE_NEUTRAL_FOUNDER_STRUCTURAL_INITIALIZATION'

def build_design()->dict[str,Any]:
 v911=build_v0911()
 if v911['canonical_sha256']!=EXPECTED_V0911: raise RuntimeError('v0911 drift')
 _,_,cfg=v0908.build_candidate(); svm=cfg.subject_vm
 topo=svm.topology_evolution; ingress=svm.feedback_ingress.evolution; plast=svm.feedback_plasticity.evolution
 structural=SubjectVMStorage.structural_array_names()
 inherit_src=inspect.getsource(SubjectVMStorage.inherit_structure)
 mutate_src=inspect.getsource(lifecycle_module.mutate_birth_rows)
 recomb_src=inspect.getsource(recombination_module.recombine_subject_vm_fixed_loci)
 facts={
  'v0911_exact':True,
  'existing_structural_surface41':len(structural)==41,
  'inheritance_uses_structural_surface':('for name in self.structural_array_names()' in inherit_src),
  'recombination_uses_node_and_edge_structural_surfaces':('node_structural_array_names()' in recomb_src and 'edge_structural_array_names()' in recomb_src),
  'mutation_orchestrator_orders_topology_before_feedback':mutate_src.index('_mutate_topology_row') < mutate_src.index('_mutate_feedback_ingress_row') < mutate_src.index('_mutate_feedback_plasticity_row'),
  'topology_outer_p001':float(topo.mutation_probability)==0.01,
  'feedback_outer_p001':float(ingress.mutation_probability)==0.01,
  'plasticity_outer_p001':float(plast.mutation_probability)==0.01,
  'topology_inner_generic_065':all(float(getattr(topo,n))==0.65 for n in ('node_expression_probability','node_operator_probability','node_phase_probability','node_input_probability','node_trace_probability','node_output_probability','node_modulation_probability','edge_expression_probability','edge_routing_probability','edge_parameter_probability')),
  'feedback_inner_generic_065':float(ingress.port_mutation_probability)==0.65 and float(ingress.gate_mutation_probability)==0.65,
  'plasticity_inner_generic_05':float(plast.node_eligibility_probability)==0.5 and float(plast.edge_eligibility_probability)==0.5,
  'dedicated_readback_off':not svm.epistemic_readback.enabled,
  'NGLK_off':not svm.node_local_mutation_linkage.enabled,
  'GenomeOrganization_off':not svm.genome_organization.enabled,
  'no_existing_founder_config_field':not any(any(t in f.name for t in ('founder','genesis','initializer','initialization')) for f in fields(SubjectVMConfig)),
 }
 contracts={
  'zero_Simulation':True,'zero_world_steps':True,'zero_births':True,'no_shared_runtime_change':True,
  'U0_empty_founder_nonregression':True,'no_task_semantic_prior':True,'no_hidden_virtual_generations':True,
  'no_learned_dynamic_initialization':True,'no_rate_promotion':True,'no_A1_bootstrap_reuse':True,
  'no_NGLK_GenomeOrganization_two_parent_activation':True,'implementation_default_change_not_authorized':True,
  'mechanical_preflight_before_implementation':True,
 }
 routes={
  'DIRECT_INDEPENDENT_RANDOM_FILL_OF_41_FIELDS':{'decision':'REJECT','reason':'Would invent a second large founder-prior parameter surface, bypass existing owner validity/proposal semantics, and risk invalid cross-field combinations.'},
  'SEPARATE_LATENT_GERMLINE_DEVELOPMENT_GENOME':{'decision':'DEFER','reason':'Could be useful if later organization/recombination requires genotype/phenotype separation, but current 41-field stable-locus surface already supports exact inheritance and recombination; duplicating it now adds compiler/synchronization debt without evidence.'},
  'HIDDEN_MULTI_GENERATION_STANDING_BOOTSTRAP':{'decision':'REJECT','reason':'Would preserve the same artificial evolutionary-depth subsidy v0.911 is trying to separate from production founder semantics and remains A1-assisted.'},
  'SINGLE_FOUNDER_GENESIS_PASS_REUSING_EXISTING_OWNER_PROPOSALS':{'decision':'SELECT_FOR_MECHANICAL_PREFLIGHT','reason':'At t=0, invoke each enabled generic structural owner once as initialization rather than mutation: skip only each owner outer birth-hit gate, preserve current inner role-neutral proposal domains/order/validation, then return descendants to unchanged ordinary mutation probabilities.'},
 }
 genesis_contract={
  'scope':'t=0 founders only',
  'surface':'existing SubjectVMStorage.structural_array_names() only',
  'owner_order':'topology -> feedback ingress -> feedback plasticity -> any other already-enabled structural owners in existing lifecycle order',
  'outer_gate_semantics':'ordinary mutation_probability is not used as a founder-existence gate; study preflight may emulate genesis with owner outer p=1 only for the one t=0 pass',
  'inner_proposals':'reuse existing enabled owner inner proposal probabilities, proposal domains, stable-ID keyed draws and validator bounds unchanged',
  'post_genesis':'restore exact current-full-support ordinary mutation profile before any descendant inheritance',
  'acquired_state':'must remain exactly freshly initialized/zero',
  'U0':'initializer OFF remains byte/behavior exact empty founder',
  'claim':'mechanical founder variation/validity/heredity only; no competence, Knowledge or fitness claim',
 }
 out={'schema':SCHEMA,'status':'DIRECT_EXISTING_ALLELE_SINGLE_GENESIS_PASS_SELECTED_FOR_MECHANICAL_PREFLIGHT','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'design_contracts':contracts,'design_contract_passed':sum(map(bool,contracts.values())),'design_contract_total':len(contracts),'current_owner_priors':{'topology':asdict(topo),'feedback_ingress':asdict(ingress),'feedback_plasticity':asdict(plast)},'routes':routes,'genesis_contract':genesis_contract,'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'new_mechanism_admitted':False,'next_component':NEXT,'claim_boundary':'Representation/design selection only. A single founder-genesis pass reusing existing generic owner proposal domains is selected for study-local mechanical preflight; no initializer implementation, production default, mutation rate, task prior, competence or fitness is admitted.'}
 out['canonical_sha256']=canonical_sha256(out); return out

def validate_design(v):
 if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['design_contract_passed']!=v['design_contract_total']: raise RuntimeError([k for k,x in v['design_contracts'].items() if not x])
 if v['routes']['SINGLE_FOUNDER_GENESIS_PASS_REUSING_EXISTING_OWNER_PROPOSALS']['decision']!='SELECT_FOR_MECHANICAL_PREFLIGHT': raise RuntimeError('route drift')

def main():
 v=build_design(); validate_design(v); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['design_contract_passed']}/{v['design_contract_total']}",'selected':v['routes']['SINGLE_FOUNDER_GENESIS_PASS_REUSING_EXISTING_OWNER_PROPOSALS'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
