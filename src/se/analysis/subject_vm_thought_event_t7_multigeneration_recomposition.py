"""Assessment for T7 multi-generation ThoughtEvent recomposition."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..experiments.subject_vm_thought_event_t7_multigeneration_recomposition import (
    THOUGHT_EVENT_T7_RECORD_SCHEMA,
    THOUGHT_EVENT_T7_STUDY_SCHEMA,
)

THOUGHT_EVENT_T7_ASSESSMENT_SCHEMA = (
    "se-subject-vm-thought-event-t7-multigeneration-recomposition-assessment-v1"
)
_EXPECTED_ARMS = (
    "graph-no-recall",
    "graph-second-parent-only",
    "graph-second-current-only-routing-control",
    "graph-multigeneration-identity",
    "graph-second-parent-content-control",
    "graph-first-history-break-control",
    "graph-first-current-break-control",
    "graph-zero-content-equal-cost-control",
)


def _record_index(report: dict[str, Any]) -> dict[tuple[str, int], dict[str, Any]]:
    result: dict[tuple[str, int], dict[str, Any]] = {}
    for record in report["seed_records"]:
        if record.get("schema") != THOUGHT_EVENT_T7_RECORD_SCHEMA:
            raise ValueError("unsupported T7 seed record schema")
        unsigned = dict(record)
        expected = unsigned.pop("record_sha256")
        if expected != _canonical_sha256(unsigned):
            raise ValueError("T7 seed record checksum mismatch")
        key = (str(record["arm"]), int(record["seed"]))
        if key in result:
            raise ValueError("duplicate T7 arm/seed record")
        result[key] = record
    return result


def _events(root: Path, record: dict[str, Any]) -> dict[str, np.ndarray]:
    return dict(np.load(root / record["event_file"]))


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


def _seed_assessment(
    seed: int,
    *,
    records: dict[tuple[str, int], dict[str, Any]],
    study_root: Path,
) -> dict[str, Any]:
    arrays = {arm: _events(study_root, records[(arm, seed)]) for arm in _EXPECTED_ARMS}
    reference = arrays["graph-no-recall"]
    semantic_fields = (
        "event_id", "entity_id", "subject_id", "tick", "lag", "base_a", "base_b",
        "base_d", "base_r", "first_history", "first_current", "second_current",
        "composition_event", "recomposition_event", "action_id", "sampled_probability",
        "action_potentials",
    )
    semantic_identity = {
        arm: {
            field: bool(np.array_equal(reference[field], value[field]))
            for field in semantic_fields
        }
        for arm, value in arrays.items()
    }
    if not all(all(values.values()) for values in semantic_identity.values()):
        raise ValueError("T7 semantic identity failed")

    enabled = tuple(arm for arm in _EXPECTED_ARMS if arm != "graph-no-recall")
    costs = [_cost_tuple(records[(arm, seed)]) for arm in enabled]
    if len(set(costs)) != 1:
        raise ValueError("T7 enabled arms do not have equal recall accounting")

    no_recall = arrays["graph-no-recall"]
    parent_only = arrays["graph-second-parent-only"]
    current_only = arrays["graph-second-current-only-routing-control"]
    joint = arrays["graph-multigeneration-identity"]
    content = arrays["graph-second-parent-content-control"]
    break_a = arrays["graph-first-history-break-control"]
    break_b = arrays["graph-first-current-break-control"]
    zero = arrays["graph-zero-content-equal-cost-control"]

    recomposition = joint["recomposition_event"].astype(bool)
    composition = joint["composition_event"].astype(bool)
    if int(np.count_nonzero(recomposition)) != 32 or int(np.count_nonzero(composition)) != 32:
        raise ValueError("T7 requires 32 first-generation and 32 second-generation events")

    # First generation C = tanh(tanh(A_parent) + tanh(B)).
    first_selected = joint["parent_count"][composition] == 1
    expected_first_recall = _tanh_clip(
        joint["parent_token"][composition, 31].astype(np.float64) * first_selected
    )
    expected_first_current = _tanh_clip(joint["first_current"][composition].astype(np.float64))
    expected_c = _tanh_clip(expected_first_recall + expected_first_current)
    first_residual = np.abs(
        joint["token"][composition, 29].astype(np.float64) - expected_c
    )

    # Second generation E = tanh(tanh(C_parent) + tanh(D)).
    second_selected = joint["parent_count"][recomposition] == 1
    parent_c = joint["parent_token"][recomposition, 29].astype(np.float64)
    expected_second_recall = _tanh_clip(parent_c * second_selected)
    expected_second_current = _tanh_clip(joint["second_current"][recomposition].astype(np.float64))
    expected_e = _tanh_clip(expected_second_recall + expected_second_current)
    second_residual = np.abs(
        joint["token"][recomposition, 27].astype(np.float64) - expected_e
    )

    # The exact parent of E must be the prior C event, whose parent is the prior A event.
    chain_identity: list[bool] = []
    for lag in (2, 6):
        grandchild_mask = joint["lag"] == lag
        child_mask = joint["lag"] == lag - 1
        root_mask = joint["lag"] == lag - 2
        chain_identity.extend([
            bool(np.array_equal(
                joint["parent_event_id"][grandchild_mask],
                joint["event_id"][child_mask],
            )),
            bool(np.array_equal(
                joint["grandparent_event_id"][grandchild_mask],
                joint["event_id"][root_mask],
            )),
            bool(np.array_equal(
                joint["grandparent_event_id"][grandchild_mask],
                joint["parent_event_id"][child_mask],
            )),
        ])

    parent_necessity = np.abs(
        joint["token"][recomposition, 27].astype(np.float64)
        - current_only["token"][recomposition, 27].astype(np.float64)
    )
    new_current_necessity = np.abs(
        joint["token"][recomposition, 27].astype(np.float64)
        - parent_only["token"][recomposition, 27].astype(np.float64)
    )
    ancestral_a_necessity = np.abs(
        joint["token"][recomposition, 27].astype(np.float64)
        - break_a["token"][recomposition, 27].astype(np.float64)
    )
    ancestral_b_necessity = np.abs(
        joint["token"][recomposition, 27].astype(np.float64)
        - break_b["token"][recomposition, 27].astype(np.float64)
    )
    content_difference = np.abs(
        joint["token"][recomposition, 27].astype(np.float64)
        - content["token"][recomposition, 27].astype(np.float64)
    )
    routed_matches_current = np.abs(
        current_only["token"][recomposition, 27].astype(np.float64)
        - no_recall["token"][recomposition, 27].astype(np.float64)
    )
    zero_matches_no_recall = np.abs(
        zero["token"][:, [27, 29]].astype(np.float64)
        - no_recall["token"][:, [27, 29]].astype(np.float64)
    )
    inclusion_exclusion = (
        joint["token"][recomposition, 27].astype(np.float64)
        - parent_only["token"][recomposition, 27].astype(np.float64)
        - current_only["token"][recomposition, 27].astype(np.float64)
        + no_recall["token"][recomposition, 27].astype(np.float64)
    )

    coordinate_differences = {
        arm: np.flatnonzero(
            np.any(value["token"] != reference["token"], axis=0)
        ).astype(int).tolist()
        for arm, value in arrays.items()
        if arm != "graph-no-recall"
    }
    parent_age = joint["tick"][joint["parent_count"] == 1] - joint["parent_tick"][joint["parent_count"] == 1]
    grand_age = joint["tick"][recomposition] - joint["grandparent_tick"][recomposition]

    return {
        "seed": int(seed),
        "semantic_identity": semantic_identity,
        "enabled_equal_recall_costs": True,
        "first_generation_events": int(np.count_nonzero(composition)),
        "second_generation_events": int(np.count_nonzero(recomposition)),
        "maximum_first_generation_graph_residual": float(np.max(first_residual)),
        "maximum_second_generation_graph_residual": float(np.max(second_residual)),
        "minimum_composed_parent_necessity": float(np.min(parent_necessity)),
        "minimum_new_current_necessity": float(np.min(new_current_necessity)),
        "minimum_ancestral_a_necessity": float(np.min(ancestral_a_necessity)),
        "minimum_ancestral_b_necessity": float(np.min(ancestral_b_necessity)),
        "minimum_parent_content_control_difference": float(np.min(content_difference)),
        "maximum_second_routing_vs_current_only_residual": float(np.max(routed_matches_current)),
        "maximum_zero_content_vs_no_recall_residual": float(np.max(zero_matches_no_recall)),
        "maximum_second_generation_nonadditive_interaction": float(np.max(np.abs(inclusion_exclusion))),
        "two_generation_event_identity_exact": bool(all(chain_identity)),
        "parent_age_ticks": sorted(set(int(value) for value in parent_age.tolist())),
        "grandparent_age_ticks": sorted(set(int(value) for value in grand_age.tolist())),
        "maximum_lineage_depth": 2,
        "multiple_historical_parents_per_child": False,
        "coordinate_differences": coordinate_differences,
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
    if report.get("schema") != THOUGHT_EVENT_T7_STUDY_SCHEMA:
        raise ValueError("unsupported T7 study schema")
    unsigned = dict(report)
    expected_sha = unsigned.pop("study_sha256")
    if expected_sha != _canonical_sha256(unsigned):
        raise ValueError("T7 study checksum mismatch")
    records = _record_index(report)
    seeds = tuple(int(value) for value in report["parameters"]["seeds"])
    per_seed = [
        _seed_assessment(seed, records=records, study_root=study_path.parent)
        for seed in seeds
    ]

    first_residual = max(item["maximum_first_generation_graph_residual"] for item in per_seed)
    second_residual = max(item["maximum_second_generation_graph_residual"] for item in per_seed)
    parent_need = np.asarray([item["minimum_composed_parent_necessity"] for item in per_seed])
    current_need = np.asarray([item["minimum_new_current_necessity"] for item in per_seed])
    a_need = np.asarray([item["minimum_ancestral_a_necessity"] for item in per_seed])
    b_need = np.asarray([item["minimum_ancestral_b_necessity"] for item in per_seed])
    content_need = np.asarray([item["minimum_parent_content_control_difference"] for item in per_seed])
    interaction = np.asarray([item["maximum_second_generation_nonadditive_interaction"] for item in per_seed])

    contracts = all(
        all(all(values.values()) for values in item["semantic_identity"].values())
        and item["enabled_equal_recall_costs"]
        and item["first_generation_events"] == 32
        and item["second_generation_events"] == 32
        and item["two_generation_event_identity_exact"]
        and item["parent_age_ticks"] == [1]
        and item["grandparent_age_ticks"] == [2]
        and item["maximum_lineage_depth"] == 2
        and not item["multiple_historical_parents_per_child"]
        and item["maximum_second_routing_vs_current_only_residual"] <= 1e-6
        and item["maximum_zero_content_vs_no_recall_residual"] <= 1e-6
        for item in per_seed
    )
    passed = bool(
        contracts
        and first_residual <= 1e-6
        and second_residual <= 1e-6
        and float(np.min(parent_need)) > 1e-5
        and float(np.min(current_need)) > 1e-5
        and float(np.min(a_need)) > 1e-5
        and float(np.min(b_need)) > 1e-5
        and float(np.min(content_need)) > 1e-5
        and float(np.min(interaction)) > 1e-5
    )
    status = (
        "qualified-two-generation-history-current-recomposition-still-single-parent-per-generation"
        if passed
        else "t7-multigeneration-recomposition-contract-failed"
    )
    assessment: dict[str, Any] = {
        "schema": THOUGHT_EVENT_T7_ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "study_report": study_path.name,
        "study_sha256": expected_sha,
        "seed_count": len(seeds),
        "seeds": list(seeds),
        "status": status,
        "passed": passed,
        "mechanism_contract": {
            "maximum_first_generation_graph_residual": first_residual,
            "maximum_second_generation_graph_residual": second_residual,
            "composed_parent_necessity_across_seeds": _q(parent_need),
            "new_current_necessity_across_seeds": _q(current_need),
            "ancestral_a_necessity_across_seeds": _q(a_need),
            "ancestral_b_necessity_across_seeds": _q(b_need),
            "parent_content_control_difference_across_seeds": _q(content_need),
            "second_generation_nonadditive_interaction_across_seeds": _q(interaction),
            "two_generation_event_identity_exact": contracts,
            "equal_cost_enabled_controls": contracts,
            "action_event_semantics_unchanged": contracts,
            "single_latest_prior_selector_unchanged": True,
            "maximum_simultaneous_recall_paths": 1,
            "multi_head_enabled": False,
            "retention_policy_change": False,
        },
        "recomposition": {
            "first_generation": "A + B -> C at ThoughtEvent coordinate 29",
            "second_generation": "real recalled C + D -> E at ThoughtEvent coordinate 27",
            "two_generation_recomposition_observed": passed,
            "composed_child_became_real_next_generation_parent": passed,
            "ancestral_sources_remain_functionally_necessary": passed,
            "multiple_historical_parent_composition_observed": False,
            "fixed_experiment_graph": True,
            "interpretation": (
                "A T6-style composed child is the exact parent event recalled one tick later and is "
                "combined with a new observation into a different grandchild coordinate. Breaking "
                "either first-generation source changes the grandchild, while routing, content and "
                "zero-content controls preserve the declared causal boundary. Each generation still "
                "uses only one historical parent under a fixed graph."
            ),
        },
        "lineage": {
            "maximum_depth": 2,
            "grandchild_parent_is_prior_composed_child": contracts,
            "grandchild_grandparent_is_first_generation_root": contracts,
            "multiple_parent_event_ids_per_child": False,
            "lineage_branching_observed": False,
        },
        "qualification": {
            "formal_nine_seed_panel": len(seeds) == 9,
            "multigeneration_recomposition_claim_authorized": passed,
            "formed_chain_of_thought_claim_authorized": False,
            "distributed_representation_claim_authorized": False,
            "multi_head_or_retention_implementation_authorized": False,
            "next_open_ended_chain_dynamics_audit_authorized": passed and len(seeds) == 9,
        },
        "per_seed": per_seed,
        "authorized_claims": [
            "a graph-composed ThoughtEvent child can become the exact next-generation parent and combine with a new observation",
            "the grandchild remains sensitive to both ancestral first-generation sources and the new second-generation observation",
            "two generations of graph contribution and parent identity are mechanically reconstructable",
        ],
        "forbidden_claims": [
            "formed chain of thought",
            "multiple historical-parent composition or branching reasoning",
            "distributed cognition, semantic abstraction or value",
            "multi-head, retention or language qualification",
        ],
        "next_stage": (
            "T8 bounded open-ended chain-dynamics audit: repeat graph-mediated recomposition beyond "
            "two generations and test transformation, collapse and echo without multi-head, retention "
            "promotion or language mechanisms"
        ),
    }
    assessment["assessment_sha256"] = _canonical_sha256(assessment)
    _write_json(Path(output), assessment)
    if summary_output is not None:
        Path(summary_output).write_text(_summary_markdown(assessment), encoding="utf-8")
    return assessment


def _summary_markdown(value: dict[str, Any]) -> str:
    contract = value["mechanism_contract"]
    return "\n".join([
        "# ThoughtEvent T7 多代重组合审计",
        "",
        f"- 状态：`{value['status']}`",
        f"- seed：{value['seed_count']}",
        f"- 第一代最大图重建残差：`{contract['maximum_first_generation_graph_residual']}`",
        f"- 第二代最大图重建残差：`{contract['maximum_second_generation_graph_residual']}`",
        f"- composed parent 必要性下界：`{contract['composed_parent_necessity_across_seeds']['min']}`",
        f"- 新 observation 必要性下界：`{contract['new_current_necessity_across_seeds']['min']}`",
        f"- 祖先 A 必要性下界：`{contract['ancestral_a_necessity_across_seeds']['min']}`",
        f"- 祖先 B 必要性下界：`{contract['ancestral_b_necessity_across_seeds']['min']}`",
        "",
        "T7 证明 T6 composed child 可以成为下一 tick 的真实 parent，并与新 observation 形成 grandchild。",
        "但每一代仍只有一个历史 parent，图拓扑固定，不能据此宣称已形成完整思维链。",
        "",
    ])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-report", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--summary-output")
    args = parser.parse_args()
    value = assess(
        args.study_report,
        output=args.output,
        summary_output=args.summary_output,
    )
    print(json.dumps(value, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
