from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from se.analysis.cognition_microstep_cost import (
    activation_multiplier,
    summarize_microstep_traces,
)
from se.analysis.cognition_working_set_telemetry import (
    ambiguity_within_budget,
    summarize_working_set_accounting,
    working_set_telemetry_from_snapshot,
)
from se.subject_vm.config import (
    SUBJECT_VM_BASE_INPUT_PORT_WIDTH,
    SUBJECT_VM_ENTITY_RELATION_WORKING_SET_INPUT_PORT_SCHEMA,
)
from scripts.check_cognition_budget import build_report, evaluate_breaches

ROOT = Path(__file__).resolve().parents[1]


def _accounting(**overrides):
    fields = {
        "refresh_calls": 10,
        "refreshed_rows": 40,
        "observed_references": 30,
        "inserted_references": 12,
        "evicted_references": 2,
        "expired_references": 1,
        "dead_or_remapped_references": 0,
        "relation_writes": 5,
        "relation_evictions": 0,
        "relation_drops": 1,
        "resolved_entity_operations": 19,
        "ambiguous_entity_operations": 1,
        "resolved_relation_operations": 4,
        "ambiguous_relation_operations": 0,
    }
    fields.update(overrides)
    return fields


def test_accounting_summary_reports_ambiguity_fractions() -> None:
    summary = summarize_working_set_accounting(_accounting())
    assert summary["entity_reference"]["reference_total"] == 20
    assert summary["entity_reference"]["ambiguous_fraction"] == pytest.approx(0.05)
    assert summary["relation_reference"]["ambiguous_fraction"] == 0.0
    assert ambiguity_within_budget(summary, max_ambiguous_fraction=0.05)
    assert not ambiguity_within_budget(summary, max_ambiguous_fraction=0.01)


def test_accounting_summary_requires_complete_owner_payload() -> None:
    with pytest.raises(ValueError, match="missing fields"):
        summarize_working_set_accounting({"refresh_calls": 1})
    snapshot = {"schema": "se-subject-vm-bounded-entity-relation-working-set-v1"}
    with pytest.raises(ValueError, match="accounting telemetry"):
        working_set_telemetry_from_snapshot(snapshot)
    assert working_set_telemetry_from_snapshot(
        {"accounting": _accounting()}
    )["entity_reference"]["resolved"] == 19


def test_microstep_cost_summary_and_multiplier() -> None:
    traces = [
        {
            "executed_microsteps": 4,
            "extra_activation_row_count": 32,
            "emitted_operation_rows_by_step": (3, 2, 1, 0),
            "selected_rows_by_step": (2, 2, 0, 0),
            "wall_seconds": 0.2,
            "budget_exhausted": True,
            "stopped_no_request": False,
        },
        {
            "executed_microsteps": 2,
            "extra_activation_row_count": 16,
            "emitted_operation_rows_by_step": (1, 0),
            "selected_rows_by_step": (1,),
            "wall_seconds": 0.1,
            "budget_exhausted": True,
            "stopped_no_request": False,
        },
    ]
    summary = summarize_microstep_traces(traces)
    assert summary["ticks"] == 2
    assert summary["executed_microsteps_total"] == 6
    assert summary["extra_activation_rows_total"] == 48
    assert summary["emitted_operation_rows_total"] == 7
    assert summary["selected_recall_rows_total"] == 5
    assert summary["wall_seconds_mean"] == pytest.approx(0.15)
    assert activation_multiplier(summary) == pytest.approx(1.0 + 6 / 2)
    with pytest.raises(ValueError):
        summarize_microstep_traces([])


def _duck_config(*, enabled: bool):
    if enabled:
        schema = SUBJECT_VM_ENTITY_RELATION_WORKING_SET_INPUT_PORT_SCHEMA
        entity_ports = tuple(range(8))
        relation_ports = tuple(range(8, 12))
    else:
        schema = "objective-entity-input-ports-v1"
        entity_ports = ()
        relation_ports = ()
    activation = SimpleNamespace(
        input_port_schema=schema,
        entity_reference_capacity=8,
        relation_reference_capacity=4,
        reference_retention_ticks=120,
        entity_reference_token_ports=entity_ports,
        relation_reference_token_ports=relation_ports,
    )
    subject_vm = SimpleNamespace(
        activation=activation,
        trace=SimpleNamespace(token_width=64),
        entity_relation_working_set_enabled=enabled,
    )
    return SimpleNamespace(subject_vm=subject_vm, policy=SimpleNamespace(partner_samples=6))


def test_budget_report_enabled_widths_and_margin() -> None:
    report = build_report(_duck_config(enabled=True))
    expected_width = (
        int(SUBJECT_VM_BASE_INPUT_PORT_WIDTH) + 8 * 6 + 4 * (2 + 2 * 8)
    )
    assert report["working_set_enabled"] is True
    assert report["input_port_width_total"] == expected_width
    assert report["structural_port_occupancy"] == pytest.approx(12 / 64)
    assert report["partner_samples_capacity_margin"] == 8 - (6 + 1)
    assert evaluate_breaches(report, max_structural_occupancy=0.75) == []


def test_budget_report_disabled_and_breach_paths() -> None:
    report = build_report(_duck_config(enabled=False))
    assert report["input_port_width_total"] == int(SUBJECT_VM_BASE_INPUT_PORT_WIDTH)
    assert report["partner_samples_capacity_margin"] is None
    assert evaluate_breaches(report, max_structural_occupancy=0.75) == []
    hot = dict(report)
    hot["structural_port_occupancy"] = 0.9
    hot["partner_samples_capacity_margin"] = -1
    breaches = evaluate_breaches(hot, max_structural_occupancy=0.75)
    assert len(breaches) == 2


def test_budget_script_cli_passes_on_committed_smoke_config() -> None:
    import subprocess
    import sys

    config = (
        ROOT
        / "configs"
        / "mvp_short_subject_vm_stage3c24_rank2_selection_audit.json"
    )
    completed = subprocess.run(
        (sys.executable, str(ROOT / "scripts" / "check_cognition_budget.py"), "--config", str(config)),
        capture_output=True,
        text=True,
        check=True,
    )
    payload = json.loads(completed.stdout)
    assert payload["passed"] is True
    assert payload["working_set_enabled"] is False
    assert payload["breaches"] == []
