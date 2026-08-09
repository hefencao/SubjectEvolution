"""SG-11R2 committed proposal+eligibility+target provenance smoke.

This is a provenance prerequisite, not an attribution or learning experiment.
The fixture configures a small role-neutral Subject VM, then lets ordinary
``activate -> commit_objective_events`` execution create local eligibility,
delayed association, a graph-produced family proposal, and exact target binding.
SG-11R2 only resolves that already-committed record by immutable event identity.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..subject_vm import (
    ATTRIBUTION_TRACE_PROVENANCE_SCHEMA,
    LOCAL_ELIGIBILITY_FLAG,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_ASSOCIATION_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_MODULATION_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE3C1_SCHEMA,
    SUBJECT_VM_TARGET_BINDING_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMAssociationConfig,
    SubjectVMConfig,
    SubjectVMEligibilityConfig,
    SubjectVMModulationConfig,
    SubjectVMObjectiveEventBatch,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMTargetBindingConfig,
    SubjectVMTraceConfig,
    resolve_committed_historical_write_target,
)

SG11R2_SMOKE_SCHEMA = "se-subject-vm-thought-event-sg11r2-committed-provenance-smoke-v1"
TOKEN_WIDTH = 32
TARGET_IDS = (101, 102)
OWNER_ENTITY_ID = 5001
OWNER_SUBJECT_ID = 7001
HISTORICAL_EVENT_ID = 700


def _vm_cfg() -> SubjectVMConfig:
    return SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE3C1_SCHEMA,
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
            capacity_per_subject=8,
            retention_ticks=8,
        ),
        eligibility=SubjectVMEligibilityConfig(
            schema=SUBJECT_VM_ELIGIBILITY_SCHEMA,
            decay=0.5,
            clip=2.0,
            max_age_ticks=6,
        ),
        association=SubjectVMAssociationConfig(
            schema=SUBJECT_VM_ASSOCIATION_SCHEMA,
            request_token_port=0,
            request_threshold=0.5,
            similarity_threshold=0.8,
            min_delay_ticks=1,
            max_delay_ticks=6,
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
        raise ValueError("SG-11R2 node order must be a permutation of stable target IDs")
    runtime = SubjectVMRuntime.initialize(
        _vm_cfg(),
        entity_capacity=1,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([OWNER_ENTITY_ID], dtype=np.uint64),
        subject_ids=np.asarray([OWNER_SUBJECT_ID], dtype=np.uint64),
    )
    assert runtime.storage is not None
    storage = runtime.storage

    # Two competing eligible target nodes. Stable identity determines which
    # input primes each node; storage slot order is intentionally permutable.
    storage.node_expressed[0, :2] = True
    storage.node_id[0, :2] = np.asarray(node_order, dtype=np.uint32)
    storage.node_operator_id[0, :2] = np.uint8(0)
    storage.node_activation_period[0, :2] = np.uint16(1)
    storage.node_activation_phase[0, :2] = np.uint16(0)
    storage.node_input_gate[0, :2] = np.float32(1.0)
    storage.node_plasticity_flags[0, :2] = np.uint8(LOCAL_ELIGIBILITY_FLAG)
    storage.node_eligibility_gate[0, :2] = np.float32(1.0)
    for slot, stable_id in enumerate(node_order):
        storage.node_input_port[0, slot] = 8 if int(stable_id) == 101 else 9

    # Five ordinary readout nodes produce only a content address and generic
    # association/modulation controls. No target identity enters these ports.
    readout = (
        (201, 0, 31),  # content address
        (202, 1, 0),   # delayed-association request
        (203, 2, 1),   # modulation request
        (204, 3, 2),   # objective-fact projection: first coordinate
        (205, 4, 23),  # generic parameter-family projection: family 0
    )
    for slot, (stable_id, input_port, trace_port) in enumerate(readout, start=2):
        storage.node_expressed[0, slot] = True
        storage.node_id[0, slot] = np.uint32(stable_id)
        storage.node_operator_id[0, slot] = np.uint8(0)
        storage.node_activation_period[0, slot] = np.uint16(1)
        storage.node_activation_phase[0, slot] = np.uint16(0)
        storage.node_input_port[0, slot] = np.int16(input_port)
        storage.node_input_gate[0, slot] = np.float32(1.0)
        storage.node_trace_port[0, slot] = np.int16(trace_port)
        storage.node_trace_gate[0, slot] = np.float32(1.0)
    storage.validate_internal()
    return runtime


def _objective_event(*, tick: int, event_id: int, energy_delta: float) -> SubjectVMObjectiveEventBatch:
    objective_delta = np.zeros((1, 12), dtype=np.float32)
    objective_delta[0, 0] = np.float32(energy_delta)
    return SubjectVMObjectiveEventBatch(
        tick=int(tick),
        rows=np.asarray([0], dtype=np.int32),
        event_ids=np.asarray([event_id], dtype=np.uint64),
        entity_ids=np.asarray([OWNER_ENTITY_ID], dtype=np.uint64),
        subject_ids=np.asarray([OWNER_SUBJECT_ID], dtype=np.uint64),
        action_ids=np.asarray([0], dtype=np.int16),
        target_subject_ids=np.asarray([0], dtype=np.uint64),
        success=np.asarray([True]),
        failure_reason=np.asarray([0], dtype=np.uint8),
        sampled_probability=np.asarray([0.5], dtype=np.float32),
        objective_delta=objective_delta,
        resolution_resource_delta=np.zeros((1, 4), dtype=np.float32),
        resolution_internal_resource_delta=np.zeros((1, 4), dtype=np.float32),
        resolution_energy_cost=np.zeros(1, dtype=np.float32),
    )


def _activate(runtime: SubjectVMRuntime, *, tick: int, inputs: dict[int, float]):
    values = np.zeros((1, 16), dtype=np.float32)
    for port, value in inputs.items():
        values[0, int(port)] = np.float32(value)
    return runtime.activate(
        rows=np.asarray([0], dtype=np.int32),
        input_values=values,
        tick=int(tick),
        output_width=8,
    )


def _commit(runtime: SubjectVMRuntime, *, tick: int, event_id: int, energy_delta: float) -> None:
    runtime.commit_objective_events(
        _objective_event(tick=tick, event_id=event_id, energy_delta=energy_delta)
    )


def _case(
    *,
    event_id: int,
    target_id: int = 101,
    node_order: tuple[int, int] = TARGET_IDS,
    prime_eligibility: bool = True,
    propose: bool = True,
    energy_delta: float = 3.0,
    append_later_event: bool = False,
) -> dict[str, Any]:
    runtime = _runtime(node_order)
    assert runtime.trace_storage is not None

    # Historical content-address event. It contains no association/modulation request.
    _activate(runtime, tick=0, inputs={0: 1.0})
    _commit(runtime, tick=0, event_id=HISTORICAL_EVENT_ID, energy_delta=0.0)

    # Real prior activation creates the short-lived local eligibility carrier.
    prime_inputs: dict[int, float] = {}
    if prime_eligibility:
        prime_inputs[8 if int(target_id) == 101 else 9] = 1.0
    _activate(runtime, tick=1, inputs=prime_inputs)
    runtime.discard_pending_thought_tokens()

    # Current graph token requests delayed association and, when enabled,
    # modulation. The objective contrast is supplied only at event commit.
    current_inputs = {0: 1.0, 1: 1.0}
    if propose:
        current_inputs.update({2: 1.0, 3: 1.0, 4: 1.0})
    _activate(runtime, tick=2, inputs=current_inputs)
    _commit(runtime, tick=2, event_id=int(event_id), energy_delta=float(energy_delta))

    resolved = resolve_committed_historical_write_target(
        runtime.trace_storage, event_id=int(event_id), family=0
    )
    resolved_slot = None if resolved is None else int(resolved.slot)

    latest_event_before_append = int(event_id)
    latest_event_after_append = latest_event_before_append
    if append_later_event:
        _activate(runtime, tick=3, inputs={0: 1.0})
        _commit(runtime, tick=3, event_id=int(event_id) + 10000, energy_delta=0.0)
        latest_slot = runtime.trace_storage.latest_slot(0)
        assert latest_slot is not None
        latest_event_after_append = int(runtime.trace_storage.event_id[0, latest_slot])
        resolved_again = resolve_committed_historical_write_target(
            runtime.trace_storage, event_id=int(event_id), family=0
        )
        if resolved is None:
            assert resolved_again is None
        else:
            assert resolved_again is not None
            assert resolved_again.stable_signature() == resolved.stable_signature()
            assert int(resolved_again.slot) == int(resolved.slot)

    return {
        "event_id": int(event_id),
        "node_order": [int(v) for v in node_order],
        "prime_eligibility": bool(prime_eligibility),
        "proposal_requested": bool(propose),
        "energy_delta": float(energy_delta),
        "target": None
        if resolved is None
        else {
            "event_tick": int(resolved.event_tick),
            "trace_slot": int(resolved.slot),
            "row": int(resolved.row),
            "subject_id": int(resolved.subject_id),
            "family": int(resolved.target.family),
            "target_kind": int(resolved.target.target_kind),
            "target_index": int(resolved.target.target_index),
            "target_id": int(resolved.target.target_id),
            "eligibility_value": float(resolved.target.eligibility_value),
            "eligibility_age": int(resolved.target.eligibility_age),
            "family_proposal": float(resolved.target.family_proposal),
            "stable_signature": list(resolved.stable_signature()),
        },
        "resolved_trace_slot": resolved_slot,
        "latest_event_before_append": latest_event_before_append,
        "latest_event_after_append": latest_event_after_append,
        "trace_accounting": {
            "association_assignments": int(runtime.trace_accounting.association_assignments),
            "modulation_proposals": int(runtime.trace_accounting.modulation_proposals),
            "binding_bound_events": int(runtime.trace_accounting.binding_bound_events),
            "binding_rejected_no_carrier": int(runtime.trace_accounting.binding_rejected_no_carrier),
        },
    }


def audit_payload() -> dict[str, Any]:
    return {
        "schema": ATTRIBUTION_TRACE_PROVENANCE_SCHEMA,
        "candidate_space_task_difficulty_shortcut_audit": {
            "capability_experiment": False,
            "structurally_eligible_target_nodes": 2,
            "simultaneously_nonzero_historical_carriers": 1,
            "family_width": 6,
            "families_exercised": 1,
            "breadth_claim_authorized": False,
            "task_difficulty_claim_authorized": False,
            "event_id_used_to_choose_target": False,
            "event_id_used_to_choose_proposal": False,
            "target_slot_used_as_stable_identity": False,
            "experiment_direct_eligibility_write": False,
            "experiment_direct_binding_metadata_write": False,
            "experiment_supplied_family_proposal": False,
        },
        "provenance_path": (
            "SubjectVMRuntime.activate -> real local eligibility -> target_candidates -> "
            "commit_objective_events -> delayed association -> graph modulation proposal -> "
            "ordinary target binding -> committed trace event -> SG-11R2 read-only resolver"
        ),
        "controls": {
            "event_id_recoding": "opposite-parity IDs preserve stable proposal/target signature",
            "node_slot_permutation": "target index changes but stable target/proposal signature is preserved",
            "proposal_polarity": "same target history with opposite objective contrast flips graph-produced proposal sign",
            "eligibility_cut": "proposal can exist but unresolved family remains none; no target fallback",
            "proposal_cut": "eligibility can exist but unresolved family remains none; no proposal fallback",
            "nonlatest_event_lookup": "a later committed event cannot redirect lookup away from the requested event ID",
        },
        "what_result_does_not_authorize": [
            "historical causal attribution",
            "SG-11B selector qualification",
            "SG-11C panel-selected multi-event consensus",
            "ordinary-runtime long-term eligibility memory",
            "behavioral learning",
            "persistent learning",
            "multi-behavior competition",
        ],
    }


def run_smoke(*, output: Path) -> dict[str, Any]:
    output.mkdir(parents=True, exist_ok=True)
    id_even = _case(event_id=9100, append_later_event=True)
    id_odd = _case(event_id=9101)
    slot_a = _case(event_id=9200, node_order=(101, 102))
    slot_b = _case(event_id=9201, node_order=(102, 101))
    other_target = _case(event_id=9300, target_id=102)
    negative_proposal = _case(event_id=9350, energy_delta=-3.0)
    eligibility_cut = _case(event_id=9400, prime_eligibility=False)
    proposal_cut = _case(event_id=9500, propose=False)

    assert id_even["target"] is not None and id_odd["target"] is not None
    assert id_even["target"]["target_id"] == id_odd["target"]["target_id"] == 101
    assert id_even["target"]["stable_signature"] == id_odd["target"]["stable_signature"]
    assert id_even["latest_event_after_append"] != id_even["event_id"]
    assert id_even["resolved_trace_slot"] == id_even["target"]["trace_slot"]

    assert slot_a["target"] is not None and slot_b["target"] is not None
    assert slot_a["target"]["target_id"] == slot_b["target"]["target_id"] == 101
    assert slot_a["target"]["target_index"] == 0 and slot_b["target"]["target_index"] == 1
    assert slot_a["target"]["stable_signature"] == slot_b["target"]["stable_signature"]

    assert other_target["target"] is not None and other_target["target"]["target_id"] == 102
    assert negative_proposal["target"] is not None
    assert id_even["target"]["family_proposal"] == 1.0
    assert negative_proposal["target"]["family_proposal"] == -1.0
    assert eligibility_cut["target"] is None
    assert eligibility_cut["trace_accounting"]["modulation_proposals"] == 1
    assert eligibility_cut["trace_accounting"]["binding_bound_events"] == 0
    assert eligibility_cut["trace_accounting"]["binding_rejected_no_carrier"] >= 1
    assert proposal_cut["target"] is None
    assert proposal_cut["trace_accounting"]["modulation_proposals"] == 0

    report = {
        "schema": SG11R2_SMOKE_SCHEMA,
        "event_id_recoding": {"even": id_even, "odd": id_odd, "preserved": True},
        "node_slot_permutation": {"canonical": slot_a, "permuted": slot_b, "preserved": True},
        "distinct_runtime_target": other_target,
        "proposal_polarity": {
            "positive": id_even,
            "negative": negative_proposal,
            "target_preserved": True,
            "proposal_sign_flipped": True,
        },
        "eligibility_cut": {"result": eligibility_cut, "resolved_none": True, "fallback_used": False},
        "proposal_cut": {"result": proposal_cut, "resolved_none": True, "fallback_used": False},
        "nonlatest_event_lookup": {
            "requested_event_id": id_even["event_id"],
            "latest_event_id": id_even["latest_event_after_append"],
            "requested_event_preserved": True,
        },
        "audit": audit_payload(),
        "authorization": {
            "committed_event_proposal_eligibility_target_provenance": True,
            "event_id_recoding_robustness": True,
            "node_slot_stable_identity": True,
            "no_fallback_on_eligibility_or_proposal_cut": True,
            "sg11c_panel_selected_consensus": False,
            "historical_causal_attribution": False,
            "ordinary_runtime_long_term_memory": False,
            "behavioral_learning": False,
        },
    }
    (output / "report.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run_smoke(output=args.output), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
