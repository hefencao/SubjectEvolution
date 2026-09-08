from __future__ import annotations
from pathlib import Path
from typing import Any
import numpy as np
from se.runtime.sim import Simulation
from studies.knowledge_founder_activated_integrated_sender_content_paired_panel_preflight_v1 import panel as integrated
from studies.knowledge_integrated_natural_sender_content_development_observer_v1.observer import IntegratedSenderContentObserver
from studies.knowledge_integrated_sender_content_learned_write_causal_panel_preflight_v1.cut import LearnedWriteCut

SEEDS=tuple(range(916101,916109));TICKS=256;INITIAL=24;MAX_ENTITIES=64

def _close(sim): sim.metrics.close();sim.evolution_progress.close();sim.knowledge.close()

def run_arm(root:Path,*,seed:int,cut:bool)->dict[str,Any]:
    cfg=integrated.build_config(seed,founder_on=True)
    sim=Simulation(cfg,root,backend='cpu'); obs=IntegratedSenderContentObserver(); cutctx=LearnedWriteCut() if cut else None
    try:
        if cutctx is None:
            with obs:
                for _ in range(TICKS):sim.step()
        else:
            with cutctx:
                with obs:
                    for _ in range(TICKS):sim.step()
        st=sim.subject_vm.storage
        if st is None:raise RuntimeError('storage required')
        alive=np.flatnonzero(np.asarray(sim.entities.alive,dtype=bool)); gen=np.asarray(sim.entities.generation[alive],dtype=np.uint32) if alive.size else np.zeros(0,dtype=np.uint32)
        return {'seed':seed,'cut':cut,'ticks':int(sim.tick),'observer':obs.payload(),
          'learned_node_l1':float(np.sum(np.abs(st.node_learned_bias_delta),dtype=np.float64)),'learned_edge_l1':float(np.sum(np.abs(st.edge_learned_forward_gate_delta),dtype=np.float64)),
          'runtime_feedback_plasticity_accounting':sim.subject_vm.feedback_plasticity_accounting.__dict__.copy(),
          'cut_accounting':None if cutctx is None else cutctx.accounting.__dict__.copy(),
          'births':int(sim.total_births),'deaths':int(sim.total_deaths),'alive':int(sim.entities.alive.sum()),'living_max_generation':int(gen.max()) if gen.size else 0}
    finally:_close(sim)
