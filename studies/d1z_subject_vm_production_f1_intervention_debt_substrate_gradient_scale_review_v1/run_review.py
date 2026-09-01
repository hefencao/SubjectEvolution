"""Zero-Simulation intervention-debt / substrate-gradient-scale source review."""
from __future__ import annotations
import hashlib, json, math, re
from pathlib import Path
from typing import Any
from se.experiments.catalytic_feedback_network_incubation_f1 import Parameters, _subject_vm_config

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=HERE/'review.json'
BRIDGE_SUMMARY=ROOT/'studies/d1z_subject_vm_production_f1_nglk_ecological_bridge_opportunity_v1/result_summary.json'
SG47_REPORT=ROOT/'studies/d1z_subject_vm_thought_attribution_catalytic_selection_bridge_sg47_v1/formal/formal_report.json'
SG47_ASSESS=ROOT/'studies/d1z_subject_vm_thought_attribution_catalytic_selection_bridge_sg47_v1/formal/formal_assessment.json'
F1_SOURCE=ROOT/'src/se/experiments/catalytic_feedback_network_incubation_f1.py'
PAIR_SOURCE=ROOT/'src/se/experiments/catalytic_feedback_network_incubation_f1_within_world_selection.py'
BOOT_SOURCE=ROOT/'src/se/experiments/subject_vm_feedback_mixing_standing_variation.py'
MATCH_DOC=ROOT/'docs/迭代/v0.411_ObjectiveItem_source_recall_match_input实现.md'
ALIGN_DOC=ROOT/'docs/迭代/v0.406_intrinsic_plasticity_selection_alignment_not_qualified与context_stability_source_review下一步.md'
GENOME_AUTH=ROOT/'docs/alignment/SUBJECT_GENOME_DEVELOPMENT_AUTHORITY.md'
OWNER_AUTH=ROOT/'docs/alignment/SUBJECT_GRAPH_OWNERSHIP_ARCHITECTURE_AUTHORITY.md'

def canonical_sha256(v:Any)->str:
    return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def file_sha256(p:Path)->str: return hashlib.sha256(p.read_bytes()).hexdigest()
def must(text:str,needle:str)->None:
    if needle not in text: raise RuntimeError(f'missing authority token: {needle}')

def build()->dict[str,Any]:
    bridge=json.loads(BRIDGE_SUMMARY.read_text())
    sg47=json.loads(SG47_REPORT.read_text())
    sg47a=json.loads(SG47_ASSESS.read_text())
    f1=F1_SOURCE.read_text(); pair=PAIR_SOURCE.read_text(); boot=BOOT_SOURCE.read_text(); match=MATCH_DOC.read_text(); align=ALIGN_DOC.read_text(); genome=GENOME_AUTH.read_text(); owner=OWNER_AUTH.read_text()
    for text,needle in [
      (f1,'Fast, outcome-free bootstrap used only to create broad initial standing variation.'),
      (f1,'standing_feedback_mutation_probability: float = 0.75'),
      (f1,'ecological_feedback_mutation_probability: float = 0.01'),
      (pair,'storage.inherit_structure('),(pair,'_neutralize_inherited_strategy_shortcut'),
      (boot,'bootstrap_is_study_only'),(boot,'bootstrap_is_evolved_result'),
      (match,'结构 equality'),(genome,'ARCHITECTURE HYPOTHESIS / NOT IMPLEMENTED'),
      (owner,'当前不实现')]: must(text,needle)
    cfg=_subject_vm_config(Parameters(),plasticity_enabled=True,mutation_profile='ecological')
    top=cfg.topology_evolution
    # v0.464 final physical distribution, duplicated matched lineages included by design.
    final=bridge['final_physical_lineages']
    births=int(bridge['total_fixed_ecological_birth_opportunities'])
    downstream_fraction=float(final['downstream'])/4096.0
    coordinate_choices=25 # trace width 24 plus disabled choice, frozen v0.462 authority.
    specific_coordinate=float(top.mutation_probability*top.node_trace_probability/coordinate_choices)
    optimistic_bridge_necessary=float(downstream_fraction*specific_coordinate)
    one_event=float(1.0/optimistic_bridge_necessary)
    p95=float(-math.log(0.05)/optimistic_bridge_necessary)
    expected_current=float(births*optimistic_bridge_necessary)
    # Parse the two frozen v0.405 context-repeatability values rather than copying a derived conclusion.
    rhos=[float(x) for x in re.findall(r'Spearman rho=`([0-9.]+)`',align)]
    if len(rhos)!=2: raise RuntimeError(f'expected two v0.405 rhos, got {rhos}')
    intervention_debt={
      'role_free_fixed_scaffold':{
        'severity':'HIGH','disposition':'STUDY_ONLY_INITIALIZATION_DO_NOT_PROMOTE_TO_NATURAL_EVOLUTION',
        'facts':{'exact_expressed_nodes':8,'exact_expressed_edges':8,'one_each_action_output':True,'bootstrap_is_study_only':True,'bootstrap_is_evolved_result':False},
        'risk':'Constrains morphology to a designer-selected recurrent submanifold and can turn a general graph-evolution question into field assembly inside one scaffold.'},
      'standing_bootstrap_075_x3':{
        'severity':'HIGH','disposition':'SUPPLY_PROBE_ONLY_NOT_ECOLOGICAL_INHERITANCE',
        'facts':{'owner_probability':0.75,'generations':3,'world_state_used':False,'structure_copied_into_formal_founders':True},
        'risk':'Artificially manufactures heritable variation before ecology and masks the natural time needed to discover structure.'},
      'matched_donor_mate_exact_copy':{
        'severity':'HIGH','disposition':'CAUSAL_CONTROL_ONLY_NOT_REPRODUCTION',
        'risk':'Exact-copy pairing is valid for treatment identification but is not a biological/hereditary mechanism.'},
      'strategy_gene_neutralization':{
        'severity':'HIGH','disposition':'ROUTE_ISOLATION_CONTROL_ONLY',
        'risk':'Zeroing inherited policy strategy and disabling its mutation removes coadaptation/competition between basal policy heredity and SubjectVM.'},
      'fixed_carrier_and_frozen_morphology':{
        'severity':'HIGH','disposition':'CONTROL_SCAFFOLD_ONLY',
        'facts':{'max_expressed_nodes':int(top.max_expressed_nodes),'max_expressed_edges':int(top.max_expressed_edges),'node_expression_probability':float(top.node_expression_probability),'node_output_probability':float(top.node_output_probability),'edge_expression_probability':float(top.edge_expression_probability)},
        'risk':'Preserves an authored action carrier but prevents morphology/output-expression evolution from solving organization in another way.'},
      'NGLK':{
        'severity':'MEDIUM_HIGH','disposition':'EXPERIMENTAL_GENERIC_LINKAGE_CONTROL_NOT_UNASSISTED_BASELINE',
        'facts':{'enabled_in_current_F1_profile':bool(cfg.node_local_mutation_linkage.enabled),'default_off_in_shared_config':True,'linked_births_v0464':int(bridge['NGLK_totals']['linked_host_births'])},
        'risk':'Designer-imposed same-host covariance improves downstream supply but can hard-code a preferred modularity and suppress independent host exploration.'},
      'source_recall_exact_match_neural_bit':{
        'severity':'MEDIUM_HIGH','disposition':'DIAGNOSTIC_RELATION_ABI_OPT_IN_NOT_GENERAL_COGNITIVE_TARGET',
        'facts':{'enabled_input_schema_in_current_F1':str(cfg.activation.input_port_schema),'raw_ids_exposed':False,'reward_or_value_bit':False},
        'risk':'Computes exact symbolic provenance equality outside the neural graph; repeated optimization around its producer/reader/writer chain can create metric lock-in and an isolated handcrafted relation route.'},
      'generic_trace_projection_birth_evolvability':{
        'severity':'LOW_MEDIUM','disposition':'KEEP_GENERIC_DEFAULT_OFF_CAPABILITY_REVALIDATE_NECESSITY_WITHOUT_BOOTSTRAP',
        'risk':'Generic and role-neutral, but its admission trigger was partly caused by the study bootstrap clearing trace bindings.'},
      'query_downstream_joint_classifier':{
        'severity':'OBSERVER_ONLY','disposition':'KEEP_AS_NECESSARY_CONDITION_DIAGNOSTIC_NOT_EVOLUTION_TARGET',
        'risk':'Does not feed subject/fitness, but project decisions can still overfit to the authored conjunction if it remains the sole gate.'}
    }
    return {
      'schema':'se-subject-vm-production-f1-intervention-debt-substrate-gradient-scale-review-v1',
      'simulation_runs':0,'simulation_step_calls':0,'fresh_supply_runs':0,'shared_runtime_changed':False,
      'current_F1_profile':{
        'input_schema':str(cfg.activation.input_port_schema),'NGLK_enabled':bool(cfg.node_local_mutation_linkage.enabled),
        'ecological_owner_probability':float(top.mutation_probability),'node_trace_probability':float(top.node_trace_probability),
        'node_expression_probability':float(top.node_expression_probability),'node_output_probability':float(top.node_output_probability),'edge_expression_probability':float(top.edge_expression_probability)},
      'intervention_debt':intervention_debt,
      'substrate_diagnosis':{
        'hard_substrate_absence_supported':False,
        'general_computation_learning_heredity_substrate_present':True,
        'generic_joint_operator_reachability_already_observed':True,
        'current_problem':'natural composition/incidence plus stable ecological usefulness, not a demonstrated missing semantic learner or memory owner'},
      'selection_gradient_diagnosis':{
        'designer_scalar_reward_absent_by_contract':True,
        'ordinary_lifecycle_selection_mechanically_active':True,
        'sg47_mechanism_healthy_sources':int(sg47['mechanism_healthy_sources']),
        'sg47_identity_positive_final_alive_sources':int(sg47['identity_selection_summary']['positive_final_alive_sources']),
        'sg47_identity_positive_birth_sources':int(sg47['identity_selection_summary']['positive_cumulative_birth_sources']),
        'sg47_identity_positive_birth_pair_win_sources':int(sg47['identity_selection_summary']['positive_birth_pair_win_sources']),
        'sg47_identity_birth_median':float(sg47['identity_selection_summary']['cumulative_birth_median']),
        'sg47_qualified':bool(sg47a['qualified']),
        'v0405_cross_world_spearman_rho':rhos,
        'stable_general_positive_gradient_supported':False,
        'context_dependent_structure_environment_effect_supported':True},
      'scale_diagnosis':{
        'v0464_births':births,'final_downstream_fraction':downstream_fraction,
        'specific_trace_coordinate_creation_per_birth':specific_coordinate,
        'optimistic_necessary_event_probability_per_population_birth':optimistic_bridge_necessary,
        'expected_births_for_one_optimistic_necessary_event':one_event,
        'births_for_95pct_at_least_one_optimistic_necessary_event':p95,
        'expected_optimistic_events_in_v0464_budget':expected_current,
        'important_boundary':'This is only an optimistic necessary-event scale (a specified trace-coordinate creation on a downstream background), not a sufficient joint probability or a recommendation to run that many births.',
        'current_scale_insufficient_for_uniform_clonal_bridge_search':True,
        'blind_scale_rescue_authorized':False},
      'heredity_diagnosis':{
        'current_single_parent_clonal_structure_inheritance':True,
        'separate_lineage_partial_structures_can_directly_combine':False,
        'NGLK_only_links_node_host_within_one_birth':True,
        'generic_hereditary_search_geometry_bottleneck_plausible':True,
        'new_hereditary_mechanism_necessity_established':False,
        'reason':'Ecological gradient stability and unassisted baseline behavior are not yet separated from the scaffold/linkage interventions.'},
      'hold_dispositions':{
        'correlated_plasticity_motif_mutation':'KEEP_HOLD_REJECT_AS_NEXT_HANDCRAFTED_SHORTCUT',
        'heritable_latent_ownership_geometry':'KEEP_HOLD_NOT_CAUSALLY_ISOLATED',
        'fully_dynamic_lifetime_ownership':'KEEP_HOLD_EXPLICITLY_NOT_RELEVANT_NOW',
        'cross_parent_recombination':'NO_RUNTIME_ADMISSION_REOPEN_DESIGN_ONLY_AFTER_UNASSISTED_BASELINE_AND_GRADIENT_AUDIT_IF_CLONAL_COMPOSITION_REMAINS_LIMITING',
        'generic_evolvable_linkage_or_gene_duplication':'ARCHITECTURE_CANDIDATE_ONLY_PREFER_OVER_SEMANTIC_CORRELATED_MOTIF_IF_FUTURE_EVIDENCE_REQUIRES_HEREDITARY_ORGANIZATION'},
      'decision':{
        'demote_interventions_before_next_evolution_claim':True,
        'selection_can_run_as_current_joint_qualification':False,
        'new_runtime_mechanism_admitted':False,
        'next_p0':'REVIEW_UNASSISTED_SUBJECT_VM_EVOLUTION_BASELINE_AND_SELECTION_GRADIENT_DESIGN',
        'next_design_constraints':[
          'No role-free standing bootstrap as the source of natural founder variation.',
          'No matched donor-to-mate copy except explicit causal-control arms.',
          'No strategy-gene surgery in the natural baseline.',
          'NGLK off in the unassisted baseline; NGLK may remain a labeled experimental comparison arm.',
          'Source-recall exact-match input must not be the sole or required cognitive route; keep it as an opt-in diagnostic relation arm.',
          'Do not use query/downstream/joint classifier as fitness or mutation target.',
          'Separate environment-gradient stability, hereditary search supply, and functional learning mediation before any HOLD mechanism admission.'
        ]}
    }

if __name__=='__main__':
    payload=build(); OUT.write_text(json.dumps(payload,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
    print(json.dumps({'canonical_sha256':canonical_sha256(payload),'file_sha256':file_sha256(OUT),'scale':payload['scale_diagnosis'],'holds':payload['hold_dispositions']},ensure_ascii=False,indent=2))
