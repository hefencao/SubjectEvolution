from __future__ import annotations

import importlib.util
import json
from pathlib import Path

from se.subject_vm import (
    SUBJECT_VM_ENTITY_RELATION_CANDIDATE_RESULT_INPUT_PORT_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA,
    subject_vm_input_port_width,
)


ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "studies" / "d1z_subject_vm_ordered_fact_carry_panel_v1" / "run_observation.py"


def _runner_module():
    spec = importlib.util.spec_from_file_location("ordered_fact_carry_panel", RUNNER)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_ordered_fact_carry_panel_contract_is_opt_in_and_role_neutral() -> None:
    module = _runner_module()
    cfg = module.subject_vm_config()
    assert cfg.activation.input_port_schema == SUBJECT_VM_ENTITY_RELATION_CANDIDATE_RESULT_INPUT_PORT_SCHEMA
    assert subject_vm_input_port_width(cfg.activation) == 78
    assert cfg.thought_event.recall.schema == SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA
    assert cfg.thought_event.recall.multi_evidence_max_results == 2
    assert cfg.thought_event.capacity_per_subject == 64
    assert cfg.thought_event.retention_ticks == 48
    assert module.PANEL_SEEDS == tuple(range(92001, 92017))
    assert module.PANEL_TICKS == 256


def test_ordered_fact_carry_summary_preserves_negative_and_control_boundary() -> None:
    summary = json.loads(
        (ROOT / "studies" / "d1z_subject_vm_ordered_fact_carry_panel_v1" / "panel_summary.json").read_text(
            encoding="utf-8"
        )
    )
    assert summary["status"] == "RECORDING_ONLY_OBSERVATION_COMPLETE"
    assert summary["capacity_preflight"]["capacity_12"]["status"] == "FAIL_CLOSED_PANEL_CAPACITY"
    assert summary["capacity_preflight"]["capacity_64"]["status"] == "COMPLETE"
    assert summary["aggregate"]["addressed_target_change_after_failure_count"] == 0
    assert summary["claim_boundary"].startswith("Recording-only")
