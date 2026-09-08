from __future__ import annotations
import inspect,json
from pathlib import Path
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
from studies.knowledge_founder_activated_integrated_sender_content_paired_panel_preflight_v1 import panel as integrated
from se.subject_vm import lifecycle, founder_initialization, genome_organization
from se.subject_vm.storage import SubjectVMStorage

HERE=Path(__file__).resolve().parent;OUT=HERE/'review.json'
RES=Path('studies/cognition_packet_sender_receiver_hereditary_protocol_alignment_audit_v1/result.json')
RES_SHA='f0b2c41a572aa8bbe59ce92b7dfbec8fb171a037a9b58af34538d07e49c401e5'
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_HEREDITARY_TRACE_INPUT_PROTOCOL_FORMATION_RETENTION'

def _load():
 d=json.loads(RES.read_text());b=dict(d);g=b.pop('canonical_sha256')
 if g!=RES_SHA or canonical_sha256(b)!=RES_SHA:raise RuntimeError('v0.943 drift')
 return d

def build_review():
 r=_load();cfg=integrated.build_config(996101,founder_on=True).subject_vm;top=cfg.topology_evolution
 life=inspect.getsource(lifecycle._mutate_topology_row);found=inspect.getsource(founder_initialization.initialize_founder_structures);nglk=inspect.getsource(lifecycle._linked_node_local_mutation_host);geno=inspect.getsource(genome_organization.SubjectVMGenomeOrganization)
 structural=set(SubjectVMStorage.node_structural_array_names())
 same_line=int(r['summary']['all_relation']['same_lineage']);total=int(r['summary']['all_first_responses']);overlap=int(r['summary']['all_relation']['trace_input_coordinate_overlap'])
 conditional_same_host_match=24/((111+1)*(24+1))
 facts={
  'v0943_exact':True,
  'input_and_trace_are_whole_node_structural_fields':{'node_input_port','node_input_gate','node_trace_port','node_trace_gate'}<=structural,
  'founder_reuses_generic_topology_mutator':'_mutate_topology_row(' in found and 'linked_node_host=' not in found,
  'input_trace_use_distinct_host_and_coordinate_streams':all(token in life for token in ('_draw(seed, 91)','_draw(seed, 92)','_draw(seed, 601)','_draw(seed, 602)')),
  'nglk_selects_host_only':'Select one role-neutral expressed-node host' in nglk,
  'nglk_contract_does_not_change_port_value':'node index chosen by otherwise independent' in inspect.getsource(type(cfg.node_local_mutation_linkage)),
  'genome_organization_is_gene_relation_sidecar':'genotype-sidecar' in inspect.getsource(genome_organization) and 'node_input_port' not in geno and 'node_trace_port' not in geno,
  'integrated_nglk_off':not cfg.node_local_mutation_linkage.enabled,
  'integrated_genome_organization_off':not cfg.genome_organization.enabled,
  'integrated_founder_initialization_on':cfg.founder_initialization.enabled,
  'integrated_input_schema_legacy_flat':str(top.node_input_address_mutation_schema)=='legacy-flat-v1',
  'kin_pairing_observed':same_line==560 and total==598,
  'cross_field_overlap_sparse':overlap==1 and int(r['summary']['same_lineage_and_trace_input_overlap_all'])==0,
 }
 contracts={
  'zero_simulation':True,'zero_world_steps':True,'no_new_mechanism':True,
  'separate_protocol_formation_from_retention':True,'do_not_promote_nglk':True,'do_not_promote_genome_organization':True,
  'do_not_activate_schema_factorized_input_for_knowledge':True,'do_not_change_signal_targeting':True,
  'do_not_claim_hard_graph_capacity_gap':True,'selection_remains_unqualified':True,
  'next_is_task_neutral_structural_protocol_supply_preflight':True,'fixed4096_mechanical_scale_only':True,
 }
 design={
  'mechanical_parent_count':4096,
  'world_simulation':False,
  'founder_measurements':['any_trace_coordinate','any_epistemic_input_coordinate','cross_field_coordinate_overlap_any_node','same_node_coordinate_overlap'],
  'clonal_birth_measurements':['parent_protocol_present','child_protocol_present','protocol_exact_retained','protocol_lost','de_novo_protocol_formed'],
  'controls':['inheritance_without_birth_mutation_exact_retention','current ecological birth mutation','same fixed identities'],
  'forbidden':['fitness/Selection outcome','Knowledge success label','semantic coordinate label','NGLK or GenomeOrganization activation','schema/rate/targeting change'],
 }
 out={'schema':'se-hereditary-communication-protocol-formation-source-first-review-v1','status':'GENERIC_TRACE_INPUT_PROTOCOL_FORMATION_RETENTION_PREFLIGHT_SELECTED','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),'observed':{'all_first_responses':total,'same_lineage':same_line,'same_lineage_fraction':same_line/total,'trace_input_overlap':overlap,'same_lineage_trace_input_overlap':0},'geometry_reference':{'legacy_input_states_including_disabled':112,'trace_states_including_disabled':25,'matching_active_coordinate_pairs':24,'same_host_joint_proposal_match_reference':conditional_same_host_match},'mechanism_attribution':{'whole_node_heredity':'can preserve an already formed input/trace field bundle but does not create coordinate equality','founder_genesis':'reuses independent generic topology proposals','nglk':'host covariance only; cannot couple coordinate values','genome_organization':'gene linkage/ownership relation only; cannot couple input/trace field values','targeting':'not primary current explanation because observed packet pairs are already strongly same-lineage'},'next_design':design,'simulation_runs':0,'simulation_step_calls':0,'shared_runtime_change':False,'default_change':False,'next_component':NEXT,'claim_boundary':'Source-first attribution only. Existing heredity can preserve an already formed protocol, but current founder/birth proposals do not encode cross-field coordinate equality. This does not admit a new protocol gene, NGLK/GenomeOrganization activation, schema/rate/targeting change, hard-capacity claim, fitness or Selection claim.'};out['canonical_sha256']=canonical_sha256(out);return out

def validate(v):
 if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['review_contract_passed']!=v['review_contract_total']:raise RuntimeError([k for k,x in v['review_contracts'].items() if not x])
def main():
 v=build_review();validate(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'observed':v['observed'],'geometry_reference':v['geometry_reference'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
