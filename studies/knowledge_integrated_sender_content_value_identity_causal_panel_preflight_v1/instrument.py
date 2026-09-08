from __future__ import annotations
from contextlib import AbstractContextManager
from typing import Any
import numpy as np
from se.runtime import sim as sim_module, signalling as signalling_module

Key=tuple[int,int]

class ContentIdentityRecorder(AbstractContextManager['ContentIdentityRecorder']):
    def __init__(self)->None:
        self._saved=[]
        self.pending:dict[Key,np.ndarray]={}
        self.packets:dict[Key,dict[str,Any]]={}
    def _patch(self,owner,name,value):
        self._saved.append((owner,name,getattr(owner,name)));setattr(owner,name,value)
    @staticmethod
    def _put(store,key,value):
        if key in store:
            old=store[key]
            a=old['value'] if isinstance(old,dict) else old
            b=value['value'] if isinstance(value,dict) else value
            if not np.array_equal(a,b): raise RuntimeError(f'duplicate content key diverged: {key}')
            return
        store[key]=value
    def __enter__(self):
        og=sim_module.subject_vm_action_potentials
        of=signalling_module._freeze_epistemic_signal_packets
        def graph(simulation,active,energy,local_resources,info):
            out=og(simulation,active,energy,local_resources,info)
            rows=np.asarray(active,dtype=np.int32)
            emitted,tokens=simulation.subject_vm.pending_thought_token_values(rows)
            entity=np.asarray(simulation.entities.entity_id[rows],dtype=np.uint64)
            tick=int(simulation.tick)
            for i in np.flatnonzero(np.asarray(emitted,dtype=bool)).tolist():
                self._put(self.pending,(tick,int(entity[i])),np.asarray(tokens[i],dtype=np.float32).copy())
            return out
        def freeze(simulation,*args,**kwargs):
            actors=np.asarray(kwargs.get('actors',()),dtype=np.int32)
            side=of(simulation,*args,**kwargs)
            if side is None or actors.size==0:return side
            side=side.normalized(actors.size);present=np.asarray(side.present,dtype=bool)
            entity=np.asarray(simulation.entities.entity_id[actors],dtype=np.uint64);tick=int(simulation.tick)
            for i in np.flatnonzero(present).tolist():
                self._put(self.packets,(tick,int(entity[i])),{'value':np.asarray(side.payload_q[i],dtype=np.int16).copy(),'source_action_event_id':int(side.source_action_event_ids[i])})
            return side
        self._patch(sim_module,'subject_vm_action_potentials',graph)
        self._patch(signalling_module,'_freeze_epistemic_signal_packets',freeze)
        return self
    def __exit__(self,*args):
        while self._saved:
            o,n,v=self._saved.pop();setattr(o,n,v)
        return None

def _exact_equal(a:np.ndarray,b:np.ndarray,*,packet:bool)->bool:
    aa=np.asarray(a);bb=np.asarray(b)
    if aa.shape!=bb.shape:return False
    if packet:return bool(np.array_equal(aa.astype(np.int16,copy=False),bb.astype(np.int16,copy=False)))
    return bool(np.array_equal(aa.astype(np.float32,copy=False).view(np.uint32),bb.astype(np.float32,copy=False).view(np.uint32)))

def _exact_mask(a:np.ndarray,b:np.ndarray,*,packet:bool)->np.ndarray:
    aa=np.asarray(a);bb=np.asarray(b)
    if packet:return aa.astype(np.int16,copy=False)!=bb.astype(np.int16,copy=False)
    return aa.astype(np.float32,copy=False).view(np.uint32)!=bb.astype(np.float32,copy=False).view(np.uint32)

def compare_records(a:dict[Key,Any],b:dict[Key,Any],*,packet:bool,max_examples:int=8)->dict[str,Any]:
    ka=set(a);kb=set(b);common=sorted(ka&kb);ao=sorted(ka-kb);bo=sorted(kb-ka)
    diverged=[];coord=np.zeros(24,dtype=np.int64);max_linf=0.0;max_l1=0.0;meta_diff=0
    for key in common:
        av=a[key]['value'] if packet else a[key];bv=b[key]['value'] if packet else b[key]
        if packet and int(a[key]['source_action_event_id'])!=int(b[key]['source_action_event_id']):meta_diff+=1
        if _exact_equal(av,bv,packet=packet):continue
        mask=_exact_mask(av,bv,packet=packet);coord+=mask.astype(np.int64)
        delta=np.asarray(av,dtype=np.float64)-np.asarray(bv,dtype=np.float64)
        max_linf=max(max_linf,float(np.max(np.abs(delta))));max_l1=max(max_l1,float(np.sum(np.abs(delta),dtype=np.float64)))
        if len(diverged)<max_examples:
            diverged.append({'key':[key[0],key[1]],'different_coordinates':np.flatnonzero(mask).astype(int).tolist(),'intact':[float(x) if not packet else int(x) for x in np.asarray(av).tolist()],'cut':[float(x) if not packet else int(x) for x in np.asarray(bv).tolist()]})
    return {'intact_keys':len(ka),'cut_keys':len(kb),'common_keys':len(common),'intact_only_keys':len(ao),'cut_only_keys':len(bo),'common_value_divergent':sum(not _exact_equal(a[k]['value'] if packet else a[k],b[k]['value'] if packet else b[k],packet=packet) for k in common),'common_value_equal':sum(_exact_equal(a[k]['value'] if packet else a[k],b[k]['value'] if packet else b[k],packet=packet) for k in common),'different_coordinate_counts':coord.astype(int).tolist(),'max_linf':max_linf,'max_l1':max_l1,'source_action_event_id_different_on_common_keys':meta_diff if packet else None,'examples':diverged}
