"""Assessment for T5 graph-mediated parent-child ThoughtEvent transformation."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..experiments.subject_vm_thought_event_t5_graph_transformation import (
    THOUGHT_EVENT_T5_RECORD_SCHEMA,
    THOUGHT_EVENT_T5_STUDY_SCHEMA,
)

THOUGHT_EVENT_T5_ASSESSMENT_SCHEMA = "se-subject-vm-thought-event-t5-graph-transformation-assessment-v1"
_EXPECTED_ARMS = (
    "direct-identity-baseline",
    "graph-no-recall",
    "graph-identity",
    "graph-rotate-content-control",
    "graph-routing-shuffle-control",
    "graph-zero-content-equal-cost-control",
)


def _record_index(report: dict[str, Any]) -> dict[tuple[str, int], dict[str, Any]]:
    result: dict[tuple[str, int], dict[str, Any]] = {}
    for record in report["seed_records"]:
        if record.get("schema") != THOUGHT_EVENT_T5_RECORD_SCHEMA:
            raise ValueError("unsupported T5 seed record schema")
        unsigned = dict(record)
        expected = unsigned.pop("record_sha256")
        if expected != _canonical_sha256(unsigned):
            raise ValueError("T5 seed record checksum mismatch")
        key = (str(record["arm"]), int(record["seed"]))
        if key in result:
            raise ValueError("duplicate T5 arm/seed record")
        result[key] = record
    return result


def _events(study_root: Path, record: dict[str, Any]) -> dict[str, np.ndarray]:
    return dict(np.load(study_root / record["event_file"]))


def _cost_tuple(record: dict[str, Any]) -> tuple[int, ...]:
    value = record["final_recall_accounting"]
    return tuple(int(value[key]) for key in (
        "candidate_slots_scanned", "selected_events", "read_coordinates",
        "ingress_paths", "counted_search_cost_units", "counted_read_cost_units",
        "counted_ingress_cost_units",
    ))


def _tanh_clip(values: np.ndarray, clip: float = 8.0) -> np.ndarray:
    array = np.asarray(values, dtype=np.float64)
    return clip * np.tanh(array / clip)


def _q(values: np.ndarray) -> dict[str, float]:
    array = np.asarray(values, dtype=np.float64)
    return {
        "min": float(np.min(array)),
        "median": float(np.median(array)),
        "max": float(np.max(array)),
    }


def _centered_rank(tokens: np.ndarray) -> int:
    centered = np.asarray(tokens, dtype=np.float64)
    centered = centered - np.mean(centered, axis=0, keepdims=True)
    singular = np.linalg.svd(centered, compute_uv=False)
    return int(np.count_nonzero(singular > 1e-8))


def _lineage_metrics(events: dict[str, np.ndarray]) -> tuple[int, bool]:
    ids = events["event_id"].astype(np.uint64)
    parents = events["parent_event_id"].astype(np.uint64)
    subjects = events["subject_id"].astype(np.uint64)
    depth_by_id: dict[int, int] = {}
    root_by_id: dict[int, int] = {}
    max_depth = 0
    roots_per_subject: dict[int, set[int]] = {}
    order = np.argsort(events["tick"], kind="stable")
    for index in order.tolist():
        event_id = int(ids[index])
        parent_id = int(parents[index])
        subject = int(subjects[index])
        if parent_id == 0:
            depth = 0
            root = event_id
        else:
            if parent_id not in depth_by_id:
                raise ValueError("T5 parent event is not earlier in saved event stream")
            depth = depth_by_id[parent_id] + 1
            root = root_by_id[parent_id]
        depth_by_id[event_id] = depth
        root_by_id[event_id] = root
        max_depth = max(max_depth, depth)
        roots_per_subject.setdefault(subject, set()).add(root)
    return max_depth, all(len(values) == 1 for values in roots_per_subject.values())


def _best_scalar_residual(parent: np.ndarray, child: np.ndarray) -> tuple[float, float, float]:
    x = np.asarray(parent, dtype=np.float64)
    y = np.asarray(child, dtype=np.float64)
    denominator = float(np.dot(x, x))
    coefficient = 0.0 if denominator == 0.0 else float(np.dot(x, y) / denominator)
    residual = y - coefficient * x
    return coefficient, float(np.max(np.abs(residual))), float(np.sqrt(np.mean(residual * residual)))


def _seed_assessment(
    seed: int,
    *,
    records: dict[tuple[str, int], dict[str, Any]],
    study_root: Path,
    direct_gate: float,
) -> dict[str, Any]:
    arrays = {arm: _events(study_root, records[(arm, seed)]) for arm in _EXPECTED_ARMS}
    reference = arrays["graph-no-recall"]
    semantic_fields = (
        "event_id", "entity_id", "subject_id", "tick", "lag", "base_cue",
        "current_cue", "action_id", "sampled_probability", "action_potentials",
    )
    semantic_identity = {
        arm: {field: bool(np.array_equal(reference[field], value[field])) for field in semantic_fields}
        for arm, value in arrays.items()
    }
    if not all(all(fields.values()) for fields in semantic_identity.values()):
        raise ValueError("T5 semantic identity failed")

    zero = arrays["graph-zero-content-equal-cost-control"]
    if not np.array_equal(reference["token"], zero["token"]):
        raise ValueError("T5 zero-content control changed graph token")

    enabled_arms = (
        "direct-identity-baseline", "graph-identity", "graph-rotate-content-control",
        "graph-routing-shuffle-control", "graph-zero-content-equal-cost-control",
    )
    costs = [_cost_tuple(records[(arm, seed)]) for arm in enabled_arms]
    if len(set(costs)) != 1:
        raise ValueError("T5 enabled arms do not have equal recall accounting")

    direct = arrays["direct-identity-baseline"]
    direct_parent = direct["parent_token"][:, 30].astype(np.float64)
    direct_expected = direct["current_cue"].astype(np.float64) + (
        direct_gate * direct_parent * (direct["parent_count"] == 1)
    )
    direct_residual = np.abs(direct["token"][:, 30].astype(np.float64) - direct_expected)

    graph = arrays["graph-identity"]
    graph_parent = graph["parent_token"][:, 31].astype(np.float64)
    selected = graph["parent_count"] == 1
    expected_node8 = _tanh_clip(graph_parent * selected)
    expected_node10 = _tanh_clip(graph["current_cue"].astype(np.float64) + expected_node8)
    node8_residual = np.abs(graph["node8_value"].astype(np.float64) - expected_node8)
    node10_residual = np.abs(graph["node10_value"].astype(np.float64) - expected_node10)
    graph_token_residual = np.abs(graph["token"][:, 31].astype(np.float64) - expected_node10)

    rotate = arrays["graph-rotate-content-control"]
    rotate_parent = rotate["parent_token"][:, 30].astype(np.float64)
    rotate_expected_node8 = _tanh_clip(rotate_parent * (rotate["parent_count"] == 1))
    rotate_expected = _tanh_clip(rotate["current_cue"].astype(np.float64) + rotate_expected_node8)
    rotate_residual = np.abs(rotate["token"][:, 31].astype(np.float64) - rotate_expected)

    shuffled = arrays["graph-routing-shuffle-control"]
    shuffled_parent = shuffled["parent_token"][:, 31].astype(np.float64)
    shuffled_node8 = _tanh_clip(shuffled_parent * (shuffled["parent_count"] == 1))
    shuffled_expected_31 = _tanh_clip(shuffled["current_cue"].astype(np.float64))
    shuffled_expected_30 = _tanh_clip(shuffled["current_cue"].astype(np.float64) + shuffled_node8)
    shuffled_31_residual = np.abs(shuffled["token"][:, 31].astype(np.float64) - shuffled_expected_31)
    shuffled_30_residual = np.abs(shuffled["token"][:, 30].astype(np.float64) - shuffled_expected_30)

    hidden = (graph["current_cue"] == 0.0) & selected
    coefficient, scalar_max_residual, scalar_rmse = _best_scalar_residual(
        graph_parent[hidden], graph["token"][hidden, 31]
    )
    latest_cue = np.where(graph["lag"] < 4, graph["base_cue"], -graph["base_cue"])
    delayed_accuracy = float(
        np.mean(np.sign(graph["token"][graph["current_cue"] == 0.0, 31]) == np.sign(latest_cue[graph["current_cue"] == 0.0]))
    )
    rotate_accuracy = float(
        np.mean(np.sign(rotate["token"][rotate["current_cue"] == 0.0, 31]) == np.sign(latest_cue[rotate["current_cue"] == 0.0]))
    )

    parent_mask = graph["parent_count"] == 1
    age = graph["tick"][parent_mask] - graph["parent_tick"][parent_mask]
    max_depth, single_root = _lineage_metrics(graph)
    coordinate_differences = {
        arm: np.flatnonzero(np.any(arrays[arm]["token"] != reference["token"], axis=0)).astype(int).tolist()
        for arm in (
            "graph-identity", "graph-rotate-content-control",
            "graph-routing-shuffle-control",
        )
    }

    return {
        "seed": int(seed),
        "semantic_identity": semantic_identity,
        "zero_content_token_identity": True,
        "enabled_equal_recall_costs": True,
        "direct_recurrence_max_abs_residual": float(np.max(direct_residual)),
        "graph_node8_max_abs_residual": float(np.max(node8_residual)),
        "graph_node10_max_abs_residual": float(np.max(node10_residual)),
        "graph_token_max_abs_residual": float(np.max(graph_token_residual)),
        "rotate_graph_max_abs_residual": float(np.max(rotate_residual)),
        "routing_shuffle_coordinate31_max_abs_residual": float(np.max(shuffled_31_residual)),
        "routing_shuffle_coordinate30_max_abs_residual": float(np.max(shuffled_30_residual)),
        "best_scalar_hidden_coefficient": coefficient,
        "best_scalar_hidden_max_abs_residual": scalar_max_residual,
        "best_scalar_hidden_rmse": scalar_rmse,
        "graph_identity_hidden_cue_sign_accuracy": delayed_accuracy,
        "rotate_hidden_cue_sign_accuracy": rotate_accuracy,
        "parent_links": int(np.count_nonzero(parent_mask)),
        "parent_age_ticks": sorted(set(int(value) for value in age.tolist())),
        "maximum_lineage_depth": max_depth,
        "single_root_per_subject": single_root,
        "coordinate_differences": coordinate_differences,
        "centered_rank": {arm: _centered_rank(value["token"]) for arm, value in arrays.items()},
        "final_enabled_recall_cost_tuple": list(costs[0]),
    }


def assess(
    study_report: str | Path,
    *,
    output: str | Path,
    summary_output: str | Path | None = None,
) -> dict[str, Any]:
    study_path = Path(study_report).expanduser().resolve()
    report = json.loads(study_path.read_text(encoding="utf-8"))
    if report.get("schema") != THOUGHT_EVENT_T5_STUDY_SCHEMA:
        raise ValueError("unsupported T5 study schema")
    unsigned = dict(report)
    expected_sha = unsigned.pop("study_sha256")
    if expected_sha != _canonical_sha256(unsigned):
        raise ValueError("T5 study checksum mismatch")
    records = _record_index(report)
    seeds = tuple(int(value) for value in report["parameters"]["seeds"])
    direct_gate = float(report["parameters"]["direct_recall_gate"])
    per_seed = [
        _seed_assessment(
            seed,
            records=records,
            study_root=study_path.parent,
            direct_gate=direct_gate,
        )
        for seed in seeds
    ]
    exact_residual = max(
        max(
            item["graph_node8_max_abs_residual"],
            item["graph_node10_max_abs_residual"],
            item["graph_token_max_abs_residual"],
            item["rotate_graph_max_abs_residual"],
            item["routing_shuffle_coordinate31_max_abs_residual"],
            item["routing_shuffle_coordinate30_max_abs_residual"],
        )
        for item in per_seed
    )
    scalar_residuals = np.asarray(
        [item["best_scalar_hidden_max_abs_residual"] for item in per_seed],
        dtype=np.float64,
    )
    delayed = np.asarray(
        [item["graph_identity_hidden_cue_sign_accuracy"] for item in per_seed],
        dtype=np.float64,
    )
    contracts = all(
        all(all(fields.values()) for fields in item["semantic_identity"].values())
        and item["zero_content_token_identity"]
        and item["enabled_equal_recall_costs"]
        and item["direct_recurrence_max_abs_residual"] <= 1e-6
        and item["parent_links"] == 144
        and item["parent_age_ticks"] == [1]
        and item["maximum_lineage_depth"] == 9
        and item["single_root_per_subject"]
        and item["coordinate_differences"]["graph-identity"] == [31]
        and item["coordinate_differences"]["graph-rotate-content-control"] == [31]
        and item["coordinate_differences"]["graph-routing-shuffle-control"] == [30]
        for item in per_seed
    )
    passed = bool(
        contracts
        and exact_residual <= 1e-6
        and float(np.min(scalar_residuals)) > 1e-5
        and float(np.min(delayed)) == 1.0
    )
    status = (
        "qualified-fixed-graph-mediated-nonlinear-transformation-still-single-coordinate"
        if passed
        else "t5-graph-transformation-contract-failed"
    )
    assessment: dict[str, Any] = {
        "schema": THOUGHT_EVENT_T5_ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "study_report": study_path.name,
        "study_sha256": expected_sha,
        "seed_count": len(seeds),
        "seeds": list(seeds),
        "status": status,
        "passed": passed,
        "mechanism_contract": {
            "direct_baseline_reconstructed": contracts,
            "graph_path_reconstructed": exact_residual <= 1e-6,
            "maximum_exact_graph_residual": exact_residual,
            "best_scalar_hidden_max_abs_residual_across_seeds": _q(scalar_residuals),
            "fixed_scalar_recurrence_rejected_at_1e_5": float(np.min(scalar_residuals)) > 1e-5,
            "graph_identity_hidden_cue_sign_accuracy_across_seeds": _q(delayed),
            "routing_control_redirects_effect_to_coordinate_30": contracts,
            "zero_content_matches_graph_no_recall": contracts,
            "action_event_semantics_unchanged": contracts,
            "single_latest_prior_selector_unchanged": True,
            "multi_head_enabled": False,
            "retention_policy_change": False,
        },
        "transformation": {
            "path": [
                "parent ThoughtEvent coordinate 31",
                "node 8 tanh recall transform",
                "phase-ordered zero-delay edge 1",
                "node 10 tanh current-cue integrator",
                "child ThoughtEvent coordinate 31",
            ],
            "graph_mediated_parent_child_transformation_observed": passed,
            "operator_and_routing_dependence_observed": passed,
            "same_coordinate_recursive_state": True,
            "cross_coordinate_composition_observed": False,
            "multiple_parent_composition_observed": False,
            "evolved_topology": False,
            "interpretation": (
                "The child token is exactly reconstructed from two ordinary graph operators "
                "and one routed edge, and cannot be exactly represented by one fixed scalar "
                "parent coefficient on hidden-input ticks. The representation nevertheless "
                "remains a fixed-bootstrap, one-parent, one-coordinate recurrence."
            ),
        },
        "lineage": {
            "single_root_latest_parent_chain_remains": contracts,
            "maximum_depth": 9,
            "lineage_diversification_observed": False,
        },
        "qualification": {
            "formal_nine_seed_panel": len(seeds) == 9,
            "graph_transformation_claim_authorized": passed,
            "formed_chain_of_thought_claim_authorized": False,
            "distributed_representation_claim_authorized": False,
            "multi_head_or_retention_implementation_authorized": False,
            "next_cross_coordinate_or_multi_source_audit_authorized": passed and len(seeds) == 9,
        },
        "per_seed": per_seed,
        "authorized_claims": [
            "a prior ThoughtEvent can be transformed through ordinary graph operators and routing before child emission",
            "the graph-path content effect is separated from zero-content, rotated-content and routing controls",
            "the fixed graph transformation is nonlinear relative to one constant scalar parent coefficient",
        ],
        "forbidden_claims": [
            "formed chain of thought",
            "distributed cognition or semantic abstraction",
            "evolved graph topology",
            "multiple-parent composition",
            "multi-head, retention or language qualification",
        ],
        "next_stage": (
            "T6 cross-coordinate or multi-source graph composition audit before any multi-head, "
            "retention promotion or language mechanism"
        ),
    }
    assessment["assessment_sha256"] = _canonical_sha256(assessment)
    _write_json(Path(output).expanduser().resolve(), assessment)
    if summary_output is not None:
        summary = Path(summary_output).expanduser().resolve()
        summary.parent.mkdir(parents=True, exist_ok=True)
        summary.write_text(_summary_markdown(assessment), encoding="utf-8")
    return assessment


def _summary_markdown(value: dict[str, Any]) -> str:
    mechanism = value["mechanism_contract"]
    transformation = value["transformation"]
    return "\n".join([
        "# ThoughtEvent T5 图中介 parent-child 变换审计",
        "",
        f"状态：`{value['status']}`",
        "",
        "## 冻结结果",
        "",
        f"- 图路径最大精确重建残差：`{mechanism['maximum_exact_graph_residual']}`。",
        f"- 最优固定标量递推最大残差跨 seed：`{mechanism['best_scalar_hidden_max_abs_residual_across_seeds']['min']}`～`{mechanism['best_scalar_hidden_max_abs_residual_across_seeds']['max']}`。",
        f"- graph-mediated transformation：`{transformation['graph_mediated_parent_child_transformation_observed']}`。",
        "- routing shuffle 将 recalled effect 改道到 coordinate 30，child coordinate 31 回到 no-recall 路径。",
        "- parent lineage 仍为单 root、单 parent、深度 9；没有 cross-coordinate 或 multiple-parent composition。",
        "",
        "该结果授权固定图中的非线性 parent-child 变换，不授权思维链、分布式认知、multi-head、retention 或语言。",
        "",
    ])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-report", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--summary-output")
    args = parser.parse_args()
    result = assess(args.study_report, output=args.output, summary_output=args.summary_output)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
