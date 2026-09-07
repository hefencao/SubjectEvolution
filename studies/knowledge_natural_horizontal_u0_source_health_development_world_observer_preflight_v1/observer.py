from __future__ import annotations
from contextlib import AbstractContextManager
from typing import Any
import numpy as np
from se.information import InformationSystem
from se.knowledge.epistemic import KnowledgeEpistemicMixin
from se.knowledge.epistemic_packet import TOKEN_WIDTH
from se.runtime import signalling as signalling_module
from se.runtime import sim as sim_module
from se.subject_vm.runtime import SubjectVMRuntime
from studies.knowledge_natural_horizontal_u0_source_health_pipeline_preflight_v1.contract import empty_stage_vector, normalize_mask
from studies.knowledge_natural_horizontal_u0_source_health_pipeline_preflight_v1.observer import graph_present, nonzero_mask, structural_trace_mask, token_address_mask

class U0WorldObserver(AbstractContextManager["U0WorldObserver"]):
    def __init__(self):
        self._saved=[]; self.stage=empty_stage_vector(); self.calls={"birth":0,"graph":0,"freeze":0,"delivery":0,"receive":0}
        self.source_actions={}; self.physical_events={}; self.join_misses={"delivery_without_freeze":0,"ingress_without_delivery":0,"graph_without_source":0}
    def _patch(self,owner,name,value): self._saved.append((owner,name,getattr(owner,name))); setattr(owner,name,value)
    def _hit(self,w,n=1): self.stage[w]+=int(n)
    def _structure(self,runtime,row):
        if graph_present(runtime,row): self._hit("W1")
        t=structural_trace_mask(runtime,row); a=token_address_mask(runtime,row)
        if t:self._hit("W2")
        if a:self._hit("W3")
        return t,a
    def __enter__(self):
        original_birth=sim_module.commit_subject_vm_birth_runtime
        original_graph=sim_module.subject_vm_action_potentials
        original_freeze=signalling_module._freeze_epistemic_signal_packets
        original_delivery=InformationSystem._receive_direct_events
        original_receive=KnowledgeEpistemicMixin.receive_epistemic_packets
        original_pending=SubjectVMRuntime.pending_thought_token_values
        def birth(simulation,allocation,accepted_parents,newborns):
            result=original_birth(simulation,allocation,accepted_parents,newborns); self.calls["birth"]+=1
            rows=np.asarray(newborns,dtype=np.int32); self._hit("W0",rows.size)
            for row in rows.tolist(): self._structure(simulation.subject_vm,row)
            return result
        def freeze(simulation,*args,**kwargs):
            sidecar=original_freeze(simulation,*args,**kwargs); self.calls["freeze"]+=1
            actors=np.asarray(kwargs.get("actors",()),dtype=np.int32)
            if sidecar is None or actors.size==0:return sidecar
            sidecar=sidecar.normalized(actors.size); emitted,tokens=original_pending(simulation.subject_vm,actors)
            for local in np.flatnonzero(np.asarray(sidecar.present,dtype=bool)).tolist():
                row=int(actors[local]); action_id=int(sidecar.source_action_event_ids[local]); token=np.asarray(tokens[local],dtype=np.float32); payload=np.asarray(sidecar.payload_q[local],dtype=np.int16)
                trace=structural_trace_mask(simulation.subject_vm,row); float_mask=nonzero_mask(token); qmask=nonzero_mask(payload)
                self.source_actions[action_id]={"trace":trace,"float":float_mask,"quantized":qmask}
                self._hit("W5")
            return sidecar
        def delivery(info,*args,**kwargs):
            events=original_delivery(info,*args,**kwargs); self.calls["delivery"]+=1; sidecar=getattr(events,"epistemic_packets",None)
            if sidecar is None or not int(events.size):return events
            sidecar=sidecar.normalized(int(events.size))
            for pos in np.flatnonzero(np.asarray(sidecar.present,dtype=bool)).tolist():
                aid=int(sidecar.source_action_event_ids[pos]); eid=int(events.event_ids[pos])
                if aid not in self.source_actions:self.join_misses["delivery_without_freeze"]+=1
                self.physical_events[eid]=aid; self._hit("W6")
            return events
        def receive(knowledge,*args,**kwargs):
            stats=original_receive(knowledge,*args,**kwargs); self.calls["receive"]+=1; ingress=getattr(knowledge,"epistemic_ingress",None)
            if ingress is None:return stats
            ingress=ingress.normalized()
            for eid in np.asarray(ingress.signal_event_ids,dtype=np.uint64).tolist():
                if int(eid) not in self.physical_events:self.join_misses["ingress_without_delivery"]+=1
                self._hit("W7")
            return stats
        def graph(simulation,active,energy,local_resources,info):
            self.calls["graph"]+=1; active_rows=np.asarray(active,dtype=np.int32)
            for row in active_rows.tolist(): self._structure(simulation.subject_vm,int(row))
            ingress=simulation.knowledge.epistemic_ingress
            if ingress is not None:
                ingress=ingress.normalized()
                for idx,row in enumerate(np.asarray(ingress.rows,dtype=np.int32).tolist()):
                    eid=int(ingress.signal_event_ids[idx]); aid=self.physical_events.get(eid); address=set(token_address_mask(simulation.subject_vm,int(row)))
                    if aid is None or aid not in self.source_actions:
                        self.join_misses["graph_without_source"]+=1; continue
                    src=self.source_actions[aid]
                    if set(src["trace"]) & address:self._hit("W8")
                    if set(src["float"]) & address:self._hit("W9")
                    if set(src["quantized"]) & address:self._hit("W10")
            result=original_graph(simulation,active_rows,energy,local_resources,info)
            emitted,values=original_pending(simulation.subject_vm,active_rows)
            if values.shape!=(active_rows.size,TOKEN_WIDTH):raise RuntimeError("pending token width drift")
            self._hit("W4",int(np.count_nonzero(np.asarray(emitted,dtype=bool) & np.any(np.asarray(values)!=0.0,axis=1))))
            return result
        self._patch(sim_module,"commit_subject_vm_birth_runtime",birth)
        self._patch(signalling_module,"_freeze_epistemic_signal_packets",freeze)
        self._patch(InformationSystem,"_receive_direct_events",delivery)
        self._patch(KnowledgeEpistemicMixin,"receive_epistemic_packets",receive)
        self._patch(sim_module,"subject_vm_action_potentials",graph)
        return self
    def __exit__(self,exc_type,exc,tb):
        while self._saved:
            o,n,v=self._saved.pop(); setattr(o,n,v)
        return None
    def payload(self):
        return {"stage_counts":dict(self.stage),"world_support":{k:bool(v>0) for k,v in self.stage.items()},"call_counts":dict(self.calls),"source_action_records":len(self.source_actions),"physical_event_records":len(self.physical_events),"join_misses":dict(self.join_misses)}
