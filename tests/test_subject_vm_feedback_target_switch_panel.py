from __future__ import annotations

import importlib.util
from pathlib import Path

from se.subject_vm import (
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_FEEDBACK_INPUT_PORT_SCHEMA,
    subject_vm_input_port_width,
)


ROOT = Path(__file__).resolve().parents[1]
RUNNER = (
    ROOT
    / "studies"
    / "d1z_subject_vm_world_intent_feedback_target_switch_panel_v1"
    / "run_observation.py"
)


def _runner_module():
    spec = importlib.util.spec_from_file_location("feedback_target_switch_panel", RUNNER)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_feedback_target_switch_panel_is_paired_and_neutral() -> None:
    module = _runner_module()
    cfg = module.subject_vm_config()
    assert (
        cfg.activation.input_port_schema
        == SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_FEEDBACK_INPUT_PORT_SCHEMA
    )
    assert subject_vm_input_port_width(cfg.activation) == 86
    assert module.PANEL_SEEDS == tuple(range(92001, 92017))
    assert module.PANEL_TICKS == 256
    assert module.PANEL_OBJECTIVE_ITEM_CAPACITY == 4
    assert module.PANEL_OBJECTIVE_ITEM_REFERENCE_TOKEN_PORTS == (6, 7, 19, 21)
    assert not hasattr(module, "goal")
    assert not hasattr(module, "solver")
