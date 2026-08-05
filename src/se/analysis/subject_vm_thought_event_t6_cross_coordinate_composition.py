"""Assessment for T6 cross-coordinate historical/current ThoughtEvent composition."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..experiments.subject_vm_thought_event_t6_cross_coordinate_composition import (
    THOUGHT_EVENT_T6_RECORD_SCHEMA,
    THOUGHT_EVENT_T6_STUDY_SCHEMA,
)

THOUGHT_EVENT_T6_ASSESSMENT_SCHEMA = (
    "se-subject-vm-thought-event-t6-cross-coordinate-composition-assessment-v1"
)
_EXPECTED_ARMS = (
    "graph-no-composition",
    "graph-history-only",
    "graph-current-only-zero-history-equal-cost-control",
    "graph-joint-identity",
    "graph-joint-rotate-history-control",
    "graph-history-routing-shuffle-control",
)


def _record_index(report: dict[str, Any]) -> dict[tuple[str, int], dict[str, Any]]:
    result: dict[tuple[str, int], dict[str, Any]] = {}
    for record in report["seed_records"]:
        if record.get("schema") != THOUGHT_EVENT_T6_RECORD_SCHEMA:
            raise ValueError("unsupported T6 seed record schema")
        unsigned = dict(record)
        expected = unsigned.pop("record_sha256")
        if expected != _canonical_sha256(unsigned):
            raise ValueError("T6 seed record checksum mismatch")
        key = (str(record["arm"]), int(record["seed"]))
        if key in result:
            raise ValueError("duplicate T6 arm/seed record")
        result[key] = record
    return result


def _events(study_root: Path, record: dict[str, Any]) -> dict[str, np.ndarray]:
    path = study_root / record["event_file"]
    return dict(np.load(path))


def _cost_tuple(record: dict[str, Any]) -> tuple[int, ...]:
    value = record["final_recall_accounting"]
    return tuple(
        int(value[key])
        for key in (
            "candidate_slots_scanned",
            "selected_events",
            "read_coordinates",
            "ingress_paths",
            "counted_search_cost_units",
            "counted_read_cost_units",
            "counted_ingress_cost_units",
        )
    )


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


def _lineage_metrics(events: dict[str, np.ndarray]) -> tuple[int, bool, int]:
    ids = events["event_id"].astype(np.uint64)
    parents = events["parent_event_id"].astype(np.uint64)
    subjects = events["subject_id"].astype(np.uint64)
    depth_by_id: dict[int, int] = {}
    root_by_id: dict[int, int] = {}
    roots_per_subject: dict[int, set[int]] = {}
    max_depth = 0
    parent_links = 0
    order = np.argsort(events["tick"], kind="stable")
    for index in order.tolist():
        event_id = int(ids[index])
        parent_id = int(parents[index])
        subject = int(subjects[index])
        if parent_id == 0:
            depth = 0
            root = event_id
        else:
            parent_links += 1
            if parent_id not in depth_by_id:
                raise ValueError("T6 parent event is not earlier in saved event stream")
            depth = depth_by_id[parent_id] + 1
            root = root_by_id[parent_id]
        depth_by_id[event_id] = depth
        root_by_id[event_id] = root
        max_depth = max(max_depth, depth)
        roots_per_subject.setdefault(subject, set()).add(root)
    return max_depth, all(len(values) == 1 for values in roots_per_subject.values()), parent_links


def _seed_assessment(
    seed: int,
    *,
    records: dict[tuple[str, int], dict[str, Any]],
    study_root: Path,
) -> dict[str, Any]:
    arrays = {arm: _events(study_root, records[(arm, seed)]) for arm in _EXPECTED_ARMS}
    reference = arrays["graph-no-composition"]
    semantic_fields = (
        "event_id",
        "entity_id",
        "subject_id",
        "tick",
        "lag",
        "base_history",
        "base_current",
        "base_distractor",
        "history_cue",
        "current_cue",
        "expected_parent_distractor",
        "composition_event",
        "action_id",
        "sampled_probability",
        "action_potentials",
    )
    semantic_identity = {
        arm: {
            field: bool(np.array_equal(reference[field], value[field]))
            for field in semantic_fields
        }
        for arm, value in arrays.items()
    }
    if not all(all(fields.values()) for fields in semantic_identity.values()):
        raise ValueError("T6 semantic identity failed")

    enabled_arms = tuple(arm for arm in _EXPECTED_ARMS if arm != "graph-no-composition")
    costs = [_cost_tuple(records[(arm, seed)]) for arm in enabled_arms]
    if len(set(costs)) != 1:
        raise ValueError("T6 enabled arms do not have equal recall accounting")

    no_comp = arrays["graph-no-composition"]
    history_only = arrays["graph-history-only"]
    current_only = arrays["graph-current-only-zero-history-equal-cost-control"]
    joint = arrays["graph-joint-identity"]
    rotate = arrays["graph-joint-rotate-history-control"]
    routed = arrays["graph-history-routing-shuffle-control"]

    selected = joint["parent_count"] == 1
    parent_history = joint["parent_token"][:, 31].astype(np.float64)
    parent_distractor = joint["parent_token"][:, 30].astype(np.float64)
    current_cue = joint["current_cue"].astype(np.float64)

    expected_history_node = _tanh_clip(joint["history_cue"].astype(np.float64))
    expected_current_node = _tanh_clip(current_cue)
    expected_recall_node = _tanh_clip(parent_history * selected)
    expected_joint = _tanh_clip(expected_recall_node + expected_current_node)
    expected_history_only = _tanh_clip(expected_recall_node)
    expected_current_only = _tanh_clip(expected_current_node)
    expected_rotate_recall = _tanh_clip(
        rotate["parent_token"][:, 30].astype(np.float64)
        * (rotate["parent_count"] == 1)
    )
    expected_rotate = _tanh_clip(expected_rotate_recall + expected_current_node)
    expected_routed_sink = _tanh_clip(
        routed["parent_token"][:, 31].astype(np.float64)
        * (routed["parent_count"] == 1)
    )

    residuals = {
        "history_node": np.abs(joint["node9_value"].astype(np.float64) - expected_history_node),
        "current_node": np.abs(joint["node10_value"].astype(np.float64) - expected_current_node),
        "recall_node": np.abs(joint["node8_value"].astype(np.float64) - expected_recall_node),
        "joint_integrator": np.abs(joint["node11_value"].astype(np.float64) - expected_joint),
        "joint_token": np.abs(joint["token"][:, 29].astype(np.float64) - expected_joint),
        "history_only": np.abs(history_only["token"][:, 29].astype(np.float64) - expected_history_only),
        "current_only": np.abs(current_only["token"][:, 29].astype(np.float64) - expected_current_only),
        "rotate_joint": np.abs(rotate["token"][:, 29].astype(np.float64) - expected_rotate),
        "routing_output": np.abs(routed["token"][:, 29].astype(np.float64) - expected_current_only),
        "routing_sink": np.abs(routed["token"][:, 28].astype(np.float64) - expected_routed_sink),
        "no_composition": np.abs(no_comp["token"][:, 29].astype(np.float64)),
    }

    composition = joint["composition_event"].astype(bool)
    if int(np.count_nonzero(composition)) != 32:
        raise ValueError("T6 requires 32 composition events per arm/seed")
    if not np.all(selected[composition]):
        raise ValueError("T6 composition event lacks latest-prior parent")

    history_necessity = np.abs(
        joint["token"][composition, 29].astype(np.float64)
        - current_only["token"][composition, 29].astype(np.float64)
    )
    current_necessity = np.abs(
        joint["token"][composition, 29].astype(np.float64)
        - history_only["token"][composition, 29].astype(np.float64)
    )
    inclusion_exclusion = (
        joint["token"][composition, 29].astype(np.float64)
        - history_only["token"][composition, 29].astype(np.float64)
        - current_only["token"][composition, 29].astype(np.float64)
        + no_comp["token"][composition, 29].astype(np.float64)
    )
    same_sign = (
        np.sign(parent_history[composition])
        == np.sign(current_cue[composition])
    )
    if not np.any(same_sign):
        raise ValueError("T6 probe lost same-sign joint stratum")

    rotate_difference = np.abs(
        joint["token"][composition, 29].astype(np.float64)
        - rotate["token"][composition, 29].astype(np.float64)
    )
    distractor_differs = (
        np.sign(parent_history[composition])
        != np.sign(parent_distractor[composition])
    )
    routing_output_matches_current = np.abs(
        routed["token"][composition, 29].astype(np.float64)
        - current_only["token"][composition, 29].astype(np.float64)
    )

    max_depth, single_root, parent_links = _lineage_metrics(joint)
    parent_mask = joint["parent_count"] == 1
    parent_age = joint["tick"][parent_mask] - joint["parent_tick"][parent_mask]
    coordinate_differences = {
        arm: np.flatnonzero(
            np.any(arrays[arm]["token"] != reference["token"], axis=0)
        ).astype(int).tolist()
        for arm in _EXPECTED_ARMS[1:]
    }

    return {
        "seed": int(seed),
        "semantic_identity": semantic_identity,
        "enabled_equal_recall_costs": True,
        "maximum_exact_graph_residual": float(
            max(float(np.max(value)) for value in residuals.values())
        ),
        "residuals": {key: float(np.max(value)) for key, value in residuals.items()},
        "composition_events": int(np.count_nonzero(composition)),
        "minimum_history_source_necessity": float(np.min(history_necessity)),
        "minimum_current_source_necessity": float(np.min(current_necessity)),
        "maximum_same_sign_nonadditive_interaction": float(
            np.max(np.abs(inclusion_exclusion[same_sign]))
        ),
        "rotated_history_changes_joint_when_distractor_differs": bool(
            np.all(rotate_difference[distractor_differs] > 1e-5)
        ),
        "maximum_routing_output_vs_current_only_residual": float(
            np.max(routing_output_matches_current)
        ),
        "parent_links": parent_links,
        "parent_age_ticks": sorted(set(int(value) for value in parent_age.tolist())),
        "maximum_lineage_depth": max_depth,
        "single_root_per_subject": single_root,
        "coordinate_differences": coordinate_differences,
        "centered_rank": {
            arm: _centered_rank(value["token"]) for arm, value in arrays.items()
        },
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
    if report.get("schema") != THOUGHT_EVENT_T6_STUDY_SCHEMA:
        raise ValueError("unsupported T6 study schema")
    unsigned = dict(report)
    expected_sha = unsigned.pop("study_sha256")
    if expected_sha != _canonical_sha256(unsigned):
        raise ValueError("T6 study checksum mismatch")
    records = _record_index(report)
    seeds = tuple(int(value) for value in report["parameters"]["seeds"])
    per_seed = [
        _seed_assessment(seed, records=records, study_root=study_path.parent)
        for seed in seeds
    ]

    exact_residual = max(item["maximum_exact_graph_residual"] for item in per_seed)
    min_history = np.asarray(
        [item["minimum_history_source_necessity"] for item in per_seed], dtype=np.float64
    )
    min_current = np.asarray(
        [item["minimum_current_source_necessity"] for item in per_seed], dtype=np.float64
    )
    interactions = np.asarray(
        [item["maximum_same_sign_nonadditive_interaction"] for item in per_seed],
        dtype=np.float64,
    )
    contracts = all(
        all(all(fields.values()) for fields in item["semantic_identity"].values())
        and item["enabled_equal_recall_costs"]
        and item["composition_events"] == 32
        and item["parent_links"] == 144
        and item["parent_age_ticks"] == [1]
        and item["maximum_lineage_depth"] == 9
        and item["single_root_per_subject"]
        and item["rotated_history_changes_joint_when_distractor_differs"]
        and item["maximum_routing_output_vs_current_only_residual"] <= 1e-6
        and item["coordinate_differences"]["graph-joint-identity"] == [29]
        and item["coordinate_differences"]["graph-joint-rotate-history-control"] == [29]
        and item["coordinate_differences"]["graph-history-routing-shuffle-control"] == [28, 29]
        for item in per_seed
    )
    passed = bool(
        contracts
        and exact_residual <= 1e-6
        and float(np.min(min_history)) > 1e-5
        and float(np.min(min_current)) > 1e-5
        and float(np.min(interactions)) > 1e-5
    )
    status = (
        "qualified-cross-coordinate-history-current-graph-composition-still-single-parent"
        if passed
        else "t6-cross-coordinate-composition-contract-failed"
    )
    assessment: dict[str, Any] = {
        "schema": THOUGHT_EVENT_T6_ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "study_report": study_path.name,
        "study_sha256": expected_sha,
        "seed_count": len(seeds),
        "seeds": list(seeds),
        "status": status,
        "passed": passed,
        "mechanism_contract": {
            "maximum_exact_graph_residual": exact_residual,
            "history_source_necessity_across_seeds": _q(min_history),
            "current_source_necessity_across_seeds": _q(min_current),
            "same_sign_nonadditive_interaction_across_seeds": _q(interactions),
            "joint_child_requires_both_registered_sources": passed,
            "rotated_history_content_control_specific": contracts,
            "routing_shuffle_redirects_history_to_coordinate_28": contracts,
            "zero_history_equal_cost_control_exact": contracts,
            "action_event_semantics_unchanged": contracts,
            "single_latest_prior_selector_unchanged": True,
            "multi_head_enabled": False,
            "retention_policy_change": False,
        },
        "composition": {
            "path": [
                "parent ThoughtEvent coordinate 31",
                "node 8 tanh recall transform",
                "history edge 1",
                "current signal-1",
                "node 10 tanh observation transform",
                "current edge 2",
                "node 11 tanh integrator",
                "child ThoughtEvent coordinate 29",
            ],
            "cross_coordinate_composition_observed": passed,
            "historical_and_current_source_composition_observed": passed,
            "multiple_historical_parent_composition_observed": False,
            "same_parent_and_child_coordinate": False,
            "evolved_topology": False,
            "interpretation": (
                "The child coordinate 29 is exactly reconstructed from a parent-coordinate-31 "
                "history path and an independent current-observation path. Removing either source "
                "changes every registered composition event, while content rotation and routing "
                "controls alter only the declared path. The lineage nevertheless remains one "
                "latest-prior parent per child under a fixed experiment graph."
            ),
        },
        "lineage": {
            "single_root_latest_parent_chain_remains": contracts,
            "maximum_depth": 9,
            "lineage_diversification_observed": False,
            "multiple_parent_event_ids_per_child": False,
        },
        "qualification": {
            "formal_nine_seed_panel": len(seeds) == 9,
            "cross_coordinate_composition_claim_authorized": passed,
            "formed_chain_of_thought_claim_authorized": False,
            "distributed_representation_claim_authorized": False,
            "multi_head_or_retention_implementation_authorized": False,
            "next_multigeneration_recomposition_audit_authorized": passed and len(seeds) == 9,
        },
        "per_seed": per_seed,
        "authorized_claims": [
            "one historical ThoughtEvent coordinate and one independent current observation can be composed through ordinary graph routing into a different child coordinate",
            "the registered child requires both sources and is separated from content, routing and equal-cost controls",
            "the composition includes a measurable nonlinear joint interaction in the same-sign probe stratum",
        ],
        "forbidden_claims": [
            "formed chain of thought",
            "multiple historical-parent composition",
            "distributed cognition or semantic abstraction",
            "evolved graph topology",
            "multi-head, retention or language qualification",
        ],
        "next_stage": (
            "T7 multi-generation recomposition audit: recall a T6-composed child and combine it "
            "with a new observation before any multi-head, retention promotion or language mechanism"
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
    composition = value["composition"]
    return "\n".join(
        [
            "# ThoughtEvent T6 跨 coordinate 历史—当前组合审计",
            "",
            f"状态：`{value['status']}`",
            "",
            "## 冻结结果",
            "",
            f"- 图路径最大精确重建残差：`{mechanism['maximum_exact_graph_residual']}`。",
            f"- 历史来源必要性跨 seed：`{mechanism['history_source_necessity_across_seeds']['min']}`～`{mechanism['history_source_necessity_across_seeds']['max']}`。",
            f"- 当前来源必要性跨 seed：`{mechanism['current_source_necessity_across_seeds']['min']}`～`{mechanism['current_source_necessity_across_seeds']['max']}`。",
            f"- 同号分层非加性交互：`{mechanism['same_sign_nonadditive_interaction_across_seeds']['min']}`～`{mechanism['same_sign_nonadditive_interaction_across_seeds']['max']}`。",
            f"- cross-coordinate composition：`{composition['cross_coordinate_composition_observed']}`。",
            "- parent lineage 仍为单 root、单 latest parent、最大深度 9；没有 multiple-parent composition。",
            "",
            "该结果授权固定图中的跨 coordinate 历史—当前组合，不授权完整思维链、multi-head、retention 或语言。",
            "",
        ]
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-report", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--summary-output")
    args = parser.parse_args()
    result = assess(
        args.study_report,
        output=args.output,
        summary_output=args.summary_output,
    )
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
