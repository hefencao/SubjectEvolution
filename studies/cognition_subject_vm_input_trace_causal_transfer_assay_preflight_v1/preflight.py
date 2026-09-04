from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm import SubjectVMRuntime
from se.subject_vm.activation import ACTIVATION_PHASE_MASK, execute_activation
from se.subject_vm.activation import OP_LINEAR
from se.subject_vm.ports import subject_vm_input_port_names
from se.subject_vm.profiles import unified_subject_vm_capability_config

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
SCHEMA = "se-cognition-subject-vm-input-trace-causal-transfer-assay-preflight-v1"
SLOT_A = 1
SLOT_B = 2
TRACE_A = 1
TRACE_B = 2


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _cfg():
    cfg = unified_subject_vm_capability_config()
    if not cfg.trace_enabled or int(cfg.trace.token_width) < 3:
        raise RuntimeError("unified SubjectVM trace surface is unavailable")
    return cfg


def _input_port(slot: int) -> int:
    names = subject_vm_input_port_names(_cfg().activation)
    name = f"entity-reference-{int(slot)}-observed-current"
    if name not in names:
        raise RuntimeError(f"missing input coordinate: {name}")
    return int(names.index(name))


def _runtime(kind: str, *, slot: int, trace_port: int) -> SubjectVMRuntime:
    cfg = _cfg()
    rt = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=1,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([9001], dtype=np.uint64),
        subject_ids=np.asarray([9901], dtype=np.uint64),
    )
    s = rt.storage
    assert s is not None
    s.node_expressed[0, :] = False
    s.edge_expressed[0, :] = False
    if kind == "same-node":
        s.node_expressed[0, 0] = True
        s.node_operator_id[0, 0] = OP_LINEAR
        s.node_activation_period[0, 0] = 1
        s.node_activation_phase[0, 0] = 0
        s.node_input_port[0, 0] = np.int16(_input_port(slot))
        s.node_input_gate[0, 0] = np.float32(1.0)
        s.node_trace_port[0, 0] = np.int16(trace_port)
        s.node_trace_gate[0, 0] = np.float32(1.0)
    elif kind in {"cross-node-zero-delay", "cross-node-delay-one"}:
        s.node_expressed[0, :2] = True
        s.node_operator_id[0, :2] = OP_LINEAR
        s.node_activation_period[0, :2] = 1
        s.node_activation_phase[0, 0] = 0
        s.node_activation_phase[0, 1] = 1
        s.node_input_port[0, 0] = np.int16(_input_port(slot))
        s.node_input_gate[0, 0] = np.float32(1.0)
        s.node_trace_port[0, 1] = np.int16(trace_port)
        s.node_trace_gate[0, 1] = np.float32(1.0)
        s.edge_expressed[0, 0] = True
        s.edge_source[0, 0] = 0
        s.edge_target[0, 0] = 1
        s.edge_forward_gate[0, 0] = np.float32(1.0)
        s.edge_bandwidth[0, 0] = np.float32(4.0)
        s.edge_phase_mask[0, 0] = np.uint8(ACTIVATION_PHASE_MASK)
        s.edge_delay[0, 0] = np.uint16(0 if kind == "cross-node-zero-delay" else 1)
    else:
        raise ValueError(kind)
    s.validate_internal()
    return rt


def _inputs(*, active_slot: int | None) -> np.ndarray:
    width = len(subject_vm_input_port_names(_cfg().activation))
    values = np.zeros((1, width), dtype=np.float32)
    if active_slot is not None:
        values[0, _input_port(active_slot)] = np.float32(1.0)
    return values


def _tokens(result: Any) -> np.ndarray:
    if result.thought_tokens is None:
        raise RuntimeError("trace-enabled activation did not emit thought token batch")
    return np.asarray(result.thought_tokens.tokens[0], dtype=np.float64)


def _one_tick(kind: str, *, wired_slot: int, trace_port: int, active_slot: int | None) -> np.ndarray:
    rt = _runtime(kind, slot=wired_slot, trace_port=trace_port)
    assert rt.storage is not None
    out = execute_activation(
        rt.storage,
        rows=np.asarray([0], dtype=np.int32),
        input_values=_inputs(active_slot=active_slot),
        tick=0,
        output_width=8,
        enable_learning_writes=False,
    )
    return _tokens(out)


def _delayed(*, wired_slot: int, trace_port: int, active_slot_tick0: int | None) -> tuple[np.ndarray, np.ndarray]:
    rt = _runtime("cross-node-delay-one", slot=wired_slot, trace_port=trace_port)
    assert rt.storage is not None
    first = execute_activation(
        rt.storage,
        rows=np.asarray([0], dtype=np.int32),
        input_values=_inputs(active_slot=active_slot_tick0),
        tick=0,
        output_width=8,
        enable_learning_writes=False,
    )
    second = execute_activation(
        rt.storage,
        rows=np.asarray([0], dtype=np.int32),
        input_values=_inputs(active_slot=None),
        tick=1,
        output_width=8,
        enable_learning_writes=False,
    )
    return _tokens(first), _tokens(second)


def _effect(treated: np.ndarray, control: np.ndarray, port: int) -> dict[str, Any]:
    delta = treated - control
    return {
        "target_port": int(port),
        "target_delta": float(delta[port]),
        "off_target_l1": float(np.sum(np.abs(np.delete(delta, port)))),
        "nonzero_target": bool(abs(float(delta[port])) > 1e-7),
        "off_target_exact_zero": bool(np.all(delta[np.arange(delta.size) != port] == 0.0)),
    }


def build_preflight() -> dict[str, Any]:
    zero = _one_tick("same-node", wired_slot=SLOT_A, trace_port=TRACE_A, active_slot=None)
    same = _one_tick("same-node", wired_slot=SLOT_A, trace_port=TRACE_A, active_slot=SLOT_A)
    wrong = _one_tick("same-node", wired_slot=SLOT_A, trace_port=TRACE_A, active_slot=SLOT_B)
    same_effect = _effect(same, zero, TRACE_A)
    wrong_effect = _effect(wrong, zero, TRACE_A)

    cross_zero = _one_tick("cross-node-zero-delay", wired_slot=SLOT_A, trace_port=TRACE_A, active_slot=None)
    cross_treated = _one_tick("cross-node-zero-delay", wired_slot=SLOT_A, trace_port=TRACE_A, active_slot=SLOT_A)
    cross_effect = _effect(cross_treated, cross_zero, TRACE_A)

    delayed_control = _delayed(wired_slot=SLOT_A, trace_port=TRACE_A, active_slot_tick0=None)
    delayed_treated = _delayed(wired_slot=SLOT_A, trace_port=TRACE_A, active_slot_tick0=SLOT_A)
    delayed_t0_effect = _effect(delayed_treated[0], delayed_control[0], TRACE_A)
    delayed_t1_effect = _effect(delayed_treated[1], delayed_control[1], TRACE_A)

    perm_a0 = _one_tick("cross-node-zero-delay", wired_slot=SLOT_A, trace_port=TRACE_A, active_slot=None)
    perm_a1 = _one_tick("cross-node-zero-delay", wired_slot=SLOT_A, trace_port=TRACE_A, active_slot=SLOT_A)
    perm_b0 = _one_tick("cross-node-zero-delay", wired_slot=SLOT_B, trace_port=TRACE_B, active_slot=None)
    perm_b1 = _one_tick("cross-node-zero-delay", wired_slot=SLOT_B, trace_port=TRACE_B, active_slot=SLOT_B)
    perm_a = _effect(perm_a1, perm_a0, TRACE_A)
    perm_b = _effect(perm_b1, perm_b0, TRACE_B)
    permutation_exact = abs(float(perm_a["target_delta"]) - float(perm_b["target_delta"])) <= 1e-7

    conditions = {
        "same_node_transfer": same_effect["nonzero_target"] and same_effect["off_target_exact_zero"],
        "wrong_input_exact_zero": (not wrong_effect["nonzero_target"]) and wrong_effect["off_target_exact_zero"],
        "cross_node_zero_delay_transfer": cross_effect["nonzero_target"] and cross_effect["off_target_exact_zero"],
        "delay_one_has_no_same_tick_target_effect": not delayed_t0_effect["nonzero_target"],
        "delay_one_has_next_tick_transfer": delayed_t1_effect["nonzero_target"] and delayed_t1_effect["off_target_exact_zero"],
        "slot_permutation_equivariant": bool(permutation_exact),
    }
    if not all(conditions.values()):
        raise RuntimeError(f"causal-transfer assay preflight failed: {conditions}")

    body: dict[str, Any] = {
        "schema": SCHEMA,
        "evidence_class": "MECHANICAL_CAUSAL_TRANSFER_ASSAY_PREFLIGHT",
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "fixtures": {
            "same_node": same_effect,
            "wrong_input": wrong_effect,
            "cross_node_zero_delay": cross_effect,
            "cross_node_delay_one_tick0": delayed_t0_effect,
            "cross_node_delay_one_tick1": delayed_t1_effect,
            "permutation_slot_a": perm_a,
            "permutation_slot_b": perm_b,
        },
        "contract": conditions,
        "assay_semantics": {
            "classification_uses_functional_token_delta_not_structural_colocation": True,
            "arbitrary_legal_graph_path_allowed": True,
            "same_node_not_required": True,
            "wrong_input_control_required": True,
            "slot_permutation_control_required": True,
            "delayed_cross_tick_path_allowed": True,
            "task_reward_fitness_or_selection_read": False,
        },
        "source_identity": {
            rel: file_sha256(PROJECT / rel)
            for rel in (
                "src/se/subject_vm/activation.py",
                "src/se/subject_vm/storage.py",
                "src/se/subject_vm/recombination.py",
                "src/se/subject_vm/ports.py",
                "docs/迭代/v0.568_generic_subject_vm_input_binding_address_trace_lineage_assembly_source-first审查.md",
            )
        },
        "classification": "FUNCTIONAL_INPUT_TO_TRACE_CAUSAL_TRANSFER_ASSAY_MECHANICALLY_QUALIFIED_EVOLVED_STRUCTURE_AUDIT_DESIGN_NEXT",
        "selection_qualification": False,
        "V7_authorized": False,
        "next_p0": "REVIEW_GENERIC_SUBJECT_VM_EVOLVED_STRUCTURE_INPUT_TO_TRACE_CAUSAL_TRANSFER_AUDIT_DESIGN_SOURCE_FIRST",
    }
    body["canonical_sha256"] = canonical_sha256(body)
    return body


def main() -> None:
    value = build_preflight()
    (STUDY / "preflight.json").write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"canonical_sha256": value["canonical_sha256"], "classification": value["classification"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
