"""SG-13: role-neutral retained-state evolvability substrate component.

The Subject VM already stores ``node_retention`` structurally and executes
retained-linear / retained-tanh operators, but prior generic topology birth
mutation had no owner for the retention coefficient. A retained operator born
from topology mutation therefore remained memoryless when its inherited
retention was zero.

This component does not encode any G4 cue, Action, outcome, value or temporal
answer. It asks only whether generic birth mutation can create a non-zero
retention coefficient and whether the existing activation runtime then carries
state across a later zero-input tick. A zero-retention sibling is the control.
"""
from __future__ import annotations

from dataclasses import asdict
from typing import Any

import numpy as np

from ..subject_vm import (
    OP_RETAINED_LINEAR,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE2_SCHEMA,
    SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMTopologyEvolutionConfig,
    validate_subject_vm_config,
)

SCHEMA = "se-subject-vm-retained-state-evolvability-sg13-component-v1"


def _cfg(*, mutate_retention: bool) -> SubjectVMConfig:
    p = 1.0 if mutate_retention else 0.0
    cfg = SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE2_SCHEMA,
        node_state_width=1,
        regions=tuple(
            SubjectVMRegionConfig(name=name, node_capacity=1, edge_capacity=0, update_period=1)
            for name in SUBJECT_VM_REGION_NAMES
        ),
        activation=SubjectVMActivationConfig(
            schema=SUBJECT_VM_ACTIVATION_SCHEMA,
            input_port_schema=SUBJECT_VM_INPUT_PORT_SCHEMA,
            output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
            activation_clip=8.0,
            output_clip=8.0,
        ),
        topology_evolution=SubjectVMTopologyEvolutionConfig(
            schema=SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
            enabled=True,
            mutation_probability=p,
            node_retention_probability=p,
            retention_mutation_std=0.5 if mutate_retention else 0.0,
            retention_min=0.0,
            retention_max=1.0 if mutate_retention else 0.0,
            gate_mutation_std=0.25,
            gate_min=-1.0,
            gate_max=1.0,
            bandwidth_mutation_std=0.25,
            bandwidth_min=0.25,
            bandwidth_max=1.0,
            max_activation_phase=1,
            max_expressed_nodes=4,
            max_expressed_edges=0,
            birth_mutation_base_cost_units=2,
            birth_mutation_per_field_cost_units=1,
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _runtime(cfg: SubjectVMConfig) -> SubjectVMRuntime:
    rows = np.asarray([0, 1], dtype=np.int32)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=2,
        active_rows=rows,
        entity_ids=np.asarray([1001, 1002], dtype=np.uint64),
        subject_ids=np.asarray([5001, 5002], dtype=np.uint64),
    )
    storage = runtime.storage
    assert storage is not None
    storage.node_expressed[0, 0] = True
    storage.node_operator_id[0, 0] = np.uint16(OP_RETAINED_LINEAR)
    storage.node_activation_period[0, 0] = np.uint16(1)
    storage.node_activation_phase[0, 0] = np.uint16(0)
    storage.node_input_port[0, 0] = np.int16(0)
    storage.node_input_gate[0, 0] = np.float32(1.0)
    storage.node_retention[0, 0] = np.float32(0.0)
    storage.validate_internal()
    return runtime


def _birth(runtime: SubjectVMRuntime, *, child_entity: int, child_subject: int) -> None:
    storage = runtime.storage
    assert storage is not None
    child = np.asarray([1], dtype=np.int32)
    parent = np.asarray([0], dtype=np.int32)
    runtime.release_deaths(child, storage.owner_entity_id.copy(), storage.owner_subject_id.copy())
    entity_ids = storage.owner_entity_id.copy()
    subject_ids = storage.owner_subject_id.copy()
    entity_ids[1] = np.uint64(child_entity)
    subject_ids[1] = np.uint64(child_subject)
    runtime.inherit_births(parent, child, entity_ids, subject_ids)


def _two_tick_state(runtime: SubjectVMRuntime) -> tuple[float, float]:
    row = np.asarray([1], dtype=np.int32)
    first_input = np.zeros((1, 16), dtype=np.float32)
    first_input[0, 0] = np.float32(1.0)
    second_input = np.zeros((1, 16), dtype=np.float32)
    runtime.activate(rows=row, input_values=first_input, tick=1, output_width=8)
    storage = runtime.storage
    assert storage is not None
    first = float(storage.node_state[1, 0, 0])
    runtime.activate(rows=row, input_values=second_input, tick=2, output_width=8)
    second = float(storage.node_state[1, 0, 0])
    return first, second


def run() -> dict[str, Any]:
    control = _runtime(_cfg(mutate_retention=False))
    treatment = _runtime(_cfg(mutate_retention=True))
    _birth(control, child_entity=9001, child_subject=9901)
    _birth(treatment, child_entity=9001, child_subject=9901)
    control_storage = control.storage
    treatment_storage = treatment.storage
    assert control_storage is not None and treatment_storage is not None
    control_retention = float(control_storage.node_retention[1, 0])
    treatment_retention = float(treatment_storage.node_retention[1, 0])
    control_first, control_second = _two_tick_state(control)
    treatment_first, treatment_second = _two_tick_state(treatment)
    return {
        "schema": SCHEMA,
        "control": {
            "child_retention": control_retention,
            "tick1_state": control_first,
            "tick2_zero_input_state": control_second,
            "topology_accounting": asdict(control.topology_evolution_accounting),
        },
        "treatment": {
            "child_retention": treatment_retention,
            "tick1_state": treatment_first,
            "tick2_zero_input_state": treatment_second,
            "topology_accounting": asdict(treatment.topology_evolution_accounting),
        },
        "node_retention_is_structural": "node_retention" in treatment_storage.structural_array_names(),
        "reads_action": False,
        "reads_feedback": False,
        "reads_value": False,
        "reads_outcome": False,
        "role_specific_mutation": False,
        "qualified": bool(
            control_retention == 0.0
            and control_second == 0.0
            and 0.0 < treatment_retention <= 1.0
            and treatment_first > 0.0
            and treatment_second > 0.0
            and treatment.topology_evolution_accounting.node_retention_mutations == 1
        ),
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2, sort_keys=True))
