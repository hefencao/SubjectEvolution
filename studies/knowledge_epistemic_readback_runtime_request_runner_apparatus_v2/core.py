from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np
import se.runtime.subject_vm_activation as activation_module
from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from se.knowledge.epistemic_packet import quantize_thought_token
from se.subject_vm.runtime import SubjectVMRuntime
from studies.knowledge_epistemic_readback_activation_composition_preflight_v1.preflight import compose_f1_epistemic

ARM = "intact-lifetime-plasticity"
SEARCH_PHASE_STEPS = 191
TOTAL_PHASE_HORIZON = 192


class FollowupComplete(RuntimeError):
    pass


def composed_cfg(*, seed: int, p: f1.Parameters):
    cfg = compose_f1_epistemic(
        outer_mutation_probability=float(p.ecological_topology_mutation_probability)
    )
    return replace(cfg, run=replace(cfg.run, seed=int(seed)))


def _pair(simulation: Any, row: int) -> tuple[int, int]:
    return int(simulation.entities.entity_id[row]), int(simulation.entities.primary_subject_id[row])


def _alive_pairs(simulation: Any) -> set[tuple[int, int]]:
    return {_pair(simulation, int(row)) for row in np.flatnonzero(simulation.entities.alive)}


def _joint(simulation: Any, row: int) -> bool:
    storage = simulation.subject_vm.storage
    if storage is None:
        raise RuntimeError("SubjectVM storage unavailable")
    query = np.any(storage.node_expressed[row] & (storage.node_epistemic_query_port[row] >= 0))
    request = np.any(storage.node_expressed[row] & (storage.node_epistemic_request_gate[row] != 0.0))
    return bool(query and request)


def execute_seed(seed: int, output_root: Path) -> dict[str, Any]:
    parameters = f1.Parameters()
    phase_step = 0
    source_pair: tuple[int, int] | None = None
    source_birth_phase = 0
    focus_records: list[dict[str, Any]] = []
    pending: list[Any] = []
    project_calls = 0
    transition_calls = 0

    original_cfg = f1._formal_cfg
    original_step = f1.Simulation.step
    original_project = SubjectVMRuntime.project_epistemic_query
    original_transition = activation_module.prepare_epistemic_readback_transition

    def project_wrapper(self: SubjectVMRuntime, rows: np.ndarray):
        nonlocal project_calls
        project_calls += 1
        batch = original_project(self, rows)
        pending.append(batch)
        return batch

    def transition_wrapper(simulation: Any, **kwargs: Any):
        nonlocal transition_calls
        transition_calls += 1
        before = len(pending)
        transition = original_transition(simulation, **kwargs)
        if len(pending) != before + 1:
            raise RuntimeError("observer did not see exactly one production projection per transition")
        projection = pending.pop(before)
        if source_pair is not None and phase_step + 1 == source_birth_phase + 1:
            positions = [
                index
                for index, row in enumerate(np.asarray(projection.rows, dtype=np.int32).tolist())
                if _pair(simulation, int(row)) == source_pair
            ]
            if len(positions) != 1:
                raise RuntimeError("prospective focus source not uniquely present on next activation")
            index = positions[0]
            query_nonzero = bool(np.any(quantize_thought_token(projection.query_values[index])))
            threshold_requested = bool(projection.requested[index])
            projection_paid = bool(transition.projection_paid[index])
            selected = bool(transition.selection.selected[index]) if transition.selection is not None else False
            focus_records.append({
                "transition_index": len(focus_records),
                "request_value": float(projection.request_values[index]),
                "threshold_requested": threshold_requested,
                "quantized_query_nonzero": query_nonzero,
                "projection_paid": projection_paid,
                "request_visible": bool(threshold_requested and query_nonzero and projection_paid),
                "eligible_copy_count": int(transition.eligible_copy_counts[index]),
                "search_paid": bool(transition.search_paid[index]),
                "selected": selected,
                "read_ingress_paid": bool(transition.read_ingress_paid[index]),
                "exposed": bool(transition.exposed[index]),
            })
        return transition

    def step_wrapper(simulation: Any, *args: Any, **kwargs: Any):
        nonlocal phase_step, source_pair, source_birth_phase
        before = _alive_pairs(simulation)
        result = original_step(simulation, *args, **kwargs)
        phase_step += 1
        after_rows = np.flatnonzero(simulation.entities.alive).astype(np.int32)
        newborn_rows = [int(row) for row in after_rows.tolist() if _pair(simulation, int(row)) not in before]
        if source_pair is None and phase_step <= SEARCH_PHASE_STEPS:
            candidates = [row for row in newborn_rows if _joint(simulation, row)]
            if candidates:
                row = min(candidates, key=lambda item: _pair(simulation, item)[0])
                source_pair = _pair(simulation, row)
                source_birth_phase = phase_step
        if source_pair is not None and phase_step == source_birth_phase + 1:
            if len(focus_records) != 2:
                raise RuntimeError(f"expected exactly two max2 focus transitions, got {len(focus_records)}")
            raise FollowupComplete
        return result

    f1._formal_cfg = composed_cfg
    f1.Simulation.step = step_wrapper
    SubjectVMRuntime.project_epistemic_query = project_wrapper
    activation_module.prepare_epistemic_readback_transition = transition_wrapper
    full_horizon_complete = False
    try:
        try:
            f1._run_arm(seed=int(seed), arm=ARM, output_root=Path(output_root), p=parameters)
            full_horizon_complete = True
        except FollowupComplete:
            pass
    finally:
        f1._formal_cfg = original_cfg
        f1.Simulation.step = original_step
        SubjectVMRuntime.project_epistemic_query = original_project
        activation_module.prepare_epistemic_readback_transition = original_transition
    if pending:
        raise RuntimeError("observer left unmatched projection batches")
    if source_pair is None:
        if phase_step != TOTAL_PHASE_HORIZON or not full_horizon_complete or focus_records:
            raise RuntimeError("source-absent execution did not terminate at fixed192-step horizon")
    else:
        if phase_step != source_birth_phase + 1 or len(focus_records) != 2:
            raise RuntimeError("source-found execution violated exact next-phase followup")
    return {
        "seed": int(seed),
        "phase_step_calls": int(phase_step),
        "full_horizon_complete": bool(full_horizon_complete),
        "source_available": source_pair is not None,
        "source_pair": None if source_pair is None else [int(source_pair[0]), int(source_pair[1])],
        "source_birth_phase_step": int(source_birth_phase),
        "focus_records": focus_records,
        "runtime_request_primary": bool(any(record["request_visible"] for record in focus_records)),
        "project_wrapper_calls": int(project_calls),
        "transition_wrapper_calls": int(transition_calls),
        "source_selection_uses_future_request": False,
        "source_selection_uses_future_hit": False,
        "source_selection_uses_fitness_or_action_success": False,
    }
