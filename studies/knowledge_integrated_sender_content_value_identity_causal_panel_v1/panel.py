from __future__ import annotations
from pathlib import Path
from typing import Any
import numpy as np
from se.runtime.sim import Simulation
from studies.knowledge_founder_activated_integrated_sender_content_paired_panel_preflight_v1 import panel as integrated
from studies.knowledge_integrated_natural_sender_content_development_observer_v1.observer import IntegratedSenderContentObserver
from studies.knowledge_integrated_sender_content_learned_write_causal_panel_preflight_v1.cut import LearnedWriteCut
from studies.knowledge_integrated_sender_content_value_identity_causal_panel_preflight_v1.instrument import ContentIdentityRecorder
SEEDS=tuple(range(916101,916109));TICKS=256

def _close(sim):sim.metrics.close();sim.evolution_progress.close();sim.knowledge.close()
def run_arm(root:Path,*,seed:int,cut:bool)->dict[str,Any]:
 cfg=integrated.build_config(seed,founder_on=True);sim=Simulation(cfg,root,backend='cpu');obs=IntegratedSenderContentObserver();rec=ContentIdentityRecorder();cutctx=LearnedWriteCut() if cut else None
 try:
  if cutctx is None:
   with obs:
    with rec:
     for _ in range(TICKS):sim.step()
  else:
   with cutctx:
    with obs:
     with rec:
      for _ in range(TICKS):sim.step()
  st=sim.subject_vm.storage
  if st is None:raise RuntimeError('storage required')
  return {'seed':seed,'cut':cut,'ticks':int(sim.tick),'observer':obs.payload(),'pending':rec.pending,'packets':rec.packets,'learned_node_l1':float(np.sum(np.abs(st.node_learned_bias_delta),dtype=np.float64)),'learned_edge_l1':float(np.sum(np.abs(st.edge_learned_forward_gate_delta),dtype=np.float64)),'births':int(sim.total_births),'deaths':int(sim.total_deaths),'alive':int(sim.entities.alive.sum()),'cut_accounting':None if cutctx is None else cutctx.accounting.__dict__.copy()}
 finally:_close(sim)
