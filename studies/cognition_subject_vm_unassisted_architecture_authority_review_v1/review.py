from __future__ import annotations
import hashlib, json
from pathlib import Path

PROJECT=Path(__file__).resolve().parents[2]
STUDY=Path(__file__).resolve().parent
SCHEMA='se-cognition-subject-vm-unassisted-architecture-authority-review-v1'
CLASSIFICATION='EXISTING_EMPTY_FOUNDER_MORPHOLOGY_AND_WHOLE_LOCUS_HEREDITY_SUFFICIENT_FOR_RECOVERY_BASELINE_NEW_STRUCTURAL_GENE_NOT_ADMITTED_INTERNAL_COMPOSITIONAL_REPRESENTATION_BOUNDARY_NEXT'
SOURCES=(
 'src/se/subject_vm/storage.py',
 'src/se/subject_vm/recombination.py',
 'src/se/subject_vm/profiles.py',
 'src/se/experiments/subject_vm_topology_evolution_sg06a_source_health.py',
 'docs/迭代/v0.455_generic_structural_gene_linkage_recombination_evolvability设计审查.md',
 'docs/迭代/v0.465_production_f1_intervention_debt_substrate_gradient_scale_source-first审查.md',
 'docs/迭代/v0.550_current-observed_entity_targeted_move_social_unassisted_founder_topology_source-first审查.md',
 'docs/迭代/v0.551_current-observed_entity_targeted_move_social_unassisted_unified_topology_genesis机械预检.md',
 'docs/alignment/SUBJECT_GENOME_DEVELOPMENT_AUTHORITY.md',
 'docs/alignment/SUBJECT_GRAPH_OWNERSHIP_ARCHITECTURE_AUTHORITY.md',
)
def fsha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def csha(x:object)->str:return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def req(text:str,*xs:str):
 miss=[x for x in xs if x not in text]
 if miss: raise RuntimeError(f'authority/source drift: {miss}')

def build_review()->dict[str,object]:
 t={p:(PROJECT/p).read_text() for p in SOURCES}
 req(t[SOURCES[0]],'Heritable whole-node allele fields in stable locus order.','Heritable whole-edge allele fields in stable locus order.','Structural inheritance only. Dynamic state and eligibility reset.')
 req(t[SOURCES[1]],'two-parent SubjectVM recombination requires identical fixed-locus capacity','_copy_whole_locus_alleles','node_structural_array_names()','edge_structural_array_names()')
 req(t[SOURCES[3]],'zero-mutation arm must','exactly empty Subject Graph','node_expression_probability=field','node_output_probability=field','edge_expression_probability=field')
 req(t[SOURCES[4]],'已经在同一node形成的字段组合会被完整保留','缺口在组合形成，不在inheritance拆散')
 req(t[SOURCES[5]],'INTERVENTION DEBT IDENTIFIED','STUDY_ONLY_INITIALIZATION_DO_NOT_PROMOTE_TO_NATURAL_EVOLUTION','NGLK OFF')
 req(t[SOURCES[6]],'fixed carrier不能被偷渡成自然founder','SG-06A已经关闭generic clean-graph reachability','NGLK必须在unassisted genesis baseline中关闭')
 req(t[SOURCES[7]],'UNASSISTED_CURRENT_UNIFIED_TOPOLOGY_GENESIS_MECHANICALLY_QUALIFIED','current unified input width=`462`，trace width=`24`','NGLK=`OFF`')
 req(t[SOURCES[8]],'node allele必须整组继承，禁止逐field crossover','edge allele必须整组继承','不资格化variable-length genome、gene duplication或evolvable linkage')
 req(t[SOURCES[9]],'Unassisted baseline non-regression authority','A1 结果本身可以完全有效','不得静默覆盖 U0 authority')
 d:dict[str,object]={
  'schema':SCHEMA,'classification':CLASSIFICATION,
  'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'fresh_family_selected':False,
  'historical_authority_recovery':{
   'v0465_intervention_debt_review_already_existed':True,
   'v0550_unassisted_founder_boundary_already_existed':True,
   'v0551_current_unified_empty_founder_genesis_already_mechanically_qualified':True,
   'route_level_authority_propagation_failed_later':True,
  },
  'not_missing':[
   'GENERIC_EMPTY_FOUNDER_GRAPH_GENESIS_OWNER',
   'WHOLE_NODE_HEREDITARY_ALLELE',
   'WHOLE_EDGE_HEREDITARY_ALLELE',
   'FIXED_LOCUS_TWO_PARENT_RECOMBINATION_SUBSTRATE',
   'COMPONENT_SIGN_OBSERVABILITY',
  ],
  'existing_fixed_capacity_baseline':{
   'physical_node_capacity':16,'physical_edge_capacity':16,'founder_expressed_nodes':0,'founder_expressed_edges':0,
   'input_width':462,'trace_width':24,'NGLK':False,'fixed_scaffold':False,
   'generic_morphology_owner_available':True,'node_and_edge_expression_evolvable':True,'action_output_morphology_evolvable':True,
   'whole_node_inheritance':True,'whole_edge_inheritance':True,'variable_length_genome_required_now':False,
  },
  'refined_missing_capabilities':[
   {'priority':1,'id':'GRAPH_INTERNAL_COMPOSITIONAL_REPRESENTATION','reason':'Current route externalizes most cognition state into engineered intermediate ports and exact-positive token groups; the graph needs reusable latent binding/composition rather than more semantic coordinates.'},
   {'priority':2,'id':'STABLE_ORDINARY_ECOLOGICAL_SELECTION_GRADIENT_FOR_COMPOSITE_COGNITION','reason':'v0.465 already showed strong source/world sign instability; without a stable ordinary consequence gradient, more expressive morphology only enlarges neutral/deleterious search.'},
   {'priority':3,'id':'PRACTICAL_UNASSISTED_COMPOSITION_SEARCH_GEOMETRY','reason':'Only after U0 partial capabilities and a stable gradient coexist should coordinated mutation, NGLK, recombination, linkage or duplication be compared as evolvability treatments.'},
   {'priority':4,'id':'EXTERNAL_VALIDITY_NON_REGRESSION_GOVERNANCE','reason':'v0.465/v0.550/v0.551 boundaries were correct but later assisted diagnostics regained root-cause authority; this must be a durable architecture rule.'},
  ],
  'mechanism_dispositions':{
   'new_whole_node_gene':'REJECT_REDUNDANT_EXISTING_WHOLE_NODE_ALLELE',
   'variable_length_genome_or_gene_duplication':'DEFER_NOT_NEEDED_FOR_BASELINE_RECOVERY',
   'NGLK':'ASSISTED_EVOLVABILITY_TREATMENT_ONLY',
   'fixed8_scaffold':'SOURCE_HEALTH_OR_CAUSAL_CONTROL_ONLY',
   'schema_factorized_address_mutation':'OPTIONAL_EVOLVABILITY_TREATMENT_REPRESENTATION_PRIOR_EXPLICIT',
   'two_parent_fixed_locus_recombination':'EXISTING_OPTIONAL_SUBSTRATE_NOT_AUTOMATIC_BASELINE',
  },
  'decision':{
   'architecture_recovery_requires_shared_runtime_change':False,
   'reuse_v0551_U0_as_baseline_authority':True,
   'do_not_repeat_v0551_mechanical_genesis':True,
   'do_not_run_fresh':True,
   'next_p0':'REVIEW_GENERIC_SUBJECT_VM_INTERNAL_COMPOSITIONAL_REPRESENTATION_BOUNDARY_SOURCE_FIRST',
  },
  'source_identity':[{'path':p,'sha256':fsha(PROJECT/p)} for p in SOURCES],
 }
 d['canonical_sha256']=csha(d)
 return d

def main():
 d=build_review(); (STUDY/'review.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'classification':d['classification'],'canonical_sha256':d['canonical_sha256']}))
if __name__=='__main__':main()
