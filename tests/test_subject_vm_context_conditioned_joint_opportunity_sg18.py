from __future__ import annotations
import json
import numpy as np
from pathlib import Path
from se.cfg import load_config
from se.runtime.sim import Simulation
from se.experiments.subject_vm_context_conditioned_joint_opportunity_sg18 import (
 Parameters,_configured_world,_configure_context_graph,_alive_rows,BASE_CONFIG,
 ACQ_CONTEXT_NODE,REP_CONTEXT_NODE,ACQ_EDGE,REP_EDGE,LOCAL_RESOURCE0_INPUT_PORT,FERTILITY_INPUT_PORT,
)
ROOT=Path(__file__).resolve().parents[1]

def test_sg18_context_edges_use_existing_objective_ports_and_edge_plasticity(tmp_path:Path)->None:
 p=Parameters(seeds=(28111,)); cfg=_configured_world(load_config(ROOT/BASE_CONFIG),seed=28111,p=p,evolve_readout=False)
 from dataclasses import replace
 from se.cfg import validate_config
 cfg=replace(cfg,entities=replace(cfg.entities,harvest_rate=p.acquisition_window_harvest_rate)); validate_config(cfg)
 sim=Simulation(cfg,tmp_path/'sg18',backend='cpu'); rows=_alive_rows(sim); _configure_context_graph(sim,rows,p); st=sim.subject_vm.storage; assert st is not None
 assert np.all(st.node_input_port[rows,ACQ_CONTEXT_NODE]==LOCAL_RESOURCE0_INPUT_PORT)
 assert np.all(st.node_input_port[rows,REP_CONTEXT_NODE]==FERTILITY_INPUT_PORT)
 assert np.all(st.edge_eligibility_gate[rows,ACQ_EDGE]==1.0) and np.all(st.edge_eligibility_gate[rows,REP_EDGE]==1.0)
 assert cfg.subject_vm.topology_evolution.enabled is False

def test_sg18_formal_qualifies_context_conditioned_joint_learning() -> None:
    assessment=json.loads((ROOT/'studies/d1z_subject_vm_context_conditioned_joint_opportunity_sg18_v1/formal/sg18_formal_assessment.json').read_text(encoding='utf-8'))
    assert assessment['status']=='QUALIFIED-CONTEXT-CONDITIONED-JOINT-OPPORTUNITY-LEARNING-PREREQUISITE'
    assert assessment['qualified'] is True and assessment['qualified_source_count']==8 and assessment['required_qualified_sources']==7
    assert min(r['acquisition_success_ratio_intact_over_cut'] for r in assessment['sources'])>=1.25
    assert min(r['birth_ratio_intact_over_cut'] for r in assessment['sources'])>=1.25
    assert all(r['acquisition_edge_delta_intact']>0 and r['reproduction_edge_delta_intact']>0 for r in assessment['sources'])
    assert all(r['acquisition_edge_delta_cut']==0 and r['reproduction_edge_delta_cut']==0 for r in assessment['sources'])
