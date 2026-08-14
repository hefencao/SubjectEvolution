from __future__ import annotations

from pathlib import Path
import numpy as np

from se.cfg import load_config
from se.runtime.sim import Simulation
from se.experiments.subject_vm_multiopportunity_value_system_sg15 import (
    ACQUISITION_NODE, ACQUISITION_PORT, BASE_CONFIG, DISTRACTOR_NODE, DISTRACTOR_PORT,
    HARVEST_NODE, REPRODUCE_NODE, REPRODUCTION_NODE, REPRODUCTION_PORT,
    Parameters, _alive_rows, _configure_graph, _configured_world,
)

ROOT = Path(__file__).resolve().parents[1]


def test_sg15_controlled_and_denovo_graphs_share_two_action_and_fact_geometry(tmp_path: Path) -> None:
    p = Parameters(seeds=(26001,))
    base = load_config(ROOT / BASE_CONFIG)
    ccfg = _configured_world(base, seed=26001, p=p, evolve_readout=False)
    dcfg = _configured_world(base, seed=26001, p=p, evolve_readout=True)
    c = Simulation(ccfg, tmp_path / "c", backend="cpu"); d = Simulation(dcfg, tmp_path / "d", backend="cpu")
    cr = _alive_rows(c); dr = _alive_rows(d)
    _configure_graph(c, cr, p, controlled_value=True); _configure_graph(d, dr, p, controlled_value=False)
    cs = c.subject_vm.storage; ds = d.subject_vm.storage
    assert cs is not None and ds is not None
    assert np.all(cs.node_output_port[cr, HARVEST_NODE] == ds.node_output_port[dr, HARVEST_NODE])
    assert np.all(cs.node_output_port[cr, REPRODUCE_NODE] == ds.node_output_port[dr, REPRODUCE_NODE])
    for node, port in ((ACQUISITION_NODE, ACQUISITION_PORT), (REPRODUCTION_NODE, REPRODUCTION_PORT), (DISTRACTOR_NODE, DISTRACTOR_PORT)):
        assert np.all(cs.node_feedback_port[cr, node] == port)
        assert np.all(ds.node_feedback_port[dr, node] == port)
        assert np.all(cs.node_feedback_gate[cr, node] == ds.node_feedback_gate[dr, node])
    assert np.all(cs.node_modulation_gate[cr, ACQUISITION_NODE] == 1.0)
    assert np.all(cs.node_modulation_gate[cr, REPRODUCTION_NODE] == 1.0)
    assert np.all(cs.node_modulation_gate[cr, DISTRACTOR_NODE] == 0.0)
    assert np.all(ds.node_modulation_gate[dr][:, [ACQUISITION_NODE, REPRODUCTION_NODE, DISTRACTOR_NODE]] == 0.0)
    assert ccfg.subject_vm.topology_evolution.enabled is False
    assert dcfg.subject_vm.topology_evolution.enabled is True


def test_sg15_reproduction_value_fact_is_energy_cost_coordinate_not_reward() -> None:
    # 8 Action one-hot coordinates + 20th zero-based objective-fact coordinate.
    assert REPRODUCTION_PORT == 28
    assert ACQUISITION_PORT == 20


def test_sg15_frozen_development_holds_on_reproduction_opportunity_leverage() -> None:
    import json
    assessment = json.loads((ROOT / "studies/d1z_subject_vm_multiopportunity_value_system_sg15_v1/development/sg15_development_hold_assessment.json").read_text(encoding="utf-8"))
    assert assessment["status"] == "DEVELOPMENT-HOLD-REPRODUCTION-OPPORTUNITY-SELECTION-LEVERAGE-INSUFFICIENT"
    assert assessment["formal_target_frozen"] is False
    assert assessment["controlled_value_health"]["harvest_learned_bias_intact"] > 1.0
    assert assessment["controlled_value_health"]["reproduce_learned_bias_intact"] > 0.0
    assert assessment["controlled_value_health"]["reproduce_learned_bias_write_cut"] == 0.0
    assert assessment["controlled_value_health"]["reproduce_success_ratio_over_cut"] < 1.10
    assert assessment["de_novo"]["final_joint_nonzero_survivors"] == 1
    assert assessment["de_novo"]["final_joint_positive_survivors"] == 0
    assert assessment["distractor_exact_zero"] is True
