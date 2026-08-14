from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

from se.cfg import load_config
from se.runtime.sim import Simulation
from se.experiments.subject_vm_multifact_value_readout_selection_sg14 import (
    BASE_CONFIG,
    DEVELOPMENT_SEEDS,
    DISTRACTOR_NODE,
    DISTRACTOR_PORT,
    Parameters,
    RESOURCE0_NODE,
    RESOURCE0_PORT,
    RESOURCE3_NODE,
    RESOURCE3_PORT,
    _alive_rows,
    _configure_graph,
    _configured_world,
)

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "protocols/targets/subject_vm_multifact_value_readout_selection_sg14_v1.json"
FINAL = ROOT / "analyses/d1z_subject_vm_multifact_value_readout_selection_sg14_v1/final"
SOURCE = ROOT / "src/se/experiments/subject_vm_multifact_value_readout_selection_sg14.py"


def test_sg14_target_is_source_locked_and_formal_seeds_are_independent() -> None:
    target = json.loads(TARGET.read_text(encoding="utf-8"))
    assert target["experiment_source_sha256"] == hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    assert not (set(target["formal_seeds"]) & set(DEVELOPMENT_SEEDS))
    assert target["controls"]["controlled_value_middleware_is_diagnostic_only"] is True
    assert target["controls"]["de_novo_founder_readout_gates_zero"] is True


def test_sg14_controlled_and_de_novo_graphs_differ_only_in_readout_ownership_and_evolution(tmp_path: Path) -> None:
    p = Parameters(seeds=(25001,))
    base = load_config(ROOT / BASE_CONFIG)
    controlled_cfg = _configured_world(base, seed=25001, p=p, evolve_readout=False)
    denovo_cfg = _configured_world(base, seed=25001, p=p, evolve_readout=True)
    controlled = Simulation(controlled_cfg, tmp_path / "controlled", backend="cpu")
    denovo = Simulation(denovo_cfg, tmp_path / "denovo", backend="cpu")
    cr = _alive_rows(controlled); dr = _alive_rows(denovo)
    _configure_graph(controlled, cr, p, controlled_value=True)
    _configure_graph(denovo, dr, p, controlled_value=False)
    cs = controlled.subject_vm.storage; ds = denovo.subject_vm.storage
    assert cs is not None and ds is not None
    for node, port in ((RESOURCE0_NODE, RESOURCE0_PORT), (RESOURCE3_NODE, RESOURCE3_PORT), (DISTRACTOR_NODE, DISTRACTOR_PORT)):
        assert np.all(cs.node_feedback_port[cr, node] == port)
        assert np.all(ds.node_feedback_port[dr, node] == port)
        assert np.all(cs.node_feedback_gate[cr, node] == ds.node_feedback_gate[dr, node])
    assert np.all(cs.node_modulation_gate[cr, RESOURCE0_NODE] == 1.0)
    assert np.all(cs.node_modulation_gate[cr, RESOURCE3_NODE] == 1.0)
    assert np.all(cs.node_modulation_gate[cr, DISTRACTOR_NODE] == 0.0)
    assert np.all(ds.node_modulation_gate[dr][:, [RESOURCE0_NODE, RESOURCE3_NODE, DISTRACTOR_NODE]] == 0.0)
    assert controlled_cfg.subject_vm.topology_evolution.enabled is False
    assert denovo_cfg.subject_vm.topology_evolution.enabled is True
    assert denovo_cfg.subject_vm.topology_evolution.node_modulation_probability == 1.0


def test_sg14_frozen_formal_evidence_qualifies_both_health_and_selection() -> None:
    assessment = json.loads((FINAL / "sg14_assessment.json").read_text(encoding="utf-8"))
    audit = json.loads((FINAL / "sg14_distractor_audit.json").read_text(encoding="utf-8"))
    assert assessment["controlled_value_health_source_count"] == 8
    assert assessment["qualified_selection_source_count"] == 8
    assert assessment["qualified"] is True
    assert audit["zero_exact"] is True
    assert audit["nonzero_count"] == 0
