from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any
import numpy as np
from se.knowledge.epistemic_packet import TOKEN_WIDTH, quantize_thought_token
from se.subject_vm.ports import subject_vm_input_port_names
from se.subject_vm.runtime import SubjectVMRuntime
from .contract import empty_stage_vector, normalize_mask

def epistemic_abi(cfg) -> dict[str,Any]:
    names=subject_vm_input_port_names(cfg.activation)
    present=[i for i,n in enumerate(names) if n=="epistemic-packet-present"]
    token=[i for i,n in enumerate(names) if n.startswith("epistemic-thought-token-")]
    if len(present)!=1 or len(token)!=TOKEN_WIDTH: raise RuntimeError("epistemic ABI drift")
    return {"input_width":len(names),"packet_present_port":present[0],"token_ports":token}

def token_address_mask(runtime: SubjectVMRuntime,row:int)->list[int]:
    s=runtime.storage
    if s is None:return []
    port_to_coord={p:i for i,p in enumerate(epistemic_abi(runtime.cfg)["token_ports"])}
    exp=np.asarray(s.node_expressed[row],dtype=bool); gates=np.asarray(s.node_input_gate[row]); ports=np.asarray(s.node_input_port[row])
    out=[]
    for node in np.flatnonzero(exp & (gates!=0.0)).tolist():
        c=port_to_coord.get(int(ports[node]))
        if c is not None: out.append(c)
    return normalize_mask(out)

def structural_trace_mask(runtime: SubjectVMRuntime,row:int)->list[int]:
    s=runtime.storage
    if s is None:return []
    exp=np.asarray(s.node_expressed[row],dtype=bool); gates=np.asarray(s.node_trace_gate[row]); ports=np.asarray(s.node_trace_port[row])
    return normalize_mask(int(ports[n]) for n in np.flatnonzero(exp & (gates!=0.0) & (ports>=0) & (ports<TOKEN_WIDTH)).tolist())

def graph_present(runtime:SubjectVMRuntime,row:int)->bool:
    s=runtime.storage
    return bool(s is not None and (np.any(s.node_expressed[row]) or np.any(s.edge_expressed[row])))

def nonzero_mask(values)->list[int]:
    a=np.asarray(values)
    if a.shape!=(TOKEN_WIDTH,): raise ValueError("token must be24D")
    return normalize_mask(np.flatnonzero(a!=0).tolist())

@dataclass
class WorldStageAccumulator:
    stage_counts: dict[str,int]=field(default_factory=empty_stage_vector)
    source_actions: dict[int,dict[str,Any]]=field(default_factory=dict)
    physical_events: dict[int,dict[str,Any]]=field(default_factory=dict)
    ingress_events: dict[int,dict[str,Any]]=field(default_factory=dict)
    controlled_only: bool=False
    def _hit(self,w:str,n:int=1): self.stage_counts[w]+=int(n)
    def record_birth(self,count:int=1): self._hit("W0",count)
    def record_structure(self,runtime,row:int):
        if graph_present(runtime,row): self._hit("W1")
        t=structural_trace_mask(runtime,row); a=token_address_mask(runtime,row)
        if t:self._hit("W2")
        if a:self._hit("W3")
        return {"trace_mask":t,"address_mask":a}
    def record_pending(self,*,source_action_event_id:int,sender_entity_id:int,sender_subject_id:int,token,structural_trace):
        m=nonzero_mask(token)
        if m:self._hit("W4")
        self.source_actions[int(source_action_event_id)]={"sender_entity_id":int(sender_entity_id),"sender_subject_id":int(sender_subject_id),"sender_structural_trace_mask":normalize_mask(structural_trace),"sender_float_nonzero_mask":m,"payload_q":None}
    def record_freeze(self,*,source_action_event_id:int,payload_q):
        rec=self.source_actions[int(source_action_event_id)]; q=nonzero_mask(payload_q); rec["payload_q"]=np.asarray(payload_q,dtype=np.int16).tolist(); rec["quantized_nonzero_mask"]=q; self._hit("W5")
    def record_delivery(self,*,physical_event_id:int,source_action_event_id:int,receiver_entity_id:int):
        src=self.source_actions[int(source_action_event_id)]
        self.physical_events[int(physical_event_id)]={"source_action_event_id":int(source_action_event_id),"receiver_entity_id":int(receiver_entity_id),"payload_q":src["payload_q"]}; self._hit("W6")
    def record_ingress(self,*,physical_event_id:int,payload_q):
        event=self.physical_events[int(physical_event_id)]
        if list(np.asarray(payload_q,dtype=np.int16))!=list(event["payload_q"]): raise RuntimeError("delivery/ingress payload drift")
        self.ingress_events[int(physical_event_id)]={"payload_q":list(np.asarray(payload_q,dtype=np.int16))}; self._hit("W7")
    def record_receiver(self,*,physical_event_id:int,runtime,row:int):
        event=self.physical_events[int(physical_event_id)]; src=self.source_actions[event["source_action_event_id"]]; address=token_address_mask(runtime,row)
        s=set(src["sender_structural_trace_mask"]); f=set(src["sender_float_nonzero_mask"]); q=set(src["quantized_nonzero_mask"]); a=set(address)
        structural=normalize_mask(s&a); actual=normalize_mask(f&a); quant=normalize_mask(q&a)
        if structural:self._hit("W8")
        if actual:self._hit("W9")
        if quant:self._hit("W10")
        return {"receiver_address_mask":address,"structural_overlap_mask":structural,"actual_float_overlap_mask":actual,"quantized_overlap_mask":quant}
    def payload(self): return {"stage_counts":dict(self.stage_counts),"source_action_count":len(self.source_actions),"physical_event_count":len(self.physical_events),"ingress_event_count":len(self.ingress_events),"controlled_only":self.controlled_only}
