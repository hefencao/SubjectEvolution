from __future__ import annotations
from types import MethodType
from typing import Any
import numpy as np

class InternalDriveObserver:
    """Instance-local read-only adapter over the existing contribution-trace seam."""
    def __init__(self, simulation: Any) -> None:
        self.sim=simulation;self._saved_rows=None;self._saved_stage=None
        self.stage_calls=0;self.selected_row_calls=0;self.selected_rows=0;self.records=0;self.trace_node_records=0
        self.trace_nodes_with_input=0;self.trace_nodes_with_nonzero_input_value=0;self.trace_nodes_with_nonzero_input_contribution=0
        self.trace_nodes_with_nonzero_incoming_edge=0;self.trace_nodes_with_nonzero_bias=0;self.trace_nodes_with_nonzero_accumulator=0
        self.trace_nodes_with_nonzero_node_value=0;self.trace_nodes_with_nonzero_trace_contribution=0
        self.trace_records_with_any_row_nonzero_input=0;self.trace_records_with_zero_selected_input_but_other_nonzero_input=0
        self.input_port_counts={};self.trace_host_counts={}
        self.trace_node_samples=[]
    def __enter__(self):
        sim=self.sim;self._saved_rows=sim._subject_vm_activation_contribution_rows;self._saved_stage=sim._stage_subject_vm_activation_contribution_trace
        observer=self
        def rows(_sim,active):
            a=np.asarray(active,dtype=np.int32);storage=_sim.subject_vm.storage
            if storage is None or a.size==0:return np.zeros(0,dtype=np.int32)
            expressed=np.asarray(storage.node_expressed[a],dtype=bool);ports=np.asarray(storage.node_trace_port[a],dtype=np.int32);gates=np.asarray(storage.node_trace_gate[a],dtype=np.float32)
            selected=a[np.any(expressed & (ports>=0) & (gates!=0.0),axis=1)]
            observer.selected_row_calls+=1;observer.selected_rows+=int(selected.size);return selected.copy()
        def stage(_sim,batch):
            observer.stage_calls+=1
            if batch is None:return None
            storage=_sim.subject_vm.storage
            if storage is None:return None
            for record in batch.records:
                observer.records+=1;row=int(record['world_row'])
                for node in record['node_activations']:
                    ni=int(node['node_index'])
                    if not bool(storage.node_expressed[row,ni]):continue
                    port=int(storage.node_trace_port[row,ni]);gate=float(storage.node_trace_gate[row,ni])
                    if port<0 or gate==0.0:continue
                    observer.trace_node_records+=1
                    row_inputs=np.asarray(record['input_values'],dtype=np.float32);row_nonzero=int(np.count_nonzero(row_inputs!=0.0))
                    input_port=int(node['input_port']);iv=0.0 if node['input_value'] is None else float(node['input_value']);ic=float(node['input_contribution']);edge=float(node['incoming_edge_contribution']);bias=float(node['bias_value']);acc=float(node['accumulator']);nv=float(node['node_value']);tc=nv*gate
                    observer.trace_nodes_with_input+=int(input_port>=0)
                    observer.trace_records_with_any_row_nonzero_input+=int(row_nonzero>0)
                    observer.trace_records_with_zero_selected_input_but_other_nonzero_input+=int(input_port>=0 and iv==0.0 and row_nonzero>0)
                    observer.input_port_counts[str(input_port)]=observer.input_port_counts.get(str(input_port),0)+1
                    host=f"{int(storage.owner_subject_id[row])}:{int(storage.node_id[row,ni])}";observer.trace_host_counts[host]=observer.trace_host_counts.get(host,0)+1
                    observer.trace_nodes_with_nonzero_input_value+=int(input_port>=0 and iv!=0.0)
                    observer.trace_nodes_with_nonzero_input_contribution+=int(ic!=0.0)
                    observer.trace_nodes_with_nonzero_incoming_edge+=int(edge!=0.0)
                    observer.trace_nodes_with_nonzero_bias+=int(bias!=0.0)
                    observer.trace_nodes_with_nonzero_accumulator+=int(acc!=0.0)
                    observer.trace_nodes_with_nonzero_node_value+=int(nv!=0.0)
                    observer.trace_nodes_with_nonzero_trace_contribution+=int(tc!=0.0)
                    if len(observer.trace_node_samples)<16:
                        observer.trace_node_samples.append({'tick':int(batch.tick),'world_row':row,'node_index':ni,'trace_port':port,'trace_gate':gate,'input_port':input_port,'row_nonzero_input_count':row_nonzero,'input_value':iv,'input_contribution':ic,'incoming_edge_contribution':edge,'bias_value':bias,'accumulator':acc,'node_value':nv,'trace_contribution':tc})
            return None
        sim._subject_vm_activation_contribution_rows=MethodType(rows,sim);sim._stage_subject_vm_activation_contribution_trace=MethodType(stage,sim);return self
    def __exit__(self,*args):
        if self._saved_rows is not None:self.sim._subject_vm_activation_contribution_rows=self._saved_rows
        if self._saved_stage is not None:self.sim._stage_subject_vm_activation_contribution_trace=self._saved_stage
        return None
    def payload(self):
        return {k:getattr(self,k) for k in ('stage_calls','selected_row_calls','selected_rows','records','trace_node_records','trace_nodes_with_input','trace_nodes_with_nonzero_input_value','trace_nodes_with_nonzero_input_contribution','trace_nodes_with_nonzero_incoming_edge','trace_nodes_with_nonzero_bias','trace_nodes_with_nonzero_accumulator','trace_nodes_with_nonzero_node_value','trace_nodes_with_nonzero_trace_contribution','trace_records_with_any_row_nonzero_input','trace_records_with_zero_selected_input_but_other_nonzero_input')}|{'input_port_counts':dict(self.input_port_counts),'trace_host_counts':dict(self.trace_host_counts)}|{'trace_node_samples':list(self.trace_node_samples)}
