from __future__ import annotations
from contextlib import AbstractContextManager
from typing import Any
import numpy as np
from se.knowledge.epistemic import KnowledgeEpistemicMixin
from se.runtime import signalling as signalling_module
from se.runtime import sim as sim_module

class JointSupplyObserver(AbstractContextManager['JointSupplyObserver']):
    def __init__(self):
        self._saved=[];self.packets={};self.pending={};self.responses={};self.duplicate_pending=0;self.duplicate_packet_key=0
    def _patch(self,o,n,v):self._saved.append((o,n,getattr(o,n)));setattr(o,n,v)
    @staticmethod
    def row_addresses(storage,row:int):
        expr=np.asarray(storage.node_expressed[row],dtype=bool);ports=np.asarray(storage.node_input_port[row],dtype=np.int32);gates=np.asarray(storage.node_input_gate[row],dtype=np.float64)
        nodes=np.flatnonzero(expr&(ports>=87)&(ports<=110)&(np.abs(gates)>1e-8))
        return [{'node':int(n),'coordinate':int(ports[n]-87),'flat_port':int(ports[n]),'gate':float(gates[n])} for n in nodes.tolist()]
    def __enter__(self):
        of=signalling_module._freeze_epistemic_signal_packets;orx=KnowledgeEpistemicMixin.receive_epistemic_packets;og=sim_module.subject_vm_action_potentials
        def freeze(simulation,*args,**kwargs):
            side=of(simulation,*args,**kwargs);actors=np.asarray(kwargs.get('actors',()),dtype=np.int32)
            if side is None or actors.size==0:return side
            side=side.normalized(actors.size);ids=np.asarray(simulation.entities.entity_id[actors],dtype=np.uint64);tick=int(simulation.tick)
            for i in np.flatnonzero(np.asarray(side.present,dtype=bool)).tolist():
                key=(tick,int(ids[i]))
                if key in self.packets:self.duplicate_packet_key+=1;raise RuntimeError('duplicate packet key')
                self.packets[key]={'source_action_event_id':int(side.source_action_event_ids[i]),'payload_q':np.asarray(side.payload_q[i],dtype=np.int16).copy()}
            return side
        def receive(knowledge,*args,**kwargs):
            out=orx(knowledge,*args,**kwargs);ing=getattr(knowledge,'epistemic_ingress',None)
            if ing is None:return out
            ing=ing.normalized();entity=np.asarray(kwargs['entity_ids'],dtype=np.uint64)
            for i,row in enumerate(np.asarray(ing.rows,dtype=np.int32).tolist()):
                if row in self.pending:self.duplicate_pending+=1;raise RuntimeError('packet receiver repeated before first graph response')
                self.pending[row]={'source_action_event_id':int(ing.source_action_event_ids[i]),'receiver_entity_id':int(entity[row]),'receipt_tick':int(ing.tick)}
            return out
        def graph(simulation,active,energy,local_resources,info):
            out=og(simulation,active,energy,local_resources,info);rows=np.asarray(active,dtype=np.int32);st=simulation.subject_vm.storage
            if st is None:return out
            for row in rows.tolist():
                meta=self.pending.pop(int(row),None)
                if meta is None:continue
                aid=int(meta['source_action_event_id'])
                if aid in self.responses:raise RuntimeError('source action maps to multiple first responses')
                add=self.row_addresses(st,int(row));self.responses[aid]={**meta,'response_tick':int(simulation.tick),'addresses':add,'any_token_address':bool(add)}
            return out
        self._patch(signalling_module,'_freeze_epistemic_signal_packets',freeze);self._patch(KnowledgeEpistemicMixin,'receive_epistemic_packets',receive);self._patch(sim_module,'subject_vm_action_potentials',graph);return self
    def __exit__(self,*args):
        while self._saved:o,n,v=self._saved.pop();setattr(o,n,v)
        return None

def compare_joint(intact_packets:dict,cut_packets:dict,intact_responses:dict)->dict[str,Any]:
    ik=set(intact_packets);ck=set(cut_packets);common=sorted(ik&ck);changed=[];action_mismatch=0;coord=np.zeros(24,dtype=np.int64);joint=[];delivered=[]
    for key in common:
        a=intact_packets[key];b=cut_packets[key]
        if int(a['source_action_event_id'])!=int(b['source_action_event_id']):action_mismatch+=1;continue
        av=np.asarray(a['payload_q'],dtype=np.int16);bv=np.asarray(b['payload_q'],dtype=np.int16)
        diff=np.flatnonzero(av!=bv).astype(int).tolist()
        if not diff:continue
        for c in diff:coord[c]+=1
        aid=int(a['source_action_event_id']);rec=intact_responses.get(aid);item={'key':[int(key[0]),int(key[1])],'source_action_event_id':aid,'changed_coordinates':diff,'delivered_with_first_response':rec is not None,'receiver_entity_id':None if rec is None else int(rec['receiver_entity_id']),'receiver_any_token_address':False if rec is None else bool(rec['any_token_address']),'receiver_addresses':[] if rec is None else rec['addresses']};changed.append(item)
        if rec is not None:
            delivered.append(item)
            if bool(rec['any_token_address']):joint.append(item)
    return {'intact_packet_keys':len(ik),'cut_packet_keys':len(ck),'common_packet_keys':len(common),'intact_only_packet_keys':len(ik-ck),'cut_only_packet_keys':len(ck-ik),'common_action_event_id_mismatch':action_mismatch,'same_event_changed_packets':len(changed),'changed_delivered_first_response':len(delivered),'changed_delivered_receiver_any_address':len(joint),'changed_coordinate_counts':coord.astype(int).tolist(),'changed_records':changed,'joint_records':joint}
