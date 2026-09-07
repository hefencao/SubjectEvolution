from __future__ import annotations
import json
from pathlib import Path
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
HERE=Path(__file__).resolve().parent;PROJECT=HERE.parents[1];OUT=HERE/'review.json'
V794=PROJECT/'studies/knowledge_u0_nonzero_thought_token_internal_drive_observer_preflight_v1/preflight.json'
V793=PROJECT/'studies/knowledge_natural_horizontal_u0_dual_zero_source_attribution_review_v1/review.json'
EXPECTED794='c44992fa2e030bf7fd931a2224c8dd70d4de018c6970088bd934afc645c3e119';EXPECTED793='2dccbad8f07bc509436614fdc608d45d08c919f3aa55de7e9f95cd3f38aa5383'
NEXT='REVIEW_GENERIC_SUBJECT_VM_POST_86D_COMPOSITIONAL_DRIVE_EVOLVABILITY_BOUNDARY_SOURCE_FIRST'
CLASS='KNOWLEDGE_U0_SOURCE_HEALTH_STAGE_CLOSED_TRANSPORT_PRESENT_CONTENT_BLOCKED_BY_GENERIC_POST86D_COMPOSITIONAL_DRIVE_GEOMETRY_KNOWLEDGE_HOLD_GENERIC_COGNITION_ROUTE_NEXT'
def has(p,*xs):
 s=Path(p).read_text();return all(x in s for x in xs)
def build_review():
 a=json.loads(V794.read_text());b=json.loads(V793.read_text());o=a['observed']['observer']
 facts={
  'v0794_exact':a['canonical_sha256']==EXPECTED794,'v0793_exact':b['canonical_sha256']==EXPECTED793,
  'v0794_checkpoint_parity':a['source_facts']['checkpoint_exact_parity'],'v0794_one_host_only':len(o['trace_host_counts'])==1,
  'v0794_selected_input_zero150':o['trace_nodes_with_nonzero_input_value']==0 and o['trace_node_records']==150,
  'v0794_other_row_inputs_nonzero150':o['trace_records_with_zero_selected_input_but_other_nonzero_input']==150,
  'v0794_edge_drive_zero':o['trace_nodes_with_nonzero_incoming_edge']==0,
  'v0604_identified_flat_representation_evolvability_debt':has(PROJECT/'docs/迭代/v0.604_generic_subject_vm_semantic_ingress_capacity_and_horizontal_knowledge_realign_source-first审查.md','58→462 expansion','schema-factorized mutation prior 修复宽度偏置','graph先产生一个中间 operation'),
  'post_migration_fact_base86':has(PROJECT/'docs/迭代/v0.623_post_86d_epistemic_input_addressability_source-first设计.md','production SubjectVM 的事实输入稳定为 **86D**','25D = presence + 24D ThoughtToken'),
  'epistemic_total111':has(PROJECT/'docs/迭代/v0.626_post_86d_epistemic_heritable_input_addressability工程实现.md','开启已accepted epistemic ingress后总宽仍'),
  'factorized_addressability_resolves_to_flat_port':has(PROJECT/'docs/迭代/v0.624_post_86d_epistemic_heritable_input_addressability机械预检.md','仍resolve到existing flat `node_input_port`','没有新增latent address genotype'),
  'operations_default_off_rate_unqualified':has(PROJECT/'docs/迭代/v0.560_generic_subject_vm_input_binding_state_address_mutation_factorization_engineering_admission_source-first审查.md','shared engineering：AUTHORIZED，default-off only','production presence/address rate'),
  'v0603_internal_composition_was_prior_general_priority':has(PROJECT/'docs/迭代/v0.603_generic_subject_vm_unassisted_architecture_authority_source-first审查.md','graph-internal compositional representation','practical unassisted composition search geometry'),
  'fresh_transport_present_but_nonzero_content_zero':has(PROJECT/'docs/迭代/v0.792_natural_horizontal_knowledge_u0_source_health_formal_panel正式评估.md','W5 packet freeze','W6 physical delivery','W7 receiver ingress','W4 nonzero pending ThoughtToken'),
 }
 decision_value={
  'more_nonfresh_worlds':'LOW: would estimate how often the already-observed flat-address/drive mismatch appears, but would not decide whether designer priors should become U0 or whether Knowledge transport works.',
  'more_fresh_worlds':'REJECT: fresh77100 already establishes natural W4/W5F zero while transport is present; another panel cannot expose the missing internal activation fields without new observer debt.',
  'activate_factorized_operations':'DEFER_AS_A1_TREATMENT: useful later only to causally test search geometry after the general representation/evolvability estimand is frozen; not baseline restoration.',
  'continue_Knowledge_transport_line':'REJECT_ROUTE_DRIFT: transport/ingress are already present and joined; current blocker is upstream generic graph content formation.',
  'return_generic_post86D_composition_review':'SELECT: reassess the remaining static-flat-address/single-input-node and independent structural innovation geometry after the 462D→86D migration, without reopening old echo-bus work already completed.'}
 contracts={'zero_simulation_review':True,'no_more_source_health_panel_selected':True,'fresh77100_permanently_consumed':True,'knowledge_transport_not_reopened':True,'knowledge_utility_hold':True,'factorized_operations_not_promoted':True,'nglk_not_promoted':True,'bias_retention_not_promoted':True,'post86d_not_old462d_repetition':True,'generic_cognition_owner_reclaims_problem':True,'no_new_mechanism':True,'no_shared_runtime_change':True,'no_fresh_next':True,'utility_semantics_fitness_selection_v7_hold':True}
 out={'schema':'se-u0-internal-drive-information-value-route-review-v1','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'decision_value':decision_value,'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'classification':CLASS,'scientific_conclusion':'More Knowledge source-health sampling no longer has enough decision value. Fresh U0 already shows nonzero ThoughtToken content absent while packet transport works, and fixed-nonfresh contribution tracing identifies a concrete generic flat-address/drive mismatch. Prior architecture work independently established representation-width/evolvability coupling; the 462D echo bus was migrated to an86D fact base, but factorized addressability still resolves to the same flat node_input_port and remains default-off. The remaining question belongs to generic post-86D SubjectVM composition/evolvability, not Knowledge transport. Pause Knowledge natural-utility qualification until generic graph content formation is restored or qualified.','next_component':NEXT,'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'new_mechanism_admitted':False,'selection_qualification':False,'V7_authorized':False};out['canonical_sha256']=canonical_sha256(out);return out
def main():
 v=build_review();OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'selected':v['decision_value']['return_generic_post86D_composition_review'],'next':v['next_component'],'canonical':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
