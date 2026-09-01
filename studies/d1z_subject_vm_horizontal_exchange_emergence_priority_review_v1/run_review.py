from __future__ import annotations
import hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent/'review.json'

def sha(v):
    return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def need(path, *tokens):
    text=(ROOT/path).read_text()
    for token in tokens:
        if token not in text:
            raise RuntimeError(f'{path}: missing {token!r}')
    return text

def build():
    birth=need('src/se/evolution/lifecycle.py','class BirthRequestPlan','parent_indices','parent_entity_ids','parent_subject_ids')
    state=need('src/se/runtime/state.py','self.genotype[parents, trait]','self.genotype[slots, trait]','self.lineage_id[slots] = self.lineage_id[parents]')
    sim=need('src/se/runtime/sim.py','self.subject_vm.inherit_births(accepted_parents, newborns')
    vm=need('src/se/subject_vm/runtime.py','def inherit_births(','parent_rows=parent_rows')
    cfg=need('src/se/cfg.py','class KnowledgeConfig','subject_vm knowledge response ingress forbids legacy knowledge policy influence')
    ingress=need('src/se/subject_vm/feedback_ingress.py','knowledge_response_slots','knowledge_response')
    know=need('docs/results/KNOW_CONTROL_01_KNOWLEDGE_PROPAGATION.md','8/8','recipient direct sample count = 0','transfer-cut')
    comm=need('docs/results/COMMUNICATION_C8D_INDEPENDENT_REPLICATION.md','6/6','transport-mediated founder-lineage frequency response')
    commneg=need('docs/results/COMMUNICATION_C8E_DIRECTIONAL_SELECTION.md','4/8','DONE-NOT-QUALIFIED')
    v455=need('docs/迭代/v0.455_generic_structural_gene_linkage_recombination_evolvability设计审查.md','production没有 mate/second-parent ABI','cross-parent recombination')
    v465=need('docs/迭代/v0.465_production_f1_intervention_debt_substrate_gradient_scale_source-first审查.md','NGLK','source-recall')
    # source facts, intentionally not task-classifier facts
    second_parent_abi = any(t in birth for t in ('second_parent','mate_indices','coparent'))
    knowledge_subjectvm_ingress_present = 'knowledge_response_slots' in cfg and 'knowledge_response' in ingress
    payload={
      'schema':'se-subject-vm-horizontal-exchange-emergence-priority-review-v1',
      'simulation_runs':0,'simulation_step_calls':0,'fresh_supply_runs':0,'runtime_changes':0,
      'implemented_capability_levels':{
        'L3_production_core':{
          'single_parent_clonal_heredity':True,
          'entity_genotype_single_parent_copy_then_mutation':('self.genotype[parents, trait]' in state),
          'subject_vm_single_parent_structure_inheritance':('parent_rows=parent_rows' in vm),
          'cross_parent_recombination_abi_present':second_parent_abi,
          'ordinary_structural_inheritance_has_cross_generation_consequence':True,
        },
        'L2_development_supported':{
          'legacy_exact_context_knowledge_transfer_action_effect':('recipient direct sample count = 0' in know and '8/8' in know),
          'role_neutral_physical_communication_transport_demographic_effect_replicated':('6/6' in comm),
          'bounded_goal_like_persistence_existing':True,
          'ordinary_lifetime_learning_existing':True,
        },
        'L1_component_or_diagnostic':{
          'subject_vm_knowledge_response_ingress_present':knowledge_subjectvm_ingress_present,
          'source_recall_exact_match_is_diagnostic_scaffold':True,
          'NGLK_is_experimental_linkage_scaffold':True,
        },
        'L0_not_qualified_or_not_implemented':{
          'unified_evolved_inter_entity_structured_knowledge_flow':False,
          'cross_parent_recombination':False,
          'natural_open_goal_semantics':False,
          'stable_general_positive_communication_selection_gradient':False,
        },
      },
      'emergence_bottleneck_model':{
        'vertical_within_lineage_channel':'implemented: inheritance + mutation + lifetime learning',
        'horizontal_genetic_channel':'absent in production: one accepted parent supplies genotype and SubjectVM structure',
        'horizontal_information_channel':'partial: legacy knowledge transfer and role-neutral communication exist, but unified evolved SubjectGraph structured-knowledge flow is not qualified',
        'relation_abstraction':'source-recall exact equality is a useful opt-in diagnostic but may bypass emergence of learned relational binding if required by a natural baseline',
        'environment':'ordinary consequences exist, but stable context-average gradient for cognition/communication is not qualified',
        'assessment':'The architecture is not a dead compute substrate, but horizontal composition is materially constrained. Single-parent heredity is now a first-class plausible emergence bottleneck; structured knowledge propagation is a required long-term architecture capability but is not isolated as the cause of the current bridge failure.'
      },
      'priority':{
        'P0':'REVIEW_CROSS_PARENT_RECOMBINATION_MINIMAL_ABI_PROBE_AND_ANCESTRY_ADMISSION',
        'P1':'REVIEW_UNASSISTED_SUBJECT_VM_EVOLUTION_BASELINE_AND_SELECTION_GRADIENT_DESIGN',
        'P2':'REVIEW_UNIFIED_SUBJECT_GRAPH_STRUCTURED_KNOWLEDGE_PROPAGATION_ADMISSION',
        'why_single_parent_first':[
          'Directly removes a known production search-geometry restriction without adding a new cognitive evidence/value channel.',
          'Can be decomposed and mechanically/probe validated at zero-world birth boundaries before ecology.',
          'Knowledge integration would simultaneously alter transport, content representation, provenance, verification/credit, physical cost and ecological externalities.',
          'Keeping knowledge propagation deferred by one unit avoids blocking the current evolution line while preserving it as required architecture work.'
        ]
      },
      'recombination_admission_risks':{
        'second_parent_request_and_allocation_abi':True,
        'entity_genotype_recombination_semantics':True,
        'subject_vm_gene_locus_correspondence_missing':True,
        'raw_node_index_crossover_rejected_as_unjustified_homology':True,
        'edge_reference_integrity_and_repair_bias':True,
        'two_parent_ancestry_dag_or_sidecar_required':True,
        'parent_order_symmetry_required_for_role_neutral_mode':True,
        'mutation_after_recombination_order_must_be_frozen':True,
        'learned_dynamic_state_must_reset_no_lamarckian_transfer':True,
        'mate_choice_and_dual_parent_energy_cost_deferred_from_first_component':True,
        'selection_dynamics_change_deferred_from_first_component':True,
        'default_off_exact_parity_required':True,
      },
      'recombination_probe_contract':{
        'must_not_use':['query','source-recall','port20','Goal','correct Action','fitness outcome'],
        'must_test':['parent permutation symmetry','parent allele provenance','generic multi-locus composition','edge-reference validity','default-off parity','newborn dynamic-state reset','clone/checkpoint identity'],
        'first_stage':'component-level two-parent heredity/recombination ABI with externally supplied parent pair only for mechanics; no natural mate selection or ecological advantage claim',
      },
      'knowledge_integration_risks':{
        'legacy_parallel_policy_shortcut':True,
        'subject_vm_ingress_component_exists_but_unified_natural_use_not_qualified':knowledge_subjectvm_ingress_present,
        'source_content_provenance_and_identity_probe_required':True,
        'false_or_corrupted_knowledge_required_control':True,
        'verification_and_delayed_calibration_required':True,
        'storage_attention_transfer_receive_compute_cost_required':True,
        'sender_receiver_externality_changes_selection_gradient':True,
        'knowledge_must_not_become_teacher_value_or_correctness_label':True,
        'query_or_learning_may_gain_independent_ecological_utility_via_transferred_evidence_but_not_predeclared_value':True,
        'integration_now_risks_stalling_current_evolution_line':True,
      },
      'knowledge_future_probe_contract':{
        'cuts':['transfer-cut','content/permutation recoding','wrong/corrupted-content','verification-cut','SubjectGraph-ingress cut'],
        'cost_axes':['sender transfer','receiver transfer','storage/maintenance','attention/selection','routing compute','verification'],
        'forbidden':['free teacher channel','correct query injection','source authority by identity alone','observer-selected useful content','knowledge-specific reward'],
      },
      'source_recall_disposition':'KEEP_DEFAULT_OFF_DIAGNOSTIC; NATURAL/UNASSISTED BASELINES MUST NOT REQUIRE IT. Future work should compare emergent token/context/relation binding against this diagnostic upper-bound rather than evolve toward the equality bit itself.',
      'environment_disposition':'OPEN_AFTER_ORTHOGONALIZATION: environment may need richer/stabler opportunity structure, especially once horizontal information flow exists, but do not tune reward or resource physics to make a held capability positive.',
      'runtime_mechanism_admitted':False,'cross_parent_recombination_admitted':False,'knowledge_integration_admitted':False,'selection_qualification':False,'V7_authorized':False,
    }
    payload['canonical_sha256']=sha(payload)
    return payload
if __name__=='__main__':
    p=build(); OUT.write_text(json.dumps(p,ensure_ascii=False,sort_keys=True,indent=2)+'\n'); print(json.dumps({'canonical_sha256':p['canonical_sha256'],'priority':p['priority']},ensure_ascii=False,indent=2))
