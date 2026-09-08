from __future__ import annotations
from contextlib import AbstractContextManager
import numpy as np
from se.knowledge.epistemic import KnowledgeEpistemicMixin
from se.runtime import sim as sim_module

class AddressSupplyCoverageObserver(AbstractContextManager['AddressSupplyCoverageObserver']):
 def __init__(self):
  self._saved=[];self.pending={};self.receiver_records=[];self.active_row_ticks=0;self.address_row_ticks=0;self.unique_address_entities=set();self.coordinate_row_ticks=np.zeros(24,dtype=np.int64);self.duplicate_pending=0
 def _patch(self,o,n,v):self._saved.append((o,n,getattr(o,n)));setattr(o,n,v)
 @staticmethod
 def row_addresses(storage,row):
  expr=np.asarray(storage.node_expressed[row],dtype=bool);ports=np.asarray(storage.node_input_port[row],dtype=np.int32);gates=np.asarray(storage.node_input_gate[row],dtype=np.float64);nodes=np.flatnonzero(expr&(ports>=87)&(ports<=110)&(np.abs(gates)>1e-8));return [(int(n),int(ports[n]-87),int(ports[n]),float(gates[n])) for n in nodes.tolist()]
 def __enter__(self):
  orx=KnowledgeEpistemicMixin.receive_epistemic_packets;og=sim_module.subject_vm_action_potentials
  def receive(knowledge,*args,**kwargs):
   out=orx(knowledge,*args,**kwargs);ing=getattr(knowledge,'epistemic_ingress',None)
   if ing is None:return out
   ing=ing.normalized();entity=np.asarray(kwargs['entity_ids'],dtype=np.uint64)
   for i,row in enumerate(np.asarray(ing.rows,dtype=np.int32).tolist()):
    if row in self.pending:self.duplicate_pending+=1;raise RuntimeError('packet receiver repeated before first graph response')
    self.pending[row]={'receiver_entity_id':int(entity[row]),'source_action_event_id':int(ing.source_action_event_ids[i]),'receipt_tick':int(ing.tick)}
   return out
  def graph(simulation,active,energy,local_resources,info):
   out=og(simulation,active,energy,local_resources,info);rows=np.asarray(active,dtype=np.int32);st=simulation.subject_vm.storage
   if st is None:return out
   ids=np.asarray(simulation.entities.entity_id[rows],dtype=np.uint64)
   self.active_row_ticks+=int(rows.size)
   for pos,row in enumerate(rows.tolist()):
    add=self.row_addresses(st,int(row))
    if add:
     self.address_row_ticks+=1;self.unique_address_entities.add(int(ids[pos]));coords={x[1] for x in add}
     for c in coords:self.coordinate_row_ticks[c]+=1
    if int(row) in self.pending:
     meta=self.pending.pop(int(row));self.receiver_records.append({**meta,'response_tick':int(simulation.tick),'addresses':[{'node':n,'coordinate':c,'flat_port':p,'gate':g} for n,c,p,g in add],'any_token_address':bool(add)})
   return out
  self._patch(KnowledgeEpistemicMixin,'receive_epistemic_packets',receive);self._patch(sim_module,'subject_vm_action_potentials',graph);return self
 def __exit__(self,*args):
  while self._saved:o,n,v=self._saved.pop();setattr(o,n,v)
  return None
