from __future__ import annotations
import hashlib,inspect,json
from pathlib import Path
from typing import Any
from se.subject_vm.storage import SubjectVMStorage
from se.subject_vm import lifecycle as lifecycle_module
from studies.knowledge_epistemic_readback_activation_composition_preflight_v1.preflight import compose_f1_epistemic
from se.experiments import catalytic_feedback_network_incubation_f1 as f1
PROJECT=Path(__file__).resolve().parents[2];HERE=Path(__file__).resolve().parent
ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/knowledge_epistemic_readback_natural_runtime_request_attribution_panel_v1')
ASSESS=PROJECT/'studies/knowledge_epistemic_readback_natural_runtime_request_attribution_panel_v1_assessment/assessment.json'
V0640=PROJECT/'docs/迭代/v0.640_post_86d_dedicated_epistemic_query_readback工程实现.md'
V0456=PROJECT/'docs/迭代/v0.456_generic_node_local_birth_mutation_host_linkage工程实现.md'
CLASSIFICATION='FIRST_JOINT_NEWBORN_ASSAY_MEASURES_DE_NOVO_READBACK_PLACEMENT_INHERITED_COADAPTATION_UNTESTED_ARCHITECTURE_INTERVENTION_PREMATURE'
NEXT_COMPONENT='PREFLIGHT_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_INHERITED_LINEAGE_MATURATION_OBSERVER'
def canon(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def build_review()->dict[str,Any]:
 assess=json.loads(ASSESS.read_text());source_raw=[]
 for d in sorted(ROOT.glob('source_*')):
  raw=json.loads((d/'raw.json').read_text())
  if raw['source_available']:
   phase=int(raw['source_birth_phase_step']);birth=next(x for x in raw['source_search_records'] if int(x['phase_step'])==phase);source_raw.append((raw,birth))
 cfg=compose_f1_epistemic(outer_mutation_probability=float(f1.Parameters().ecological_topology_mutation_probability)).subject_vm
 readback_src=inspect.getsource(lifecycle_module._mutate_epistemic_readback_row)
 inherit_src=inspect.getsource(SubjectVMStorage.inherit_structure)
 v640=V0640.read_text();v456=V0456.read_text()
 facts={
 'v0671_valid':assess['validity_passed']==assess['validity_total']==12,
 'fresh653_complete_sources_5':len(source_raw)==5,
 'all_source_births_have_readback_mutation_delta_1':all(int(b['readback_accounting_delta']['mutated_births'])==1 for _r,b in source_raw),
 'all_source_births_have_query_port_mutation':all(int(b['readback_accounting_delta']['port_mutations'])==1 for _r,b in source_raw),
 'all_source_births_have_request_gate_mutation':all(int(b['readback_accounting_delta']['request_gate_mutations'])==1 for _r,b in source_raw),
 'all_sources_have_exactly_one_cumulative_readback_mutated_birth':all(int(r['readback_birth_accounting']['mutated_births'])==1 for r,_b in source_raw),
 'therefore_no_prior_readback_mutation_in_at_risk_history':all(int(r['readback_birth_accounting']['mutated_births'])==int(b['readback_accounting_delta']['mutated_births']) for r,b in source_raw),
 'source_is_selected_immediately_after_completed_birth_step':all(int(r['source_birth_phase_step'])==int(b['phase_step']) for r,b in source_raw),
 'functional_followup_tracks_same_source_not_descendants':all(len(r['focus_records'])==6 and r['functional_censor']['functional_complete'] for r,_b in source_raw),
 'readback_fields_are_whole_node_structural_alleles':'node_epistemic_query_port' in v640 and 'whole-node structural allele' in v640,
 'whole_node_inheritance_is_existing_owner':'for name in self.structural_array_names()' in inherit_src,
 'specialized_readback_mutator_does_not_accept_linked_host':'linked_node_host' not in inspect.signature(lifecycle_module._mutate_epistemic_readback_row).parameters,
 'v0640_explicitly_rejects_readback_nglk_coupling':'specialized readback mutation owner不消费generic NGLK `linked_node_host`' in v640,
 'v0456_nglk_excludes_specialized_projection_owners':'recall / signal / target specialized projection owner' in v456,
 'f1_nglk_enabled':cfg.node_local_mutation_linkage.enabled is True,
 'f1_genome_organization_disabled':cfg.genome_organization.enabled is False,
 'readback_host_is_independent_random_expressed_node_when_no_active_query':'active[0]' in readback_src and '_draw(seed, 2, namespace=ns)' in readback_src,
 }
 contracts={
 'do_not_claim_new_linkage_mechanism_required_from_fresh653':True,
 'do_not_attach_readback_to_nglk_without_separate_general_admission':True,
 'do_not_add_readback_specific_semantic_binder':True,
 'do_not_redefine_source_as_already_driven_host':True,
 'do_not_raise_readback_mutation_rate':True,
 'do_not_lower_request_threshold':True,
 'do_not_extend_three_step_same_newborn_followup':True,
 'preserve_whole_node_readback_heredity':True,
 'distinguish_de_novo_placement_from_cross_generation_coadaptation':True,
 'next_assay_must_follow_inherited_readback_structure_across_descendant_births':True,
 'next_assay_records_readback_allele_persistence_and_host_identity':True,
 'next_assay_records_generic_node_local_mutations_on_same_readback_host':True,
 'next_assay_records_host_drive_reachability_and_actual_activation':True,
 'next_assay_uses_fixed_bounded_generation_or_birth_budget_not_run_until_positive':True,
 'next_assay_does_not_use_fitness_probe_or_request_outcome_to_choose_lineage':True,
 'development_mechanical_preflight_before_new_fresh_identity':True,
 'genome_organization_enablement_not_yet_authorized':True,
 'knowledge_utility_selection_v7_remain_hold':True,
 }
 result={'schema':'se-readback-host-drive-coexpression-architecture-review-v1','source_facts':facts,'source_fact_passed':sum(bool(v) for v in facts.values()),'source_fact_total':len(facts),'review_contracts':contracts,'review_contract_passed':sum(bool(v) for v in contracts.values()),'review_contract_total':len(contracts),'fresh653_source_birth_summary':[{'panel':r['panel'],'seed':int(r['seed']),'source_birth_phase_step':int(r['source_birth_phase_step']),'births_at_risk':int(r['ordinary_birth_opportunities']),'source_birth_readback_delta':b['readback_accounting_delta'],'cumulative_readback_accounting':r['readback_birth_accounting']} for r,b in source_raw],'architecture_options':{
 'A_direct_nglk_coupling':'REJECT_EXISTING_AUTHORITY_AND_INSUFFICIENT_EVIDENCE',
 'B_driven_source_filter':'REJECT_MEASUREMENT_SELECTION_NOT_CAPABILITY',
 'C_raise_rate_or_followup':'REJECT_POST_HOC_SCALE_RESCUE',
 'D_enable_genome_organization_now':'DEFER_UNTESTED_NEED',
 'E_inherited_lineage_maturation_assay':'SELECT_LOWEST_DEBT_IDENTIFIABILITY_NEXT'},
 'interpretation':{'fresh653_estimand':'All five observed sources are de novo readback-mutant newborns with no earlier readback mutation in their at-risk histories. Immediate same-newborn zero drive therefore does not identify failure of inherited whole-node coadaptation.','current_architecture':'Readback alleles already inherit as whole-node structure; specialized mutation-host independence from NGLK is accepted and intentional. Existing architecture must first be given an assay that allows inherited descendants and later generic structural mutations to act.','next_question':'Can a role-neutral readback allele persist across descendant births and acquire or retain ordinary graph drive at the same host under existing heredity/mutation machinery, before any new linkage owner is admitted?'},'classification':CLASSIFICATION,'next_component':NEXT_COMPONENT,'fresh_scientific_runs':0,'shared_runtime_change':False,'runtime_request_qualification':False,'knowledge_utility_qualification':False,'selection_qualification':False,'V7_authorized':False}
 result['canonical_sha256']=canon(result);return result
def main():
 r=build_review();(HERE/'review.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:r[k] for k in ('source_fact_passed','source_fact_total','review_contract_passed','review_contract_total','architecture_options','classification','next_component','canonical_sha256')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
