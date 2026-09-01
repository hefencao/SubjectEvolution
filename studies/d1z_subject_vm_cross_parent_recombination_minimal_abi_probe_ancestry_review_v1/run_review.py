from __future__ import annotations
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent/'review.json'

def canonical(v): return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def need(path,*tokens):
    text=(ROOT/path).read_text()
    for token in tokens:
        if token not in text: raise RuntimeError(f'{path}: missing {token!r}')
    return text

def build():
    birth=need('src/se/evolution/lifecycle.py','class BirthRequestPlan','parent_indices','parent_entity_ids','parent_subject_ids')
    storage=need('src/se/subject_vm/storage.py','self._node_id_template = np.arange(1, n + 1','self._edge_id_template = np.arange(1, m + 1','def inherit_structure(','def structural_array_names','def _validate_stage2_edges')
    lifecycle=need('src/se/subject_vm/lifecycle.py','def _identity_seed(','parent_entity_id','def _mutate_topology_row','neutralized_excess_nodes','neutralized_excess_edges')
    entity=need('src/se/runtime/state.py','self.lineage_id[slots] = self.lineage_id[parents]','self.genotype[parents, trait]','self.genotype[slots, trait]')
    subjects=need('src/se/subjects/graph.py','class SubjectEdgeType','GENE_LINEAGE','DESCENDS_FROM','def register_bodies')
    authority=need('docs/alignment/SUBJECT_GENOME_DEVELOPMENT_AUTHORITY.md','NodeGene','EdgeGene','stable structural identity','inheritance / mutation / recombination','developmental graph decode','当前生产机制仍以 `SubjectVMStorage.structural_array_names()` 为结构继承边界')
    v466=need('docs/迭代/v0.466_horizontal_exchange_emergence_single_parent_knowledge_priority_source-first审查.md','index-wise crossover','parent permutation symmetry','recombination')
    structural_names_block=storage.split('def structural_array_names()',1)[1].split('def stage1_snapshot_array_names',1)[0]
    payload={
      'schema':'se-subject-vm-cross-parent-recombination-minimal-abi-probe-ancestry-review-v1',
      'simulation_runs':0,'simulation_step_calls':0,'fresh_supply_runs':0,'runtime_changes':0,
      'source_facts':{
        'birth_request_parent_count':1,
        'second_parent_abi_present':any(t in birth for t in ('second_parent','co_parent','mate_indices')),
        'node_locus_template_global_per_config':True,
        'edge_locus_template_global_per_config':True,
        'node_id_in_structural_array_names':'"node_id"' in structural_names_block,
        'edge_id_in_structural_array_names':'"edge_id"' in structural_names_block,
        'current_inheritance_fixed_locus_copy':True,
        'current_subject_vm_mutation_seed_single_parent':True,
        'entity_genotype_fixed_scalar_loci':True,
        'legacy_lineage_single_parent_partition':True,
      },
      'homology_verdict':{
        'fixed_locus_v1_admissible':True,
        'scope':'same SubjectVM schema/config/capacity/region layout only',
        'reasoning':[
          'Every entity receives the same config-scoped node_id=1..N and edge_id=1..M templates before inheritance.',
          'Single-parent structural inheritance already treats each fixed locus as the correspondence point for all heritable structural fields.',
          'The active genome authority already defines NodeGene/EdgeGene as stable structural identity plus these generic fields and explicitly places recombination before developmental graph decode.',
          'Locus identity has no task/Goal/query/function semantics; phenotype role emerges from fields, connectivity, dynamics and learning.'
        ],
        'not_claimed':['variable-length genome homology','gene duplication ancestry','evolvable linkage','semantic module correspondence'],
        'bridge_not_final_genome':True,
      },
      'admitted_design':{
        'schema':'generic-fixed-locus-two-parent-recombination-v1',
        'status':'DESIGN_ADMITTED_ENGINEERING_KERNEL_NEXT',
        'genetic_parent_set':'two distinct live parents with canonical order by stable entity id; physical reproduction initiator remains a separate concept',
        'entity_genotype':'for each fixed scalar gene locus choose exactly one parental allele; no averaging',
        'subject_vm_node':'for each node locus choose one whole node structural allele from one parent; child node_id remains config template',
        'subject_vm_edge':'for each edge locus choose one whole edge structural allele from one parent including source/target locus references; child edge_id remains config template',
        'node_edge_origin_masks_independent':True,
        'parent_origin_probability':0.5,
        'origin_rng':'counter-based child identity + canonical parent pair + dedicated RECO namespaces; no world/outcome/fitness/content',
        'dynamic_state_inherited':False,
        'learned_delta_inherited':False,
        'eligibility_state_inherited':False,
        'recombination_before_birth_mutation':True,
        'default_off_single_parent_exact_parity':True,
      },
      'developmental_compatibility_compiler':{
        'required':True,
        'reads_only':['recombined heritable structural alleles','active SubjectVM config bounds','child stable identity / recombination namespaces'],
        'forbidden_reads':['world state','fitness','parent performance','query/source-recall/Goal labels','correct Action','assessor/probe result'],
        'mechanical_rules':[
          'neutralize nodes beyond configured max_expressed_nodes by identity-derived role-neutral priority and disable incident edges',
          'disable edges whose endpoints are invalid/unexpressed or whose zero-delay phase ordering is invalid',
          'neutralize edges beyond configured max_expressed_edges by identity-derived role-neutral priority',
          'enforce config-wide per-family active-path bounds (recall/feedback/signal/target/prediction) by family-specific role-neutral priority',
          'preserve local node-level invariants by copying whole node alleles rather than individual fields',
          'final validate_internal must pass or the component fails closed'
        ],
        'must_account_as_recombination_load':['neutralized_nodes','neutralized_edges','neutralized_family_paths','invalid_child_failures'],
        'silent_retry_until_valid':False,
        'semantic_repair':False,
      },
      'parentage_and_ancestry':{
        'birth_request_physical_initiator_must_remain_separate_from_genetic_parent_set':True,
        'genetic_parentage_plan_required':True,
        'canonical_parent_swap_exact':True,
        'legacy_lineage_id_not_sufficient_for_genetic_ancestry':True,
        'two_parent_ancestry_sidecar_or_graph_edges_required_before_ecological_selection':True,
        'lineage_based_selection_under_recombination_blocked_until_ancestry_aware':True,
        'natural_mate_choice_deferred':True,
        'dual_parent_energy_fertility_cost_deferred':True,
      },
      'mutation_contract':{
        'entity_genotype_existing_child_id_mutation_can_follow_recombined_base':True,
        'subject_vm_single_parent_identity_seed_not_valid_for_symmetric_two_parent_mode':True,
        'two_parent_subject_vm_mutation_seed_must_use_canonical_parent_pair':True,
        'default_off_single_parent_mutation_stream_byte_exact_required':True,
      },
      'probe_contract':{
        'required':['caller parent-order swap exactness','same-parent/identical-parent exact inheritance','per-locus parental provenance','both-parent contribution in deterministic identity panel','whole-node allele integrity','whole-edge allele integrity','mechanical normalization accounting','cross-config fail-closed','newborn dynamic/learned/eligibility exact reset','clone/checkpoint repeatability','default-off byte-exact single-parent parity'],
        'forbidden':['query','source-recall','port20','Goal','correct Action','fitness outcome','hand-selected useful node/edge loci'],
        'no_world_required':True,
      },
      'engineering_sequence':{
        'E1_next':'ENGINEER_GENERIC_FIXED_LOCUS_TWO_PARENT_RECOMBINATION_KERNEL_AND_COMPILER',
        'E1_scope':'pure/default-off parentage + origin-mask + fixed-locus recombination + compatibility compiler/provenance; no Simulation mate acquisition and no ecology',
        'E2_after_E1':'INTEGRATE_DEFAULT_OFF_TWO_PARENT_GENETIC_PARENTAGE_INTO_BIRTH_ABI',
        'E2_scope':'wire optional genetic parentage into birth/checkpoint/SubjectGraph ancestry while preserving one-parent exact path',
        'E3_after_ancestry_and_cost_review':'PREREGISTER_NATURAL_COPARENT_ACQUISITION_AND_REPRODUCTION_COST',
        'knowledge_integration_interleaving':'P2 remains high priority; do not couple knowledge propagation into E1/E2',
      },
      'cost_review':{
        'E1_compute_cost':'O(genotype_loci + node_loci + edge_loci) per recombinant birth plus bounded compatibility normalization; birth-time only, no tick hot-path cost',
        'future_physical_cost_required_before_ecology':True,
        'cost_components':['second-parent acquisition/search','second-parent fertility/energy contribution','recombination/development compute','compatibility neutralization/recombination load'],
        'do_not_make_recombination_free_in_natural_ecology':True,
      },
      'alternatives':{
        'direct_fieldwise_array_crossover':'REJECT breaks within-node gene bundles and creates excessive designer-independent epistasis destruction',
        'raw_contiguous_one_point_locus_crossover':'DEFER locus numeric adjacency has no established biological/graph meaning',
        'semantic_subgraph_or_query_motif_crossover':'REJECT task/phenotype shortcut',
        'full_variable_length_genome_gene_lineage_compiler_first':'DEFER long-term cleaner but unnecessary to remove current single-parent barrier; would stall current line',
        'fixed_locus_whole_allele_bridge':'ADMIT bounded, versioned, same-config bridge compatible with later gene duplication/evolvable linkage',
      },
      'runtime_mechanism_admitted':False,
      'design_admitted_for_engineering':True,
      'natural_two_parent_reproduction_admitted':False,
      'selection_qualification':False,'V7_authorized':False,
    }
    payload['canonical_sha256']=canonical(payload)
    return payload
if __name__=='__main__':
    x=build(); OUT.write_text(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n'); print(json.dumps({'canonical_sha256':x['canonical_sha256'],'homology':x['homology_verdict'],'engineering_sequence':x['engineering_sequence']},ensure_ascii=False,indent=2))
