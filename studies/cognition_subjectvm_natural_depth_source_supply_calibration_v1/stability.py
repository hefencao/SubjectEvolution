from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm.config import SUBJECT_VM_FEEDBACK_ACTION_WIDTH, SUBJECT_VM_FEEDBACK_EVENT_WIDTH
from studies.cognition_subjectvm_natural_depth_source_supply_calibration_v1 import calibrate as base
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

HERE = Path(__file__).resolve().parent
OUT = HERE / "stability.json"


def _masks(runtime, rows: np.ndarray) -> dict[str, np.ndarray]:
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("storage required")
    node = np.asarray(storage.node_expressed[rows], dtype=bool)
    edge = np.asarray(storage.edge_expressed[rows], dtype=bool)
    input_active = node & (np.asarray(storage.node_input_port[rows]) >= 0) & (np.abs(np.asarray(storage.node_input_gate[rows], dtype=np.float64)) > 1e-8)
    trace_active = node & (np.asarray(storage.node_trace_port[rows]) >= 0) & (np.abs(np.asarray(storage.node_trace_gate[rows], dtype=np.float64)) > 1e-8)
    output_active = node & (np.asarray(storage.node_output_port[rows]) >= 0) & (np.abs(np.asarray(storage.node_output_gate[rows], dtype=np.float64)) > 1e-8)
    feedback_port = np.asarray(storage.node_feedback_port[rows], dtype=np.int16)
    feedback_gate = np.asarray(storage.node_feedback_gate[rows], dtype=np.float64)
    fact_feedback = np.any(
        node
        & (feedback_port >= SUBJECT_VM_FEEDBACK_ACTION_WIDTH)
        & (feedback_port < SUBJECT_VM_FEEDBACK_EVENT_WIDTH)
        & (np.abs(feedback_gate) > 1e-8),
        axis=1,
    )
    node_eligibility = np.any(
        node
        & ((np.asarray(storage.node_plasticity_flags[rows]) & 1) != 0)
        & (np.abs(np.asarray(storage.node_eligibility_gate[rows], dtype=np.float64)) > 1e-8),
        axis=1,
    )
    edge_eligibility = np.any(
        edge
        & ((np.asarray(storage.plasticity_flags[rows]) & 1) != 0)
        & (np.abs(np.asarray(storage.edge_eligibility_gate[rows], dtype=np.float64)) > 1e-8),
        axis=1,
    )
    io = np.any(input_active, axis=1) & np.any(trace_active, axis=1) & np.any(output_active, axis=1)
    ready = fact_feedback & (node_eligibility | edge_eligibility)
    return {
        "node": np.any(node, axis=1),
        "generic_io": io,
        "learning_ready": ready,
        "integrated": io & ready,
    }


def _row_exact(storage, parents: np.ndarray, children: np.ndarray) -> np.ndarray:
    exact = np.ones(parents.size, dtype=bool)
    for name in storage.structural_array_names():
        a = np.asarray(getattr(storage, name)[parents])
        b = np.asarray(getattr(storage, name)[children])
        if a.ndim == 1:
            same = a == b
        else:
            same = np.all(a == b, axis=tuple(range(1, a.ndim)))
        exact &= same
    return exact


def _transition(parent: dict[str, np.ndarray], child: dict[str, np.ndarray], exact: np.ndarray) -> dict[str, Any]:
    out: dict[str, Any] = {
        "structural_exact": int(np.count_nonzero(exact)),
        "structural_changed": int(exact.size - np.count_nonzero(exact)),
    }
    for name in parent:
        p = parent[name]
        c = child[name]
        out[name] = {
            "parent_positive": int(np.count_nonzero(p)),
            "child_positive": int(np.count_nonzero(c)),
            "retained": int(np.count_nonzero(p & c)),
            "lost": int(np.count_nonzero(p & ~c)),
            "gained": int(np.count_nonzero(~p & c)),
        }
    return out


def _run_arm(name: str, ps: tuple[float, float, float]) -> dict[str, Any]:
    cfg = base._cfg(*ps)
    runtime, parent_rows, entity_ids, subject_ids = base._runtime(cfg)
    child_rows = np.arange(base.LINEAGES, base.LINEAGES * 2, dtype=np.int32)
    transitions = []
    for generation in range(1, base.MAX_DEPTH + 1):
        parent_masks = _masks(runtime, parent_rows)
        child_entities = np.arange(
            base.ENTITY_BASE + generation * base.LINEAGES,
            base.ENTITY_BASE + (generation + 1) * base.LINEAGES,
            dtype=np.uint64,
        )
        child_subjects = np.arange(
            base.SUBJECT_BASE + generation * base.LINEAGES,
            base.SUBJECT_BASE + (generation + 1) * base.LINEAGES,
            dtype=np.uint64,
        )
        entity_ids[child_rows] = child_entities
        subject_ids[child_rows] = child_subjects
        runtime.inherit_births(parent_rows, child_rows, entity_ids, subject_ids)
        child_masks = _masks(runtime, child_rows)
        exact = _row_exact(runtime.storage, parent_rows, child_rows)
        transitions.append({
            "from_generation": generation - 1,
            "to_generation": generation,
            **_transition(parent_masks, child_masks, exact),
        })
        runtime.release_deaths(parent_rows, entity_ids, subject_ids)
        entity_ids[parent_rows] = 0
        subject_ids[parent_rows] = 0
        parent_rows, child_rows = child_rows, parent_rows
    aggregate = {}
    for metric in ("generic_io", "learning_ready", "integrated"):
        parent_positive = sum(t[metric]["parent_positive"] for t in transitions)
        retained = sum(t[metric]["retained"] for t in transitions)
        lost = sum(t[metric]["lost"] for t in transitions)
        gained = sum(t[metric]["gained"] for t in transitions)
        aggregate[metric] = {
            "parent_positive_opportunities": parent_positive,
            "retained": retained,
            "lost": lost,
            "gained": gained,
            "retention_fraction": None if parent_positive == 0 else retained / parent_positive,
        }
    changed = sum(t["structural_changed"] for t in transitions)
    total = base.LINEAGES * base.MAX_DEPTH
    return {
        "arm": name,
        "outer_mutation_probabilities": {"topology": ps[0], "feedback_ingress": ps[1], "feedback_plasticity": ps[2]},
        "transitions": transitions,
        "aggregate_retention": aggregate,
        "structural_changed_births": changed,
        "structural_change_fraction": changed / total,
    }


def build_stability() -> dict[str, Any]:
    arms = [_run_arm(name, ps) for name, ps in base.ARMS.items()]
    out = {
        "schema": "se-subjectvm-natural-depth-source-supply-stability-v1",
        "status": "EXISTING_ARM_RETENTION_DIAGNOSTIC_COMPLETE",
        "lineages_per_arm": base.LINEAGES,
        "max_depth": base.MAX_DEPTH,
        "arms": arms,
        "simulation_runs": 0,
        "world_steps": 0,
        "new_arms_added": False,
        "claim_boundary": "Branch-local retention diagnostic over the same fixed arms and identity geometry. It measures heritable persistence/churn of task-neutral structural categories; it does not promote any rate.",
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def main() -> None:
    value = build_stability()
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "arms": [
            {
                "arm": arm["arm"],
                "structural_change_fraction": arm["structural_change_fraction"],
                "retention": arm["aggregate_retention"],
            }
            for arm in value["arms"]
        ],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
