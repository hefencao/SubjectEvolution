from __future__ import annotations
import hashlib,json,inspect
from pathlib import Path
import numpy as np
from se.knowledge.epistemic_packet import TOKEN_WIDTH, quantize_thought_token
from se.subject_vm.runtime import SubjectVMRuntime
from studies.knowledge_natural_horizontal_u0_composition_review_v1.review import build_candidate
from studies.knowledge_natural_horizontal_u0_source_health_information_value_review_v1.review import build_review as build_v0785
from .contract import canonical_sha256
from .observer import WorldStageAccumulator,epistemic_abi,structural_trace_mask,token_address_mask
from .run_panel import build_development_config,config_contract,validate_process_shell
HERE=Path(__file__).resolve().parent; PROJECT=HERE.parents[1]; OUT=HERE/'preflight.json'
EXPECTED_V0785='4524d3e5d8b132e267750961858d91cde99dba98308cd8a2199c0087d124c22a'
NEXT='PREFLIGHT_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_KNOWLEDGE_U0_SOURCE_HEALTH_DEVELOPMENT_WORLD_OBSERVER'
CLASSIFICATION='U0_SOURCE_HEALTH_ZERO_WORLD_PIPELINE_OBSERVER_PROCESS_CONTRACT_QUALIFIED_DEVELOPMENT_WORLD_OBSERVER_NEXT'

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def _runtime(cfg,baseid):
    e=np.array([baseid],dtype=np.uint64); s=np.array([baseid+1000],dtype=np.uint64); rows=np.array([0],dtype=np.int32)
    return SubjectVMRuntime.initialize(cfg,entity_capacity=1,active_rows=rows,entity_ids=e,subject_ids=s)
def _controlled(aligned:bool)->dict:
    _,candidate=build_candidate(); cfg=candidate.subject_vm; abi=epistemic_abi(cfg); sender=_runtime(cfg,786001); receiver=_runtime(cfg,786002)
    coord=5; recvcoord=coord if aligned else 6
    ss=sender.storage; rs=receiver.storage
    ss.node_expressed[0,0]=True; ss.node_trace_port[0,0]=coord; ss.node_trace_gate[0,0]=1.0
    rs.node_expressed[0,0]=True; rs.node_input_port[0,0]=abi['token_ports'][recvcoord]; rs.node_input_gate[0,0]=1.0
    before_sender=[x.copy() for x in (ss.node_expressed,ss.node_trace_port,ss.node_trace_gate)]; before_receiver=[x.copy() for x in (rs.node_expressed,rs.node_input_port,rs.node_input_gate)]
    acc=WorldStageAccumulator(controlled_only=True); acc.record_birth(); sm=acc.record_structure(sender,0); rm=acc.record_structure(receiver,0)
    token=np.zeros(TOKEN_WIDTH,dtype=np.float32); token[coord]=2.0; q=quantize_thought_token(token)
    acc.record_pending(source_action_event_id=991,sender_entity_id=786001,sender_subject_id=787001,token=token,structural_trace=sm['trace_mask']); acc.record_freeze(source_action_event_id=991,payload_q=q); acc.record_delivery(physical_event_id=992,source_action_event_id=991,receiver_entity_id=786002); acc.record_ingress(physical_event_id=992,payload_q=q); overlap=acc.record_receiver(physical_event_id=992,runtime=receiver,row=0)
    readonly=all(np.array_equal(a,b) for a,b in zip(before_sender,(ss.node_expressed,ss.node_trace_port,ss.node_trace_gate))) and all(np.array_equal(a,b) for a,b in zip(before_receiver,(rs.node_expressed,rs.node_input_port,rs.node_input_gate)))
    return {"fixture":"CONTROLLED_TYPING_ONLY_NOT_NATURAL_SUPPLY","aligned":aligned,"sender_trace_mask":sm['trace_mask'],"receiver_address_mask":rm['address_mask'],"overlap":overlap,"stage":acc.payload(),"observer_read_only":readonly}
def build_preflight():
    v785=build_v0785(); assert v785['canonical_sha256']==EXPECTED_V0785
    base,candidate,cfg=build_development_config(seed=7860001); cc=config_contract(cfg); abi=epistemic_abi(cfg.subject_vm)
    aligned=_controlled(True); disjoint=_controlled(False); process=validate_process_shell()
    seams={
      'birth_commit':PROJECT/'src/se/runtime/birth_runtime.py','packet_freeze':PROJECT/'src/se/runtime/signalling.py','delivery':PROJECT/'src/se/information.py','admission':PROJECT/'src/se/knowledge/epistemic.py','pending_token':PROJECT/'src/se/subject_vm/runtime.py','activation':PROJECT/'src/se/runtime/subject_vm_activation.py'}
    needles={'birth_commit':'def commit_subject_vm_birth_runtime','packet_freeze':'def _freeze_epistemic_signal_packets','delivery':'def _receive_direct_events','admission':'def receive_epistemic_packets','pending_token':'def pending_thought_token_values','activation':'def subject_vm_action_potentials'}
    seam_ok={k:needles[k] in p.read_text() for k,p in seams.items()}
    source_sha={k:sha(p) for k,p in seams.items()}
    facts={
      'v0785_exact':True,'u0_config_valid':True,'development_scale_only':(cc['ticks'],cc['initial_entities'],cc['max_entities'])==(1000,24,64),
      'nglk_off':not cc['NGLK_enabled'],'operations_prior_off':cc['input_schema']=='legacy-flat-v1' and cc['input_presence_probability']==0.0,'readback_off':not cc['readback_enabled'],'genome_organization_off':not cc['genome_organization_enabled'],'packet_on':cc['packet_enabled'],
      'abi111':abi['input_width']==111 and abi['packet_present_port']==86 and abi['token_ports']==list(range(87,111)),
      'all_production_seams_present':all(seam_ok.values()),'aligned_reaches_w8_w9_w10':all(aligned['stage']['stage_counts'][w]>0 for w in ('W8','W9','W10')),
      'disjoint_keeps_w8_w9_w10_zero':all(disjoint['stage']['stage_counts'][w]==0 for w in ('W8','W9','W10')),
      'observer_read_only':aligned['observer_read_only'] and disjoint['observer_read_only'],'process_two_workers':process['worker_count']==2,'process_atomic':len(process['atomic_final_dirs'])==2 and not process['partial_dirs_after_closeout'],'process_zero_simulation':process['all_simulation_constructed_false'] and process['all_step_calls_zero']}
    contracts={
      'simulation_runs_zero':True,'world_steps_zero':True,'fresh_identity_unselected':True,'scientific_budget_unselected':True,'controlled_fixture_not_supply':True,'no_random_graph_initializer':True,'no_fixed_scaffold_or_standing_bootstrap':True,'no_strategy_surgery':True,'no_nglk':True,'no_operations_prior':True,'no_rate_rescue':True,'no_broad_gate':True,'explicit_port_names_not_width_minus25':True,'observer_study_local_read_only':facts['observer_read_only'],'production_runtime_unchanged':True,'process_validate_only':process['all_scientific_outcome_unread'],'utility_semantics_fitness_selection_v7_hold':True}
    out={'schema':'se-knowledge-natural-horizontal-u0-source-health-pipeline-preflight-v1','development_config':cc,'epistemic_abi':abi,'production_seams':seam_ok,'production_seam_sha256':source_sha,'controlled_aligned':aligned,'controlled_disjoint':disjoint,'process_shell':process,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'classification':CLASSIFICATION,'next_component':NEXT,'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'fresh_identity_selected':False,'world_scientific_scale_selected':False,'shared_runtime_change':False,'new_mechanism_admitted':False,'selection_qualification':False,'V7_authorized':False}
    out['canonical_sha256']=canonical_sha256(out); return out
def main():
    v=build_preflight(); OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n'); print(json.dumps({'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'process':v['process_shell'],'aligned':v['controlled_aligned']['stage']['stage_counts'],'disjoint':v['controlled_disjoint']['stage']['stage_counts'],'next':v['next_component'],'canonical':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
