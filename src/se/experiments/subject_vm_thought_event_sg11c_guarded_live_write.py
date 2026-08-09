"""SG-11C selected-credit to existing guarded live-write provenance smoke."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..subject_vm import (
    LIVE_WRITE_REASON_NAMES,
    LOCAL_ELIGIBILITY_FLAG,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_ASSOCIATION_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_LIVE_WRITE_SCHEMA,
    SUBJECT_VM_MODULATION_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE3C4_SCHEMA,
    SUBJECT_VM_TARGET_BINDING_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SUBJECT_VM_TRANSACTION_SCHEMA,
    SUBJECT_VM_UPDATE_SAFETY_SCHEMA,
    TARGET_KIND_NODE,
    SubjectVMActivationConfig,
    SubjectVMAssociationConfig,
    SubjectVMConfig,
    SubjectVMEligibilityConfig,
    SubjectVMLiveWriteConfig,
    SubjectVMModulationConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMTargetBindingConfig,
    SubjectVMTraceConfig,
    SubjectVMTransactionConfig,
    SubjectVMUpdateSafetyConfig,
    snapshot_pre_activation_target_candidates,
)
from ..subject_vm.attribution_credit import select_historical_credit_locus
from ..subject_vm.attribution_episode import ATTRIBUTION_CONTROL_MODES
from ..subject_vm.attribution_live_write import (
    audit_payload as live_write_bridge_audit,
    capture_historical_write_target,
    commit_selected_historical_write,
    prepare_selected_historical_write,
    SubjectVMHistoricalWriteTarget,
)
from .subject_vm_thought_event_sg11b_historical_credit import _build_panel

SG11C_SMOKE_SCHEMA = "se-subject-vm-thought-event-sg11c-guarded-live-write-smoke-v1"
TOKEN_WIDTH = 32
EARLY_TARGET = (0, TARGET_KIND_NODE, 0, 101)
LATE_TARGET = (0, TARGET_KIND_NODE, 1, 102)


def _vm_cfg() -> SubjectVMConfig:
    return SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE3C4_SCHEMA,
        node_state_width=3,
        regions=tuple(
            SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=1, update_period=1)
            for name in SUBJECT_VM_REGION_NAMES
        ),
        activation=SubjectVMActivationConfig(
            schema=SUBJECT_VM_ACTIVATION_SCHEMA,
            input_port_schema=SUBJECT_VM_INPUT_PORT_SCHEMA,
            output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
            activation_clip=8.0,
            output_clip=8.0,
        ),
        trace=SubjectVMTraceConfig(
            schema=SUBJECT_VM_TRACE_SCHEMA,
            event_schema=SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
            token_width=TOKEN_WIDTH,
            token_clip=8.0,
            capacity_per_subject=5,
            retention_ticks=5,
        ),
        eligibility=SubjectVMEligibilityConfig(
            schema=SUBJECT_VM_ELIGIBILITY_SCHEMA,
            decay=0.5,
            clip=2.0,
            max_age_ticks=4,
        ),
        association=SubjectVMAssociationConfig(
            schema=SUBJECT_VM_ASSOCIATION_SCHEMA,
            request_token_port=0,
            request_threshold=0.5,
            similarity_threshold=0.8,
            min_delay_ticks=1,
            max_delay_ticks=4,
        ),
        modulation=SubjectVMModulationConfig(
            schema=SUBJECT_VM_MODULATION_SCHEMA,
            request_token_port=1,
            request_threshold=0.5,
            fact_weight_start_port=2,
            target_weight_start_port=23,
            proposal_clip=1.0,
        ),
        target_binding=SubjectVMTargetBindingConfig(
            schema=SUBJECT_VM_TARGET_BINDING_SCHEMA,
            min_abs_eligibility=0.1,
        ),
        update_safety=SubjectVMUpdateSafetyConfig(
            schema=SUBJECT_VM_UPDATE_SAFETY_SCHEMA,
            step_scale=0.5,
            min_abs_delta=0.01,
            family_delta_clip=(0.2,) * 6,
            event_l1_budget=0.3,
            parameter_lower_bounds=(-2.0, -2.0, -2.0, -2.0, -2.0, 0.0),
            parameter_upper_bounds=(2.0,) * 6,
        ),
        transaction=SubjectVMTransactionConfig(
            schema=SUBJECT_VM_TRANSACTION_SCHEMA,
            max_targets_per_event=6,
            base_cost_units=3,
            per_target_cost_units=2,
        ),
        live_write=SubjectVMLiveWriteConfig(
            schema=SUBJECT_VM_LIVE_WRITE_SCHEMA,
            enabled=True,
            ledger_capacity_per_subject=4,
            rollback_after_ticks=2,
            window_ticks=8,
            max_pending_transactions=2,
            max_applied_targets_per_window=2,
            max_abs_delta_per_window=0.3,
            commit_base_cost_units=5,
            commit_per_target_cost_units=2,
            rollback_base_cost_units=3,
            rollback_per_target_cost_units=1,
        ),
    )


def _runtime() -> SubjectVMRuntime:
    runtime = SubjectVMRuntime.initialize(
        _vm_cfg(), entity_capacity=1, active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([5001], dtype=np.uint64), subject_ids=np.asarray([7001], dtype=np.uint64),
    )
    assert runtime.storage is not None
    storage = runtime.storage
    storage.node_expressed[0, :2] = True
    storage.node_id[0, 0] = np.uint32(EARLY_TARGET[3])
    storage.node_id[0, 1] = np.uint32(LATE_TARGET[3])
    storage.node_bias[0, 0] = np.float32(0.10)
    storage.node_bias[0, 1] = np.float32(-0.10)
    return runtime


def _historical_targets(runtime: SubjectVMRuntime, event_ids: tuple[int, ...]) -> dict[int, SubjectVMHistoricalWriteTarget]:
    """Capture exact pre-activation local eligibility targets for immutable event IDs."""
    assert runtime.storage is not None
    storage = runtime.storage
    storage.node_plasticity_flags[0, :2] = np.uint8(LOCAL_ELIGIBILITY_FLAG)
    result: dict[int, SubjectVMHistoricalWriteTarget] = {}
    for event_id in event_ids:
        original_early = int(event_id) % 2 == 1
        storage.node_eligibility_value[0, :2] = np.float32(0.0)
        storage.node_eligibility_age[0, :2] = np.uint16(0)
        slot = 0 if original_early else 1
        storage.node_eligibility_value[0, slot] = np.float32(0.5)
        storage.node_eligibility_age[0, slot] = np.uint16(2)
        candidates = snapshot_pre_activation_target_candidates(
            storage, rows=np.asarray([0], dtype=np.int32), tick=50 + int(event_id),
            cfg=runtime.cfg.target_binding,
        )
        result[int(event_id)] = capture_historical_write_target(
            event_id=int(event_id), row=0, candidates=candidates, candidate_row=0,
            family=0, family_proposal=1.0,
        )
    return result


def _mode_result(*, root: Path, output: Path, world: str, mode: str) -> dict[str, Any]:
    records, token_lookup, _specs, _arena, _episode_ledger = _build_panel(
        root=root, world=world, output=output, control_mode=mode
    )
    selection = select_historical_credit_locus(
        records,
        token_lookup=lambda event_id: token_lookup[event_id],
        min_score=0.50,
        min_margin=0.20,
        min_samples=4,
    )
    runtime = _runtime()
    assert runtime.storage is not None and runtime.live_write_ledger is not None
    storage = runtime.storage
    ledger = runtime.live_write_ledger
    all_event_ids = tuple(
        sorted({int(record.early_event_id) for record in records} | {int(record.late_event_id) for record in records})
    )
    historical_targets = _historical_targets(runtime, all_event_ids)
    ledger_before = {name: getattr(ledger, name).copy() for name in ledger.snapshot_array_names()}
    graph_before = storage.node_bias[0, :2].copy()
    prep = prepare_selected_historical_write(
        storage,
        selection=selection,
        target_lookup=historical_targets.__getitem__,
        update_cfg=runtime.cfg.update_safety,
        transaction_cfg=runtime.cfg.transaction,
    )
    commit = commit_selected_historical_write(
        storage,
        selection=selection,
        preparation=prep,
        live_write_ledger=ledger,
        tick=100,
    )
    graph_after = storage.node_bias[0, :2].copy()
    ledger_changed = any(
        not np.array_equal(getattr(ledger, name), ledger_before[name])
        for name in ledger.snapshot_array_names()
    )
    rollback = None
    graph_rolled_back = graph_after.copy()
    if commit.committed:
        usage = ledger.rollback_due(storage, rows=np.asarray([0], dtype=np.int32), tick=102)
        graph_rolled_back = storage.node_bias[0, :2].copy()
        rollback = {
            "rolled_back_transactions": usage.rolled_back_transactions,
            "rolled_back_targets": usage.rolled_back_targets,
            "failed_transactions": usage.failed_transactions,
        }
    target = prep.consensus_target
    live = commit.live_write
    return {
        "selection": {
            "selected": selection.selected,
            "selected_locus": selection.selected_locus,
            "selected_event_ids": list(selection.selected_event_ids),
            "plasticity_enabled": selection.plasticity_enabled,
            "early_score": selection.early_score,
            "late_score": selection.late_score,
        },
        "preparation": {
            "requested": prep.requested,
            "prepared": prep.prepared,
            "reason": prep.reason,
            "representative_event_id": prep.representative_event_id,
            "consensus_target": None if target is None else {
                "row": target.row,
                "family": target.family,
                "target_kind": target.target_kind,
                "target_index": target.target_index,
                "target_id": target.target_id,
                "eligibility_value": target.eligibility_value,
                "eligibility_age": target.eligibility_age,
                "family_proposal": target.family_proposal,
            },
            "bounded_delta": None if prep.update is None else prep.update.bounded_delta.tolist(),
            "transaction_prepared": False if prep.transaction is None else prep.transaction.prepared,
            "rollback_verified": False if prep.transaction is None else prep.transaction.rollback_verified,
        },
        "commit": {
            "requested": commit.requested,
            "authorized": commit.authorized,
            "committed": commit.committed,
            "bridge_reason": commit.reason,
            "ledger_reason": None if live is None else LIVE_WRITE_REASON_NAMES[int(live.reason)],
            "ledger_slot": None if live is None else live.ledger_slot,
            "rollback_due_tick": None if live is None else live.rollback_due_tick,
            "ledger_changed": ledger_changed,
        },
        "graph": {
            "before": graph_before.tolist(),
            "after": graph_after.tolist(),
            "after_due_rollback": graph_rolled_back.tolist(),
            "rollback": rollback,
        },
    }


def run_smoke(*, output: Path) -> dict[str, Any]:
    root = Path(__file__).resolve().parents[3]
    output.mkdir(parents=True, exist_ok=True)
    worlds: dict[str, Any] = {}
    for world in ("exposure-causal", "defense-causal"):
        worlds[world] = {
            mode: _mode_result(root=root, output=output, world=world, mode=mode)
            for mode in ATTRIBUTION_CONTROL_MODES
        }
    report = {
        "schema": SG11C_SMOKE_SCHEMA,
        "stage": "SG-11C",
        "formal_evidence": False,
        "bridge": live_write_bridge_audit(),
        "worlds": worlds,
        "credit_selection_executed": True,
        "guarded_write_mechanism_executed": True,
        "historical_target_provenance_qualified": False,
        "behavioral_rewrite_executed": False,
        "claim_boundary": "mechanism smoke only: helper-supplied target reaches existing guarded write; historical eligibility/proposal provenance is not qualified",
    }
    (output / "sg11c_smoke_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    smoke = sub.add_parser("smoke")
    smoke.add_argument("--output", required=True)
    args = parser.parse_args()
    if args.cmd == "smoke":
        print(json.dumps(run_smoke(output=Path(args.output)), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
