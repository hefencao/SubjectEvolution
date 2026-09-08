from __future__ import annotations
from contextlib import AbstractContextManager
from typing import Any
import numpy as np
from se.knowledge.epistemic import KnowledgeEpistemicMixin
from se.knowledge.epistemic_packet import EpistemicPacketSidecarBatch
from se.runtime import signalling as signalling_module, sim as sim_module

class PacketPayloadSubstitution(AbstractContextManager['PacketPayloadSubstitution']):
 def __init__(self,lookup:dict[tuple[int,int],np.ndarray],*,strict:bool=True):self.lookup=lookup;self.strict=strict;self._saved=None;self.accounting={'present_packets':0,'lookup_hits':0,'payload_changed':0,'missing_keys':0}
 def __enter__(self):
  original=signalling_module._freeze_epistemic_signal_packets;self._saved=original
  def wrapped(simulation,*args,**kwargs):
   side=original(simulation,*args,**kwargs);actors=np.asarray(kwargs.get('actors',()),dtype=np.int32)
   if side is None or actors.size==0:return side
   side=side.normalized(actors.size);present=np.asarray(side.present,dtype=bool);payload=np.asarray(side.payload_q,dtype=np.int16).copy();entity=np.asarray(simulation.entities.entity_id[actors],dtype=np.uint64);tick=int(simulation.tick)
   for i in np.flatnonzero(present).tolist():
    self.accounting['present_packets']+=1;key=(tick,int(entity[i]));value=self.lookup.get(key)
    if value is None:
     self.accounting['missing_keys']+=1
     if self.strict:raise RuntimeError(f'packet substitution lookup missing {key}')
     continue
    v=np.asarray(value,dtype=np.int16)
    if v.shape!=(24,):raise RuntimeError('substitution payload width drifted')
    self.accounting['lookup_hits']+=1
    if not np.array_equal(payload[i],v):self.accounting['payload_changed']+=1
    payload[i]=v
   return EpistemicPacketSidecarBatch(present=np.asarray(side.present,dtype=bool).copy(),source_subject_ids=np.asarray(side.source_subject_ids,dtype=np.uint64).copy(),source_action_event_ids=np.asarray(side.source_action_event_ids,dtype=np.uint64).copy(),payload_q=payload).normalized(actors.size)
  signalling_module._freeze_epistemic_signal_packets=wrapped;return self
 def __exit__(self,*args):
  if self._saved is not None:signalling_module._freeze_epistemic_signal_packets=self._saved
  return None

class ReceiverFirstResponseObserver(AbstractContextManager['ReceiverFirstResponseObserver']):
 def __init__(self):self._saved=[];self.pending_by_row={};self.responses={};self.duplicate_pending=0;self.unresolved=0
 def _patch(self,o,n,v):self._saved.append((o,n,getattr(o,n)));setattr(o,n,v)
 def __enter__(self):
  orx=KnowledgeEpistemicMixin.receive_epistemic_packets;og=sim_module.subject_vm_action_potentials
  def receive(knowledge,*args,**kwargs):
   out=orx(knowledge,*args,**kwargs);ing=getattr(knowledge,'epistemic_ingress',None)
   if ing is None:return out
   ing=ing.normalized();entity=np.asarray(kwargs['entity_ids'],dtype=np.uint64)
   for i,row in enumerate(np.asarray(ing.rows,dtype=np.int32).tolist()):
    if row in self.pending_by_row:self.duplicate_pending+=1;raise RuntimeError('receiver received another epistemic packet before first graph response')
    self.pending_by_row[row]={'source_action_event_id':int(ing.source_action_event_ids[i]),'receiver_entity_id':int(entity[row]),'receipt_tick':int(ing.tick),'signal_event_id':int(ing.signal_event_ids[i]),'payload_q':np.asarray(ing.payload_q[i],dtype=np.int16).copy()}
   return out
  def graph(simulation,active,energy,local_resources,info):
   out=og(simulation,active,energy,local_resources,info);rows=np.asarray(active,dtype=np.int32);pos={int(r):i for i,r in enumerate(rows.tolist())};emitted,tokens=simulation.subject_vm.pending_thought_token_values(rows)
   for row in [r for r in list(self.pending_by_row) if r in pos]:
    meta=self.pending_by_row.pop(row);i=pos[row];key=(meta['source_action_event_id'],meta['receiver_entity_id'])
    if key in self.responses:raise RuntimeError(f'duplicate receiver response key {key}')
    potentials=None if out is None else np.asarray(out[i],dtype=np.float32).copy()
    self.responses[key]={**meta,'activation_tick':int(simulation.tick),'action_potentials':potentials,'pending_emitted':bool(np.asarray(emitted,dtype=bool)[i]),'pending_token':np.asarray(tokens[i],dtype=np.float32).copy()}
   return out
  self._patch(KnowledgeEpistemicMixin,'receive_epistemic_packets',receive);self._patch(sim_module,'subject_vm_action_potentials',graph);return self
 def __exit__(self,*args):
  self.unresolved=len(self.pending_by_row)
  while self._saved:o,n,v=self._saved.pop();setattr(o,n,v)
  return None

def _f32bits(x):
 if x is None:return None
 return np.asarray(x,dtype=np.float32).view(np.uint32)
def compare_responses(a:dict,b:dict)->dict[str,Any]:
 ka=set(a);kb=set(b);common=sorted(ka&kb);div=0;potdiv=0;tokdiv=0;presentdiv=0;examples=[]
 for k in common:
  x=a[k];y=b[k];p1=_f32bits(x['action_potentials']);p2=_f32bits(y['action_potentials']);pd=(p1 is None)!=(p2 is None) or (p1 is not None and not np.array_equal(p1,p2));td=not np.array_equal(_f32bits(x['pending_token']),_f32bits(y['pending_token']));ed=x['pending_emitted']!=y['pending_emitted']
  if pd or td or ed:
   div+=1;potdiv+=int(pd);tokdiv+=int(td);presentdiv+=int(ed)
   if len(examples)<8:examples.append({'key':[int(k[0]),int(k[1])],'receipt_tick':x['receipt_tick'],'live_activation_tick':x['activation_tick'],'sub_activation_tick':y['activation_tick'],'action_potentials_different':pd,'pending_token_different':td,'pending_emitted_different':ed})
 return {'live_keys':len(ka),'substitute_keys':len(kb),'common_keys':len(common),'live_only_keys':len(ka-kb),'substitute_only_keys':len(kb-ka),'common_response_divergent':div,'action_potential_divergent':potdiv,'pending_token_divergent':tokdiv,'pending_emitted_divergent':presentdiv,'examples':examples}
