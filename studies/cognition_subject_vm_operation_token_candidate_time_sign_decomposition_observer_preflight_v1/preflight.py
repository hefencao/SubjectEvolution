from __future__ import annotations
import hashlib,importlib.util,json,sys,tempfile
from collections import Counter
from pathlib import Path
from types import MethodType
from typing import Any
import numpy as np
PROJECT=Path(__file__).resolve().parents[2];STUDY=Path(__file__).resolve().parent
P593_PATH=PROJECT/'studies/cognition_subject_vm_operation_token_candidate_time_coactivation_observer_preflight_v1/preflight.py'
sys.path.insert(0,str(PROJECT/'src'))
from se.policy import Action
from se.runtime.sim import Simulation
from se.subject_vm import SubjectVMRuntime
from se.subject_vm.activation import OP_LINEAR,execute_activation
from se.subject_vm.ports import subject_vm_input_port_names
from se.subject_vm.profiles import unified_subject_vm_capability_config
SCHEMA='se-cognition-subject-vm-operation-token-candidate-time-sign-decomposition-observer-preflight-v1';MECH=6010001;STEPS=2

def c(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def load593():
 spec=importlib.util.spec_from_file_location('v0601_p593_authority',P593_PATH)
 if spec is None or spec.loader is None:raise RuntimeError('cannot load v0.593')
 m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);return m
P593=load593();P586=P593.P586

def families(cfg):
 a=cfg.activation;r=cfg.thought_event.recall.request_emission
 return {'entity':tuple(a.entity_reference_token_ports),'relation':tuple(a.relation_reference_token_ports),'item':tuple(a.objective_item_reference_token_ports),'action':tuple(a.candidate_action_token_ports),'argument':tuple(a.candidate_argument_token_ports),'query':tuple(r.query_token_ports)}
def sign(v:float)->str:return 'positive' if v>0 else ('negative' if v<0 else 'zero')

class SignAccumulator:
 def __init__(self,cfg):self.f=families(cfg);self.calls=0;self.rows=0;self.family={k:Counter() for k in self.f}
 def consume(self,runtime,result):
  if result.contribution_trace is None or result.thought_tokens is None:return
  s=runtime.storage;assert s is not None;self.calls+=1
  token_pos={int(r):i for i,r in enumerate(np.asarray(result.thought_tokens.rows,np.int32).tolist())}
  for row,record in zip(result.contribution_trace.rows.tolist(),result.contribution_trace.records,strict=True):
   self.rows+=1;expected=np.asarray(result.thought_tokens.tokens[token_pos[int(row)]],np.float32);rebuilt,_=P593.reconstruct_record(record,s,int(row))
   if not np.array_equal(rebuilt,expected):raise RuntimeError('token reconstruction drift')
   family_ports={k:set(map(int,v)) for k,v in self.f.items()}
   for node in record['node_activations']:
    n=int(node['node_index']);port=int(s.node_trace_port[row,n])
    if port<0:continue
    gate=float(s.node_trace_gate[row,n]);value=float(node['node_value']);product=float(np.float32(value*gate))
    for name,ports in family_ports.items():
     if port not in ports:continue
     m=self.family[name];m['projecting_nodes']+=1;m['node_value_'+sign(value)]+=1;m['trace_gate_'+sign(gate)]+=1;m['product_'+sign(product)]+=1
     for field in ('bias_value','input_contribution','recall_contribution','feedback_contribution','incoming_edge_contribution','retention_contribution','accumulator','operator_argument'):
      m[field+'_'+sign(float(node[field]))]+=1
 def payload(self):return {'calls':self.calls,'rows':self.rows,'families':{k:dict(v) for k,v in self.family.items()},'full_node_tapes_persisted':False,'node_identity_lists_persisted':False}

class Observer:
 def __init__(self,rt):self.rt=rt;self.original=rt.activate;self.acc=SignAccumulator(rt.cfg)
 def install(self):
  original=self.original;owner=self
  def wrapped(_self,**kw):
   k=dict(kw);k['contribution_trace_rows']=np.asarray(k['rows'],np.int32);res=original(**k);owner.acc.consume(owner.rt,res);return res
  self.rt.activate=MethodType(wrapped,self.rt)
 def restore(self):self.rt.activate=self.original

def fixture(name,*,bias:float,gate:float,input_value:float=0,input_gate:float=0):
 cfg=unified_subject_vm_capability_config();rt=SubjectVMRuntime.initialize(cfg,entity_capacity=1,active_rows=np.array([0],np.int32),entity_ids=np.array([11],np.uint64),subject_ids=np.array([21],np.uint64));s=rt.storage;assert s is not None
 s.node_expressed[0]=False;s.edge_expressed[0]=False;s.node_trace_port[0]=-1;s.node_trace_gate[0]=0;s.node_bias[0]=0;s.node_input_port[0]=-1;s.node_input_gate[0]=0
 s.node_expressed[0,0]=True;s.node_operator_id[0,0]=np.uint16(OP_LINEAR);s.node_activation_phase[0,0]=0;s.node_bias[0,0]=np.float32(bias);s.node_trace_port[0,0]=8;s.node_trace_gate[0,0]=np.float32(gate)
 x=np.zeros((1,len(subject_vm_input_port_names(cfg.activation))),np.float32)
 if input_gate!=0:s.node_input_port[0,0]=0;s.node_input_gate[0,0]=np.float32(input_gate);x[0,0]=np.float32(input_value)
 r=execute_activation(s,rows=np.array([0],np.int32),input_values=x,tick=0,output_width=len(Action),contribution_trace_rows=np.array([0],np.int32),enable_learning_writes=False);a=SignAccumulator(cfg);a.consume(rt,r);return {'name':name,'payload':a.payload(),'token':float(r.thought_tokens.tokens[0,8])}
def synthetic():
 cases=[fixture('positive-node-positive-gate',bias=1,gate=1),fixture('positive-node-negative-gate',bias=1,gate=-1),fixture('negative-node-positive-gate',bias=-1,gate=1),fixture('zero-node-positive-gate',bias=0,gate=1),fixture('positive-input-driven',bias=0,gate=1,input_value=2,input_gate=.5)]
 b={x['name']:x for x in cases};A=lambda n:b[n]['payload']['families']['action']
 assert A('positive-node-positive-gate')['node_value_positive']==1 and A('positive-node-positive-gate')['product_positive']==1
 assert A('positive-node-negative-gate')['node_value_positive']==1 and A('positive-node-negative-gate')['trace_gate_negative']==1 and A('positive-node-negative-gate')['product_negative']==1
 assert A('negative-node-positive-gate')['node_value_negative']==1 and A('negative-node-positive-gate')['product_negative']==1
 assert A('zero-node-positive-gate')['node_value_zero']==1 and A('zero-node-positive-gate')['product_zero']==1
 assert A('positive-input-driven')['input_contribution_positive']==1 and A('positive-input-driven')['node_value_positive']==1
 return {'cases':cases,'component_sign_cases_exact':True}
def world():
 _,cfg=P586.world_config(MECH,STEPS)
 with tempfile.TemporaryDirectory(prefix='se-v0601-sign-observer-') as td:
  root=Path(td);src=Simulation(cfg,root/'src',backend='cpu');initial=np.flatnonzero(src.entities.alive).astype(np.int32);standing=P586.prime_standing(src,initial,seed=MECH);ck=root/'standing.sechk';src.save_full_checkpoint(ck);P586.close(src)
  obs=Simulation.from_checkpoint(ck,root/'obs',backend='cpu',until_tick=STEPS);ctl=Simulation.from_checkpoint(ck,root/'ctl',backend='cpu',until_tick=STEPS);o=Observer(obs.subject_vm);o.install()
  try:
   P586._semantic_exact(obs._full_checkpoint_state(),ctl._full_checkpoint_state(),'pre');sizes=[]
   for _ in range(STEPS):obs.step();ctl.step();P586._semantic_exact(obs._full_checkpoint_state(),ctl._full_checkpoint_state(),'state');P586._semantic_exact(obs.last_intents,ctl.last_intents,'intents');sizes.append(len(json.dumps(o.acc.payload(),sort_keys=True,separators=(',',':'))))
   p=o.acc.payload();return {'mechanical_simulation_instances':3,'mechanical_world_step_calls':4,'standing':standing,'paired_world_state_exact_every_step':True,'observer_calls':p['calls'],'observer_rows':p['rows'],'payload_json_bytes_after_each_step':sizes,'payload_growth_bytes':sizes[-1]-sizes[0],'bounded_payload':True,'full_node_tapes_persisted':False,'node_identity_lists_persisted':False,'payload':p}
  finally:o.restore();P586.close(obs);P586.close(ctl)
def build():
 s=synthetic();w=world();body={'schema':SCHEMA,'evidence_class':'MECHANICAL_PREFLIGHT','mechanical_seed':MECH,'fresh_scientific_runs':0,'shared_runtime_change':False,'synthetic':s,'world':w,'observer_contract':{'generic_families':['entity','relation','item','action','argument','query'],'node_value_sign':True,'trace_gate_sign':True,'product_sign':True,'component_fields':['bias_value','input_contribution','recall_contribution','feedback_contribution','incoming_edge_contribution','retention_contribution','accumulator','operator_argument'],'uses_existing_contribution_trace_rows':True,'does_not_reexecute_graph':True,'bounded_counts_only':True,'full_node_tapes_persisted':False,'node_identity_lists_persisted':False,'observer_changes_world_state':False},'classification':'CANDIDATE_TIME_COMPONENT_SIGN_DECOMPOSITION_OBSERVER_MECHANICALLY_QUALIFIED_INFORMATION_VALUE_REVIEW_NEXT','claim_boundary':'Nonfresh mechanical observer qualification only. Mechanical component signs are not scientific evidence. No fresh execution, shared runtime change, trace sampler/rate/generation/selector/binder change, Selection or V7.','next_p0':'REVIEW_GENERIC_SUBJECT_VM_OPERATION_TOKEN_CANDIDATE_TIME_SIGN_DECOMPOSITION_FRESH_INFORMATION_VALUE_SOURCE_FIRST'};body['canonical_sha256']=c(body);return body
if __name__=='__main__':
 v=build();(STUDY/'preflight.json').write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'classification':v['classification'],'canonical_sha256':v['canonical_sha256'],'calls':v['world']['observer_calls'],'rows':v['world']['observer_rows']}))
