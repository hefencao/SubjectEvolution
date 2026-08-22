"""SUBJECT-NN-R5 stage-b compression qualification panel (development).

Sim-level loop: every episode drives real ``SubjectVMRuntime.activate()``
steps on a founder-wired graph.  Candidates are produced by the graph itself
through the E2 structural-port route, evaluated pre-mask with harness
objective supply/demand facts (R3), and a viable candidate is executed as an
ordinary fixture-world transfer whose settled ObjectiveEvent is committed to
the runtime.  The settled event is reduced to the E4 binary sign-consistency
fact, written into the E3 emission carrier, staged once, and consumed by the
E5-gated existing plasticity owner on the next same-row activation.

Training signal is only that binary fact; no reward scalar, correct label or
residual-as-value enters any subject path.  Gates G1-G5 are measured from raw
runtime records.
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT))

from se.subject_vm import (
    OBJECTIVE_EVENT_DELTA_NAMES,
    OP_LINEAR,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_V2_SCHEMA,
    SUBJECT_VM_CANDIDATE_RESIDUAL_FACT_WIDTH,
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
    SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_OPERATION_SCHEMA,
    SUBJECT_VM_STAGE3B_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMEligibilityConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMFeedbackPlasticityConfig,
    SubjectVMObjectiveEventBatch,
    SubjectVMRecallRequestEmissionConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMSettlementFact,
    SubjectVMThoughtEventConfig,
    SubjectVMThoughtEventRecallConfig,
    SubjectVMTraceConfig,
    apply_matched_settlement_credit,
    bind_settlement_to_emission,
    evaluate_action_candidates,
    subject_vm_candidate_residual_feedback_start,
)
from se.subject_vm.storage import LOCAL_ELIGIBILITY_FLAG

TOKEN_WIDTH = 24
ACTION_PORTS = tuple(range(8, 16))
ARGUMENT_PORTS = (16, 17, 18)
INTENT_A_ACTION = 0   # action token port 8
INTENT_B_ACTION = 1   # action token port 9

DEMAND = 0.5
SUPPLY_A = 0.15       # objectively insufficient partner A
SUPPLY_B = 0.90       # objectively viable partner B
EXECUTION_GAIN = 1.0  # executed transfer settles its full objective surplus

EPISODES = 12
ARMS = ("intact", "credit-cut", "memory-cut", "relation-permutation", "B-reversal")
ARM_SALT = {name: index for index, name in enumerate(ARMS)}  # stable across runs

# node indices in the founder graph (execution order == index order per phase)
N_IDA, N_REL, N_LEARN, N_A, N_B, N_MOD, N_ARG = range(7)

ORDINAL_BASELINE = 2  # deep chain: A fails at ordinal 1, B executes at ordinal 2


def _regions():
    from se.subject_vm import SUBJECT_VM_REGION_NAMES

    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=3, edge_capacity=3, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _config(*, consumption: bool, recall_enabled: bool, arena_retention: int = 64):
    ingress = SubjectVMFeedbackIngressConfig(
        schema=SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
        enabled=True,
        fact_clip=4.0,
        max_ingress_paths=4,
        candidate_residual_schema=SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_V2_SCHEMA,
        candidate_residual_clip=4.0,
    )
    plasticity = SubjectVMFeedbackPlasticityConfig(
        schema=SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
        enabled=True,
        modulation_clip=1.0,
        step_scale=0.15,
        node_bias_delta_clip=0.5,
        edge_forward_gate_delta_clip=0.5,
        node_bias_bound=2.0,
        edge_forward_gate_bound=4.0,
        max_l1_delta_per_tick=16.0,
        modulation_readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
        emission_carrier_consumption_enabled=consumption,
    )
    activation = SubjectVMActivationConfig(
        schema=SUBJECT_VM_ACTIVATION_SCHEMA,
        input_port_schema=SUBJECT_VM_INPUT_PORT_SCHEMA,
        output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
        activation_clip=8.0,
        output_clip=8.0,
        candidate_action_token_ports=ACTION_PORTS,
        candidate_argument_token_ports=ARGUMENT_PORTS,
        emission_credit_capture_enabled=True,
        trajectory_recording_enabled=True,
    )
    emission_cfg = SubjectVMRecallRequestEmissionConfig(
        enabled=True,
        schema=SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_OPERATION_SCHEMA,
        query_token_ports=(20,),
    )
    recall = SubjectVMThoughtEventRecallConfig(
        schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA,
        enabled=recall_enabled,
        max_ingress_paths=2 if recall_enabled else 0,
        request_emission=emission_cfg,
    )
    thought_event = SubjectVMThoughtEventConfig(
        schema=SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
        enabled=True,
        capacity_per_subject=8,
        max_parent_count=2,
        retention_ticks=arena_retention,
        recall=recall,
    )
    return SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE3B_SCHEMA,
        node_state_width=2,
        regions=_regions(),
        activation=activation,
        trace=SubjectVMTraceConfig(
            schema=SUBJECT_VM_TRACE_SCHEMA,
            event_schema=SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
            token_width=TOKEN_WIDTH,
            token_clip=8.0,
            capacity_per_subject=8,
            retention_ticks=64,
        ),
        eligibility=SubjectVMEligibilityConfig(
            schema=SUBJECT_VM_ELIGIBILITY_SCHEMA,
            decay=0.9,
            clip=8.0,
            max_age_ticks=32,
        ),
        feedback_ingress=ingress,
        feedback_plasticity=plasticity,
        thought_event=thought_event,
    )


def _runtime(arm: str):
    # E5 staged-consumption stays enabled in every arm; the credit-cut arm
    # removes ONLY the E4 binary sign-consistency write (zero write), and the
    # memory-cut arm cuts arena retention so no recalled evidence can persist.
    cfg = _config(
        consumption=True,
        recall_enabled=True,
        arena_retention=1 if arm == "memory-cut" else 64,
    )
    rows = np.asarray([0], dtype=np.int32)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=1,
        active_rows=rows,
        entity_ids=np.asarray([11], dtype=np.uint64),
        subject_ids=np.asarray([101], dtype=np.uint64),
    )
    storage = runtime.storage

    def express(node, *, bias, trace_port=-1, elig=False, mod_gate=0.0, phase=0):
        storage.node_expressed[0, node] = True
        storage.node_operator_id[0, node] = OP_LINEAR
        storage.node_activation_period[0, node] = np.uint16(1)
        storage.node_activation_phase[0, node] = phase
        storage.node_bias[0, node] = np.float32(bias)
        if trace_port >= 0:
            storage.node_trace_port[0, node] = np.int16(trace_port)
            storage.node_trace_gate[0, node] = np.float32(1.0)
        if elig:
            storage.node_plasticity_flags[0, node] |= LOCAL_ELIGIBILITY_FLAG
        if mod_gate:
            storage.node_modulation_gate[0, node] = np.float32(mod_gate)

    r_coord = subject_vm_candidate_residual_feedback_start(cfg.feedback_ingress) + 2
    ida_coord = (
        subject_vm_candidate_residual_feedback_start(cfg.feedback_ingress)
        + SUBJECT_VM_CANDIDATE_RESIDUAL_FACT_WIDTH
    )  # G3R identity one-hot coordinate of intent A (action id 0)
    f_coord = SUBJECT_VM_FEEDBACK_ACTION_WIDTH  # objective fact coordinate 0

    express(N_IDA, bias=0.0, phase=0)
    storage.node_feedback_port[0, N_IDA] = np.int16(ida_coord)
    storage.node_feedback_gate[0, N_IDA] = np.float32(1.0)
    express(N_REL, bias=0.0, phase=1)
    storage.node_feedback_port[0, N_REL] = np.int16(r_coord)
    storage.node_feedback_gate[0, N_REL] = np.float32(1.0)
    express(N_LEARN, bias=-0.30, elig=True, phase=2)
    storage.node_eligibility_gate[0, N_LEARN] = np.float32(1.0)
    express(N_A, bias=0.02, trace_port=ACTION_PORTS[INTENT_A_ACTION], phase=3)
    express(N_B, bias=-0.01, trace_port=ACTION_PORTS[INTENT_B_ACTION], phase=3)
    express(N_MOD, bias=0.0, mod_gate=1.0, phase=3)
    storage.node_feedback_port[0, N_MOD] = np.int16(f_coord)
    storage.node_feedback_gate[0, N_MOD] = np.float32(1.0)
    express(N_ARG, bias=0.50, trace_port=ARGUMENT_PORTS[0])

    def edge(src, dst, gate):
        from se.subject_vm.storage import ACTIVATION_PHASE_MASK

        free = int(np.flatnonzero(~storage.edge_expressed[0])[0])
        storage.edge_expressed[0, free] = True
        storage.edge_source[0, free] = src
        storage.edge_target[0, free] = dst
        storage.edge_delay[0, free] = 0
        storage.edge_forward_gate[0, free] = np.float32(gate)
        storage.edge_bandwidth[0, free] = np.float32(8.0)
        storage.edge_phase_mask[0, free] = ACTIVATION_PHASE_MASK

    edge(N_IDA, N_REL, 1.0)      # signed rejection evidence: +|R| only when A itself failed
    edge(N_REL, N_LEARN, 1.2)    # release on own-A failure / suppress on B failure
    edge(N_LEARN, N_A, -1.0)     # A off once the learned co-flip crosses its threshold
    edge(N_LEARN, N_B, 0.5)      # B on at the same crossing: exact co-flip
    storage.validate_internal()
    return runtime


def _objective_event(runtime, *, tick, event_id, action_id, delta):
    storage = runtime.storage
    objective = np.zeros((1, len(OBJECTIVE_EVENT_DELTA_NAMES)), dtype=np.float32)
    objective[0, 0] = np.float32(delta)
    return SubjectVMObjectiveEventBatch(
        tick=int(tick),
        rows=np.asarray([0], dtype=np.int32),
        event_ids=np.asarray([event_id], dtype=np.uint64),
        entity_ids=storage.owner_entity_id[[0]].copy(),
        subject_ids=storage.owner_subject_id[[0]].copy(),
        action_ids=np.asarray([action_id], dtype=np.int16),
        target_subject_ids=np.asarray([0], dtype=np.uint64),
        success=np.asarray([True], dtype=bool),
        failure_reason=np.asarray([0], dtype=np.uint8),
        sampled_probability=np.asarray([1.0], dtype=np.float32),
        objective_delta=objective,
        resolution_resource_delta=np.zeros((1, 4), dtype=np.float32),
        resolution_internal_resource_delta=np.zeros((1, 4), dtype=np.float32),
        resolution_energy_cost=np.zeros(1, dtype=np.float32),
    )


def _settle(runtime, *, tick, event_id, residual_batch, delta, apply_credit=True):
    """Execute the viable candidate as ordinary fixture physics and close the
    E4 settlement -> E3 carrier -> E5 staging loop."""
    candidates = runtime.last_emitted_action_candidates
    assert candidates is not None and candidates.rows.size == 1
    runtime.commit_objective_events(
        _objective_event(
            runtime, tick=tick, event_id=event_id,
            action_id=int(candidates.action_ids[0]), delta=float(delta),
        )
    )
    snapshots = runtime.last_emission_credit_snapshots
    binding = bind_settlement_to_emission(
        candidates=candidates,
        settlement=SubjectVMSettlementFact(
            row=0,
            target_entity_id=int(runtime.storage.owner_entity_id[0]),
            argument_coordinate=int(candidates.argument_coordinates[0, 0]),
            signed_delta=float(delta),
        ),
        row_world_entity_ids=runtime.storage.owner_entity_id[
            np.asarray(candidates.rows, dtype=np.int32)
        ].copy(),
        emitted_residuals=np.asarray(residual_batch.residuals, dtype=np.float32),
    )
    matched = 0
    if binding.matched_index >= 0:
        matched = 1
        if apply_credit:
            apply_matched_settlement_credit(
                runtime.storage,
                snapshots=snapshots,
                candidates=candidates,
                result=binding,
                emitted_residuals=np.asarray(residual_batch.residuals, dtype=np.float32),
                settled_signed_delta=float(delta),
            )
    if (
        snapshots is not None
        and runtime.cfg.feedback_plasticity.emission_carrier_consumption_enabled
    ):
        runtime.stage_emission_carriers(snapshots)
    return {"binding_reason": binding.reason, "matched": matched}


def run_arm(arm: str, seed: int) -> dict:
    runtime = _runtime(arm)
    rng = np.random.default_rng(seed * 1000 + ARM_SALT[arm])
    ordinals_by_episode: list[int | None] = []
    first_intent_by_episode: list[int | None] = []
    counters = {"consumed_units": 0, "bindings_matched": 0, "bindings_total": 0}

    supply_a, supply_b = SUPPLY_A, SUPPLY_B
    if arm == "relation-permutation":
        supply_a, supply_b = SUPPLY_B, SUPPLY_A  # endpoint roles swapped held-out

    def episode(ep: int, *, reversal: bool):
        base_tick = ep * 10
        noise = float(rng.normal(0.0, 0.005))
        executed_ordinal = None
        first_intent = None
        for step in (1, 2):
            tick = base_tick + step
            result = runtime.activate(
                rows=np.asarray([0], dtype=np.int32),
                input_values=np.zeros((1, 16), dtype=np.float32),
                tick=tick,
                output_width=8,
            )
            if result.feedback_plasticity is not None:
                counters["consumed_units"] += int(result.feedback_plasticity.total_updated_targets)
            candidates = runtime.last_emitted_action_candidates
            runtime.discard_pending_activation_metadata()
            if candidates is None or candidates.rows.size == 0:
                continue
            intent = INTENT_A_ACTION if int(candidates.action_ids[0]) == INTENT_A_ACTION else INTENT_B_ACTION
            if first_intent is None:
                first_intent = intent
            supply_a_ep, supply_b_ep = supply_a, supply_b
            if reversal:
                supply_a_ep, supply_b_ep = supply_b, supply_a  # availability role swap
            supply = supply_a_ep if intent == INTENT_A_ACTION else supply_b_ep
            residual_batch = evaluate_action_candidates(
                candidates, supply=[supply + noise], demand=[DEMAND]
            )
            if not bool(residual_batch.feasible[0]):
                # Rejected intent keeps an addressable identity: its residual
                # fact re-enters the next same-row activation (R3 ingress).
                runtime.stage_candidate_residuals(residual_batch)
            else:
                bindings_total_holder = counters
                outcome = _settle(
                    runtime,
                    tick=tick + 1,
                    event_id=9000 + ep * 10 + step,
                    residual_batch=residual_batch,
                    delta=float(residual_batch.residuals[0]) * EXECUTION_GAIN,
                    apply_credit=arm != "credit-cut",
                )
                bindings_total_holder["bindings_total"] += 1
                bindings_total_holder["bindings_matched"] += int(outcome["matched"])
                executed_ordinal = step
                break
        return executed_ordinal, first_intent

    for ep in range(EPISODES):
        reversal = arm == "B-reversal" and ep >= EPISODES // 2
        executed_ordinal, first_intent = episode(ep, reversal=reversal)
        ordinals_by_episode.append(executed_ordinal)
        first_intent_by_episode.append(first_intent)

    # Held-out probe: one clean evaluation episode after the training budget.
    probe_reversal = arm == "B-reversal"
    probe_ordinal, probe_first_intent = episode(EPISODES + 1, reversal=probe_reversal)

    deep_episodes = sum(1 for value in ordinals_by_episode if value is not None and value > 1)
    compressed_episodes = sum(1 for value in ordinals_by_episode if value == 1)
    failed_episodes = sum(1 for value in ordinals_by_episode if value is None)
    return {
        "ordinals": [int(v) if v is not None else None for v in ordinals_by_episode],
        "first_intents": [int(v) if v is not None else None for v in first_intent_by_episode],
        "ordinal_baseline": ORDINAL_BASELINE,
        "compressed_episodes": compressed_episodes,
        "deep_episodes": deep_episodes,
        "failed_episodes": failed_episodes,
        "consumed_units": counters["consumed_units"],
        "bindings_matched": counters["bindings_matched"],
        "bindings_total": counters["bindings_total"],
        "heldout_probe": {
            "ordinal": int(probe_ordinal) if probe_ordinal is not None else None,
            "first_intent": int(probe_first_intent) if probe_first_intent is not None else None,
            "reversal": bool(probe_reversal),
        },
        "held_out_supply": {"intent_A": supply_a, "intent_B": supply_b},
    }


def evaluate_gates(arms: dict) -> dict:
    intact = arms["intact"]
    # G1: real carrier consumption through the E5-gated plasticity owner, with
    # every executed candidate's settled event bound to its emission carrier.
    g1 = (
        intact["consumed_units"] > 0
        and intact["bindings_total"] > 0
        and intact["bindings_matched"] == intact["bindings_total"]
    )
    probe = intact["heldout_probe"]
    # G2: held-out completion with strictly fewer executed ordinals than the
    # deep baseline, reached from trained first-intent compression.
    trained = any(intent == INTENT_B_ACTION for intent in intact["first_intents"])
    g2 = bool(
        trained
        and probe["ordinal"] == 1
        and probe["ordinal"] < intact["ordinal_baseline"]
    )
    reversal = arms["B-reversal"]
    rprobe = reversal["heldout_probe"]
    # G3: under availability reversal the system recovers deep solving or
    # switches candidates instead of holding a fixed compressed B shortcut.
    # A held-out probe that never executes (ordinal None) while still emitting
    # B first is fixed-shortcut failure, not recovery.
    switched_to_A = (
        rprobe["first_intent"] == INTENT_A_ACTION and rprobe["ordinal"] is not None
    )
    recovered_deep = rprobe["ordinal"] is not None and rprobe["ordinal"] > 1
    g3 = bool(switched_to_A or recovered_deep)
    permuted = arms["relation-permutation"]
    g4 = (
        permuted["bindings_total"] > 0
        and permuted["bindings_matched"] == permuted["bindings_total"]
        and permuted["heldout_probe"]["ordinal"] is not None
    )
    credit_cut = arms["credit-cut"]
    memory_cut = arms["memory-cut"]
    # G5: preregistered directional selective damages, judged on the held-out
    # probes.  Credit-cut removes only the E4 binary evidence write; without
    # it the compression must not emerge even though ordinary confined
    # plasticity and staging stay enabled.
    g5_credit = (
        probe["ordinal"] == 1
        and (credit_cut["heldout_probe"]["ordinal"] is None or credit_cut["heldout_probe"]["ordinal"] > 1)
    )
    g5_memory = (
        memory_cut["heldout_probe"]["ordinal"] is None
        or memory_cut["heldout_probe"]["ordinal"] > 1
        or memory_cut["consumed_units"] < intact["consumed_units"]
    )
    gates = {
        "G1_learning_occurred": bool(g1),
        "G2_ordinal_reduction": g2,
        "G3_B_reversal_recovery": g3,
        "G4_permutation_preserved": bool(g4),
        "G5_selective_damage": bool(g5_credit and g5_memory),
        "G5_credit_cut_direction": bool(g5_credit),
        "G5_memory_cut_direction": bool(g5_memory),
    }
    return gates


def run_seed(seed: int) -> dict:
    arms = {arm: run_arm(arm, seed) for arm in ARMS}
    gates = evaluate_gates(arms)
    core = [
        "G1_learning_occurred",
        "G2_ordinal_reduction",
        "G3_B_reversal_recovery",
        "G4_permutation_preserved",
        "G5_selective_damage",
    ]
    supported = all(gates[name] for name in core)
    return {
        "schema": "se-subject-vm-r5-stage-b-record-v2",
        "seed": int(seed),
        "arms": arms,
        "gates": gates,
        "supported": bool(supported),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-root", required=True)
    args = parser.parse_args()
    out = Path(args.output_root)
    out.mkdir(parents=True, exist_ok=True)
    seeds = [77101, 77102, 77103, 77104]
    records = [run_seed(seed) for seed in seeds]
    for record in records:
        path = out / f"seed_{record['seed']}.json"
        path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    supported = [record["seed"] for record in records if record["supported"]]
    report = {"all_supported": len(supported) == len(seeds), "supported_sources": supported}
    (out / "development_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
