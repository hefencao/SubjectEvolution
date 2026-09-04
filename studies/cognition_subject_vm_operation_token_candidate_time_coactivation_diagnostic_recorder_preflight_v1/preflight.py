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
from se.subject_vm.profiles import unified_subject_vm_capability_config
from se.subject_vm.ports import subject_vm_input_port_names
SCHEMA='se-cognition-subject-vm-operation-token-candidate-time-coactivation-diagnostic-recorder-preflight-v1';MECH=5950001;STEPS=2

def c(v:Any)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def load593():
 spec=importlib.util.spec_from_file_location('v0595_p593_authority',P593_PATH)
 if spec is None or spec.loader is None:raise RuntimeError('load v593 failed')
 m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);return m
P593=load593();P586=P593.P586

def families(cfg):
 a=cfg.activation;r=cfg.thought_event.recall.request_emission
 return {'entity':tuple(a.entity_reference_token_ports),'relation':tuple(a.relation_reference_token_ports),'item':tuple(a.objective_item_reference_token_ports),'action':tuple(a.candidate_action_token_ports),'argument':tuple(a.candidate_argument_token_ports),'query':tuple(r.query_token_ports)}

class Accumulator:
 def __init__(self,cfg):
  self.f=families(cfg);self.calls=0;self.rows=0;self.family={k:Counter() for k in self.f};self.co=Counter();self.ordinal=Counter();self.candidate=Counter()
 def consume(self,runtime,result):
  if result.contribution_trace is None or result.thought_tokens is None:return
  storage=runtime.storage;assert storage is not None;batch=result.contribution_trace;tokens=result.thought_tokens;tp=np.asarray(tokens.tokens,np.float32);pos={int(r):i for i,r in enumerate(tokens.rows.tolist())};cand=set()
  b=runtime.last_emitted_action_candidates
  if b is not None:cand={int(r) for r in np.asarray(b.rows,np.int32).tolist()}
  self.calls+=1
  for row,record in zip(batch.rows.tolist(),batch.records,strict=True):
   self.rows+=1;i=pos[int(row)];tok=tp[i];ordinal=int(result.emitted_cognition_operation.cognition_ordinals[i]) if result.emitted_cognition_operation is not None else 0;self.ordinal[ordinal]+=1
   executed={int(n['node_index']) for n in record['node_activations']};active=np.asarray(storage.node_expressed[row],bool)&(np.asarray(storage.node_trace_port[row])>=0)&(np.asarray(storage.node_trace_gate[row])!=0);ports=np.asarray(storage.node_trace_port[row],np.int16)
   _,parts=P593.reconstruct_record(record,storage,int(row));byport={}
   for q in parts:byport.setdefault(int(q['trace_port']),[]).append(float(q['float32_contribution']))
   positive_groups={}
   for name,pp in self.f.items():
    pset=set(map(int,pp));struct_nodes=[n for n in np.flatnonzero(active).tolist() if int(ports[n]) in pset];exec_nodes=[n for n in struct_nodes if n in executed];vals=[tok[p] for p in pp]
    m=self.family[name];m['rows']+=1;m['structural']+=int(bool(struct_nodes));m['executed']+=int(bool(exec_nodes));m['nonzero']+=int(any(v!=0 for v in vals));m['positive']+=int(any(v>0 for v in vals));pc=sum(v>0 for v in vals);m['exact_one']+=int(pc==1);m['multi_positive']+=int(pc>1)
    cancellation=False
    for p in pp:
     xs=byport.get(int(p),[])
     if xs and any(x!=0 for x in xs) and np.float32(tok[p])==0:cancellation=True
    m['cancellation']+=int(cancellation);positive_groups[name]=pc
   self.co['action_entity']+=int(positive_groups['action']>0 and positive_groups['entity']>0);self.co['action_argument']+=int(positive_groups['action']>0 and positive_groups['argument']>0);self.co['action_relation']+=int(positive_groups['action']>0 and positive_groups['relation']>0);self.co['action_item']+=int(positive_groups['action']>0 and positive_groups['item']>0);self.co['action_entity_argument']+=int(positive_groups['action']>0 and positive_groups['entity']>0 and positive_groups['argument']>0)
   self.candidate['emitted']+=int(int(row) in cand);self.candidate['action_zero']+=int(positive_groups['action']==0);self.candidate['action_multi']+=int(positive_groups['action']>1);self.candidate['entity_zero']+=int(positive_groups['entity']==0);self.candidate['entity_single']+=int(positive_groups['entity']==1);self.candidate['entity_multi']+=int(positive_groups['entity']>1);self.candidate['argument_multi']+=int(positive_groups['argument']>1)
 def payload(self):return {'calls':self.calls,'rows':self.rows,'families':{k:dict(v) for k,v in self.family.items()},'coexpression':dict(self.co),'ordinals':{str(k):v for k,v in sorted(self.ordinal.items())},'candidate':dict(self.candidate),'bounded_keys':sum(len(v) for v in self.family.values())+len(self.co)+len(self.ordinal)+len(self.candidate)}

class StreamingObserver:
 def __init__(self,rt):self.rt=rt;self.original=rt.activate;self.acc=Accumulator(rt.cfg)
 def install(self):
  original=self.original;owner=self
  def wrapped(_self,**kw):
   k=dict(kw);k['contribution_trace_rows']=np.asarray(k['rows'],np.int32);r=original(**k);owner.acc.consume(owner.rt,r);return r
  self.rt.activate=MethodType(wrapped,self.rt)
 def restore(self):self.rt.activate=self.original

def fixture(name,entries,tick=0,periods=None):
 cfg=unified_subject_vm_capability_config();rt=SubjectVMRuntime.initialize(cfg,entity_capacity=1,active_rows=np.array([0],np.int32),entity_ids=np.array([11],np.uint64),subject_ids=np.array([21],np.uint64));s=rt.storage;assert s is not None;s.node_expressed[0]=False;s.edge_expressed[0]=False;s.node_trace_port[0]=-1;s.node_trace_gate[0]=0;s.node_bias[0]=0
 for n,(port,bias,gate) in enumerate(entries):s.node_expressed[0,n]=True;s.node_operator_id[0,n]=np.uint16(OP_LINEAR);s.node_activation_phase[0,n]=0;s.node_activation_period[0,n]=np.uint16(1 if periods is None else periods[n]);s.node_bias[0,n]=np.float32(bias);s.node_trace_port[0,n]=np.int16(port);s.node_trace_gate[0,n]=np.float32(gate)
 x=np.zeros((1,len(subject_vm_input_port_names(cfg.activation))),np.float32);r=execute_activation(s,rows=np.array([0],np.int32),input_values=x,tick=tick,output_width=len(Action),contribution_trace_rows=np.array([0],np.int32),enable_learning_writes=False);a=Accumulator(cfg);a.consume(rt,r);return {'name':name,'payload':a.payload(),'tokens':[] if r.thought_tokens is None else [float(x) for x in r.thought_tokens.tokens[0].tolist()]}

def synthetic():
 cases=[fixture('absent',[]),fixture('structural-not-executed',[(8,1,1)],tick=1,periods=[2]),fixture('positive',[(8,1,1)]),fixture('negative',[(8,-1,1)]),fixture('cancel',[(8,1,1),(8,-1,1)]),fixture('action-multi',[(8,1,1),(9,1,1)]),fixture('action-entity',[(10,1,1),(1,1,1)])];b={x['name']:x for x in cases}
 assert b['structural-not-executed']['payload']['families']['action']['structural']==1 and b['structural-not-executed']['payload']['families']['action']['executed']==0
 assert b['cancel']['payload']['families']['action']['cancellation']==1 and b['action-multi']['payload']['families']['action']['multi_positive']==1 and b['action-entity']['payload']['coexpression']['action_entity']==1
 return {'cases':cases,'all_stage_classes_exercised':True}

def world():
 _,cfg=P586.world_config(MECH,STEPS)
 with tempfile.TemporaryDirectory(prefix='se-v0595-stream-rec-') as td:
  root=Path(td);src=Simulation(cfg,root/'src',backend='cpu');initial=np.flatnonzero(src.entities.alive).astype(np.int32);standing=P586.prime_standing(src,initial,seed=MECH);ck=root/'s.sechk';src.save_full_checkpoint(ck);P586.close(src);o=Simulation.from_checkpoint(ck,root/'o',backend='cpu',until_tick=STEPS);c0=Simulation.from_checkpoint(ck,root/'c',backend='cpu',until_tick=STEPS);obs=StreamingObserver(o.subject_vm);obs.install()
  try:
   P586._semantic_exact(o._full_checkpoint_state(),c0._full_checkpoint_state(),'pre');sizes=[]
   for _ in range(STEPS):o.step();c0.step();P586._semantic_exact(o._full_checkpoint_state(),c0._full_checkpoint_state(),'state');P586._semantic_exact(o.last_intents,c0.last_intents,'intents');sizes.append(len(json.dumps(obs.acc.payload(),sort_keys=True)))
   pay=obs.acc.payload();return {'mechanical_simulation_instances':3,'mechanical_world_step_calls':4,'standing':standing,'paired_world_state_exact_every_step':True,'accumulator_calls':pay['calls'],'accumulator_rows':pay['rows'],'payload_json_bytes_after_each_step':sizes,'payload_growth_bytes':sizes[-1]-sizes[0] if len(sizes)>1 else 0,'full_node_tapes_persisted':False,'bounded_aggregate_payload':True,'payload':pay}
  finally:obs.restore();P586.close(o);P586.close(c0)

def build():
 s=synthetic();w=world();body={'schema':SCHEMA,'evidence_class':'MECHANICAL_PREFLIGHT','mechanical_seed':MECH,'fresh_scientific_runs':0,'shared_runtime_change':False,'synthetic':s,'world':w,'recorder_contract':{'generic_families':['entity','relation','item','action','argument','query'],'source_row_lists_persisted':False,'full_node_tapes_persisted':False,'aggregate_counts_only':True,'first_hit_extension_allowed_future':True,'candidate_time_stable_ids_required':False,'uses_v0593_exact_token_reconstruction':True,'observer_changes_runtime_state':False},'classification':'GENERIC_CANDIDATE_TIME_COACTIVATION_STREAMING_RECORDER_MECHANICALLY_QUALIFIED_INFORMATION_VALUE_REVIEW_NEXT','claim_boundary':'Nonfresh mechanical recorder qualification only. Mechanical count values are not scientific evidence. No fresh family, shared runtime change, trace sampler/rate change, Selection or V7 is authorized.','next_p0':'REVIEW_GENERIC_SUBJECT_VM_OPERATION_TOKEN_CANDIDATE_TIME_COACTIVATION_FRESH_DIAGNOSTIC_INFORMATION_VALUE_SOURCE_FIRST'};body['canonical_sha256']=c(body);return body
if __name__=='__main__':
 v=build();(STUDY/'preflight.json').write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps({'classification':v['classification'],'canonical_sha256':v['canonical_sha256'],'calls':v['world']['accumulator_calls'],'rows':v['world']['accumulator_rows']}))
