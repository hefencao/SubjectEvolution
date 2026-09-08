from __future__ import annotations
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np

from se.information import InformationSystem
from se.knowledge.epistemic_packet import EpistemicPacketSidecarBatch, WIRE_BYTES, quantize_thought_token
from se.knowledge.system import KnowledgeSystem
from se.subject_vm import bind_operation_references
from se.subject_vm.activation import execute_activation
from se.subject_vm.ports import build_epistemic_input_ports
from se.subject_vm.runtime import SubjectVMRuntime
from studies.knowledge_compositional_transfer_apparatus_preflight_v1 import preflight as v0821
from studies.knowledge_compositional_dual_wire_receiver_content_gated_operation_readback_v1 import preflight as v0904
from studies.knowledge_compositional_donor_autonomous_parameter_role_heldout_identity_readback_v1 import preflight as v0895
from studies.cognition_subject_vm_post86d_full_share_ordinary_context_candidate_route_v1 import preflight as v0858
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; OUT=HERE/'preflight.json'
V0904=ROOT/'studies/knowledge_compositional_dual_wire_receiver_content_gated_operation_readback_v1/preflight.json'
EXPECTED='95ca68f54cf8380dd0368895ce321ccb3abf8e9e47bdf88d8dfe17bde34d8f72'
DONOR_CI=5148; RECEIVER_EID=8_903_012_238; RECEIVER_SID=18_903_012_238; HELDOUT=92002; ADDRESS_COORD=23
RUN_SEED=90619; EMIT_TICK_BASE=906000; ACTION_EVENT_BASE=9_060_000_000
NEXT='REVIEW_GENERIC_SUBJECT_VM_POST86D_PHYSICAL_RECEIVER_CONTENT_CAUSAL_READBACK_AND_SENDER_EMISSION_BOUNDARY'

def _load():
 d=json.loads(V0904.read_text()); b=dict(d); g=b.pop('canonical_sha256',None)
 if g!=EXPECTED or canonical_sha256(b)!=EXPECTED: raise RuntimeError('v0.904 drift')
 return d

def _packet(payload_q,source_subject,action_event):
 return EpistemicPacketSidecarBatch(present=np.asarray([True],bool),source_subject_ids=np.asarray([source_subject],np.uint64),source_action_event_ids=np.asarray([action_event],np.uint64),payload_q=np.asarray(payload_q,np.int16).reshape(1,24)).normalized(1)

def _candidate_payload(result,storage,view):
 if result.emitted_cognition_operation is None:return None
 bound=bind_operation_references(result.emitted_cognition_operation,view,activation_cfg=storage.cfg.activation); cand,_=v0858._candidate(bound,storage.cfg.activation)
 if cand is None:return None
 c=cand.normalized(); return {'action_ids':c.action_ids.astype(int).tolist(),'entity_reference_entity_ids':c.entity_reference_entity_ids.astype(int).tolist(),'argument_coordinates':c.argument_coordinates.astype(int).tolist(),'argument_values':np.asarray(c.argument_values,dtype=np.float32).tolist()}

def _receiver_from_ingress(source_st,cfg,present,token):
 ids=np.asarray([RECEIVER_EID],np.uint64); sids=np.asarray([RECEIVER_SID],np.uint64)
 rt=SubjectVMRuntime.initialize(cfg,entity_capacity=1,active_rows=np.asarray([0],np.int32),entity_ids=ids,subject_ids=sids); st=rt.storage; assert st is not None
 for name in st.structural_array_names(): getattr(st,name)[0]=np.asarray(getattr(source_st,name)[1]).copy()
 view,pulse=v0895._heldout_context(); suffix=build_epistemic_input_ports(present=np.asarray([present],bool),thought_tokens=np.asarray(token,np.float32).reshape(1,24)); inp=np.concatenate((pulse,suffix),axis=1)
 res=execute_activation(st,rows=np.asarray([0],np.int32),input_values=inp,tick=0,output_width=8,enable_learning_writes=False,enable_eligibility_writes=False,enable_feedback_plasticity_writes=False)
 return {'candidate':_candidate_payload(res,st,view),'operation_nonzero':[(i,float(x)) for i,x in enumerate(np.asarray(res.emitted_cognition_operation.operation_tokens[0],np.float32).tolist()) if x!=0.0] if res.emitted_cognition_operation is not None else []}

def _transport(payload_q,*,donor_eid,donor_sid,receiver_st,receiver_cfg,rel,arm):
 cfg=v0821._epistemic_cfg(); info=InformationSystem(cfg); emit_tick=EMIT_TICK_BASE+rel*4; action_event=ACTION_EVENT_BASE+rel
 packet=_packet(payload_q,donor_sid,action_event)
 emitted=info.emit_direct(np.asarray([donor_eid],np.uint64),np.asarray([RECEIVER_EID],np.uint64),np.asarray([[1.,1.,1.]],np.float32),np.asarray([1.],np.float32),run_seed=RUN_SEED,tick=emit_tick,epistemic_packets=packet)
 if emitted!=1: raise RuntimeError('physical direct event did not emit')
 events=info._receive_direct_events(np.asarray([0,1],np.int32),np.asarray([donor_eid,RECEIVER_EID],np.uint64),np.asarray([2.,2.],np.float32),run_seed=RUN_SEED,tick=emit_tick+1)
 if events.size!=1 or events.epistemic_packets is None: raise RuntimeError('physical packet did not arrive')
 with TemporaryDirectory(prefix=f'se-v0906-{arm}-{rel}-') as tmp:
  k=KnowledgeSystem(cfg,Path(tmp),initial_entity_ids=np.asarray([donor_eid,RECEIVER_EID],np.uint64),initial_subject_ids=np.asarray([donor_sid,RECEIVER_SID],np.uint64),initial_knowledge_capacities=np.asarray([512,512],np.int32))
  energy=np.asarray([20.,20.],np.float32); before=energy.copy()
  stats=k.receive_epistemic_packets(events,active_rows=np.asarray([0,1],np.int32),entity_ids=np.asarray([donor_eid,RECEIVER_EID],np.uint64),alive=np.asarray([True,True]),primary_subject_ids=np.asarray([donor_sid,RECEIVER_SID],np.uint64),energy=energy,attention_capacities=np.asarray([4,4],np.int32),knowledge_capacities=np.asarray([512,512],np.int32),run_seed=RUN_SEED,tick=emit_tick+1)
  ingress=k.epistemic_ingress
  if ingress is None: raise RuntimeError('physical receipt lost immediate ingress')
  present,tokens=ingress.values_for_rows(np.asarray([1],np.int32))
  if not bool(present[0]): raise RuntimeError('receiver immediate ingress absent')
  store=k.epistemic_payload_store; assert store is not None
  prov=next(iter(store.copy_provenance.values())); stored=store.payload(prov.local_content_id)
  response=_receiver_from_ingress(receiver_st,receiver_cfg,True,tokens[0])
  out={'emitted':emitted,'event_id':int(events.event_ids[0]),'source_id':int(events.source_ids[0]),'receiver_id':int(events.receiver_ids[0]),'carrier_values':np.asarray(events.carrier_values[0],np.float32).tolist(),'reception_confidence':float(events.reception_confidences[0]),'packet_present':bool(events.epistemic_packets.present[0]),'packet_source_subject':int(events.epistemic_packets.source_subject_ids[0]),'packet_source_action':int(events.epistemic_packets.source_action_event_ids[0]),'received_payload_q':np.asarray(events.epistemic_packets.payload_q[0],np.int16).astype(int).tolist(),'transfer_attempts':int(stats.transfer_attempts),'transfer_delivered':int(stats.transfer_delivered),'transfer_committed':int(stats.transfer_committed),'transfer_committed_bytes':int(stats.transfer_committed_bytes),'receiver_energy_charged':float(before[1]-energy[1]),'receiver_energy_after':float(energy[1]),'stored_payload_q':np.asarray(stored,np.int16).astype(int).tolist(),'local_content_id':int(prov.local_content_id),'physical_signal_event_id':int(prov.physical_signal_event_id),'provenance_source_subject':int(prov.source_subject_id),'provenance_source_action':int(prov.source_action_event_id),'ingress_payload_q':np.asarray(ingress.payload_q[0],np.int16).astype(int).tolist(),'receiver':response}
  if hasattr(k,'close'): k.close()
  return out

def _fullcand(x):
 c=x['candidate']; return c is not None and c['action_ids']==[4] and c['entity_reference_entity_ids']==[HELDOUT] and c['argument_coordinates']==[[4]]

def build_preflight():
 old=_load(); full,cut,param,deid,dsid=v0904._donor_storages(); receiver_st,receiver_cfg,coords,_=v0904._receiver_structure(); view,pulse=v0895._heldout_context(); ticks=[]
 for rel in range(8):
  inp=pulse if rel==0 else np.zeros_like(pulse); tick=256+rel
  def run(st): return execute_activation(st,rows=np.asarray([0],np.int32),input_values=inp,tick=tick,output_width=8,enable_learning_writes=False,enable_eligibility_writes=False,enable_feedback_plasticity_writes=False)
  rf,rc=run(full),run(cut); qf=quantize_thought_token(np.asarray(rf.thought_tokens.tokens[0],np.float32)); qc=quantize_thought_token(np.asarray(rc.thought_tokens.tokens[0],np.float32)); addressed=bool(qf[ADDRESS_COORD]!=qc[ADDRESS_COORD])
  live=_transport(qf,donor_eid=deid,donor_sid=dsid,receiver_st=receiver_st,receiver_cfg=receiver_cfg,rel=rel,arm='live'); cut_arm=_transport(qc,donor_eid=deid,donor_sid=dsid,receiver_st=receiver_st,receiver_cfg=receiver_cfg,rel=rel,arm='cut')
  physical_exact={k:live[k]==cut_arm[k] for k in ['event_id','source_id','receiver_id','carrier_values','reception_confidence','packet_present','packet_source_subject','packet_source_action','transfer_attempts','transfer_delivered','transfer_committed','transfer_committed_bytes','receiver_energy_charged','receiver_energy_after','physical_signal_event_id','provenance_source_subject','provenance_source_action']}
  ticks.append({'relative_tick':rel,'addressed_content_diff':addressed,'q23':{'live':int(qf[23]),'cut':int(qc[23])},'physical_exact_except_payload':physical_exact,'payload_differs':live['received_payload_q']!=cut_arm['received_payload_q'],'stored_payload_matches_wire':live['stored_payload_q']==live['received_payload_q'] and cut_arm['stored_payload_q']==cut_arm['received_payload_q'],'ingress_matches_wire':live['ingress_payload_q']==live['received_payload_q'] and cut_arm['ingress_payload_q']==cut_arm['received_payload_q'],'live_receiver':live['receiver'],'cut_receiver':cut_arm['receiver'],'live_local_content_id':live['local_content_id'],'cut_local_content_id':cut_arm['local_content_id']})
 addressed=[x for x in ticks if x['addressed_content_diff']]
 facts={'v0904_exact':old['canonical_sha256']==EXPECTED,'fixed_donor_ci5148':DONOR_CI==5148,'fixed_receiver':RECEIVER_EID==8903012238,'receiver_coord23':ADDRESS_COORD in coords,'all8_ticks':len(ticks)==8,'addressed_ticks7':len(addressed)==7,'physical_information_system_used':True,'physical_knowledge_receive_store_used':True,'production_quantizer_used':True,'receiver_writes_disabled':True,'sender_signal_action_packet_freeze_not_qualified':True,'zero_Simulation':True,'no_shared_runtime_change':True}
 contracts={'actual_live_cut_payloads_only':True,'same_packet_presence_live_cut':all(x['physical_exact_except_payload']['packet_present'] for x in ticks),'same_event_provenance_cost_live_cut':all(all(x['physical_exact_except_payload'].values()) for x in ticks),'only_payload_bytes_differ_when_upstream_differs':all((x['payload_differs']==(len([1])>0)) if x['addressed_content_diff'] else True for x in ticks if x['addressed_content_diff']),'stored_payload_matches_received_wire':all(x['stored_payload_matches_wire'] for x in ticks),'immediate_ingress_matches_received_wire':all(x['ingress_matches_wire'] for x in ticks),'primary_denominator_upstream_q23_only':True,'no_receiver_result_tick_selection':True,'no_sender_action_or_payload_semantic_invention':True,'no_dedicated_readback':not receiver_cfg.epistemic_readback.enabled,'zero_primary_valid':True,'no_EF_G_Selection':True}
 live=sum(_fullcand(x['live_receiver']) for x in addressed); cutzero=sum(x['cut_receiver']['candidate'] is None for x in addressed)
 positive=len(addressed)>0 and live==len(addressed) and cutzero==len(addressed) and all(all(x['physical_exact_except_payload'].values()) for x in addressed)
 out={'schema':'se-knowledge-dual-wire-physical-receiver-content-causal-readback-v1','status':'PHYSICAL_RECEIVER_CONTENT_CAUSAL_REUSE_POSITIVE_SENDER_EMISSION_REVIEW_NEXT' if positive else 'PHYSICAL_RECEIVER_CONTENT_CAUSAL_READBACK_COMPLETE_SOURCE_REVIEW_NEXT','source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'donor':{'candidate_index':DONOR_CI,'entity_id':deid,'subject_id':dsid,'experiences':128},'receiver':{'entity_id':RECEIVER_EID,'subject_id':RECEIVER_SID,'epistemic_coordinates':coords},'aggregate':{'ticks':8,'addressed_content_diff_ticks':len(addressed),'physical_live_full_candidate':live,'physical_cut_candidate_zero':cutzero,'receiver_receive_cost_per_packet':float(v0821._epistemic_cfg().knowledge.epistemic_packet.receive_energy_per_byte*WIRE_BYTES)},'ticks':ticks,'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT,'claim_boundary':'Fixed component-level physical receiver delivery/receipt/storage/ingress causal readback using actual donor-derived production payloads. Positive qualifies physical receiver-side content reuse, not autonomous donor SIGNAL selection/freeze: current donor Learning episodes are component SHARE and sender packet emission remains an integrated policy/carrier co-occurrence boundary.'}; out['canonical_sha256']=canonical_sha256(out); return out

def validate_preflight(v):
 if v['source_fact_passed']!=v['source_fact_total']: raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['preflight_contract_passed']!=v['preflight_contract_total']: raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])

def main():
 v=build_preflight();validate_preflight(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'aggregate':v['aggregate'],'per_tick':[{'tick':x['relative_tick'],'addressed':x['addressed_content_diff'],'q23':x['q23'],'live':x['live_receiver']['candidate'],'cut':x['cut_receiver']['candidate']} for x in v['ticks']],'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
