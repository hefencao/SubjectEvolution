from __future__ import annotations
from pathlib import Path
from contextlib import AbstractContextManager
from typing import Any
import numpy as np
from se.runtime.sim import Simulation
from se.runtime import signalling as signalling_module
from studies.knowledge_founder_activated_integrated_sender_content_paired_panel_preflight_v1 import panel as integrated
from studies.knowledge_integrated_natural_sender_content_development_observer_v1.observer import IntegratedSenderContentObserver
from studies.knowledge_integrated_sender_content_value_identity_causal_panel_v1 import panel as v0927
from studies.knowledge_integrated_learned_packet_content_mediation_panel_preflight_v1.instrument import PacketPayloadSubstitution,ReceiverFirstResponseObserver
TICKS=256;SEEDS=tuple(range(916101,916109))

class PacketDifferenceAudit(AbstractContextManager['PacketDifferenceAudit']):
    def __init__(self,lookup):self.lookup=lookup;self._saved=None;self.changed_keys=[];self.changed_action_event_ids=[];self.present=0;self.lookup_hits=0
    def __enter__(self):
        original=signalling_module._freeze_epistemic_signal_packets;self._saved=original
        def wrapped(simulation,*args,**kwargs):
            side=original(simulation,*args,**kwargs);actors=np.asarray(kwargs.get('actors',()),dtype=np.int32)
            if side is None or actors.size==0:return side
            side=side.normalized(actors.size);entity=np.asarray(simulation.entities.entity_id[actors],dtype=np.uint64);tick=int(simulation.tick)
            for i in np.flatnonzero(np.asarray(side.present,dtype=bool)).tolist():
                self.present+=1;key=(tick,int(entity[i]));ref=self.lookup.get(key)
                if ref is None:continue
                self.lookup_hits+=1
                if not np.array_equal(np.asarray(side.payload_q[i],dtype=np.int16),np.asarray(ref,dtype=np.int16)):
                    self.changed_keys.append(key);self.changed_action_event_ids.append(int(side.source_action_event_ids[i]))
            return side
        signalling_module._freeze_epistemic_signal_packets=wrapped;return self
    def __exit__(self,*args):
        if self._saved is not None:signalling_module._freeze_epistemic_signal_packets=self._saved
        return None

def _close(sim):sim.metrics.close();sim.evolution_progress.close();sim.knowledge.close()
def cut_lookup(root:Path,seed:int):
 arm=v0927.run_arm(root,seed=seed,cut=True);return {k:np.asarray(v['value'],dtype=np.int16).copy() for k,v in arm['packets'].items()}
def run_formal(root:Path,*,seed:int,lookup:dict,substitute:bool)->dict[str,Any]:
 cfg=integrated.build_config(seed,founder_on=True);sim=Simulation(cfg,root,backend='cpu');obs=IntegratedSenderContentObserver();resp=ReceiverFirstResponseObserver();sub=PacketPayloadSubstitution(lookup,strict=True) if substitute else None;audit=PacketDifferenceAudit(lookup)
 try:
  if sub is None:
   with obs:
    with audit:
     with resp:
      for _ in range(TICKS):sim.step()
  else:
   with sub:
    with obs:
     with audit:
      with resp:
       for _ in range(TICKS):sim.step()
  st=sim.subject_vm.storage
  if st is None:raise RuntimeError('storage required')
  return {'seed':seed,'ticks':int(sim.tick),'observer':obs.payload(),'responses':resp.responses,'receiver_unresolved':resp.unresolved,'receiver_duplicate_pending':resp.duplicate_pending,'substitution_accounting':None if sub is None else dict(sub.accounting),'payload_audit':{'present':audit.present,'lookup_hits':audit.lookup_hits,'changed_keys':[[a,b] for a,b in audit.changed_keys],'changed_action_event_ids':list(audit.changed_action_event_ids)},'learned_node_l1':float(np.sum(np.abs(st.node_learned_bias_delta),dtype=np.float64)),'learned_edge_l1':float(np.sum(np.abs(st.edge_learned_forward_gate_delta),dtype=np.float64)),'births':int(sim.total_births),'deaths':int(sim.total_deaths),'alive':int(sim.entities.alive.sum())}
 finally:_close(sim)
