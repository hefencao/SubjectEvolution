from __future__ import annotations
import dataclasses, json, subprocess
from pathlib import Path
from se.knowledge.epistemic_packet import EpistemicPacketSidecarBatch, TOKEN_WIDTH
from se.subject_vm.config import subject_vm_base_input_port_width, subject_vm_input_port_width
from se.subject_vm.input_address_mutation import subject_vm_input_port_descriptors
from studies.knowledge_compositional_dual_wire_receiver_content_gated_operation_readback_v1 import preflight as v0904
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
OUT=HERE/'review.json'
V0904=ROOT/'studies/knowledge_compositional_dual_wire_receiver_content_gated_operation_readback_v1/preflight.json'
EXPECTED='95ca68f54cf8380dd0368895ce321ccb3abf8e9e47bdf88d8dfe17bde34d8f72'
LAST_SRC='85a11955f0f81a2ec0bcf1bcf5212e1204ab53c6'
NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_DUAL_WIRE_PHYSICAL_RECEIVER_CONTENT_CAUSAL_READBACK'

def _load():
 d=json.loads(V0904.read_text()); b=dict(d); g=b.pop('canonical_sha256',None)
 if g!=EXPECTED or canonical_sha256(b)!=EXPECTED: raise RuntimeError('v0.904 drift')
 return d

def _git(*args:str)->str:
 return subprocess.check_output(['git',*args],cwd=ROOT,text=True).strip()

def build_review():
 old=_load(); st,cfg,coords,_=v0904._receiver_structure()
 desc=subject_vm_input_port_descriptors(cfg.activation)
 epi=[d for d in desc if d.path[:2]==('epistemic','evidence')]
 packet_fields=[f.name for f in dataclasses.fields(EpistemicPacketSidecarBatch)]
 src_after=_git('log','--format=%H',f'{LAST_SRC}..HEAD','--','src/se')
 latest_src=_git('log','-1','--format=%H','--','src/se')
 facts={
  'v0904_exact':old['canonical_sha256']==EXPECTED,
  'no_src_changes_since_last_runtime_guard':src_after=='',
  'latest_src_commit_is_85a11955':latest_src==LAST_SRC,
  'v0904_uses_epistemic_ingress':bool(cfg.activation.epistemic_ingress.enabled),
  'v0904_dedicated_epistemic_readback_disabled':not bool(cfg.epistemic_readback.enabled),
  'v0904_NGLK_disabled':not bool(cfg.node_local_mutation_linkage.enabled),
  'v0904_genome_organization_disabled':not bool(cfg.genome_organization.enabled),
  'packet_is_fixed24D':TOKEN_WIDTH==24,
  'packet_sidecar_has_no_action_target_argument_fields':all(x not in packet_fields for x in ('action_id','target_entity_id','argument_coordinate','argument_value')),
  'epistemic_ingress_is_presence_plus24D':len(epi)==25,
  'base86_plus_epistemic25_equals111':subject_vm_base_input_port_width(cfg.activation)==86 and subject_vm_input_port_width(cfg.activation)==111,
  'receiver_capacity16_nodes16_edges':cfg.total_node_capacity==16 and cfg.total_edge_capacity==16,
  'receiver_expressed_small_graph':int(st.node_expressed[1].sum())==5 and int(st.edge_expressed[1].sum())==4,
  'current_receiver_epistemic_addresses_are_structural':sorted(coords)==[22,23],
  'feedback_and_plasticity_enabled':bool(cfg.feedback_ingress.enabled and cfg.feedback_plasticity.enabled),
  'feedback_plasticity_physical_cost_not_yet_enabled':not bool(cfg.feedback_ingress.physical_cost.enabled) and not bool(cfg.feedback_plasticity.physical_cost.enabled),
 }
 risks={
  'source_conditioning':'HIGH_FOR_PREVALENCE_LOW_FOR_MECHANISM_CAUSALITY',
  'shared_24D_operation_basis':'STRONG_GENERAL_OPERATION_ABI_PRIOR_NOT_TASK_LABEL_BUT_LIMITS_CROSS_BASIS_GENERALITY',
  'dedicated_epistemic_readback':'PARKED_REFERENCE_NOT_USED_BY_CURRENT_MAINLINE',
  'repeated_local_descendant_envelopes':'VALID_REACHABILITY_DIAGNOSTIC_NOT_NATURAL_EMERGENCE_EVIDENCE',
  'SHARE_coord23_focus':'CURRENT_SOURCE_PATH_ONLY_MUST_NOT_BECOME_NEW_RUNTIME_SEMANTICS',
  'feedback_plasticity_energy_cost':'NOT_CLOSED_FOR_ECOLOGICAL_SELECTION',
 }
 contracts={
  'review_zero_world':True,
  'review_zero_births':True,
  'review_no_shared_runtime_change':True,
  'physical_packet_selected_as_last_mechanical_seam':True,
  'physical_packet_must_reuse_existing_InformationSystem_KnowledgeSystem':True,
  'physical_packet_must_preserve_live_cut_presence_provenance_cost':True,
  'no_dedicated_readback_admission':True,
  'no_semantic_decoder_router_teacher':True,
  'no_NGLK_genome_organization_rescue':True,
  'post_physical_stop_local_source_maturation':True,
  'post_physical_require_less_selected_integrated_reuse_or_shared_basis_robustness_review':True,
  'current_positive_claim_is_reachability_and_causal_reuse_not_natural_prevalence':True,
 }
 out={
  'schema':'se-knowledge-transfer-route-generality-review-v1',
  'status':'ROUTE_REVIEW_COMPLETE_PHYSICAL_PACKET_LAST_MECHANICAL_SEAM_SELECTED',
  'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),
  'review_contracts':contracts,'review_contract_passed':sum(map(bool,contracts.values())),'review_contract_total':len(contracts),
  'current_network':{
   'regions':[(r.name,int(r.node_capacity),int(r.edge_capacity),int(r.update_period)) for r in cfg.regions],
   'node_capacity':cfg.total_node_capacity,'edge_capacity':cfg.total_edge_capacity,'node_state_width':int(cfg.node_state_width),
   'max_expressed_nodes':int(cfg.topology_evolution.max_expressed_nodes),'max_expressed_edges':int(cfg.topology_evolution.max_expressed_edges),
   'base_input_width':subject_vm_base_input_port_width(cfg.activation),'epistemic_input_width':25,'full_input_width':subject_vm_input_port_width(cfg.activation),
   'thought_token_width':int(cfg.trace.token_width),'action_output_count':8,
   'entity_reference_token_ports':list(cfg.activation.entity_reference_token_ports),
   'objective_item_reference_token_ports':list(cfg.activation.objective_item_reference_token_ports),
   'candidate_action_token_ports':list(cfg.activation.candidate_action_token_ports),
   'candidate_argument_token_ports':list(cfg.activation.candidate_argument_token_ports),
   'receiver_expressed_nodes':int(st.node_expressed[1].sum()),'receiver_expressed_edges':int(st.edge_expressed[1].sum()),
  },
  'representation_debt':risks,
  'route_decision':{
   'PHYSICAL_PACKET_CONTENT_CAUSAL_READBACK':'SELECT_AS_LAST_MECHANICAL_SEAM',
   'MORE_LOCAL_SHARE_COORD23_SOURCE_MATURATION':'REJECT_AFTER_PHYSICAL',
   'DEDICATED_EPISTEMIC_QUERY_READBACK':'REJECT_AS_MAINLINE_DEPENDENCY',
   'SEMANTIC_DECODER_OR_KNOWLEDGE_ROUTER':'REJECT',
   'CHANGE_PACKET_CODEC':'REJECT_V0900_ALREADY_CLOSED',
   'NGLK_OR_GENOME_ORGANIZATION':'REJECT_NO_HARD_GAP',
   'POST_PHYSICAL_INTEGRATED_REUSE_OR_SHARED_BASIS_ROBUSTNESS':'REQUIRE_REVIEW',
  },
  'simulation_runs':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'new_mechanism':False,
  'next_component':NEXT,
  'claim_boundary':'Architecture/route review only. The recent accepted line uses existing generic SubjectGraph, plasticity and epistemic packet substrate; it establishes source-conditioned mechanism reachability and causal reuse, not natural prevalence or cross-basis semantic generality. Physical packet delivery is admitted as the last local mechanical seam, after which more SHARE/coord23 local maturation is parked.',
 }
 out['canonical_sha256']=canonical_sha256(out); return out

def validate_review(v):
 if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['review_contract_passed']!=v['review_contract_total']: raise RuntimeError([k for k,x in v['review_contracts'].items() if not x])

def main():
 v=build_review(); validate_review(v); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n'); print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['review_contract_passed']}/{v['review_contract_total']}",'network':v['current_network'],'risks':v['representation_debt'],'route':v['route_decision'],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
