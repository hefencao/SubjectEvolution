"""Role-neutral Subject Graph readout into sampled-partner target slots."""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
from .storage import SubjectVMStorage

@dataclass(frozen=True)
class SubjectVMSignalTargetProjectionBatch:
    rows: np.ndarray
    scores: np.ndarray
    selected_slots: np.ndarray
    selected_targets: np.ndarray
    active_path_count: np.ndarray
    counted_cost_units: np.ndarray
    physical_energy: np.ndarray
    @property
    def total_active_paths(self)->int: return int(np.sum(self.active_path_count,dtype=np.int64))
    @property
    def total_counted_cost_units(self)->int: return int(np.sum(self.counted_cost_units,dtype=np.int64))
    @property
    def total_physical_energy(self)->float: return float(np.sum(self.physical_energy,dtype=np.float64))

@dataclass
class SubjectVMSignalTargetProjectionAccounting:
    projection_calls:int=0; projected_rows:int=0; active_path_units:int=0; counted_cost_units:int=0; physical_energy:float=0.0
    inherited_births:int=0; mutated_births:int=0; port_mutations:int=0; gate_mutations:int=0
    def record(self,batch:SubjectVMSignalTargetProjectionBatch)->None:
        self.projection_calls+=1; self.projected_rows+=int(batch.rows.size); self.active_path_units+=batch.total_active_paths
        self.counted_cost_units+=batch.total_counted_cost_units; self.physical_energy+=batch.total_physical_energy

def project_signal_target_slots(storage: SubjectVMStorage, rows: np.ndarray, candidate_targets: np.ndarray) -> SubjectVMSignalTargetProjectionBatch:
    cfg=storage.cfg.signal_target_projection
    if not cfg.enabled: raise RuntimeError("subject_vm signal target projection is not enabled")
    normalized=np.asarray(rows,dtype=np.int32); candidates=np.asarray(candidate_targets,dtype=np.int32)
    if normalized.ndim!=1: raise ValueError("signal target projection rows must be one-dimensional")
    if candidates.shape!=(normalized.size,int(cfg.target_width)): raise ValueError("signal target candidates must match rows and target_width")
    if normalized.size and (np.any(normalized<0) or np.any(normalized>=storage.entity_capacity) or np.unique(normalized).size!=normalized.size):
        raise ValueError("signal target projection rows must be unique in-capacity indices")
    if normalized.size and np.any(~storage.occupied[normalized]): raise ValueError("signal target projection requires occupied Subject VM rows")
    scores=np.zeros((normalized.size,int(cfg.target_width)),dtype=np.float32); active_counts=np.zeros(normalized.size,dtype=np.uint16)
    for bi,row in enumerate(normalized.tolist()):
        active=np.flatnonzero(storage.node_expressed[row] & (storage.node_target_port[row]>=0))
        if active.size>int(cfg.max_active_paths): raise ValueError("subject_vm signal target projection path count exceeds config")
        active_counts[bi]=np.uint16(active.size)
        for node in active.tolist():
            port=int(storage.node_target_port[row,node]); scores[bi,port]+=np.float32(float(storage.node_state[row,node,0])*float(storage.node_target_gate[row,node]))
    np.clip(scores,-float(cfg.score_clip),float(cfg.score_clip),out=scores)
    valid=candidates>=0
    masked=np.where(valid,scores,-np.inf)
    has=np.any(valid,axis=1)
    slots=np.where(has,np.argmax(masked,axis=1),-1).astype(np.int32)
    targets=np.full(normalized.size,-1,dtype=np.int32)
    ii=np.flatnonzero(has)
    if ii.size: targets[ii]=candidates[ii,slots[ii]]
    pcfg=cfg.physical_cost
    if pcfg.enabled:
        units=active_counts.astype(np.int64)*int(pcfg.active_path_cost_units); energy=units.astype(np.float64)*float(pcfg.energy_per_cost_unit)
    else:
        units=np.zeros(normalized.size,dtype=np.int64); energy=np.zeros(normalized.size,dtype=np.float64)
    return SubjectVMSignalTargetProjectionBatch(normalized.copy(),scores,slots,targets,active_counts,units,energy)

__all__=["SubjectVMSignalTargetProjectionBatch","SubjectVMSignalTargetProjectionAccounting","project_signal_target_slots"]
