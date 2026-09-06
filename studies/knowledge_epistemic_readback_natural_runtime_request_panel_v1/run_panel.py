from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import numpy as np
import se.runtime.subject_vm_activation as activation_module
from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from se.knowledge.epistemic_packet import quantize_thought_token
from se.subject_vm.runtime import SubjectVMRuntime
from studies.knowledge_epistemic_readback_activation_composition_preflight_v1.preflight import compose_f1_epistemic
from studies.knowledge_epistemic_readback_natural_runtime_request_panel_v1.contract import (
    MAX_WORKERS,
    PANEL_SEEDS,
    RAW_EXECUTION_SCHEMA,
    RAW_SOURCE_SCHEMA,
    RESULT_ROOT,
    SEARCH_PHASE_STEPS,
    TARGET_PATH,
    canonical_sha256,
    file_sha256,
    verify_target,
)

ARM = "intact-lifetime-plasticity"


class _FollowupComplete(RuntimeError):
    pass


def _write_json(path: Path, value: dict[str, Any]) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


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


def _composed_cfg(seed: int, parameters: f1.Parameters):
    cfg = compose_f1_epistemic(
        outer_mutation_probability=float(parameters.ecological_topology_mutation_probability)
    )
    return replace(cfg, run=replace(cfg.run, seed=int(seed)))


def execute_seed(seed: int, panel: str, output_root: Path) -> dict[str, Any]:
    if panel not in PANEL_SEEDS or seed not in PANEL_SEEDS[panel]:
        raise ValueError("seed/panel outside frozen651xxx target")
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
            request_visible = bool(threshold_requested and query_nonzero and projection_paid)
            selected = bool(transition.selection.selected[index]) if transition.selection is not None else False
            focus_records.append({
                "transition_index": len(focus_records),
                "request_value": float(projection.request_values[index]),
                "threshold_requested": threshold_requested,
                "quantized_query_nonzero": query_nonzero,
                "projection_paid": projection_paid,
                "request_visible": request_visible,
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
        newborn_rows = [
            int(row) for row in after_rows.tolist() if _pair(simulation, int(row)) not in before
        ]
        if source_pair is None and phase_step <= SEARCH_PHASE_STEPS:
            candidates = [row for row in newborn_rows if _joint(simulation, row)]
            if candidates:
                row = min(candidates, key=lambda item: _pair(simulation, item)[0])
                source_pair = _pair(simulation, row)
                source_birth_phase = phase_step
        if source_pair is not None and phase_step == source_birth_phase + 1:
            if len(focus_records) != 2:
                raise RuntimeError(f"expected exactly two max2 focus transitions, got {len(focus_records)}")
            raise _FollowupComplete
        return result

    f1._formal_cfg = _composed_cfg
    f1.Simulation.step = step_wrapper
    SubjectVMRuntime.project_epistemic_query = project_wrapper
    activation_module.prepare_epistemic_readback_transition = transition_wrapper
    full_horizon_complete = False
    try:
        try:
            f1._run_arm(seed=int(seed), arm=ARM, output_root=output_root, p=parameters)
            full_horizon_complete = True
        except _FollowupComplete:
            pass
    finally:
        f1._formal_cfg = original_cfg
        f1.Simulation.step = original_step
        SubjectVMRuntime.project_epistemic_query = original_project
        activation_module.prepare_epistemic_readback_transition = original_transition
    if pending:
        raise RuntimeError("observer left unmatched projection batches")
    if source_pair is None:
        if phase_step != 192 or not full_horizon_complete or focus_records:
            raise RuntimeError("source-absent execution did not terminate at fixed192-step horizon")
    else:
        if phase_step != source_birth_phase + 1 or len(focus_records) != 2:
            raise RuntimeError("source-found execution violated exact next-phase followup")
    primary = bool(any(record["request_visible"] for record in focus_records))
    payload = {
        "schema": RAW_SOURCE_SCHEMA,
        "panel": panel,
        "seed": int(seed),
        "arm": ARM,
        "phase_step_calls": int(phase_step),
        "full_horizon_complete": bool(full_horizon_complete),
        "source_available": source_pair is not None,
        "source_entity_id": 0 if source_pair is None else int(source_pair[0]),
        "source_subject_id": 0 if source_pair is None else int(source_pair[1]),
        "source_birth_phase_step": int(source_birth_phase),
        "focus_records": focus_records,
        "runtime_request_primary": primary,
        "threshold_requested_any": bool(any(record["threshold_requested"] for record in focus_records)),
        "quantized_query_nonzero_any": bool(any(record["quantized_query_nonzero"] for record in focus_records)),
        "projection_paid_any": bool(any(record["projection_paid"] for record in focus_records)),
        "older_content_opportunity_any": bool(any(record["eligible_copy_count"] > 0 for record in focus_records)),
        "selection_any": bool(any(record["selected"] for record in focus_records)),
        "exposure_any": bool(any(record["exposed"] for record in focus_records)),
        "project_wrapper_calls": int(project_calls),
        "transition_wrapper_calls": int(transition_calls),
        "source_selection_uses_future_request": False,
        "source_selection_uses_future_hit": False,
        "source_selection_uses_fitness_or_action_success": False,
        "controlled_fixture_used": False,
        "formal_assessment_performed": False,
    }
    payload["canonical_sha256"] = canonical_sha256(payload)
    return payload


def _execute_one(args: tuple[int, str, str]) -> dict[str, Any]:
    seed, panel, partial_path = args
    partial = Path(partial_path)
    partial.mkdir(parents=False, exist_ok=False)
    raw = execute_seed(seed, panel, partial / "f1")
    _write_json(partial / "raw.json", raw)
    manifest = {
        "panel": panel,
        "seed": int(seed),
        "raw_sha256": file_sha256(partial / "raw.json"),
        "raw_canonical_sha256": raw["canonical_sha256"],
    }
    _write_json(partial / "manifest.json", manifest)
    return manifest


def run_panel(*, max_workers: int) -> dict[str, Any]:
    verification = verify_target(TARGET_PATH, require_result_root_absent=True)
    target = json.loads(TARGET_PATH.read_text(encoding="utf-8"))
    if RESULT_ROOT.exists():
        raise RuntimeError("single-use result root already exists; resume/rerun/overwrite forbidden")
    RESULT_ROOT.mkdir(parents=True, exist_ok=False)
    jobs: list[tuple[int, str, str]] = []
    for panel, seeds in PANEL_SEEDS.items():
        for seed in seeds:
            partial = RESULT_ROOT / f"_partial_{panel}_{seed}"
            jobs.append((int(seed), panel, str(partial)))
    manifests: dict[tuple[str, int], dict[str, Any]] = {}
    failures: list[dict[str, Any]] = []
    try:
        with ProcessPoolExecutor(max_workers=int(max_workers)) as executor:
            future_map = {executor.submit(_execute_one, job): job for job in jobs}
            for future in as_completed(future_map):
                seed, panel, partial_path = future_map[future]
                try:
                    manifest = future.result()
                    final = RESULT_ROOT / f"source_{panel}_{seed}"
                    os.replace(Path(partial_path), final)
                    manifests[(panel, seed)] = manifest
                except BaseException as exc:
                    failures.append({"panel": panel, "seed": int(seed), "error": repr(exc)})
        if failures:
            _write_json(RESULT_ROOT / "failures.json", {"failures": failures})
            raise RuntimeError(f"fresh execution failed for {len(failures)} sources; rerun forbidden")
        ordered = [manifests[(panel, int(seed))] for panel, seeds in PANEL_SEEDS.items() for seed in seeds]
        execution = {
            "schema": RAW_EXECUTION_SCHEMA,
            "target_sha256": target["canonical_sha256"],
            "source_count": len(ordered),
            "final_count": len(ordered),
            "partial_count": len(list(RESULT_ROOT.glob("_partial_*"))),
            "max_workers": int(max_workers),
            "single_cli_invocation": True,
            "scientific_assessment_performed": False,
            "automatic_resume_rerun_overwrite": False,
            "target_verification": verification,
            "sources": ordered,
        }
        execution["canonical_sha256"] = canonical_sha256(execution)
        _write_json(RESULT_ROOT / "execution.json", execution)
        return execution
    except BaseException:
        raise


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-panel", action="store_true")
    parser.add_argument("--max-workers", type=int, default=MAX_WORKERS)
    args = parser.parse_args()
    if not args.run_panel:
        raise SystemExit("fresh runner requires explicit --run-panel")
    if not 1 <= int(args.max_workers) <= MAX_WORKERS:
        raise SystemExit(f"--max-workers must be within1..{MAX_WORKERS}")
    result = run_panel(max_workers=int(args.max_workers))
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
