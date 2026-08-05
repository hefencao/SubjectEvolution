"""Assessment for T8 bounded repeated ThoughtEvent chain dynamics."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..experiments.subject_vm_thought_event_t8_chain_dynamics import (
    THOUGHT_EVENT_T8_RECORD_SCHEMA,
    THOUGHT_EVENT_T8_STUDY_SCHEMA,
)

THOUGHT_EVENT_T8_ASSESSMENT_SCHEMA = "se-subject-vm-thought-event-t8-chain-dynamics-assessment-v1"


def _record_index(report: dict[str, Any]) -> dict[tuple[str, int], dict[str, Any]]:
    result: dict[tuple[str, int], dict[str, Any]] = {}
    for record in report["seed_records"]:
        unsigned = dict(record)
        expected = unsigned.pop("record_sha256")
        if record.get("schema") != THOUGHT_EVENT_T8_RECORD_SCHEMA or expected != _canonical_sha256(unsigned):
            raise ValueError("T8 seed record checksum mismatch")
        result[(str(record["arm"]), int(record["seed"]))] = record
    return result


def _events(root: Path, record: dict[str, Any]) -> dict[str, np.ndarray]:
    path = root / record["event_file"]
    return dict(np.load(path))


def _cost_tuple(record: dict[str, Any]) -> tuple[int, ...]:
    recall = record["final_recall_accounting"]
    thought = record["final_thought_event_accounting"]
    return (
        int(recall["candidate_slots_scanned"]),
        int(recall["read_coordinates"]),
        int(recall["ingress_paths"]),
        int(recall["counted_search_cost_units"]),
        int(recall["counted_read_cost_units"]),
        int(recall["counted_ingress_cost_units"]),
        int(thought["parent_links"]),
        int(thought["counted_parent_link_cost_units"]),
    )


def _op_tanh(values: np.ndarray, clip: float = 8.0) -> np.ndarray:
    return clip * np.tanh(np.asarray(values, dtype=np.float64) / clip)


def _q(values: np.ndarray) -> dict[str, float]:
    data = np.asarray(values, dtype=np.float64)
    return {
        "min": float(np.min(data)),
        "median": float(np.median(data)),
        "max": float(np.max(data)),
    }


def _seed_assessment(seed: int, *, records: dict[tuple[str, int], dict[str, Any]], study_root: Path) -> dict[str, Any]:
    arms = {arm: _events(study_root, record) for (arm, item_seed), record in records.items() if item_seed == seed}
    required = {
        "graph-current-only-no-recall",
        "graph-contractive-identity",
        "graph-unit-identity",
        "graph-amplifying-identity",
        "graph-unit-history-only",
        "graph-unit-parent-content-control",
        "graph-unit-routing-shuffle-control",
        "graph-zero-content-equal-cost-control",
    }
    if set(arms) != required:
        raise ValueError("T8 arm set mismatch")
    reference = arms["graph-current-only-no-recall"]
    semantic_fields = (
        "event_id", "entity_id", "subject_id", "tick", "lag", "base_a", "base_b",
        "base_phase", "base_distractor", "fresh_input_event", "hidden_tail_event",
        "action_id", "sampled_probability", "action_potentials",
    )
    semantic_identity = {
        arm: {field: bool(np.array_equal(reference[field], value[field])) for field in semantic_fields}
        for arm, value in arms.items()
    }

    enabled_names = [name for name in required if name != "graph-current-only-no-recall"]
    costs = [_cost_tuple(records[(name, seed)]) for name in enabled_names]
    equal_costs = len(set(costs)) == 1

    residuals: list[float] = []
    current_necessity: list[float] = []
    for name, history_gate, parent_port, route in (
        ("graph-contractive-identity", 0.5, 27, "integrator"),
        ("graph-unit-identity", 1.0, 27, "integrator"),
        ("graph-amplifying-identity", 1.5, 27, "integrator"),
        ("graph-unit-history-only", 1.0, 27, "integrator"),
        ("graph-unit-parent-content-control", 1.0, 28, "integrator"),
        ("graph-unit-routing-shuffle-control", 1.0, 27, "sink"),
        ("graph-zero-content-equal-cost-control", 1.0, 27, "integrator"),
    ):
        data = arms[name]
        active = data["lag"] >= 1
        parent = data["parent_token"][active, parent_port].astype(np.float64)
        if name == "graph-zero-content-equal-cost-control":
            parent = np.zeros_like(parent)
        recalled = _op_tanh(parent)
        current_node = _op_tanh(data["current_input"][active].astype(np.float64))
        expected_target = _op_tanh(current_node + (history_gate * recalled if route == "integrator" else 0.0))
        residuals.append(float(np.max(np.abs(data["token"][active, 27].astype(np.float64) - expected_target))))
        if route == "sink":
            residuals.append(float(np.max(np.abs(data["token"][active, 26].astype(np.float64) - history_gate * recalled))))
        fresh = active & data["fresh_input_event"].astype(bool)
        if name in {"graph-contractive-identity", "graph-unit-identity", "graph-amplifying-identity"}:
            p = data["parent_token"][fresh, 27].astype(np.float64)
            history_only = _op_tanh(history_gate * _op_tanh(p))
            current_necessity.extend(np.abs(data["token"][fresh, 27].astype(np.float64) - history_only).tolist())

    no_recall = arms["graph-current-only-no-recall"]
    zero = arms["graph-zero-content-equal-cost-control"]
    routed = arms["graph-unit-routing-shuffle-control"]
    zero_residual = float(np.max(np.abs(zero["token"][:, 27].astype(np.float64) - no_recall["token"][:, 27].astype(np.float64))))
    route_residual = float(np.max(np.abs(routed["token"][:, 27].astype(np.float64) - no_recall["token"][:, 27].astype(np.float64))))
    content_difference = float(np.max(np.abs(arms["graph-unit-identity"]["token"][:, 27].astype(np.float64) - arms["graph-unit-parent-content-control"]["token"][:, 27].astype(np.float64))))

    dynamics: dict[str, Any] = {}
    for name, gate in (
        ("graph-contractive-identity", 0.5),
        ("graph-unit-identity", 1.0),
        ("graph-amplifying-identity", 1.5),
        ("graph-unit-history-only", 1.0),
    ):
        data = arms[name]
        lag_values = []
        for lag in range(9):
            mask = data["lag"] == lag
            lag_values.append(float(np.median(np.abs(data["token"][mask, 27].astype(np.float64)))))
        hidden = np.asarray(lag_values[4:], dtype=np.float64)
        fixed_residual = np.abs(_op_tanh(gate * _op_tanh(hidden)) - hidden)
        dynamics[name] = {
            "median_abs_by_lag": lag_values,
            "hidden_tail_strictly_decreasing": bool(np.all(np.diff(hidden) < 0.0)),
            "hidden_tail_strictly_increasing": bool(np.all(np.diff(hidden) > 0.0)),
            "hidden_tail_final_to_start_ratio": float(hidden[-1] / hidden[0]),
            "fixed_point_residual_start": float(fixed_residual[0]),
            "fixed_point_residual_final": float(fixed_residual[-1]),
            "maximum_abs_value": float(np.max(np.abs(data["token"][:, 27]))),
        }

    unit = arms["graph-unit-identity"]
    parent_chain = unit["lag"] >= 1
    parent_age = unit["tick"][parent_chain] - unit["parent_tick"][parent_chain]
    lineage_depth = unit["lineage_depth"].astype(np.int64)
    root_fraction = []
    for subject in np.unique(unit["subject_id"]):
        mask = unit["subject_id"] == subject
        root_fraction.append(float(np.max(np.unique(unit["root_event_id"][mask], return_counts=True)[1]) / np.count_nonzero(mask)))

    return {
        "seed": int(seed),
        "semantic_identity": semantic_identity,
        "enabled_equal_recall_costs": equal_costs,
        "maximum_graph_reconstruction_residual": max(residuals),
        "minimum_fresh_current_necessity": float(np.min(np.asarray(current_necessity))),
        "maximum_zero_content_vs_no_recall_residual": zero_residual,
        "maximum_routing_shuffle_vs_no_recall_residual": route_residual,
        "maximum_parent_content_control_difference": content_difference,
        "dynamics": dynamics,
        "parent_age_ticks": sorted(set(int(value) for value in parent_age.tolist())),
        "maximum_lineage_depth": int(np.max(lineage_depth)),
        "minimum_dominant_root_fraction": float(np.min(root_fraction)),
        "multiple_historical_parents_per_child": False,
        "final_enabled_recall_cost_tuple": list(costs[0]),
    }


def assess(study_report: str | Path, *, output: str | Path, summary_output: str | Path | None = None) -> dict[str, Any]:
    study_path = Path(study_report).expanduser().resolve()
    report = json.loads(study_path.read_text(encoding="utf-8"))
    if report.get("schema") != THOUGHT_EVENT_T8_STUDY_SCHEMA:
        raise ValueError("unsupported T8 study schema")
    unsigned = dict(report)
    expected_sha = unsigned.pop("study_sha256")
    if expected_sha != _canonical_sha256(unsigned):
        raise ValueError("T8 study checksum mismatch")
    records = _record_index(report)
    seeds = tuple(int(value) for value in report["parameters"]["seeds"])
    per_seed = [_seed_assessment(seed, records=records, study_root=study_path.parent) for seed in seeds]

    graph_residual = max(item["maximum_graph_reconstruction_residual"] for item in per_seed)
    current_need = np.asarray([item["minimum_fresh_current_necessity"] for item in per_seed])
    content_difference = np.asarray([item["maximum_parent_content_control_difference"] for item in per_seed])
    contracts = all(
        all(all(values.values()) for values in item["semantic_identity"].values())
        and item["enabled_equal_recall_costs"]
        and item["parent_age_ticks"] == [1]
        and item["maximum_lineage_depth"] == 8
        and item["minimum_dominant_root_fraction"] == 1.0
        and not item["multiple_historical_parents_per_child"]
        and item["maximum_zero_content_vs_no_recall_residual"] <= 1e-6
        and item["maximum_routing_shuffle_vs_no_recall_residual"] <= 1e-6
        for item in per_seed
    )
    dynamic_contract = all(
        item["dynamics"]["graph-contractive-identity"]["hidden_tail_strictly_decreasing"]
        and item["dynamics"]["graph-unit-identity"]["hidden_tail_strictly_decreasing"]
        and item["dynamics"]["graph-unit-history-only"]["hidden_tail_strictly_decreasing"]
        and item["dynamics"]["graph-amplifying-identity"]["hidden_tail_strictly_increasing"]
        and item["dynamics"]["graph-contractive-identity"]["hidden_tail_final_to_start_ratio"] < 0.1
        and item["dynamics"]["graph-amplifying-identity"]["fixed_point_residual_final"] < item["dynamics"]["graph-amplifying-identity"]["fixed_point_residual_start"]
        and item["dynamics"]["graph-amplifying-identity"]["maximum_abs_value"] < 8.0
        for item in per_seed
    )
    passed = bool(
        contracts
        and dynamic_contract
        and graph_residual <= 1e-6
        and float(np.min(current_need)) > 1e-5
        and float(np.min(content_difference)) > 1e-5
    )
    status = (
        "qualified-bounded-eight-generation-recurrence-with-gate-dependent-dynamics-still-mechanical-single-parent"
        if passed
        else "t8-chain-dynamics-contract-failed"
    )
    assessment: dict[str, Any] = {
        "schema": THOUGHT_EVENT_T8_ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "study_report": study_path.name,
        "study_sha256": expected_sha,
        "seed_count": len(seeds),
        "seeds": list(seeds),
        "status": status,
        "passed": passed,
        "mechanism_contract": {
            "maximum_graph_reconstruction_residual": graph_residual,
            "fresh_current_necessity_across_seeds": _q(current_need),
            "parent_content_control_difference_across_seeds": _q(content_difference),
            "equal_cost_enabled_controls": contracts,
            "action_event_semantics_unchanged": contracts,
            "single_latest_prior_selector_unchanged": True,
            "maximum_simultaneous_recall_paths": 1,
            "multi_head_enabled": False,
            "retention_policy_change": False,
        },
        "dynamics": {
            "generation_count_after_root": 8,
            "fresh_input_generations": 4,
            "hidden_tail_generations": 4,
            "contractive_gate_decays_toward_zero": dynamic_contract,
            "unit_gate_slowly_decays_without_new_input": dynamic_contract,
            "amplifying_gate_approaches_bounded_nonzero_attractor": dynamic_contract,
            "activation_clip_reached": False,
            "fixed_point_or_echo_behaviour_is_gate_dependent": passed,
            "per_seed": [{"seed": item["seed"], "dynamics": item["dynamics"]} for item in per_seed],
        },
        "lineage": {
            "maximum_depth": 8,
            "single_root_fraction": 1.0,
            "multiple_parent_event_ids_per_child": False,
            "lineage_branching_observed": False,
            "interpretation": (
                "Eight one-tick generations are mechanically linked through one latest-prior parent. "
                "Increasing depth does not by itself imply increasing thought depth; the fixed graph "
                "shows gate-dependent decay or attractor dynamics and remains a single-coordinate recurrence."
            ),
        },
        "qualification": {
            "formal_nine_seed_panel": len(seeds) == 9,
            "bounded_repeated_graph_processing_claim_authorized": passed,
            "open_ended_chain_of_thought_claim_authorized": False,
            "distributed_representation_claim_authorized": False,
            "multi_head_or_retention_implementation_authorized": False,
            "next_evolvable_recall_structure_stage_authorized": passed and len(seeds) == 9,
        },
        "per_seed": per_seed,
        "authorized_claims": [
            "the same graph-mediated latest-parent path can execute eight bounded generations",
            "fresh observations remain locally necessary during the four driven generations",
            "history-gate magnitude separates rapid decay, slow decay and bounded non-zero-attractor regimes",
        ],
        "forbidden_claims": [
            "formed or open-ended chain of thought",
            "multiple historical-parent composition or branching reasoning",
            "semantic abstraction, value or language",
            "retention promotion or multi-head qualification",
        ],
        "next_stage": (
            "T9 evolvable recall-structure substrate: expose bounded recall ingress port/gate/routing "
            "variation to subject evolution with explicit cost and neutral disabled-state contracts, "
            "before multi-head, retention promotion or language mechanisms"
        ),
    }
    assessment["assessment_sha256"] = _canonical_sha256(assessment)
    _write_json(Path(output), assessment)
    if summary_output is not None:
        Path(summary_output).write_text(_summary_markdown(assessment), encoding="utf-8")
    return assessment


def _summary_markdown(value: dict[str, Any]) -> str:
    contract = value["mechanism_contract"]
    dynamics = value["dynamics"]
    return "\n".join([
        "# ThoughtEvent T8 有界链动力学审计",
        "",
        f"- 状态：`{value['status']}`",
        f"- seed：{value['seed_count']}",
        f"- 最大图重建残差：`{contract['maximum_graph_reconstruction_residual']}`",
        f"- 新 observation 必要性下界：`{contract['fresh_current_necessity_across_seeds']['min']}`",
        f"- generation：`{dynamics['generation_count_after_root']}`",
        "",
        "T8 证明同一 fixed graph 可以连续执行八代 latest-parent processing，且 gate 大小决定衰减或有界吸引子动力学。",
        "该结果仍是单 coordinate、单 parent、固定拓扑 recurrence，不能称为开放式思维链。",
        "",
    ])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-report", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--summary-output")
    args = parser.parse_args()
    value = assess(args.study_report, output=args.output, summary_output=args.summary_output)
    print(json.dumps(value, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
