from __future__ import annotations
from contextlib import AbstractContextManager
from typing import Any
import numpy as np
from se.knowledge.epistemic import KnowledgeEpistemicMixin
from se.runtime import signalling as signalling_module, sim as sim_module

class NaturalReceiverAddressAudit(AbstractContextManager['NaturalReceiverAddressAudit']):
 def __init__(self,cut_lookup:dict[tuple[int,int],np.ndarray],target_actions:set[int]):
  self.lookup=cut_lookup;self.target_actions=target_actions;self._saved=[];self.changed={};self.pending={};self.records={};self.missing_lookup=0
 def _patch(self,o,n,v):self._saved.append((o,n,getattr(o,n)));setattr(o,n,v)
 def __enter__(self):
  of=signalling_module._freeze_epistemic_signal_packets;orr=KnowledgeEpistemicMixin.receive_epistemic_packets;og=sim_module.subject_vm_action_potentials
  def freeze(simulation,*args,**kwargs):
   side=of(simulation,*args,**kwargs);actors=np.asarray(kwargs.get('actors',()),dtype=np.int32)
   if side is None or actors.size==0:return side
   side=side.normalized(actors.size);entity=np.asarray(simulation.entities.entity_id[actors],dtype=np.uint64);tick=int(simulation.tick)
   for i in np.flatnonzero(np.asarray(side.present,dtype=bool)).tolist():
    aid=int(side.source_action_event_ids[i])
    if aid not in self.target_actions:continue
    key=(tick,int(entity[i]));ref=self.lookup.get(key)
    if ref is None:self.missing_lookup+=1;continue
    live=np.asarray(side.payload_q[i],dtype=np.int16);cut=np.asarray(ref,dtype=np.int16);coords=np.flatnonzero(live!=cut).astype(int).tolist()
    self.changed[aid]={'sender_entity_id':int(entity[i]),'tick':tick,'changed_coordinates':coords,'live_values':[int(live[c]) for c in coords],'cut_values':[int(cut[c]) for c in coords]}
   return side
  def receive(knowledge,*args,**kwargs):
   out=orr(knowledge,*args,**kwargs);ing=getattr(knowledge,'epistemic_ingress',None)
   if ing is None:return out
   ing=ing.normalized();entity=np.asarray(kwargs['entity_ids'],dtype=np.uint64)
   for i,row in enumerate(np.asarray(ing.rows,dtype=np.int32).tolist()):
    aid=int(ing.source_action_event_ids[i])
    if aid not in self.target_actions:continue
    if aid in self.pending or aid in self.records:raise RuntimeError(f'duplicate target action receipt {aid}')
    self.pending[aid]={'row':row,'receiver_entity_id':int(entity[row]),'receipt_tick':int(ing.tick),'signal_event_id':int(ing.signal_event_ids[i])}
   return out
  def graph(simulation,active,energy,local_resources,info):
   out=og(simulation,active,energy,local_resources,info);rows=set(int(x) for x in np.asarray(active,dtype=np.int32).tolist());st=simulation.subject_vm.storage
   if st is None:return out
   for aid,meta in list(self.pending.items()):
    row=int(meta['row'])
    if row not in rows:continue
    ch=self.changed.get(aid)
    if ch is None:raise RuntimeError(f'target action {aid} received without changed-payload record')
    expr=np.asarray(st.node_expressed[row],dtype=bool);ports=np.asarray(st.node_input_port[row],dtype=np.int32);gates=np.asarray(st.node_input_gate[row],dtype=np.float64)
    active_nodes=np.flatnonzero(expr & (ports>=0) & (np.abs(gates)>1e-8)).tolist();addresses=[]
    changed=set(int(c) for c in ch['changed_coordinates'])
    for n in active_nodes:
     port=int(ports[n]);coord=port-87 if 87<=port<=110 else None
     addresses.append({'node':int(n),'flat_port':port,'epistemic_coordinate':coord,'gate':float(gates[n]),'overlaps_changed':coord in changed if coord is not None else False})
    self.records[aid]={**ch,**meta,'response_tick':int(simulation.tick),'active_input_addresses':addresses,'changed_coordinate_overlap_nodes':sum(bool(a['overlaps_changed']) for a in addresses),'any_epistemic_token_address':any(a['epistemic_coordinate'] is not None for a in addresses)}
    del self.pending[aid]
   return out
  self._patch(signalling_module,'_freeze_epistemic_signal_packets',freeze);self._patch(KnowledgeEpistemicMixin,'receive_epistemic_packets',receive);self._patch(sim_module,'subject_vm_action_potentials',graph);return self
 def __exit__(self,*args):
  while self._saved:o,n,v=self._saved.pop();setattr(o,n,v)
  return None
