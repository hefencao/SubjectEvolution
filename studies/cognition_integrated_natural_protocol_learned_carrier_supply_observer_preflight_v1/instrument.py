from __future__ import annotations
from contextlib import AbstractContextManager
from typing import Any
import numpy as np
from se.runtime import signalling as signalling_module
from se.runtime import sim as sim_module

EPS=1.0e-12


def classify_row(storage: Any, row: int) -> dict[str, Any]:
    r=int(row)
    expressed=np.asarray(storage.node_expressed[r],dtype=bool)
    input_ports=np.asarray(storage.node_input_port[r],dtype=np.int32)
    input_gates=np.asarray(storage.node_input_gate[r],dtype=np.float64)
    trace_ports=np.asarray(storage.node_trace_port[r],dtype=np.int32)
    trace_gates=np.asarray(storage.node_trace_gate[r],dtype=np.float64)
    input_nodes=np.flatnonzero(expressed&(input_ports>=87)&(input_ports<=110)&(np.abs(input_gates)>1.0e-8))
    trace_nodes=np.flatnonzero(expressed&(trace_ports>=0)&(trace_ports<24)&(np.abs(trace_gates)>1.0e-8))
    input_coords=sorted({int(input_ports[n]-87) for n in input_nodes.tolist()})
    trace_coords=sorted({int(trace_ports[n]) for n in trace_nodes.tolist()})
    protocol_coords=sorted(set(input_coords)&set(trace_coords))
    node_learned=np.asarray(storage.node_learned_bias_delta[r],dtype=np.float64)
    edge_learned=np.asarray(storage.edge_learned_forward_gate_delta[r],dtype=np.float64)
    any_learned=bool(np.any(np.abs(node_learned)>EPS)|np.any(np.abs(edge_learned)>EPS))
    carrier_nodes=[int(n) for n in trace_nodes.tolist() if int(trace_ports[n]) in protocol_coords]
    learned_carrier_nodes=[n for n in carrier_nodes if abs(float(node_learned[n]))>EPS]
    return {
        'protocol_present':bool(protocol_coords),
        'input_coordinates':input_coords,
        'trace_coordinates':trace_coords,
        'protocol_coordinates':protocol_coords,
        'protocol_trace_carrier_nodes':carrier_nodes,
        'any_actual_learned_state':any_learned,
        'learned_protocol_trace_carrier':bool(learned_carrier_nodes),
        'learned_protocol_trace_carrier_nodes':learned_carrier_nodes,
        'node_learned_l1':float(np.sum(np.abs(node_learned),dtype=np.float64)),
        'edge_learned_l1':float(np.sum(np.abs(edge_learned),dtype=np.float64)),
    }


class IntegratedProtocolLearnedCarrierObserver(AbstractContextManager['IntegratedProtocolLearnedCarrierObserver']):
    STAGES=(
        'ACTIVE_PROTOCOL','ACTIVE_PROTOCOL_AND_ANY_LEARNED','ACTIVE_PROTOCOL_LEARNED_TRACE_CARRIER',
        'PENDING_FROM_PROTOCOL','PENDING_NONZERO_FROM_PROTOCOL','PENDING_FROM_PROTOCOL_AND_ANY_LEARNED','PENDING_FROM_PROTOCOL_LEARNED_TRACE_CARRIER',
        'PACKET_FROM_PROTOCOL','PACKET_NONZERO_FROM_PROTOCOL','PACKET_FROM_PROTOCOL_AND_ANY_LEARNED','PACKET_FROM_PROTOCOL_LEARNED_TRACE_CARRIER',
    )
    def __init__(self)->None:
        self._saved=[]
        self.stage_counts={k:0 for k in self.STAGES}
        self.stage_entities={k:set() for k in self.STAGES}
        self.generation_entities={
            'protocol':{},'protocol_and_any_learned':{},'protocol_learned_trace_carrier':{},
        }
        self.call_counts={'graph':0,'freeze':0}
        self.packet_records=0
        self.duplicate_packet_keys=0
        self.packet_keys=set()
    def _patch(self,o,n,v):self._saved.append((o,n,getattr(o,n)));setattr(o,n,v)
    def _record(self,stage:str,entity_ids:list[int]|np.ndarray)->None:
        vals=np.asarray(entity_ids,dtype=np.uint64).reshape(-1);self.stage_counts[stage]+=int(vals.size);self.stage_entities[stage].update(int(x) for x in vals.tolist())
    def _record_generation(self,name:str,generation:int,entity_id:int)->None:
        self.generation_entities[name].setdefault(int(generation),set()).add(int(entity_id))
    def _profile_arrays(self,simulation,rows:np.ndarray):
        st=simulation.subject_vm.storage
        if st is None:return []
        return [classify_row(st,int(row)) for row in np.asarray(rows,dtype=np.int32).tolist()]
    def __enter__(self):
        original_graph=sim_module.subject_vm_action_potentials
        original_freeze=signalling_module._freeze_epistemic_signal_packets
        def graph(simulation,active,energy,local_resources,info):
            result=original_graph(simulation,active,energy,local_resources,info);self.call_counts['graph']+=1
            rows=np.asarray(active,dtype=np.int32);st=simulation.subject_vm.storage
            if st is None or rows.size==0:return result
            profiles=self._profile_arrays(simulation,rows)
            entity=np.asarray(simulation.entities.entity_id[rows],dtype=np.uint64);generation=np.asarray(simulation.entities.generation[rows],dtype=np.uint32)
            emitted,tokens=simulation.subject_vm.pending_thought_token_values(rows);emitted=np.asarray(emitted,dtype=bool);tokens=np.asarray(tokens,dtype=np.float32)
            if tokens.shape!=(rows.size,24):raise RuntimeError('protocol learned-carrier observer pending token width drift')
            nonzero=np.any(tokens!=0.0,axis=1)
            for i,p in enumerate(profiles):
                eid=int(entity[i]);gen=int(generation[i])
                if p['protocol_present']:
                    self._record('ACTIVE_PROTOCOL',[eid]);self._record_generation('protocol',gen,eid)
                    if p['any_actual_learned_state']:
                        self._record('ACTIVE_PROTOCOL_AND_ANY_LEARNED',[eid]);self._record_generation('protocol_and_any_learned',gen,eid)
                    if p['learned_protocol_trace_carrier']:
                        self._record('ACTIVE_PROTOCOL_LEARNED_TRACE_CARRIER',[eid]);self._record_generation('protocol_learned_trace_carrier',gen,eid)
                    if bool(emitted[i]):
                        self._record('PENDING_FROM_PROTOCOL',[eid])
                        if bool(nonzero[i]):self._record('PENDING_NONZERO_FROM_PROTOCOL',[eid])
                        if p['any_actual_learned_state']:self._record('PENDING_FROM_PROTOCOL_AND_ANY_LEARNED',[eid])
                        if p['learned_protocol_trace_carrier']:self._record('PENDING_FROM_PROTOCOL_LEARNED_TRACE_CARRIER',[eid])
            return result
        def freeze(simulation,*args,**kwargs):
            self.call_counts['freeze']+=1
            sidecar=original_freeze(simulation,*args,**kwargs);actors=np.asarray(kwargs.get('actors',()),dtype=np.int32)
            if sidecar is None or actors.size==0:return sidecar
            sidecar=sidecar.normalized(actors.size);present=np.asarray(sidecar.present,dtype=bool)
            if not np.any(present):return sidecar
            profiles=self._profile_arrays(simulation,actors);entity=np.asarray(simulation.entities.entity_id[actors],dtype=np.uint64);tick=int(simulation.tick);q=np.asarray(sidecar.payload_q,dtype=np.int16);qnon=np.any(q!=0,axis=1)
            for i in np.flatnonzero(present).tolist():
                eid=int(entity[i]);key=(tick,eid)
                if key in self.packet_keys:self.duplicate_packet_keys+=1;raise RuntimeError('duplicate protocol learned-carrier packet key')
                self.packet_keys.add(key);self.packet_records+=1;p=profiles[i]
                if not p['protocol_present']:continue
                self._record('PACKET_FROM_PROTOCOL',[eid])
                if bool(qnon[i]):self._record('PACKET_NONZERO_FROM_PROTOCOL',[eid])
                if p['any_actual_learned_state']:self._record('PACKET_FROM_PROTOCOL_AND_ANY_LEARNED',[eid])
                if p['learned_protocol_trace_carrier']:self._record('PACKET_FROM_PROTOCOL_LEARNED_TRACE_CARRIER',[eid])
            return sidecar
        self._patch(sim_module,'subject_vm_action_potentials',graph);self._patch(signalling_module,'_freeze_epistemic_signal_packets',freeze);return self
    def __exit__(self,*args):
        while self._saved:o,n,v=self._saved.pop();setattr(o,n,v)
        return None
    def payload(self)->dict[str,Any]:
        return {
            'stage_counts':dict(self.stage_counts),
            'stage_unique_entities':{k:len(v) for k,v in self.stage_entities.items()},
            'stage_support':{k:bool(self.stage_counts[k]) for k in self.STAGES},
            'generation_unique_entities':{name:{str(g):len(v) for g,v in sorted(by.items())} for name,by in self.generation_entities.items()},
            'call_counts':dict(self.call_counts),'packet_records':int(self.packet_records),'duplicate_packet_keys':int(self.duplicate_packet_keys),
            'colocation_is_not_learned_causality':True,
        }
