from __future__ import annotations
import numpy as np
from pathlib import Path
from se.cfg import load_config
from se.runtime.sim import Simulation
from se.experiments.subject_vm_staggered_joint_value_formation_sg17 import (
    Parameters, _acquisition_open, _reproduction_open, _apply_opportunities,
    BASE_CONFIG, _configured_world, _configure_graph, _alive_rows,
    ACQUISITION_NODE, REPRODUCTION_NODE, DISTRACTOR_NODE,
)
ROOT = Path(__file__).resolve().parents[1]


def test_sg17_windows_are_fixed_nonoverlapping_and_budget_conserving(tmp_path: Path) -> None:
    p = Parameters(seeds=(28001,)); p.validate()
    assert [_reproduction_open(t, p) for t in range(8)] == [True,False,False,False,True,False,False,False]
    assert [_acquisition_open(t, p) for t in range(8)] == [False,False,True,False,False,False,True,False]
    assert p.acquisition_window_resource_budget == p.energy_budget_per_tick * p.acquisition_period_ticks
    cfg = _configured_world(load_config(ROOT / BASE_CONFIG), seed=28001, p=p, evolve_readout=False)
    sim = Simulation(cfg, tmp_path / "sg17", backend="cpu")
    a, r, exact = _apply_opportunities(sim, p, 2)
    assert a and not r and exact
    assert np.isclose(float(sim.environment.resources.sum()), 22.4, atol=1e-5)


def test_sg17_controlled_and_denovo_readout_ownership_are_separate(tmp_path: Path) -> None:
    p = Parameters(seeds=(28001,))
    for controlled in (True, False):
        cfg = _configured_world(load_config(ROOT / BASE_CONFIG), seed=28001, p=p, evolve_readout=not controlled)
        sim = Simulation(cfg, tmp_path / ("controlled" if controlled else "denovo"), backend="cpu")
        rows = _alive_rows(sim); _configure_graph(sim, rows, p, controlled_value=controlled)
        storage = sim.subject_vm.storage; assert storage is not None
        expected = 1.0 if controlled else 0.0
        assert np.all(storage.node_modulation_gate[rows, ACQUISITION_NODE] == expected)
        assert np.all(storage.node_modulation_gate[rows, REPRODUCTION_NODE] == expected)
        assert np.all(storage.node_modulation_gate[rows, DISTRACTOR_NODE] == 0.0)
        assert cfg.subject_vm.topology_evolution.enabled is (not controlled)

def test_sg17_development_hold_stops_before_denovo() -> None:
    import json
    assessment = json.loads((ROOT / 'studies/d1z_subject_vm_staggered_joint_value_formation_sg17_v1/development/sg17_development_hold_assessment.json').read_text(encoding='utf-8'))
    assert assessment['status'] == 'DEVELOPMENT-HOLD-JOINT-CONTROLLED-CONTEXT-COUPLING-UNIDENTIFIABLE'
    assert assessment['de_novo_arms_run'] is False
    assert assessment['formal_target_frozen'] is False
    row = assessment['throughput_conserved_joint_control']
    assert row['intact_harvest_bias'] > 0.0 and row['intact_reproduce_bias'] > 0.0
    assert row['birth_ratio'] < 1.0
