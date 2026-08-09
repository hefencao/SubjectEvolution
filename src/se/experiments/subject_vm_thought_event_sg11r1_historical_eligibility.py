"""SG-11R1 runtime-derived historical eligibility provenance smoke.

This smoke is intentionally narrower than SG-11C.  It proves only that a
historical event ID can freeze the pre-activation eligibility candidate emitted
by real SubjectVMRuntime activation history without event-ID or node-slot helper
mapping.  It does not attach a family proposal, perform credit selection, write
the graph, or create an ordinary-runtime memory owner.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..subject_vm import (
    ATTRIBUTION_ELIGIBILITY_PROVENANCE_SCHEMA,
    LOCAL_ELIGIBILITY_FLAG,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_ASSOCIATION_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_MODULATION_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE3C4_SCHEMA,
    SUBJECT_VM_TARGET_BINDING_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    TARGET_KIND_NODE,
    SubjectVMActivationConfig,
    SubjectVMAssociationConfig,
    SubjectVMConfig,
    SubjectVMEligibilityConfig,
    SubjectVMHistoricalEligibilityLedger,
    SubjectVMModulationConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMTargetBindingConfig,
    SubjectVMTraceConfig,
)

SG11R1_SMOKE_SCHEMA = "se-subject-vm-thought-event-sg11r1-historical-eligibility-smoke-v1"
TOKEN_WIDTH = 32
TARGET_IDS = (101, 102)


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
            capacity_per_subject=4,
            retention_ticks=4,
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
    )


def _runtime(node_order: tuple[int, int]) -> SubjectVMRuntime:
    if sorted(int(v) for v in node_order) != [101, 102]:
        raise ValueError("SG-11R1 node order must be a permutation of stable target IDs")
    runtime = SubjectVMRuntime.initialize(
        _vm_cfg(),
        entity_capacity=1,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([5001], dtype=np.uint64),
        subject_ids=np.asarray([7001], dtype=np.uint64),
    )
    assert runtime.storage is not None
    storage = runtime.storage
    storage.node_expressed[0, :2] = True
    storage.node_id[0, :2] = np.asarray(node_order, dtype=np.uint32)
    storage.node_operator_id[0, :2] = np.uint8(0)
    storage.node_activation_period[0, :2] = np.uint16(1)
    storage.node_activation_phase[0, :2] = np.uint16(0)
    storage.node_input_gate[0, :2] = np.float32(1.0)
    storage.node_plasticity_flags[0, :2] = np.uint8(LOCAL_ELIGIBILITY_FLAG)
    storage.node_eligibility_gate[0, :2] = np.float32(1.0)
    for slot, stable_id in enumerate(node_order):
        storage.node_input_port[0, slot] = 0 if int(stable_id) == 101 else 1
    return runtime


def _capture(
    *,
    target_id: int,
    event_id: int,
    node_order: tuple[int, int] = TARGET_IDS,
    prime: bool = True,
) -> dict[str, Any]:
    runtime = _runtime(node_order)
    inputs = np.zeros((1, 16), dtype=np.float32)
    if prime:
        inputs[0, 0 if int(target_id) == 101 else 1] = np.float32(1.0)
    runtime.activate(rows=np.asarray([0], dtype=np.int32), input_values=inputs, tick=0, output_width=8)
    runtime.discard_pending_thought_tokens()

    # The second activation advances the real carrier to age=1/value=0.5 and
    # snapshots it *before* this tick can create a new mark.
    followup = runtime.activate(
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=1,
        output_width=8,
    )
    ledger = SubjectVMHistoricalEligibilityLedger()
    snapshot = ledger.capture(event_id=int(event_id), activation=followup)
    resolved = ledger.resolve_family(int(event_id), 0)
    return {
        "event_id": int(event_id),
        "node_order": list(int(v) for v in node_order),
        "target": None
        if resolved is None
        else {
            "tick": resolved.tick,
            "row": resolved.row,
            "family": resolved.family,
            "target_kind": resolved.target_kind,
            "target_index": resolved.target_index,
            "target_id": resolved.target_id,
            "eligibility_value": resolved.eligibility_value,
            "eligibility_age": resolved.eligibility_age,
            "stable_signature": list(resolved.stable_signature()),
        },
        "snapshot_target_ids": list(snapshot.target_id),
    }


def audit_payload() -> dict[str, Any]:
    return {
        "schema": ATTRIBUTION_ELIGIBILITY_PROVENANCE_SCHEMA,
        "candidate_space_task_difficulty_shortcut_audit": {
            "capability_experiment": False,
            "expressed_node_candidates": 2,
            "target_family_width": 6,
            "one_historical_carrier_primed_at_a_time": True,
            "breadth_claim_authorized": False,
            "event_id_used_to_choose_target": False,
            "node_slot_used_to_choose_stable_target": False,
            "storage_eligibility_injected_by_experiment": False,
            "direct_snapshot_helper_called_by_experiment": False,
            "family_proposal_supplied": False,
        },
        "controls": {
            "event_id_recoding": "same runtime history under opposite-parity event IDs must resolve the same stable target",
            "node_slot_permutation": "stable target ID must survive swapping node slots even though target_index changes",
            "prior_eligibility_cut": "without the prior runtime activity mark, family resolution must return none",
            "no_fallback": True,
        },
        "what_result_does_not_authorize": [
            "historical causal attribution",
            "historical family-proposal provenance",
            "SG-11C selected-credit live-write provenance",
            "ordinary-runtime long-term eligibility memory",
            "behavioral learning",
            "persistent learning",
        ],
    }


def run_smoke(*, output: Path) -> dict[str, Any]:
    output.mkdir(parents=True, exist_ok=True)
    id_even = _capture(target_id=101, event_id=9100)
    id_odd = _capture(target_id=101, event_id=9101)
    slot_a = _capture(target_id=101, event_id=9200, node_order=(101, 102))
    slot_b = _capture(target_id=101, event_id=9201, node_order=(102, 101))
    other_target = _capture(target_id=102, event_id=9300, node_order=(101, 102))
    cut = _capture(target_id=101, event_id=9401, prime=False)

    assert id_even["target"] is not None and id_odd["target"] is not None
    assert id_even["target"]["target_id"] == id_odd["target"]["target_id"] == 101
    assert id_even["target"]["stable_signature"] == id_odd["target"]["stable_signature"]
    assert slot_a["target"] is not None and slot_b["target"] is not None
    assert slot_a["target"]["target_id"] == slot_b["target"]["target_id"] == 101
    assert slot_a["target"]["target_index"] == 0 and slot_b["target"]["target_index"] == 1
    assert other_target["target"] is not None and other_target["target"]["target_id"] == 102
    assert cut["target"] is None

    report = {
        "schema": SG11R1_SMOKE_SCHEMA,
        "event_id_recoding": {"even": id_even, "odd": id_odd, "preserved": True},
        "node_slot_permutation": {"canonical": slot_a, "permuted": slot_b, "stable_target_preserved": True},
        "distinct_runtime_history": other_target,
        "prior_eligibility_cut": {"result": cut, "resolved_none": True, "fallback_used": False},
        "audit": audit_payload(),
        "authorization": {
            "runtime_derived_historical_eligibility_provenance": True,
            "historical_family_proposal_provenance": False,
            "selected_credit_binding": False,
            "live_write_reconnection": False,
            "ordinary_runtime_memory": False,
            "historical_attribution": False,
            "behavioral_learning": False,
        },
    }
    (output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run_smoke(output=args.output), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
