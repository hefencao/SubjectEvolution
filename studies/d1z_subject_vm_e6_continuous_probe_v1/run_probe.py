"""E6 continuous-simulation development probe.

Enables the admitted default-off scheduling faces (E5 carrier consumption +
E6 settlement-matched binding) inside a real ``Simulation`` run on the small
production map, injects founder emitter wiring on one entity so graph-emitted
candidates actually occur, and then observes - without any caller-side
residual staging - whether natural settlements ever consume carriers.

Recording only: this probe makes no capability claim.
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "src"))

from se.cfg import load_config
from se.runtime.sim import Simulation
from se.subject_vm import (
    OP_LINEAR,
    SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_OPERATION_SCHEMA,
    SUBJECT_VM_STAGE3B_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMEligibilityConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMFeedbackPlasticityConfig,
    SubjectVMRecallRequestEmissionConfig,
    SubjectVMThoughtEventConfig,
    SubjectVMThoughtEventRecallConfig,
    SubjectVMTraceConfig,
    subject_vm_candidate_residual_feedback_start,
)
from se.subject_vm.storage import ACTIVATION_PHASE_MASK, LOCAL_ELIGIBILITY_FLAG


def _probe_subject_vm():
    activation = SubjectVMActivationConfig(
        input_port_schema=SUBJECT_VM_INPUT_PORT_SCHEMA,
        output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
        activation_clip=8.0,
        output_clip=8.0,
        candidate_action_token_ports=tuple(range(8, 16)),
        candidate_argument_token_ports=(16, 17, 18),
        emission_credit_capture_enabled=True,
    )
    ingress = SubjectVMFeedbackIngressConfig(
        schema=SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
        enabled=True,
        fact_clip=4.0,
        max_ingress_paths=4,
        candidate_residual_schema=SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_SCHEMA,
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
        emission_carrier_consumption_enabled=True,
        emission_credit_binding_enabled=True,
    )
    recall_cfg = SubjectVMThoughtEventRecallConfig(
        schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA,
        enabled=True,
        request_emission=SubjectVMRecallRequestEmissionConfig(
            enabled=True,
            schema=SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_OPERATION_SCHEMA,
            query_token_ports=(20,),
        ),
    )
    thought_event = SubjectVMThoughtEventConfig(
        schema=SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
        enabled=True,
        capacity_per_subject=8,
        max_parent_count=2,
        retention_ticks=64,
        recall=recall_cfg,
    )
    return dict(
        activation=activation,
        feedback_ingress=ingress,
        feedback_plasticity=plasticity,
        eligibility=SubjectVMEligibilityConfig(decay=0.9, clip=8.0, max_age_ticks=32),
        thought_event=thought_event,
        trace=SubjectVMTraceConfig(
            schema=SUBJECT_VM_TRACE_SCHEMA,
            event_schema=SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
            token_width=24,
            token_clip=8.0,
            capacity_per_subject=8,
            retention_ticks=64,
        ),
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-root", required=True)
    parser.add_argument("--ticks", type=int, default=60)
    args = parser.parse_args()

    from se.subject_vm import (
        SUBJECT_VM_ACTIVATION_SCHEMA as ACTIVATION_SCHEMA,
        SUBJECT_VM_STAGE3B_SCHEMA,
        SubjectVMActivationConfig,
        SubjectVMConfig,
    )

    base = load_config("configs/mvp_small.json")
    parts = _probe_subject_vm()
    activation = replace(
        parts["activation"], schema=ACTIVATION_SCHEMA
    )
    from se.subject_vm import SUBJECT_VM_REGION_NAMES, SubjectVMRegionConfig

    subject_vm = SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE3B_SCHEMA,
        node_state_width=2,
        regions=tuple(
            SubjectVMRegionConfig(name=n, node_capacity=4, edge_capacity=4, update_period=1)
            for n in SUBJECT_VM_REGION_NAMES
        ),
        activation=activation,
        **{k: v for k, v in parts.items() if k != "activation"},
    )

    cfg = replace(
        base,
        run=replace(base.run, ticks=args.ticks, metrics_period=max(args.ticks * 2, 1),
                    checkpoint_period=max(args.ticks * 2, 1)),
        subject_vm=subject_vm,
    )
    out = Path(args.output_root)
    out.mkdir(parents=True, exist_ok=True)
    sim = Simulation(cfg, out / "run", backend="cpu")

    # Founder emitter wiring on row 0 so graph-emitted candidates occur.
    storage = sim.subject_vm.storage
    r_coord = (
        subject_vm_candidate_residual_feedback_start(cfg.subject_vm.feedback_ingress) + 2
    )
    f_coord = 8

    def express(node, *, bias, phase=0, **kw):
        storage.node_expressed[0, node] = True
        storage.node_operator_id[0, node] = OP_LINEAR
        storage.node_activation_period[0, node] = np.uint16(1)
        storage.node_activation_phase[0, node] = phase
        storage.node_bias[0, node] = np.float32(bias)
        if kw.get("trace_port") is not None:
            storage.node_trace_port[0, node] = np.int16(kw["trace_port"])
            storage.node_trace_gate[0, node] = np.float32(kw.get("trace_gate", 1.0))
        if kw.get("feedback_port") is not None:
            storage.node_feedback_port[0, node] = np.int16(kw["feedback_port"])
            storage.node_feedback_gate[0, node] = np.float32(kw.get("feedback_gate", 1.0))
        if kw.get("elig"):
            storage.node_plasticity_flags[0, node] |= LOCAL_ELIGIBILITY_FLAG
            storage.node_eligibility_gate[0, node] = np.float32(1.0)
        if kw.get("mod_gate"):
            storage.node_modulation_gate[0, node] = np.float32(1.0)

    express(0, bias=0.20, phase=0, feedback_port=r_coord, feedback_gate=1.0)
    express(1, bias=0.03, phase=1, elig=True)
    express(2, bias=0.02, phase=2, trace_port=8)
    express(3, bias=-0.01, phase=2, trace_port=9)
    express(4, bias=0.0, phase=3, mod_gate=True, feedback_port=f_coord, feedback_gate=1.0)
    express(5, bias=0.50, phase=3, trace_port=16)

    def edge(src, dst, gate):
        free = int(np.flatnonzero(~storage.edge_expressed[0])[0])
        storage.edge_expressed[0, free] = True
        storage.edge_source[0, free] = src
        storage.edge_target[0, free] = dst
        storage.edge_delay[0, free] = 0
        storage.edge_forward_gate[0, free] = np.float32(gate)
        storage.edge_bandwidth[0, free] = np.float32(8.0)
        storage.edge_phase_mask[0, free] = ACTIVATION_PHASE_MASK

    edge(0, 1, -1.0)
    edge(1, 2, -1.0)
    edge(1, 3, 0.5)

    emissions = 0
    for _ in range(args.ticks):
        sim.step()
        if sim.subject_vm.last_emitted_action_candidates is not None:
            emissions += 1

    report = {
        "schema": "se-subject-vm-e6-continuous-probe-v1",
        "ticks": int(sim.tick),
        "episodes_with_candidates": emissions,
        "scheduling_accounting": dict(sim.subject_vm.emission_credit_scheduling_accounting),
        "ordinary_feedback_updated_targets": int(
            getattr(sim.subject_vm.feedback_plasticity_accounting, "updated_nodes", 0)
            + getattr(sim.subject_vm.feedback_plasticity_accounting, "updated_edges", 0)
        ),
        "carrier_accounting": dict(sim.subject_vm.emission_carrier_accounting),
        "note": "natural mode: no caller-side residual staging anywhere in the loop",
    }
    (out / "probe_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report))


if __name__ == "__main__":
    main()
