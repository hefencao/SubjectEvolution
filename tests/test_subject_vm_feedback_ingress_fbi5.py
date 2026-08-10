from __future__ import annotations

from pathlib import Path

import numpy as np

from se.experiments import subject_vm_feedback_ingress_fbi5_action_consequence_selection as fbi5
from se.experiments.subject_vm_feedback_ingress_fbi3_ecological_turnover import (
    _base_config,
    prime_balanced_action_readout_scaffold,
)
from se.runtime.sim import Simulation
from se.subject_vm.config import SUBJECT_VM_FEEDBACK_ACTION_WIDTH

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "protocols/targets/subject_vm_feedback_ingress_fbi5_action_consequence_selection_v1.json"


def _source_config(tmp_path: Path):
    merged = tmp_path / "merged.json"
    return _base_config(
        ROOT / "studies/d1n_staged_turnover_qualification_v1/frozen/qualification/source_config.json",
        ROOT / "configs/mvp_small.json",
        merged,
        fbi5._i3p(),
    )


def test_fbi5_frozen_target_and_independent_seeds() -> None:
    p = fbi5.Parameters()
    p.validate()
    assert len(fbi5.SEEDS) == 8
    assert len(set(fbi5.SEEDS)) == 8
    assert fbi5.SEEDS == fbi5._derived_seeds()
    assert not set(fbi5.SEEDS) & {
        193791241,
        2664560,
        1474800146,
        1717902167,
        1619869633,
        704170868,
        763649203,
        2122242425,
    }
    assert fbi5.verify_target(TARGET)["passed"]


def test_fbi5_structure_metrics_separate_action_and_fact_ports(tmp_path: Path) -> None:
    sim = Simulation(_source_config(tmp_path), tmp_path / "metric", backend="cpu")
    fbi5._i3p().validate()
    prime_balanced_action_readout_scaffold(sim, fbi5._i3p())
    storage = sim.subject_vm.storage
    assert storage is not None
    rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    row = int(rows[0])
    storage.node_feedback_port[row, 0] = np.int16(0)
    storage.node_feedback_gate[row, 0] = np.float32(-0.5)
    storage.node_feedback_port[row, 1] = np.int16(SUBJECT_VM_FEEDBACK_ACTION_WIDTH)
    storage.node_feedback_gate[row, 1] = np.float32(0.75)
    metrics = fbi5._structure_metrics(sim)
    assert metrics["active_action_feedback_paths_total"] == 1
    assert metrics["active_fact_feedback_paths_total"] == 1
    assert metrics["action_port_counts"][0] == 1
    assert metrics["fact_port_counts"][0] == 1
    assert metrics["action_gate_abs_mass_per_subject"] > 0.0
    assert metrics["fact_gate_abs_mass_per_subject"] > metrics["action_gate_abs_mass_per_subject"]


def test_fbi5_source_reuses_zero_path_neutrality(tmp_path: Path) -> None:
    base = _source_config(tmp_path)
    source = fbi5._source(base, fbi5.SEEDS[0], tmp_path / "seed", fbi5.Parameters())
    assert all(source["source_neutrality"].values())
    assert source["scaffold"]["founder_feedback_paths_total"] == 0
    assert Path(source["checkpoint"]).exists()
