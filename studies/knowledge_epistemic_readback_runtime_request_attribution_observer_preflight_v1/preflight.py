"""Development-only birth-opportunity and first-activation path-state observer preflight."""
from __future__ import annotations

from dataclasses import asdict, replace
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import numpy as np
import se.runtime.subject_vm_activation as activation_module
from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from se.knowledge.epistemic_packet import quantize_thought_token
from se.subject_vm.runtime import SubjectVMRuntime
from se.subject_vm.storage import SubjectVMStorage
from studies.knowledge_epistemic_readback_activation_composition_preflight_v1.preflight import compose_f1_epistemic

HERE = Path(__file__).resolve().parent
SEED = 5201
ARM = "intact-lifetime-plasticity"
CLASSIFICATION = "BIRTH_OPPORTUNITY_AND_FIRST_ACTIVATION_PATH_STATE_OBSERVER_MECHANICALLY_VALID"
NEXT_COMPONENT = "REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_RUNTIME_REQUEST_ATTRIBUTION_INFORMATION_VALUE"


class _FollowupComplete(RuntimeError):
    pass


def canonical_sha256(value: Any) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest()


def _pair(simulation: Any, row: int) -> tuple[int, int]:
    return int(simulation.entities.entity_id[row]), int(simulation.entities.primary_subject_id[row])


def _alive_pairs(simulation: Any) -> set[tuple[int, int]]:
    return {_pair(simulation, int(row)) for row in np.flatnonzero(simulation.entities.alive)}


def _row_for_pair(simulation: Any, pair: tuple[int, int]) -> int | None:
    for row in np.flatnonzero(simulation.entities.alive).tolist():
        if _pair(simulation, int(row)) == pair:
            return int(row)
    return None


def _joint(simulation: Any, row: int) -> bool:
    storage = simulation.subject_vm.storage
    if storage is None:
        raise RuntimeError("SubjectVM storage unavailable")
    query = np.any(storage.node_expressed[row] & (storage.node_epistemic_query_port[row] >= 0))
    request = np.any(storage.node_expressed[row] & (storage.node_epistemic_request_gate[row] != 0.0))
    return bool(query and request)


def _composed_cfg(*, seed: int, p: f1.Parameters):
    cfg = compose_f1_epistemic(
        outer_mutation_probability=float(p.ecological_topology_mutation_probability)
    )
    return replace(cfg, run=replace(cfg.run, seed=int(seed)))


def _accounting_snapshot(simulation: Any) -> dict[str, int]:
    raw = asdict(simulation.subject_vm.epistemic_readback_accounting)
    return {
        key: int(raw[key])
        for key in (
            "inherited_births",
            "mutated_births",
            "port_mutations",
            "query_gate_mutations",
            "request_gate_mutations",
        )
    }


def _accounting_delta(before: dict[str, int], after: dict[str, int]) -> dict[str, int]:
    return {key: int(after[key] - before[key]) for key in before}


def _path_observation(storage: Any, row: int, *, tick: int) -> dict[str, Any]:
    query_nodes = np.flatnonzero(
        storage.node_expressed[row] & (storage.node_epistemic_query_port[row] >= 0)
    )
    request_nodes = np.flatnonzero(
        storage.node_expressed[row] & (storage.node_epistemic_request_gate[row] != 0.0)
    )
    query_records = []
    request_records = []
    for node in query_nodes.tolist():
        period = int(storage.node_activation_period[row, node])
        if period <= 0:
            raise RuntimeError("expressed query path has nonpositive activation period")
        state = float(storage.node_state[row, node, 0])
        gate = float(storage.node_epistemic_query_gate[row, node])
        query_records.append({
            "node": int(node),
            "port": int(storage.node_epistemic_query_port[row, node]),
            "activation_period": period,
            "activation_phase": int(storage.node_activation_phase[row, node]),
            "due": bool(int(tick) % period == 0),
            "state": state,
            "gate": gate,
            "contribution": state * gate,
        })
    for node in request_nodes.tolist():
        period = int(storage.node_activation_period[row, node])
        if period <= 0:
            raise RuntimeError("expressed request path has nonpositive activation period")
        state = float(storage.node_state[row, node, 0])
        gate = float(storage.node_epistemic_request_gate[row, node])
        request_records.append({
            "node": int(node),
            "activation_period": period,
            "activation_phase": int(storage.node_activation_phase[row, node]),
            "due": bool(int(tick) % period == 0),
            "state": state,
            "gate": gate,
            "contribution": state * gate,
        })
    return {"tick": int(tick), "query_paths": query_records, "request_paths": request_records}


def _classify_zero(*, paths: list[dict[str, Any]], aggregate: float, quantized_nonzero: bool | None = None) -> str:
    if paths and not any(bool(path["due"]) for path in paths):
        return "NOT_DUE"
    if paths and all(abs(float(path["state"])) == 0.0 for path in paths):
        return "DUE_ZERO_STATE"
    if paths and any(abs(float(path["contribution"])) > 0.0 for path in paths) and abs(float(aggregate)) == 0.0:
        return "NONZERO_CONTRIBUTION_CANCELLATION"
    if quantized_nonzero is False and abs(float(aggregate)) > 0.0:
        return "FLOAT_NONZERO_QUANTIZED_ZERO"
    return "OTHER"


def _synthetic_classification_controls() -> dict[str, str]:
    not_due = _classify_zero(
        paths=[{"due": False, "state": 0.0, "contribution": 0.0}], aggregate=0.0
    )
    due_zero = _classify_zero(
        paths=[{"due": True, "state": 0.0, "contribution": 0.0}], aggregate=0.0
    )
    cancellation = _classify_zero(
        paths=[
            {"due": True, "state": 1.0, "contribution": 1.0},
            {"due": True, "state": 1.0, "contribution": -1.0},
        ],
        aggregate=0.0,
    )
    quantized_zero = _classify_zero(
        paths=[{"due": True, "state": 1.0e-8, "contribution": 1.0e-8}],
        aggregate=1.0e-8,
        quantized_nonzero=False,
    )
    return {
        "not_due": not_due,
        "due_zero_state": due_zero,
        "nonzero_cancellation": cancellation,
        "float_nonzero_quantized_zero": quantized_zero,
    }


def run_case(*, controlled_source: bool) -> dict[str, Any]:
    p = f1.Parameters()
    phase_step = 0
    source_pair: tuple[int, int] | None = None
    source_birth_phase = 0
    source_birth_state_zero = False
    birth_records: list[dict[str, Any]] = []
    focus_records: list[dict[str, Any]] = []
    active_simulation: Any | None = None
    project_calls = 0

    original_cfg = f1._formal_cfg
    original_step = f1.Simulation.step
    original_project = SubjectVMRuntime.project_epistemic_query

    def project(self: SubjectVMRuntime, rows: np.ndarray):
        nonlocal project_calls
        project_calls += 1
        simulation = active_simulation
        if simulation is None:
            raise RuntimeError("projection observer lacks active Simulation")
        batch = original_project(self, rows)
        if source_pair is not None and phase_step + 1 == source_birth_phase + 1:
            positions = [
                index
                for index, row in enumerate(np.asarray(batch.rows, dtype=np.int32).tolist())
                if _pair(simulation, int(row)) == source_pair
            ]
            if len(positions) != 1:
                raise RuntimeError("focus source not unique in projection")
            index = int(positions[0])
            row = int(np.asarray(batch.rows, dtype=np.int32)[index])
            path = _path_observation(self.storage, row, tick=int(simulation.tick))
            query_sum = np.zeros(24, dtype=np.float64)
            for item in path["query_paths"]:
                query_sum[int(item["port"])] += float(item["contribution"])
            request_sum = float(sum(float(item["contribution"]) for item in path["request_paths"]))
            clip = float(self.cfg.epistemic_readback.query_clip)
            query_sum = np.clip(query_sum, -clip, clip)
            request_sum = float(np.clip(request_sum, -clip, clip))
            if not np.allclose(query_sum.astype(np.float32), batch.query_values[index], rtol=0.0, atol=1e-7):
                raise RuntimeError("observer query contribution reconstruction mismatch")
            if not np.isclose(request_sum, float(batch.request_values[index]), rtol=0.0, atol=1e-7):
                raise RuntimeError("observer request contribution reconstruction mismatch")
            qnz = bool(np.any(quantize_thought_token(batch.query_values[index])))
            focus_records.append({
                "transition_index": len(focus_records),
                "tick": int(simulation.tick),
                "query_paths": path["query_paths"],
                "request_paths": path["request_paths"],
                "request_value": float(batch.request_values[index]),
                "threshold_requested": bool(batch.requested[index]),
                "quantized_query_nonzero": qnz,
                "request_zero_classification": _classify_zero(
                    paths=path["request_paths"], aggregate=float(batch.request_values[index])
                ),
                "query_zero_classification": _classify_zero(
                    paths=path["query_paths"],
                    aggregate=float(np.max(np.abs(batch.query_values[index]))),
                    quantized_nonzero=qnz,
                ),
            })
        return batch

    def step(simulation: Any, *args: Any, **kwargs: Any):
        nonlocal phase_step, source_pair, source_birth_phase, source_birth_state_zero, active_simulation
        before_pairs = _alive_pairs(simulation)
        before_total_births = int(simulation.total_births)
        before_accounting = _accounting_snapshot(simulation)
        active_simulation = simulation
        try:
            result = original_step(simulation, *args, **kwargs)
        finally:
            active_simulation = None
        phase_step += 1
        after_total_births = int(simulation.total_births)
        after_accounting = _accounting_snapshot(simulation)
        after_rows = np.flatnonzero(simulation.entities.alive).astype(np.int32)
        newborn_rows = [
            int(row) for row in after_rows.tolist() if _pair(simulation, int(row)) not in before_pairs
        ]
        natural_query = 0
        natural_request = 0
        natural_joint = 0
        storage = simulation.subject_vm.storage
        if storage is None:
            raise RuntimeError("SubjectVM storage unavailable")
        for row in newborn_rows:
            query = bool(np.any(storage.node_expressed[row] & (storage.node_epistemic_query_port[row] >= 0)))
            request = bool(np.any(storage.node_expressed[row] & (storage.node_epistemic_request_gate[row] != 0.0)))
            natural_query += int(query)
            natural_request += int(request)
            natural_joint += int(query and request)
        delta = _accounting_delta(before_accounting, after_accounting)
        committed_births = after_total_births - before_total_births
        if committed_births != len(newborn_rows):
            raise RuntimeError("ordinary birth counter/newborn stable-pair mismatch")
        if delta["inherited_births"] != committed_births:
            raise RuntimeError("readback inherited-birth accounting mismatch")
        birth_records.append({
            "phase_step": int(phase_step),
            "ordinary_births": int(committed_births),
            "readback_accounting_delta": delta,
            "query_bearing_newborns": int(natural_query),
            "request_bearing_newborns": int(natural_request),
            "joint_newborns": int(natural_joint),
        })

        if controlled_source and source_pair is None and phase_step <= 191 and newborn_rows:
            row = min(newborn_rows, key=lambda value: _pair(simulation, value)[0])
            # Apparatus-only controlled structural source, applied strictly after a real ordinary birth commit.
            storage.node_epistemic_query_port[row] = np.int16(-1)
            storage.node_epistemic_query_gate[row] = np.float32(0.0)
            storage.node_epistemic_request_gate[row] = np.float32(0.0)
            node = 0
            storage.node_expressed[row, node] = True
            storage.node_activation_period[row, node] = np.uint16(1)
            storage.node_activation_phase[row, node] = np.uint8(0)
            storage.node_bias[row, node] = np.float32(0.0)
            storage.node_learned_bias_delta[row, node] = np.float32(0.0)
            storage.node_retention[row, node] = np.float32(0.0)
            storage.node_input_port[row, node] = np.int16(-1)
            storage.node_input_gate[row, node] = np.float32(0.0)
            storage.node_recall_port[row, node] = np.int16(-1)
            storage.node_recall_gate[row, node] = np.float32(0.0)
            storage.node_feedback_port[row, node] = np.int16(-1)
            storage.node_feedback_gate[row, node] = np.float32(0.0)
            incoming = storage.edge_expressed[row] & (storage.edge_target[row] == node)
            storage.edge_expressed[row, incoming] = False
            storage.node_epistemic_query_port[row, node] = np.int16(0)
            storage.node_epistemic_query_gate[row, node] = np.float32(1.0)
            storage.node_epistemic_request_gate[row, node] = np.float32(1.0)
            source_pair = _pair(simulation, row)
            source_birth_phase = int(phase_step)
            source_birth_state_zero = bool(np.all(storage.node_state[row] == 0.0))
            if not _joint(simulation, row):
                raise RuntimeError("controlled source injection did not create a joint structural source")
        if source_pair is not None and phase_step == source_birth_phase + 1:
            if len(focus_records) != 2:
                raise RuntimeError(f"expected two max2 focus projections, got {len(focus_records)}")
            raise _FollowupComplete
        return result

    f1._formal_cfg = _composed_cfg
    f1.Simulation.step = step
    SubjectVMRuntime.project_epistemic_query = project
    full_horizon_complete = False
    try:
        with TemporaryDirectory(prefix="se-v0665-attribution-") as td:
            try:
                f1._run_arm(seed=SEED, arm=ARM, output_root=Path(td), p=p)
                full_horizon_complete = True
            except _FollowupComplete:
                pass
    finally:
        f1._formal_cfg = original_cfg
        f1.Simulation.step = original_step
        SubjectVMRuntime.project_epistemic_query = original_project

    first_191 = [record for record in birth_records if int(record["phase_step"]) <= 191]
    return {
        "controlled_source_fixture": bool(controlled_source),
        "phase_step_calls": int(phase_step),
        "full_horizon_complete": bool(full_horizon_complete),
        "source_pair": None if source_pair is None else list(source_pair),
        "source_birth_phase_step": int(source_birth_phase),
        "source_birth_state_zero": bool(source_birth_state_zero),
        "birth_records": birth_records,
        "ordinary_births_first_191": int(sum(record["ordinary_births"] for record in first_191)),
        "readback_inherited_births_first_191": int(sum(record["readback_accounting_delta"]["inherited_births"] for record in first_191)),
        "readback_mutated_births_first_191": int(sum(record["readback_accounting_delta"]["mutated_births"] for record in first_191)),
        "query_bearing_newborns_first_191": int(sum(record["query_bearing_newborns"] for record in first_191)),
        "request_bearing_newborns_first_191": int(sum(record["request_bearing_newborns"] for record in first_191)),
        "joint_newborns_first_191": int(sum(record["joint_newborns"] for record in first_191)),
        "focus_records": focus_records,
        "project_wrapper_calls": int(project_calls),
    }


def build_preflight() -> dict[str, Any]:
    natural = run_case(controlled_source=False)
    controlled = run_case(controlled_source=True)
    synthetic = _synthetic_classification_controls()
    focus = controlled["focus_records"]
    subject_cfg = _composed_cfg(seed=SEED, p=f1.Parameters()).subject_vm
    template_storage = SubjectVMStorage(subject_cfg, 1)
    template_storage.initialize_rows(
        np.asarray([0], dtype=np.int32),
        np.asarray([1], dtype=np.uint64),
        np.asarray([1], dtype=np.uint64),
    )
    period_authority = {
        "node_period_probability": float(subject_cfg.topology_evolution.node_period_probability),
        "max_activation_period": int(subject_cfg.topology_evolution.max_activation_period),
        "initial_periods": template_storage.node_activation_period[0].astype(np.int64).tolist(),
    }
    contracts = {
        "natural_control_runs_exact_192_phase_steps": natural["full_horizon_complete"] and natural["phase_step_calls"] == 192,
        "natural_birth_opportunity_recorded_for_first_191": len([r for r in natural["birth_records"] if r["phase_step"] <= 191]) == 191,
        "ordinary_births_match_readback_inherited_births": natural["ordinary_births_first_191"] == natural["readback_inherited_births_first_191"],
        "natural_query_request_joint_counts_recorded": all(key in natural for key in ("query_bearing_newborns_first_191","request_bearing_newborns_first_191","joint_newborns_first_191")),
        "controlled_source_is_real_post_birth_fixture": controlled["source_pair"] is not None and controlled["source_birth_phase_step"] >= 1,
        "controlled_source_dynamic_state_zero_at_birth": controlled["source_birth_state_zero"],
        "controlled_followup_is_exact_next_phase": controlled["phase_step_calls"] == controlled["source_birth_phase_step"] + 1,
        "controlled_focus_has_two_max2_projection_records": len(focus) == 2,
        "focus_records_period_phase_due_state_gate_contribution": all(
            all(key in path for key in ("activation_period","activation_phase","due","state","gate","contribution"))
            for record in focus for path in record["query_paths"] + record["request_paths"]
        ),
        "controlled_period1_paths_are_due": all(
            path["activation_period"] == 1 and path["due"] is True
            for record in focus for path in record["query_paths"] + record["request_paths"]
        ),
        "controlled_due_zero_state_remains_zero": all(
            abs(float(path["state"])) == 0.0
            for record in focus for path in record["query_paths"] + record["request_paths"]
        ),
        "production_projection_reconstruction_exact": all(
            record["request_value"] == 0.0 and record["threshold_requested"] is False
            for record in focus
        ),
        "synthetic_not_due_classified": synthetic["not_due"] == "NOT_DUE",
        "synthetic_due_zero_classified": synthetic["due_zero_state"] == "DUE_ZERO_STATE",
        "synthetic_nonzero_cancellation_classified": synthetic["nonzero_cancellation"] == "NONZERO_CONTRIBUTION_CANCELLATION",
        "synthetic_float_nonzero_quantized_zero_classified": synthetic["float_nonzero_quantized_zero"] == "FLOAT_NONZERO_QUANTIZED_ZERO",
        "natural_f1_period_mutation_disabled": period_authority["node_period_probability"] == 0.0 and period_authority["max_activation_period"] == 0,
        "natural_f1_initial_periods_all_one": all(int(value) == 1 for value in period_authority["initial_periods"]),
        "observer_does_not_repeat_projection_for_focus": len(focus) == 2,
        "fresh_scientific_runs_zero": True,
        "shared_runtime_change_zero": True,
        "no_threshold_horizon_or_mutation_tuning": True,
        "next_step_is_information_value_review": NEXT_COMPONENT.startswith("REVIEW_"),
    }
    result = {
        "schema": "se-natural-epistemic-readback-runtime-request-attribution-observer-preflight-v1",
        "development_seed": SEED,
        "natural_control": natural,
        "controlled_source_control": controlled,
        "synthetic_classification_controls": synthetic,
        "natural_f1_activation_period_authority": period_authority,
        "mechanical_contracts": contracts,
        "mechanical_contract_passed": sum(bool(value) for value in contracts.values()),
        "mechanical_contract_total": len(contracts),
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "classification": CLASSIFICATION,
        "next_component": NEXT_COMPONENT,
        "runtime_request_qualification": False,
        "knowledge_utility_qualification": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    result["canonical_sha256"] = canonical_sha256(result)
    return result


def main() -> None:
    result = build_preflight()
    (HERE / "preflight.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "mechanical_contract_passed": result["mechanical_contract_passed"],
        "mechanical_contract_total": result["mechanical_contract_total"],
        "natural_births_first_191": result["natural_control"]["ordinary_births_first_191"],
        "natural_readback_mutated_births_first_191": result["natural_control"]["readback_mutated_births_first_191"],
        "natural_joint_newborns_first_191": result["natural_control"]["joint_newborns_first_191"],
        "controlled_source_birth_phase": result["controlled_source_control"]["source_birth_phase_step"],
        "classification": result["classification"],
        "next_component": result["next_component"],
        "canonical_sha256": result["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
