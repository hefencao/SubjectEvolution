from __future__ import annotations
from contextlib import AbstractContextManager
import numpy as np
from se.information import InformationSystem
from se.knowledge.epistemic import KnowledgeEpistemicMixin
from se.knowledge.epistemic_packet import TOKEN_WIDTH
from se.runtime import signalling as signalling_module
from se.runtime import sim as sim_module
from se.subject_vm.runtime import SubjectVMRuntime
from studies.knowledge_natural_horizontal_u0_source_health_pipeline_preflight_v1.contract import empty_stage_vector
from studies.knowledge_natural_horizontal_u0_source_health_pipeline_preflight_v1.observer import graph_present,nonzero_mask,structural_trace_mask,token_address_mask
from .contract import CONTENT_SIDECARS
class FormalWorldObserver(AbstractContextManager['FormalWorldObserver']):
 def __init__(self):
  self._saved=[];self.stage=empty_stage_vector();self.content={k:0 for k in CONTENT_SIDECARS};self.calls={'birth':0,'graph':0,'freeze':0,'delivery':0,'receive':0};self.source_actions={};self.physical_events={};self.ingress_events={};self.join_misses={'delivery_without_freeze':0,'ingress_without_delivery':0,'graph_without_source':0}
 def _patch(self,o,n,v):self._saved.append((o,n,getattr(o,n)));setattr(o,n,v)
 def _hit(self,w,n=1):self.stage[w]+=int(n)
 def _structure(self,runtime,row):
  if graph_present(runtime,row):self._hit('W1')
  t=structural_trace_mask(runtime,row);a=token_address_mask(runtime,row)
  if t:self._hit('W2')
  if a:self._hit('W3')
  return t,a
 def __enter__(self):
  ob=sim_module.commit_subject_vm_birth_runtime;og=sim_module.subject_vm_action_potentials;of=signalling_module._freeze_epistemic_signal_packets;od=InformationSystem._receive_direct_events;orx=KnowledgeEpistemicMixin.receive_epistemic_packets;op=SubjectVMRuntime.pending_thought_token_values
  def birth(sim,allocation,parents,newborns):
   z=ob(sim,allocation,parents,newborns);self.calls['birth']+=1;rows=np.asarray(newborns,dtype=np.int32);self._hit('W0',rows.size)
   for row in rows.tolist():self._structure(sim.subject_vm,row)
   return z
  def freeze(sim,*args,**kwargs):
   side=of(sim,*args,**kwargs);self.calls['freeze']+=1;actors=np.asarray(kwargs.get('actors',()),dtype=np.int32)
   if side is None or not actors.size:return side
   side=side.normalized(actors.size);emitted,tokens=op(sim.subject_vm,actors)
   for local in np.flatnonzero(np.asarray(side.present,dtype=bool)).tolist():
    row=int(actors[local]);aid=int(side.source_action_event_ids[local]);token=np.asarray(tokens[local],dtype=np.float32);q=np.asarray(side.payload_q[local],dtype=np.int16);t=structural_trace_mask(sim.subject_vm,row);fm=nonzero_mask(token);qm=nonzero_mask(q)
    self.source_actions[aid]={'trace':t,'float':fm,'quantized':qm};self._hit('W5');self.content['W5_any_packet_freeze']+=1
    if fm:self.content['W5F_sender_float_nonzero_freeze']+=1
    if qm:self.content['W5Q_quantized_nonzero_freeze']+=1
   return side
  def delivery(info,*args,**kwargs):
   ev=od(info,*args,**kwargs);self.calls['delivery']+=1;side=getattr(ev,'epistemic_packets',None)
   if side is None or not int(ev.size):return ev
   side=side.normalized(int(ev.size))
   for pos in np.flatnonzero(np.asarray(side.present,dtype=bool)).tolist():
    aid=int(side.source_action_event_ids[pos]);eid=int(ev.event_ids[pos]);qm=nonzero_mask(np.asarray(side.payload_q[pos],dtype=np.int16));
    if aid not in self.source_actions:self.join_misses['delivery_without_freeze']+=1
    self.physical_events[eid]=aid;self._hit('W6');
    if qm:self.content['W6Q_delivered_quantized_nonzero']+=1
   return ev
  def receive(knowledge,*args,**kwargs):
   stats=orx(knowledge,*args,**kwargs);self.calls['receive']+=1;ing=getattr(knowledge,'epistemic_ingress',None)
   if ing is None:return stats
   ing=ing.normalized()
   for idx,eid0 in enumerate(np.asarray(ing.signal_event_ids,dtype=np.uint64).tolist()):
    eid=int(eid0);qm=nonzero_mask(np.asarray(ing.payload_q[idx],dtype=np.int16))
    if eid not in self.physical_events:self.join_misses['ingress_without_delivery']+=1
    self.ingress_events[eid]=self.physical_events.get(eid);self._hit('W7');
    if qm:self.content['W7Q_ingress_quantized_nonzero']+=1
   return stats
  def graph(sim,active,energy,resources,info):
   self.calls['graph']+=1;rows=np.asarray(active,dtype=np.int32)
   for row in rows.tolist():self._structure(sim.subject_vm,int(row))
   ing=sim.knowledge.epistemic_ingress
   if ing is not None:
    ing=ing.normalized()
    for idx,row in enumerate(np.asarray(ing.rows,dtype=np.int32).tolist()):
     eid=int(ing.signal_event_ids[idx]);aid=self.physical_events.get(eid);addr=set(token_address_mask(sim.subject_vm,int(row)))
     if aid is None or aid not in self.source_actions:self.join_misses['graph_without_source']+=1;continue
     src=self.source_actions[aid]
     if set(src['trace'])&addr:self._hit('W8')
     if set(src['float'])&addr:self._hit('W9')
     if set(src['quantized'])&addr:self._hit('W10')
   z=og(sim,rows,energy,resources,info);emitted,values=op(sim.subject_vm,rows)
   if values.shape!=(rows.size,TOKEN_WIDTH):raise RuntimeError('pending ThoughtToken width drift')
   self._hit('W4',int(np.count_nonzero(np.asarray(emitted,dtype=bool)&np.any(np.asarray(values)!=0.0,axis=1))))
   return z
  self._patch(sim_module,'commit_subject_vm_birth_runtime',birth);self._patch(signalling_module,'_freeze_epistemic_signal_packets',freeze);self._patch(InformationSystem,'_receive_direct_events',delivery);self._patch(KnowledgeEpistemicMixin,'receive_epistemic_packets',receive);self._patch(sim_module,'subject_vm_action_potentials',graph);return self
 def __exit__(self,*args):
  while self._saved:o,n,v=self._saved.pop();setattr(o,n,v)
  return None
 def payload(self):return {'stage_counts':dict(self.stage),'stage_support':{k:bool(v>0) for k,v in self.stage.items()},'content_sidecars':dict(self.content),'content_support':{k:bool(v>0) for k,v in self.content.items()},'call_counts':dict(self.calls),'join_misses':dict(self.join_misses),'source_action_record_count':len(self.source_actions),'physical_event_record_count':len(self.physical_events),'ingress_event_record_count':len(self.ingress_events)}
