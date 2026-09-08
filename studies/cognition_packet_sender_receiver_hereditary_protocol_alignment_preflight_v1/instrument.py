from __future__ import annotations
from contextlib import AbstractContextManager
from typing import Any
import numpy as np
from se.knowledge.epistemic import KnowledgeEpistemicMixin
from se.runtime import signalling as signalling_module
from se.runtime import sim as sim_module


def _parents(entities,row:int)->list[int]:
    count=int(entities.genetic_parent_count[row])
    return [int(x) for x in np.asarray(entities.genetic_parent_entity_ids[row,:count],dtype=np.uint64).tolist() if int(x)>0]

def ancestry_relation(sender:dict[str,Any],receiver:dict[str,Any])->dict[str,bool]:
    sp=set(int(x) for x in sender['parent_entity_ids']);rp=set(int(x) for x in receiver['parent_entity_ids']);se=int(sender['entity_id']);re=int(receiver['entity_id'])
    return {'same_lineage':int(sender['lineage_id'])==int(receiver['lineage_id']),'sender_parent_of_receiver':se in rp,'receiver_parent_of_sender':re in sp,'share_immediate_parent':bool(sp & rp),'same_entity':se==re}

class HereditaryProtocolObserver(AbstractContextManager['HereditaryProtocolObserver']):
    def __init__(self):
        self._saved=[];self.sender_by_action={};self.pending={};self.records=[];self.duplicate_action=0;self.duplicate_pending=0
    def _patch(self,o,n,v):self._saved.append((o,n,getattr(o,n)));setattr(o,n,v)
    @staticmethod
    def _trace_coords(storage,row:int)->list[int]:
        expr=np.asarray(storage.node_expressed[row],dtype=bool);ports=np.asarray(storage.node_trace_port[row],dtype=np.int32);gates=np.asarray(storage.node_trace_gate[row],dtype=np.float64)
        return sorted({int(ports[n]) for n in np.flatnonzero(expr&(ports>=0)&(np.abs(gates)>1e-8)).tolist()})
    @staticmethod
    def _input_coords(storage,row:int)->list[int]:
        expr=np.asarray(storage.node_expressed[row],dtype=bool);ports=np.asarray(storage.node_input_port[row],dtype=np.int32);gates=np.asarray(storage.node_input_gate[row],dtype=np.float64)
        return sorted({int(ports[n]-87) for n in np.flatnonzero(expr&(ports>=87)&(ports<=110)&(np.abs(gates)>1e-8)).tolist()})
    @staticmethod
    def _identity(simulation,row:int)->dict[str,Any]:
        e=simulation.entities
        return {'entity_id':int(e.entity_id[row]),'subject_id':int(e.primary_subject_id[row]),'lineage_id':int(e.lineage_id[row]),'generation':int(e.generation[row]),'parent_entity_ids':_parents(e,row)}
    def __enter__(self):
        of=signalling_module._freeze_epistemic_signal_packets;orx=KnowledgeEpistemicMixin.receive_epistemic_packets;og=sim_module.subject_vm_action_potentials
        def freeze(simulation,*args,**kwargs):
            side=of(simulation,*args,**kwargs);actors=np.asarray(kwargs.get('actors',()),dtype=np.int32)
            if side is None or actors.size==0:return side
            side=side.normalized(actors.size);st=simulation.subject_vm.storage
            for i in np.flatnonzero(np.asarray(side.present,dtype=bool)).tolist():
                aid=int(side.source_action_event_ids[i]);row=int(actors[i])
                if aid in self.sender_by_action:self.duplicate_action+=1;raise RuntimeError('duplicate packet source action')
                ident=self._identity(simulation,row);ident['emit_tick']=int(simulation.tick);ident['trace_coordinates']=[] if st is None else self._trace_coords(st,row);self.sender_by_action[aid]=ident
            return side
        def receive(knowledge,*args,**kwargs):
            out=orx(knowledge,*args,**kwargs);ing=getattr(knowledge,'epistemic_ingress',None)
            if ing is None:return out
            ing=ing.normalized();active=np.asarray(kwargs['active_rows'],dtype=np.int32)
            # knowledge mixin has world arrays but not simulation object; use captured entity arrays supplied in kwargs.
            entity_ids=np.asarray(kwargs['entity_ids'],dtype=np.uint64);subjects=np.asarray(kwargs['primary_subject_ids'],dtype=np.uint64)
            # lineage/generation are filled on first graph response from Simulation; receipt identity is action+world row.
            for i,row in enumerate(np.asarray(ing.rows,dtype=np.int32).tolist()):
                aid=int(ing.source_action_event_ids[i])
                if row in self.pending:self.duplicate_pending+=1;raise RuntimeError('receiver repeated before response')
                self.pending[int(row)]={'source_action_event_id':aid,'receipt_tick':int(ing.tick),'receiver_entity_id':int(entity_ids[row]),'receiver_subject_id':int(subjects[row])}
            return out
        def graph(simulation,active,energy,local_resources,info):
            out=og(simulation,active,energy,local_resources,info);st=simulation.subject_vm.storage
            for row in np.asarray(active,dtype=np.int32).tolist():
                meta=self.pending.pop(int(row),None)
                if meta is None:continue
                aid=int(meta['source_action_event_id']);sender=self.sender_by_action.get(aid)
                if sender is None:raise RuntimeError('accepted packet lacks sender provenance')
                receiver=self._identity(simulation,int(row));receiver['input_coordinates']=[] if st is None else self._input_coords(st,int(row));relation=ancestry_relation(sender,receiver)
                self.records.append({'source_action_event_id':aid,'sender':sender,'receiver':receiver,'relation':relation,'trace_input_coordinate_overlap':sorted(set(sender['trace_coordinates'])&set(receiver['input_coordinates'])),'receipt_tick':int(meta['receipt_tick']),'response_tick':int(simulation.tick)})
            return out
        self._patch(signalling_module,'_freeze_epistemic_signal_packets',freeze);self._patch(KnowledgeEpistemicMixin,'receive_epistemic_packets',receive);self._patch(sim_module,'subject_vm_action_potentials',graph);return self
    def __exit__(self,*args):
        while self._saved:o,n,v=self._saved.pop();setattr(o,n,v)
        return None
