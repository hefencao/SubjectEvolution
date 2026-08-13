from dataclasses import replace
from pathlib import Path
import numpy as np
from se.cfg import load_config
from se.runtime.sim import Simulation
from se.experiments.subject_vm_catalytic_value_lifecycle_bridge_g2 import (
    Parameters, _configured_world, _configure_value_graph, _fixed_global_resource_budget,
)

def test_g2_fixed_budget_and_value_sign_are_subject_graph_native(tmp_path: Path):
    p=Parameters(seeds=(18001,))
    base=load_config('configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json')
    cfg=_configured_world(base,seed=18001,p=p)
    sim=Simulation(cfg,tmp_path/'run',backend='cpu')
    rows=np.flatnonzero(sim.entities.alive).astype(np.int32)
    sim.entities.genotype[rows]=0.0; sim.entities.energy[rows]=p.initial_energy; sim.entities.fertility[rows]=p.initial_fertility
    cohorts=_configure_value_graph(sim,rows,p)
    st=sim.subject_vm.storage; assert st is not None
    assert np.all(st.node_feedback_gate[cohorts['positive-intact'],11] == 8.0)
    assert np.all(st.node_feedback_gate[cohorts['negative-intact'],11] == -8.0)
    assert np.all(st.node_learned_bias_delta[rows,9] == 0.0)
    _fixed_global_resource_budget(sim,p)
    total=sim.environment.resources.sum(axis=(1,2),dtype=np.float64)
    assert np.allclose(total, [3.6,0.0,0.0,1.8], atol=1e-6)
    assert sim.subject_vm.cfg.association.schema == 'disabled'
    assert sim.subject_vm.cfg.live_write.schema == 'disabled'
