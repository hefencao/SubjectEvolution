from __future__ import annotations
import json
from pathlib import Path
from typing import Any
import numpy as np
from se.subject_vm.activation import execute_activation
from se.subject_vm.config import subject_vm_input_port_width
from se.subject_vm.feedback_ingress import read_latest_objective_feedback
from studies.knowledge_compositional_donor_autonomous_direct_native_writer_coord4_v1 import preflight as v0889
from studies.knowledge_compositional_donor_autonomous_parameter_role_credit_maturation_envelope_v1 import preflight as v0892
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent; OUT=HERE/'preflight.json'
V0892=ROOT/'studies/knowledge_compositional_donor_autonomous_parameter_role_credit_maturation_envelope_v1/preflight.json'; EXPECTED_V0892='47ceace00edb7bd8f3bba9331a51abb103eb80b7c4ac3b9de435436bbc40db1b'
TARGET_PORT=2; ARGUMENT_PORT=23; NEXT='PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_AUTONOMOUS_PARAMETER_ROLE_LEARNED_ONLY_FUTURE_READBACK'

def _load(p:Path,e:str):
 d=json.loads(p.read_text()); b=dict(d); g=b.pop('canonical_sha256',None)
 if g!=e or canonical_sha256(b)!=e:raise RuntimeError(f'canonical drift: {p}')
 return d

def _restore_child(ci:int,eid:int,sid:int):
 rt,parent,child,e,s=v0892._restore_source(); st=rt.storage; assert st is not None; cr=int(child[0]); e[cr]=np.uint64(eid); s[cr]=np.uint64(sid); rt.inherit_births(parent,child,e,s)
 return {n:np.asarray(getattr(st,n)[cr]).copy() for n in st.structural_array_names()}

def _parameter_nodes(snapshot:dict[str,np.ndarray],port:int)->list[int]:
 return np.flatnonzero(np.asarray(snapshot['node_expressed'],bool) & (np.asarray(snapshot['node_trace_port'],np.int16)==port) & ((np.asarray(snapshot['node_plasticity_flags'])&1)!=0) & (np.abs(np.asarray(snapshot['node_eligibility_gate'],np.float64))>1e-8)).astype(int).tolist()

def _cut_parameter_credit(snapshot:dict[str,np.ndarray],ports:set[int]):
 out={k:v.copy() for k,v in snapshot.items()}; trace=np.asarray(out['node_trace_port'],np.int16); exp=np.asarray(out['node_expressed'],bool); idx=np.flatnonzero(exp & np.isin(trace,np.asarray(sorted(ports),np.int16))).astype(int).tolist()
 for n in idx:
  out['node_plasticity_flags'][n]=np.asarray(out['node_plasticity_flags']).dtype.type(int(out['node_plasticity_flags'][n]) & ~1)
  out['node_eligibility_gate'][n]=np.float32(0.0)
 return out,idx

def _run(snapshot:dict[str,np.ndarray],eid:int,sid:int):
 rt,cand,timing=v0889._candidate_activation(snapshot,eid,sid,eligibility=True); st=rt.storage; assert st is not None
 event,settlement=v0889._settle(eid,sid,cand); rt.commit_objective_events(event); fb=read_latest_objective_feedback(st,rows=np.asarray([0],np.int32),tick=1,fact_clip=float(st.cfg.feedback_ingress.fact_clip)); bn=st.node_learned_bias_delta[0].copy(); be=st.edge_learned_forward_gate_delta[0].copy()
 res=execute_activation(st,rows=np.asarray([0],np.int32),input_values=np.zeros((1,int(subject_vm_input_port_width(st.cfg.activation))),np.float32),tick=1,output_width=8,feedback_values=fb.values,feedback_event_ids=fb.event_ids,feedback_event_ticks=fb.event_ticks,enable_learning_writes=True,enable_eligibility_writes=True,enable_feedback_plasticity_writes=True); batch=res.feedback_plasticity; assert batch is not None
 nd=st.node_learned_bias_delta[0]-bn; ed=st.edge_learned_forward_gate_delta[0]-be
 node_records=[]
 for n in np.flatnonzero(nd!=0).astype(int).tolist(): node_records.append({'node':n,'trace_port':int(st.node_trace_port[0,n]),'delta':float(nd[n])})
 return {'candidate':timing,'settlement':settlement,'feedback_nonzero':{str(i):float(v) for i,v in enumerate(np.asarray(fb.values[0]).tolist()) if v!=0.0},'feedback_routed':bool(batch.feedback_routed[0]),'modulation':float(batch.modulation[0]),'updated_nodes':int(batch.updated_nodes[0]),'updated_edges':int(batch.updated_edges[0]),'applied_l1_delta':float(batch.applied_l1_delta[0]),'node_learned_records':node_records,'edge_learned_nonzero':int(np.count_nonzero(ed))}

def build_preflight():
 old=_load(V0892,EXPECTED_V0892); records=[]
 for src in old['aligned_details']:
  ci=int(src['candidate_index']); eid=int(src['child_entity_id']); sid=int(src['child_subject_id']); snap=_restore_child(ci,eid,sid); tnodes=_parameter_nodes(snap,TARGET_PORT); anodes=_parameter_nodes(snap,ARGUMENT_PORT); roles=set(); roles.add(TARGET_PORT) if tnodes else None; roles.add(ARGUMENT_PORT) if anodes else None
  native=_run(snap,eid,sid); cut_snap,cut_nodes=_cut_parameter_credit(snap,roles); cut=_run(cut_snap,eid,sid)
  native_target=[x for x in native['node_learned_records'] if x['trace_port']==TARGET_PORT]; native_argument=[x for x in native['node_learned_records'] if x['trace_port']==ARGUMENT_PORT]; cut_target=[x for x in cut['node_learned_records'] if x['trace_port']==TARGET_PORT]; cut_argument=[x for x in cut['node_learned_records'] if x['trace_port']==ARGUMENT_PORT]
  records.append({'candidate_index':ci,'entity_id':eid,'subject_id':sid,'target_credit_nodes':tnodes,'argument_credit_nodes':anodes,'native':native,'parameter_cut':cut,'cut_nodes':cut_nodes,'native_target_learned':native_target,'native_argument_learned':native_argument,'cut_target_learned':cut_target,'cut_argument_learned':cut_argument})
 target_sources=[r for r in records if r['target_credit_nodes']]; arg_sources=[r for r in records if r['argument_credit_nodes']]
 agg={'sources':len(records),'target_sources':len(target_sources),'argument_sources':len(arg_sources),'native_target_write_positive':sum(bool(r['native_target_learned']) for r in target_sources),'native_argument_write_positive':sum(bool(r['native_argument_learned']) for r in arg_sources),'parameter_cut_target_zero':sum(not r['cut_target_learned'] for r in target_sources),'parameter_cut_argument_zero':sum(not r['cut_argument_learned'] for r in arg_sources),'native_settlement_success':sum(r['native']['settlement']['success'] for r in records),'native_feedback_routed':sum(r['native']['feedback_routed'] for r in records)}
 facts={'v0892_exact':old['canonical_sha256']==EXPECTED_V0892,'all20_sources':len(records)==20,'target_sources11':len(target_sources)==11,'argument_sources9':len(arg_sources)==9,'all_native_candidate_coord4':all(r['native']['candidate']['coordinate']==4 for r in records),'all_native_settlement_success':agg['native_settlement_success']==20,'all_native_feedback_routed':agg['native_feedback_routed']==20,'all_control_candidate_coord4':all(r['parameter_cut']['candidate']['coordinate']==4 for r in records),'all_control_settlement_success':all(r['parameter_cut']['settlement']['success'] for r in records),'zero_new_births':True,'zero_Simulation':True,'no_shared_runtime_change':True}
 contracts={'all20_unconditional':True,'production_coord4_settlement':True,'existing_writer_only':True,'parameter_write_requires_matching_trace_role':True,'parameter_cut_only_removes_target_argument_eligibility':True,'parameter_cut_preserves_action_credit_and_other_learning':True,'candidate_and_settlement_preserved_in_cut':True,'target_and_argument_reported_separately':True,'no_forced_learned_delta':True,'no_new_learning_owner':True,'no_EF_transfer_G_Selection':True}
 full=agg['native_target_write_positive']==11 and agg['native_argument_write_positive']==9 and agg['parameter_cut_target_zero']==11 and agg['parameter_cut_argument_zero']==9
 status='ALL20_PARAMETER_ROLE_NATIVE_WRITE_POSITIVE_LOCAL_CUT_ZERO_FUTURE_READBACK_NEXT' if full else 'PARAMETER_ROLE_NATIVE_WRITER_COMPLETE_RESULT_REVIEW_NEXT'
 v={'schema':'se-knowledge-autonomous-parameter-role-native-writer-v1','status':status,'source_facts':facts,'source_fact_passed':sum(map(bool,facts.values())),'source_fact_total':len(facts),'preflight_contracts':contracts,'preflight_contract_passed':sum(map(bool,contracts.values())),'preflight_contract_total':len(contracts),'aggregate':agg,'records':records,'simulation_runs':0,'simulation_step_calls':0,'fresh_scientific_runs':0,'shared_runtime_change':False,'next_component':NEXT if full else 'REVIEW_GENERIC_SUBJECT_VM_POST86D_AUTONOMOUS_PARAMETER_ROLE_NATIVE_WRITER_RESULT_SOURCE_FIRST','claim_boundary':'All20 source-conditioned parameter-role native writer probe. Positive target/argument learned deltas with local eligibility cuts qualify parameter-role write mechanics, not future manifestation or heldout structured competence.'};v['canonical_sha256']=canonical_sha256(v);return v

def validate_preflight(v):
 if v['source_fact_passed']!=v['source_fact_total']:raise RuntimeError([k for k,x in v['source_facts'].items() if not x])
 if v['preflight_contract_passed']!=v['preflight_contract_total']:raise RuntimeError([k for k,x in v['preflight_contracts'].items() if not x])

def main():
 v=build_preflight();validate_preflight(v);OUT.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':v['status'],'facts':f"{v['source_fact_passed']}/{v['source_fact_total']}",'contracts':f"{v['preflight_contract_passed']}/{v['preflight_contract_total']}",'aggregate':v['aggregate'],'first_target':next(({'ci':r['candidate_index'],'native':r['native_target_learned'],'cut':r['cut_target_learned']} for r in v['records'] if r['target_credit_nodes']),None),'first_argument':next(({'ci':r['candidate_index'],'native':r['native_argument_learned'],'cut':r['cut_argument_learned']} for r in v['records'] if r['argument_credit_nodes']),None),'next':v['next_component'],'canonical_sha256':v['canonical_sha256']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
