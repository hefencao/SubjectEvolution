from __future__ import annotations
import hashlib,importlib.util,json,sys,tempfile
from pathlib import Path
from types import MethodType
from typing import Any
import numpy as np

PROJECT=Path(__file__).resolve().parents[2];STUDY=Path(__file__).resolve().parent
P586_PATH=PROJECT/'studies/cognition_entity_targeted_movement_basis_invariant_world_diagnostic_pipeline_preflight_v1/preflight.py'
sys.path.insert(0,str(PROJECT/'src'))
from se.policy import Action
from se.runtime.sim import Simulation
from se.subject_vm import SubjectVMRuntime
from se.subject_vm.activation import OP_LINEAR,execute_activation
from se.subject_vm.profiles import unified_subject_vm_capability_config
from se.subject_vm.ports import subject_vm_input_port_names

SCHEMA='se-cognition-subject-vm-operation-token-candidate-time-coactivation-observer-preflight-v1'
MECHANICAL_SEED=5930001;WORLD_STEPS=2

def csha(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def fsha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def load_p586():
 spec=importlib.util.spec_from_file_location('v0593_p586_authority',P586_PATH)
 if spec is None or spec.loader is None:raise RuntimeError('cannot load v0.586 authority')
 m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);return m
P586=load_p586()

def reconstruct_record(record:dict[str,Any],storage,row:int)->tuple[np.ndarray,list[dict[str,Any]]]:
 width=int(storage.cfg.trace.token_width); token=np.zeros(width,dtype=np.float32); parts=[]
 for node in record['node_activations']:
  n=int(node['node_index']);port=int(storage.node_trace_port[row,n]);gate=float(storage.node_trace_gate[row,n]);value=float(node['node_value'])
  if port<0:continue
  contribution=np.float32(value*gate);before=np.float32(token[port]);token[port]+=contribution
  parts.append({'node_index':n,'trace_port':port,'node_value':value,'trace_gate':gate,'float32_contribution':float(contribution),'port_running_sum_before':float(before),'port_running_sum_after':float(token[port])})
 np.clip(token,-float(storage.cfg.trace.token_clip),float(storage.cfg.trace.token_clip),out=token)
 return token,parts

def capture_result(runtime:SubjectVMRuntime,result)->list[dict[str,Any]]:
 if result.contribution_trace is None or result.thought_tokens is None:return []
 batch=result.contribution_trace; tokens=result.thought_tokens
 pos={int(r):i for i,r in enumerate(np.asarray(tokens.rows,dtype=np.int32).tolist())};out=[]
 for row,record in zip(batch.rows.tolist(),batch.records,strict=True):
  i=pos[int(row)];rebuilt,parts=reconstruct_record(record,runtime.storage,int(row))
  expected=np.asarray(tokens.tokens[i],dtype=np.float32)
  if not np.array_equal(rebuilt,expected):raise RuntimeError('candidate-time thought-token reconstruction drift')
  op=result.emitted_cognition_operation;ordinal=None;emitted=bool(tokens.emitted[i])
  if op is not None:
   op_pos={int(r):j for j,r in enumerate(np.asarray(op.rows,dtype=np.int32).tolist())};j=op_pos[int(row)]
   if not np.array_equal(np.asarray(op.operation_tokens[j],np.float32),expected):raise RuntimeError('operation/thought token drift')
   ordinal=int(op.cognition_ordinals[j])
  out.append({'tick':int(tokens.tick),'row':int(row),'cognition_ordinal':ordinal,'emitted':emitted,'tokens':[float(x) for x in expected.tolist()],'positive_ports':[int(x) for x in np.flatnonzero(expected>0).tolist()],'parts':parts})
 return out

def synthetic_fixture(name:str,entries:list[tuple[int,float,float]])->dict[str,Any]:
 cfg=unified_subject_vm_capability_config();rt=SubjectVMRuntime.initialize(cfg,entity_capacity=1,active_rows=np.asarray([0],np.int32),entity_ids=np.asarray([101],np.uint64),subject_ids=np.asarray([201],np.uint64));s=rt.storage;assert s is not None
 s.node_expressed[0]=False;s.edge_expressed[0]=False;s.node_trace_port[0]=-1;s.node_trace_gate[0]=0;s.node_bias[0]=0
 for n,(port,bias,gate) in enumerate(entries):
  s.node_expressed[0,n]=True;s.node_operator_id[0,n]=np.uint16(OP_LINEAR);s.node_activation_phase[0,n]=np.uint16(0);s.node_bias[0,n]=np.float32(bias);s.node_trace_port[0,n]=np.int16(port);s.node_trace_gate[0,n]=np.float32(gate)
 x=np.zeros((1,len(subject_vm_input_port_names(cfg.activation))),np.float32)
 r=execute_activation(s,rows=np.asarray([0],np.int32),input_values=x,tick=0,output_width=len(Action),contribution_trace_rows=np.asarray([0],np.int32),enable_learning_writes=False)
 rows=capture_result(rt,r);tok=np.zeros(24,np.float32) if r.thought_tokens is None else np.asarray(r.thought_tokens.tokens[0],np.float32)
 return {'name':name,'tokens':[float(v) for v in tok.tolist()],'positive_ports':[int(v) for v in np.flatnonzero(tok>0).tolist()],'captured_rows':len(rows),'part_count':0 if not rows else len(rows[0]['parts'])}

def synthetic_contract()->dict[str,Any]:
 cases=[synthetic_fixture('single',[(8,2.0,0.5)]),synthetic_fixture('same-port-sum',[(8,1.0,1.0),(8,2.0,0.5)]),synthetic_fixture('same-port-cancel',[(8,1.0,1.0),(8,-1.0,1.0)]),synthetic_fixture('absent',[]),synthetic_fixture('action-entity-coexpression',[(10,1.0,1.0),(1,2.0,1.0)])]
 by={x['name']:x for x in cases}
 if by['single']['tokens'][8]!=1.0 or by['same-port-sum']['tokens'][8]!=2.0 or by['same-port-cancel']['tokens'][8]!=0.0 or any(by['absent']['tokens']):raise RuntimeError('synthetic aggregation contract drift')
 if by['action-entity-coexpression']['positive_ports']!=[1,10]:raise RuntimeError('synthetic coexpression drift')
 return {'cases':cases,'all_exact':True}

class Observer:
 def __init__(self,runtime:SubjectVMRuntime):self.runtime=runtime;self.records=[];self.calls=0;self.original=runtime.activate
 def install(self):
  original=self.original;observer=self
  def wrapped(_self,**kwargs):
   k=dict(kwargs);rows=np.asarray(k['rows'],dtype=np.int32);k['contribution_trace_rows']=rows
   result=original(**k);observer.calls+=1;observer.records.extend(capture_result(observer.runtime,result));return result
  self.runtime.activate=MethodType(wrapped,self.runtime)
 def restore(self):self.runtime.activate=self.original

def semantic_exact(a:Any,b:Any,label:str)->int:return P586._semantic_exact(a,b,label)
def world_contract()->dict[str,Any]:
 _,cfg=P586.world_config(MECHANICAL_SEED,WORLD_STEPS)
 with tempfile.TemporaryDirectory(prefix='se-v0593-token-observer-') as td:
  root=Path(td);src=Simulation(cfg,root/'src',backend='cpu');initial=np.flatnonzero(src.entities.alive).astype(np.int32);standing=P586.prime_standing(src,initial,seed=MECHANICAL_SEED);ck=root/'standing.sechk';src.save_full_checkpoint(ck);P586.close(src)
  obs=Simulation.from_checkpoint(ck,root/'obs',backend='cpu',until_tick=WORLD_STEPS);ctl=Simulation.from_checkpoint(ck,root/'ctl',backend='cpu',until_tick=WORLD_STEPS);observer=Observer(obs.subject_vm);observer.install()
  try:
   pre=semantic_exact(obs._full_checkpoint_state(),ctl._full_checkpoint_state(),'prestate');steps=[]
   for tick in range(WORLD_STEPS):
    obs.step();ctl.step();state=semantic_exact(obs._full_checkpoint_state(),ctl._full_checkpoint_state(),'world state');semantic_exact(obs.last_intents,ctl.last_intents,'intents');semantic_exact(obs.last_resolutions,ctl.last_resolutions,'resolutions');steps.append({'tick':tick,'state_semantic_leaf_count':state})
   if observer.calls<=0 or len(observer.records)<=0:raise RuntimeError('observer captured no mechanical activation rows')
   ordinals=sorted({r['cognition_ordinal'] for r in observer.records if r['cognition_ordinal'] is not None})
   return {'mechanical_simulation_instances':3,'mechanical_world_step_calls':WORLD_STEPS*2,'standing':standing,'paired_prestate_exact':True,'prestate_semantic_leaf_count':pre,'paired_world_state_exact_every_step':True,'step_reports':steps,'observer_activation_calls':observer.calls,'observer_row_records':len(observer.records),'observed_cognition_ordinals':ordinals,'all_operation_tokens_exactly_reconstructed':True,'observer_shared_state_member':False}
  finally:
   observer.restore();P586.close(obs);P586.close(ctl)

def build()->dict[str,Any]:
 s=synthetic_contract();w=world_contract();body={'schema':SCHEMA,'evidence_class':'MECHANICAL_PREFLIGHT','mechanical_seed':MECHANICAL_SEED,'fresh_scientific_runs':0,'shared_runtime_change':False,'future_fresh_family_selected':False,'synthetic':s,'world':w,'observer_contract':{'uses_existing_contribution_trace_rows':True,'wraps_runtime_activate_study_local_only':True,'calls_original_once_and_returns_original_result':True,'reconstructs_token_from_same_tick_node_value_times_trace_gate':True,'captures_each_runtime_activate_call_including_internal_microsteps':True,'does_not_reexecute_graph':True,'does_not_write_subject_vm_state':True,'candidate_time_structural_snapshot_full_copy_required':False},'classification':'CANDIDATE_TIME_OPERATION_TOKEN_COACTIVATION_OBSERVER_MECHANICALLY_QUALIFIED_SOURCE_FIRST_DIAGNOSTIC_DESIGN_NEXT','claim_boundary':'Nonfresh mechanical observer qualification only. Synthetic token values and mechanical world emissions are not scientific evidence. The wrapper is study-local and does not authorize shared runtime changes, fresh execution, trace sampler/rate changes, Selection or V7.','next_p0':'REVIEW_GENERIC_SUBJECT_VM_OPERATION_TOKEN_CANDIDATE_TIME_COACTIVATION_DIAGNOSTIC_DESIGN_SOURCE_FIRST'};body['canonical_sha256']=csha(body);return body

def main():
 v=build();(STUDY/'preflight.json').write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'classification':v['classification'],'canonical_sha256':v['canonical_sha256'],'observer_calls':v['world']['observer_activation_calls'],'observer_rows':v['world']['observer_row_records']}))
if __name__=='__main__':main()
