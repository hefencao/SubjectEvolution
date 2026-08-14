from __future__ import annotations

import json
from pathlib import Path
import numpy as np

from se.cfg import load_config
from se.runtime.sim import Simulation
from se.experiments.subject_vm_reproduction_opportunity_leverage_sg16 import (
    ACQUISITION_NODE,
    BASE_CONFIG,
    DISTRACTOR_NODE,
    Parameters,
    REPRODUCTION_NODE,
    _alive_rows,
    _configure_graph,
    _configured_world,
    _season_open,
)

ROOT = Path(__file__).resolve().parents[1]


def test_sg16_season_schedule_is_fixed_outcome_blind_periodic() -> None:
    p = Parameters(seeds=(27011,))
    assert [_season_open(t, p) for t in range(8)] == [True, False, False, False, True, False, False, False]


def test_sg16_diagnostic_can_isolate_reproduction_readout_without_runtime_change(tmp_path: Path) -> None:
    p = Parameters(seeds=(27011,))
    cfg = _configured_world(load_config(ROOT / BASE_CONFIG), seed=27011, p=p)
    sim = Simulation(cfg, tmp_path / "sg16", backend="cpu")
    rows = _alive_rows(sim)
    _configure_graph(sim, rows, p, controlled_value=True)
    storage = sim.subject_vm.storage
    assert storage is not None
    # SG-16 runner neutralizes acquisition after the shared SG-15 graph fixture.
    storage.node_modulation_gate[rows, ACQUISITION_NODE] = np.float32(0.0)
    storage.node_modulation_gate[rows, REPRODUCTION_NODE] = np.float32(1.0)
    storage.node_modulation_gate[rows, DISTRACTOR_NODE] = np.float32(0.0)
    assert np.all(storage.node_modulation_gate[rows, ACQUISITION_NODE] == 0.0)
    assert np.all(storage.node_modulation_gate[rows, REPRODUCTION_NODE] == 1.0)
    assert np.all(storage.node_modulation_gate[rows, DISTRACTOR_NODE] == 0.0)
    assert cfg.subject_vm.topology_evolution.enabled is False


def test_sg16_formal_qualifies_reproduction_opportunity_leverage() -> None:
    assessment = json.loads(
        (ROOT / "studies/d1z_subject_vm_reproduction_opportunity_leverage_sg16_v1/formal/sg16_formal_assessment.json").read_text(encoding="utf-8")
    )
    assert assessment["status"] == "QUALIFIED-SEASONAL-REPRODUCTION-OPPORTUNITY-SELECTION-LEVERAGE"
    assert assessment["qualified"] is True
    assert assessment["qualified_source_count"] == 8
    assert assessment["required_qualified_sources"] == 7
    assert min(row["birth_ratio_intact_over_cut"] for row in assessment["sources"]) >= 1.25
    assert min(row["season_reproduce_attempt_ratio_intact_over_cut"] for row in assessment["sources"]) >= 1.25
    assert all(row["reproduce_learned_bias_intact"] > 0.0 for row in assessment["sources"])
    assert all(row["reproduce_learned_bias_write_cut"] == 0.0 for row in assessment["sources"])


def test_sg16_rejected_joint_middleware_attempt_is_not_evidence() -> None:
    summary = json.loads(
        (ROOT / "studies/d1z_subject_vm_reproduction_opportunity_leverage_sg16_v1/development/sg16_development_summary.json").read_text(encoding="utf-8")
    )
    assert summary["rejected_attempt"]["used_as_scientific_evidence"] is False
    assert summary["period_or_threshold_retuned_after_accepted_design"] is False
    assert all(row["qualified_development"] for row in summary["development_sources"])
