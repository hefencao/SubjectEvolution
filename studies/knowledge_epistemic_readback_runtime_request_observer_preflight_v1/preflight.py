"""Mechanical exactness preflight for a study-local runtime-request observer."""
from __future__ import annotations

from contextlib import contextmanager
from copy import deepcopy
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any, Iterator

import numpy as np

import se.runtime.subject_vm_activation as activation_module
from se.knowledge.epistemic_packet import quantize_thought_token
from se.subject_vm.runtime import SubjectVMRuntime
from tests.test_subject_vm_epistemic_readback import _prepare_paired_simulation_readback_fixture

STUDY = Path(__file__).resolve().parent
CLASSIFICATION = "STUDY_LOCAL_RUNTIME_REQUEST_OBSERVER_MECHANICALLY_EXACT_FRESH_PANEL_REVIEW_NEXT"
NEXT_COMPONENT = "REVIEW_POST_86D_NATURAL_EPISTEMIC_READBACK_RUNTIME_REQUEST_PANEL_PREREGISTRATION"


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _equal(a: Any, b: Any) -> bool:
    if isinstance(a, np.ndarray) and isinstance(b, np.ndarray):
        return bool(np.array_equal(a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(_equal(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(_equal(x, y) for x, y in zip(a, b, strict=True))
    return bool(a == b)


def _trace_without_wall(runtime: SubjectVMRuntime) -> dict[str, Any]:
    trace = deepcopy(runtime.last_cognitive_microstep_trace)
    if trace is None:
        raise RuntimeError("controlled fixture did not publish microstep trace")
    trace.pop("wall_seconds", None)
    return trace


@contextmanager
def exact_readback_observer(records: list[dict[str, Any]]) -> Iterator[dict[str, int]]:
    """Capture the one real projection call used by each production transition."""
    original_project = SubjectVMRuntime.project_epistemic_query
    original_transition = activation_module.prepare_epistemic_readback_transition
    pending: list[Any] = []
    counters = {"project_wrapper_calls": 0, "transition_wrapper_calls": 0}

    def project_wrapper(self: SubjectVMRuntime, rows: np.ndarray):
        counters["project_wrapper_calls"] += 1
        batch = original_project(self, rows)
        pending.append(batch)
        return batch

    def transition_wrapper(simulation: Any, **kwargs: Any):
        counters["transition_wrapper_calls"] += 1
        before = len(pending)
        transition = original_transition(simulation, **kwargs)
        if len(pending) != before + 1:
            raise RuntimeError("observer did not see exactly one production projection per transition")
        projection = pending.pop(before)
        query_nonzero = np.asarray(
            [bool(np.any(quantize_thought_token(row))) for row in np.asarray(projection.query_values)],
            dtype=bool,
        )
        requested = np.asarray(projection.requested, dtype=bool)
        projection_paid = np.asarray(transition.projection_paid, dtype=bool)
        request_visible = projection_paid & requested & query_nonzero
        eligible = np.asarray(transition.eligible_copy_counts, dtype=np.int64)
        selection_selected = (
            np.asarray(transition.selection.selected, dtype=bool)
            if transition.selection is not None
            else np.zeros(requested.size, dtype=bool)
        )
        records.append({
            "row_count": int(requested.size),
            "threshold_requested_rows": int(np.count_nonzero(requested)),
            "quantized_query_nonzero_rows": int(np.count_nonzero(query_nonzero)),
            "projection_paid_rows": int(np.count_nonzero(projection_paid)),
            "request_visible_rows": int(np.count_nonzero(request_visible)),
            "eligible_older_content_rows": int(np.count_nonzero(eligible > 0)),
            "search_paid_rows": int(np.count_nonzero(transition.search_paid)),
            "selection_selected_rows": int(np.count_nonzero(selection_selected)),
            "read_ingress_paid_rows": int(np.count_nonzero(transition.read_ingress_paid)),
            "exposed_rows": int(np.count_nonzero(transition.exposed)),
            "focus_request_value": float(projection.request_values[0]),
            "focus_threshold_requested": bool(requested[0]),
            "focus_quantized_query_nonzero": bool(query_nonzero[0]),
            "focus_projection_paid": bool(projection_paid[0]),
            "focus_request_visible": bool(request_visible[0]),
            "focus_eligible_copy_count": int(eligible[0]),
            "focus_search_paid": bool(transition.search_paid[0]),
            "focus_selection_selected": bool(selection_selected[0]),
            "focus_read_ingress_paid": bool(transition.read_ingress_paid[0]),
            "focus_exposed": bool(transition.exposed[0]),
        })
        return transition

    SubjectVMRuntime.project_epistemic_query = project_wrapper
    activation_module.prepare_epistemic_readback_transition = transition_wrapper
    try:
        yield counters
        if pending:
            raise RuntimeError("observer left unmatched projection batches")
    finally:
        SubjectVMRuntime.project_epistemic_query = original_project
        activation_module.prepare_epistemic_readback_transition = original_transition


def build_preflight() -> dict[str, Any]:
    with TemporaryDirectory(prefix="se-v0647-readback-observer-") as td:
        root = Path(td)
        _, baseline, row_a = _prepare_paired_simulation_readback_fixture(root / "baseline", backend="cpu")
        _, observed, row_b = _prepare_paired_simulation_readback_fixture(root / "observed", backend="cpu")
        if row_a != row_b:
            raise RuntimeError("controlled focus row drift")
        baseline_stats = baseline.step()
        records: list[dict[str, Any]] = []
        with exact_readback_observer(records) as counters:
            observed_stats = observed.step()
        baseline_snapshot = baseline.subject_vm.snapshot_state()
        observed_snapshot = observed.subject_vm.snapshot_state()
        stats_fields = (
            "subject_vm_epistemic_readback_projection_cost_units",
            "subject_vm_epistemic_readback_search_cost_units",
            "subject_vm_epistemic_readback_read_cost_units",
            "subject_vm_epistemic_readback_ingress_cost_units",
            "subject_vm_epistemic_readback_physical_cost_units",
            "subject_vm_epistemic_readback_physical_energy",
        )
        mechanical = {
            "transition_count_exact": len(records) == 2,
            "project_wrapper_call_count_exact": counters["project_wrapper_calls"] == 2,
            "transition_wrapper_call_count_exact": counters["transition_wrapper_calls"] == 2,
            "production_accounting_projection_calls_exact": observed.subject_vm.epistemic_readback_accounting.projection_calls == baseline.subject_vm.epistemic_readback_accounting.projection_calls == 2,
            "subject_vm_snapshot_exact": _equal(baseline_snapshot, observed_snapshot),
            "entity_energy_exact": bool(np.array_equal(baseline.entities.energy, observed.entities.energy)),
            "published_trace_sans_wall_exact": _equal(_trace_without_wall(baseline.subject_vm), _trace_without_wall(observed.subject_vm)),
            "readback_stats_exact": all(getattr(baseline_stats, name) == getattr(observed_stats, name) for name in stats_fields),
            "first_transition_request_visible": records[0]["focus_request_visible"] is True,
            "first_transition_exposed": records[0]["focus_exposed"] is True,
            "second_transition_request_visible": records[1]["focus_request_visible"] is True,
            "second_transition_has_older_content": records[1]["focus_eligible_copy_count"] == 1,
            "second_transition_search_paid": records[1]["focus_search_paid"] is True,
            "second_transition_not_selected_after_same_chain_exclusion": records[1]["focus_selection_selected"] is False,
            "second_transition_not_exposed": records[1]["focus_exposed"] is False,
            "request_hit_layers_distinguishable": records[1]["focus_request_visible"] and not records[1]["focus_exposed"],
            "request_value_crosses_frozen_threshold": records[0]["focus_request_value"] >= 0.5 and records[1]["focus_request_value"] >= 0.5,
        }
        result = {
            "schema": "se-natural-epistemic-readback-runtime-request-observer-preflight-v1",
            "mechanical_contract_passed": sum(bool(v) for v in mechanical.values()),
            "mechanical_contract_total": len(mechanical),
            "mechanical_contracts": mechanical,
            "observer_records": records,
            "baseline_accounting": asdict(baseline.subject_vm.epistemic_readback_accounting),
            "observed_accounting": asdict(observed.subject_vm.epistemic_readback_accounting),
            "controlled_simulation_step_calls": 2,
            "fresh_scientific_runs": 0,
            "shared_runtime_change": False,
            "observer_shared_runtime_state": False,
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
    (STUDY / "preflight.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in ("mechanical_contract_passed", "mechanical_contract_total", "classification", "next_component", "canonical_sha256")}, indent=2))


if __name__ == "__main__":
    main()
