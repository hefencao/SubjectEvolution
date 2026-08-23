from __future__ import annotations

import importlib.util
from pathlib import Path

from se.subject_vm import (
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_INPUT_PORT_SCHEMA,
    subject_vm_input_port_width,
)


ROOT = Path(__file__).resolve().parents[1]
RUNNER = (
    ROOT
    / "studies"
    / "d1z_subject_vm_objective_item_trajectory_panel_v1"
    / "run_observation.py"
)


def _runner_module():
    spec = importlib.util.spec_from_file_location("objective_item_panel", RUNNER)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_objective_item_panel_uses_existing_neutral_owner() -> None:
    module = _runner_module()
    cfg = module.subject_vm_config()
    assert (
        cfg.activation.input_port_schema
        == SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_INPUT_PORT_SCHEMA
    )
    assert cfg.activation.objective_item_capacity == 4
    assert cfg.activation.objective_item_reference_token_ports == (6, 7, 19, 21)
    assert subject_vm_input_port_width(cfg.activation) == 74
    assert cfg.activation.pre_mask_candidate_evaluation_enabled is True
    assert not hasattr(module, "goal")
    assert not hasattr(module, "solver")


def test_objective_item_panel_keeps_paired_recording_contract() -> None:
    module = _runner_module()
    assert module.PANEL_SEEDS == tuple(range(92001, 92017))
    assert module.PANEL_TICKS == 256
    assert module.PANEL_OBJECTIVE_ITEM_CAPACITY == 4
    assert module.PANEL_OBJECTIVE_ITEM_REFERENCE_TOKEN_PORTS == (6, 7, 19, 21)


def test_objective_item_panel_observation_records_parent_sidecars(tmp_path: Path) -> None:
    module = _runner_module()
    report = module.run_observation(output_root=tmp_path, seed=92001, ticks=256)
    assert report["recording_only"] is True
    assert report["natural_capability_qualification"] is False
    assert report["panel_contract"]["input_port_width"] == 74
    assert report["panel_contract"]["objective_item_capacity"] == 4
    records = report["tick_records"]
    assert records
    assert any("objective_item_owner_diagnostics" in record for record in records)
    # Parent continuation is allowed to be absent in a finite random source;
    # if present, it must remain observer-visible rather than being inferred.
    candidate_rows = [
        candidate
        for record in records
        for candidate in record.get("candidate_emissions", ())
    ]
    assert all("objective_item_parent_id" in candidate for candidate in candidate_rows)
