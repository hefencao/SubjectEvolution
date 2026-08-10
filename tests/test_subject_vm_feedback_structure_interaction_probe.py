from __future__ import annotations

import numpy as np

from se.experiments.subject_vm_feedback_mixing_standing_variation import Parameters, _subject_vm_config, prime_role_free_mixing_standing_variation
from se.experiments.subject_vm_feedback_structure_interaction_probe import probe_feedback_structure_interaction
from se.subject_vm import ACTIVATION_PHASE_MASK, OP_LINEAR, OP_TANH, SubjectVMRuntime
from se.subject_vm.config import SUBJECT_VM_FEEDBACK_ACTION_WIDTH


def _runtime() -> SubjectVMRuntime:
    cfg = _subject_vm_config(Parameters(), feedback_mutate=False)
    return SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=1,
        active_rows=np.array([0], dtype=np.int32),
        entity_ids=np.array([17], dtype=np.uint64),
        subject_ids=np.array([23], dtype=np.uint64),
    )


def _clear(runtime: SubjectVMRuntime) -> None:
    s = runtime.storage
    assert s is not None
    row = 0
    s.node_expressed[row] = False
    s.edge_expressed[row] = False
    for name in (
        "node_input_port", "node_output_port", "node_trace_port", "node_signal_port",
        "node_target_port", "node_recall_port", "node_feedback_port",
    ):
        getattr(s, name)[row] = np.int16(-1)
    for name in (
        "node_input_gate", "node_output_gate", "node_trace_gate", "node_signal_gate",
        "node_target_gate", "node_recall_gate", "node_feedback_gate", "node_bias",
    ):
        getattr(s, name)[row] = np.float32(0.0)
    s.node_state[row] = np.float32(0.0)
    s.edge_source[row] = np.int32(-1)
    s.edge_target[row] = np.int32(-1)
    s.edge_forward_gate[row] = np.float32(0.0)
    s.edge_bandwidth[row] = np.float32(0.0)
    s.edge_delay[row] = np.uint16(0)
    s.edge_phase_mask[row] = np.uint8(0)


def _fact_only() -> SubjectVMRuntime:
    runtime = _runtime()
    _clear(runtime)
    s = runtime.storage
    assert s is not None
    s.node_expressed[0, 0] = True
    s.node_operator_id[0, 0] = np.uint16(OP_LINEAR)
    s.node_feedback_port[0, 0] = np.int16(SUBJECT_VM_FEEDBACK_ACTION_WIDTH)
    s.node_feedback_gate[0, 0] = np.float32(1.0)
    s.node_output_port[0, 0] = np.int16(0)
    s.node_output_gate[0, 0] = np.float32(1.0)
    s.validate_internal()
    return runtime


def _convergent() -> SubjectVMRuntime:
    runtime = _runtime()
    _clear(runtime)
    s = runtime.storage
    assert s is not None
    for node in (0, 1, 2):
        s.node_expressed[0, node] = True
        s.node_operator_id[0, node] = np.uint16(OP_LINEAR if node < 2 else OP_TANH)
        s.node_activation_phase[0, node] = np.uint16(0)
    s.node_feedback_port[0, 0] = np.int16(0)
    s.node_feedback_gate[0, 0] = np.float32(2.0)
    s.node_feedback_port[0, 1] = np.int16(SUBJECT_VM_FEEDBACK_ACTION_WIDTH)
    s.node_feedback_gate[0, 1] = np.float32(2.0)
    s.node_output_port[0, 2] = np.int16(0)
    s.node_output_gate[0, 2] = np.float32(1.0)
    for edge, source in enumerate((0, 1)):
        s.edge_expressed[0, edge] = True
        s.edge_source[0, edge] = np.int32(source)
        s.edge_target[0, edge] = np.int32(2)
        s.edge_forward_gate[0, edge] = np.float32(1.0)
        s.edge_bandwidth[0, edge] = np.float32(1.0)
        s.edge_delay[0, edge] = np.uint16(1)
        s.edge_phase_mask[0, edge] = np.uint8(ACTIVATION_PHASE_MASK)
    s.validate_internal()
    return runtime


def test_fact_only_path_has_response_without_action_conditioned_interaction() -> None:
    result = probe_feedback_structure_interaction(_fact_only(), source_row=0, activation_steps=2)
    assert result.total_fact_response_rms > 0.0
    assert result.action_conditioned_interaction_rms < 1e-12
    assert result.interaction_fraction < 1e-12


def test_convergent_action_and_fact_paths_create_action_conditioned_interaction() -> None:
    runtime = _convergent()
    result = probe_feedback_structure_interaction(runtime, source_row=0, activation_steps=2)
    assert result.total_fact_response_rms > 0.0
    assert result.action_conditioned_interaction_rms > 1e-5
    assert result.interaction_fraction > 1e-4

    action_cut = probe_feedback_structure_interaction(
        runtime, source_row=0, activation_steps=2, cut_action_feedback=True
    )
    fact_cut = probe_feedback_structure_interaction(
        runtime, source_row=0, activation_steps=2, cut_fact_feedback=True
    )
    assert action_cut.action_conditioned_interaction_rms < 1e-12
    assert fact_cut.total_fact_response_rms < 1e-12
    assert fact_cut.action_conditioned_interaction_rms < 1e-12


def test_probe_transplant_does_not_modify_source_or_copy_lifetime_state() -> None:
    runtime = _convergent()
    s = runtime.storage
    assert s is not None
    s.node_state[0] = np.float32(3.0)
    s.feedback_valid[0] = True
    s.feedback_event_id[0] = np.uint64(99)
    s.feedback_event_tick[0] = np.int64(7)
    s.feedback_action_id[0] = np.int16(3)
    s.feedback_fact[0] = np.float32(2.0)
    before_state = s.node_state[0].copy()
    before_feedback = s.feedback_fact[0].copy()

    first = probe_feedback_structure_interaction(runtime, source_row=0, activation_steps=2)
    second = probe_feedback_structure_interaction(runtime, source_row=0, activation_steps=2)
    assert first.summary() == second.summary()
    assert np.array_equal(s.node_state[0], before_state)
    assert np.array_equal(s.feedback_fact[0], before_feedback)
    assert int(s.feedback_event_id[0]) == 99


def test_qualified_mixing_scaffold_supports_recurrent_action_fact_interaction() -> None:
    runtime = _runtime()
    prime_role_free_mixing_standing_variation(runtime, np.array([0], dtype=np.int32), seed=619543988)
    s = runtime.storage
    assert s is not None
    s.node_feedback_port[0, 0] = np.int16(0)
    s.node_feedback_gate[0, 0] = np.float32(1.0)
    s.node_feedback_port[0, 1] = np.int16(SUBJECT_VM_FEEDBACK_ACTION_WIDTH)
    s.node_feedback_gate[0, 1] = np.float32(1.0)
    s.validate_internal()

    one = probe_feedback_structure_interaction(runtime, source_row=0, activation_steps=1)
    recurrent = probe_feedback_structure_interaction(runtime, source_row=0, activation_steps=8)
    assert one.action_conditioned_interaction_rms < 1e-12
    assert recurrent.action_conditioned_interaction_rms > 1e-5
    assert recurrent.interaction_fraction > 1e-4
