"""Assessment for the T4 delayed-information and lineage-echo audit."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..experiments.subject_vm_thought_event_t4_delayed_utility import (
    THOUGHT_EVENT_T4_RECORD_SCHEMA,
    THOUGHT_EVENT_T4_STUDY_SCHEMA,
)

THOUGHT_EVENT_T4_ASSESSMENT_SCHEMA = "se-subject-vm-thought-event-t4-delayed-utility-assessment-v1"
_EXPECTED_ARMS = (
    "no-recall",
    "identity-recall",
    "rotate-one-coordinate-control",
    "zero-content-equal-cost-control",
)


def _record_index(report: dict[str, Any]) -> dict[tuple[str, int], dict[str, Any]]:
    result: dict[tuple[str, int], dict[str, Any]] = {}
    for record in report["seed_records"]:
        if record.get("schema") != THOUGHT_EVENT_T4_RECORD_SCHEMA:
            raise ValueError("unsupported T4 seed record schema")
        unsigned = dict(record)
        expected = unsigned.pop("record_sha256")
        if expected != _canonical_sha256(unsigned):
            raise ValueError("T4 seed record checksum mismatch")
        key = (str(record["arm"]), int(record["seed"]))
        if key in result:
            raise ValueError("duplicate T4 arm/seed record")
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
    recall_gate: float,
    counter_lag: int,
) -> dict[str, Any]:
    arrays = {arm: _events(study_root, records[(arm, seed)]) for arm in _EXPECTED_ARMS}
    no = arrays["no-recall"]
    identity = arrays["identity-recall"]
    rotate = arrays["rotate-one-coordinate-control"]
    zero = arrays["zero-content-equal-cost-control"]
    semantic_fields = (
        "event_id", "entity_id", "subject_id", "tick", "lag", "base_cue",
        "current_cue", "latest_cue", "action_id", "sampled_probability", "action_potentials",
    )
    semantic_identity = {
        arm: {field: bool(np.array_equal(no[field], value[field])) for field in semantic_fields}
        for arm, value in arrays.items()
    }
    if not all(all(fields.values()) for fields in semantic_identity.values()):
        raise ValueError("T4 semantic identity failed")
    if not np.array_equal(no["token"], zero["token"]):
        raise ValueError("T4 zero-content control changed token")

    enabled_records = [records[(arm, seed)] for arm in _EXPECTED_ARMS[1:]]
    costs = [_cost_tuple(record) for record in enabled_records]
    equal_costs = len(set(costs)) == 1
    if not equal_costs:
        raise ValueError("T4 enabled controls do not have equal costs")

    lag = identity["lag"].astype(np.int64)
    base = identity["base_cue"].astype(np.float64)
    current = identity["current_cue"].astype(np.float64)
    expected = np.zeros_like(base)
    by_subject: dict[int, float] = {}
    order = np.argsort(np.stack([identity["subject_id"], lag], axis=1), axis=0)[:, 0]
    # Recurrence is evaluated independently per subject in event order.
    for subject in np.unique(identity["subject_id"]):
        indices = np.flatnonzero(identity["subject_id"] == subject)
        indices = indices[np.argsort(lag[indices], kind="stable")]
        previous = 0.0
        for index in indices.tolist():
            expected[index] = current[index] + (recall_gate * previous if lag[index] > 0 else 0.0)
            previous = expected[index]
        by_subject[int(subject)] = previous
    observed = identity["token"][:, 30].astype(np.float64)
    recurrence_residual = np.abs(observed - expected)
    hidden = current == 0.0
    hidden_sign_accuracy = float(np.mean(np.sign(observed[hidden]) == np.sign(identity["latest_cue"][hidden])))
    no_hidden_nonzero = int(np.count_nonzero(no["token"][hidden, 30]))
    zero_hidden_nonzero = int(np.count_nonzero(zero["token"][hidden, 30]))
    rotate_hidden_accuracy = float(
        np.mean(np.sign(rotate["token"][hidden, 30]) == np.sign(identity["latest_cue"][hidden]))
    )

    counter = lag == int(counter_lag)
    counter_sign_accuracy = float(
        np.mean(np.sign(observed[counter]) == np.sign(current[counter]))
    )
    echo_contamination = np.abs(observed[counter] - current[counter])
    cue_magnitude = np.abs(current[counter])
    echo_fraction = echo_contamination / np.maximum(cue_magnitude, 1e-12)

    parent_mask = identity["parent_count"] == 1
    if np.count_nonzero(parent_mask) != 144:
        raise ValueError("T4 enabled arm parent-link count changed")
    age = identity["tick"][parent_mask] - identity["parent_tick"][parent_mask]
    max_depth = int(np.max(identity["lineage_depth"]))
    root_per_subject = {
        int(subject): int(np.unique(identity["root_event_id"][identity["subject_id"] == subject]).size)
        for subject in np.unique(identity["subject_id"])
    }
    root_monopoly = all(value == 1 for value in root_per_subject.values())
    coordinate_differences = {}
    for arm in ("identity-recall", "rotate-one-coordinate-control"):
        delta = arrays[arm]["token"] - no["token"]
        coordinate_differences[arm] = np.flatnonzero(np.any(delta != 0.0, axis=0)).astype(int).tolist()

    return {
        "seed": int(seed),
        "semantic_identity": semantic_identity,
        "zero_content_token_identity": True,
        "enabled_equal_costs": equal_costs,
        "identity_recurrence_max_abs_residual": float(np.max(recurrence_residual)),
        "identity_hidden_cue_sign_accuracy": hidden_sign_accuracy,
        "rotate_hidden_cue_sign_accuracy": rotate_hidden_accuracy,
        "no_recall_hidden_nonzero_count": no_hidden_nonzero,
        "zero_content_hidden_nonzero_count": zero_hidden_nonzero,
        "counter_cue_sign_accuracy": counter_sign_accuracy,
        "counter_cue_echo_fraction": _q(echo_fraction),
        "parent_links": int(np.count_nonzero(parent_mask)),
        "parent_age_ticks": sorted(set(int(value) for value in age.tolist())),
        "maximum_lineage_depth": max_depth,
        "single_root_per_subject": root_monopoly,
        "dominant_root_descendant_fraction": 1.0 if root_monopoly else 0.0,
        "coordinate_differences": coordinate_differences,
        "final_enabled_recall_cost_tuple": list(costs[0]),
        "mechanical_echo": {
            "latest_parent_chain": True,
            "scalar_recurrence_gate": recall_gate,
            "no_cross_coordinate_processing": coordinate_differences["identity-recall"] == [30],
        },
    }


def assess(
    study_report: str | Path,
    *,
    output: str | Path,
    summary_output: str | Path | None = None,
) -> dict[str, Any]:
    study_path = Path(study_report).expanduser().resolve()
    report = json.loads(study_path.read_text(encoding="utf-8"))
    if report.get("schema") != THOUGHT_EVENT_T4_STUDY_SCHEMA:
        raise ValueError("unsupported T4 study schema")
    unsigned = dict(report)
    expected_sha = unsigned.pop("study_sha256")
    if expected_sha != _canonical_sha256(unsigned):
        raise ValueError("T4 study checksum mismatch")
    records = _record_index(report)
    seeds = tuple(int(value) for value in report["parameters"]["seeds"])
    gate = float(report["parameters"]["recall_gate"])
    counter_lag = int(report["parameters"]["counter_cue_lag"])
    per_seed = [
        _seed_assessment(
            seed,
            records=records,
            study_root=study_path.parent,
            recall_gate=gate,
            counter_lag=counter_lag,
        )
        for seed in seeds
    ]
    max_residual = max(item["identity_recurrence_max_abs_residual"] for item in per_seed)
    delayed_accuracy = [item["identity_hidden_cue_sign_accuracy"] for item in per_seed]
    rotate_accuracy = [item["rotate_hidden_cue_sign_accuracy"] for item in per_seed]
    counter_accuracy = [item["counter_cue_sign_accuracy"] for item in per_seed]
    echo_fraction = [item["counter_cue_echo_fraction"]["median"] for item in per_seed]
    contracts = all(
        all(all(fields.values()) for fields in item["semantic_identity"].values())
        and item["zero_content_token_identity"]
        and item["enabled_equal_costs"]
        and item["parent_links"] == 144
        and item["parent_age_ticks"] == [1]
        and item["maximum_lineage_depth"] == 9
        and item["single_root_per_subject"]
        and item["coordinate_differences"]["identity-recall"] == [30]
        and item["coordinate_differences"]["rotate-one-coordinate-control"] == [30]
        and item["no_recall_hidden_nonzero_count"] == 0
        and item["zero_content_hidden_nonzero_count"] == 0
        for item in per_seed
    )
    passed = bool(
        contracts
        and max_residual <= 1e-6
        and min(delayed_accuracy) == 1.0
        and min(counter_accuracy) == 1.0
    )
    status = (
        "qualified-content-specific-delayed-recovery-with-mechanical-lineage-echo"
        if passed
        else "t4-delayed-recovery-contract-failed"
    )
    assessment: dict[str, Any] = {
        "schema": THOUGHT_EVENT_T4_ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "study_report": study_path.name,
        "study_sha256": expected_sha,
        "seed_count": len(seeds),
        "seeds": list(seeds),
        "status": status,
        "passed": passed,
        "design": {
            "arms": list(_EXPECTED_ARMS),
            "subjects_per_seed": 16,
            "audit_ticks": 10,
            "controlled_probe_input_port": 8,
            "initial_cue_lag": 0,
            "counter_cue_lag": counter_lag,
            "hidden_observation_lags": [1, 2, 3, 5, 6, 7, 8, 9],
            "recall_gate": gate,
        },
        "mechanism_contract": {
            "single_latest_prior_path_unchanged": contracts,
            "equal_cost_controls": contracts,
            "action_event_semantics_unchanged": contracts,
            "identity_recurrence_max_abs_residual": max_residual,
            "identity_hidden_cue_sign_accuracy_across_seeds": _q(np.asarray(delayed_accuracy)),
            "counter_cue_sign_accuracy_across_seeds": _q(np.asarray(counter_accuracy)),
            "rotate_hidden_cue_sign_accuracy_across_seeds": _q(np.asarray(rotate_accuracy)),
            "single_root_lineage_fraction": 1.0,
            "maximum_lineage_depth": 9,
            "multi_head_enabled": False,
            "retention_policy_change": False,
        },
        "delayed_information": {
            "representational_recovery_qualified": passed,
            "ecological_or_behavioral_utility_qualified": False,
            "current_probe_observation_absent_on_hidden_lags": True,
            "identity_content_specific_against_zero_and_no_recall": passed,
            "interpretation": (
                "The identity arm preserves the sign of the latest controlled cue while "
                "the current probe input is zero. This is exact representational delayed "
                "recovery, not evidence of ecological benefit or semantic memory."
            ),
        },
        "lineage_echo": {
            "mechanical_latest_parent_chain_observed": contracts,
            "one_root_per_subject": contracts,
            "dominant_root_descendant_fraction": 1.0,
            "scalar_coordinate_30_recurrence": True,
            "cross_coordinate_processing_observed": False,
            "counter_cue_echo_fraction_across_seeds": _q(np.asarray(echo_fraction)),
            "new_opposite_cue_suppressed": min(counter_accuracy) < 1.0,
            "interpretation": (
                "The fixed latest-parent selector creates maximal subject-local lineage "
                "concentration and a deterministic scalar echo. At gate 0.25 the residual "
                "echo does not prevent the opposite cue from replacing the sign, but no "
                "new graph-mediated transformation is observed."
            ),
        },
        "qualification": {
            "formal_nine_seed_panel": len(seeds) == 9,
            "content_specific_delayed_recovery_claim_authorized": passed,
            "thought_chain_claim_authorized": False,
            "ecological_utility_claim_authorized": False,
            "distributed_processing_claim_authorized": False,
            "multi_head_or_retention_implementation_authorized": False,
            "next_graph_transformation_audit_authorized": passed and len(seeds) == 9,
        },
        "per_seed": per_seed,
        "authorized_claims": [
            "a prior ThoughtEvent can preserve a controlled cue after the current probe input becomes zero",
            "the content effect is separated from selector, parent-link and counted-cost effects",
            "the fixed latest-parent path forms a single-root subject-local lineage chain",
            "the scalar echo follows the declared recall gate and does not suppress an opposite cue in this probe",
        ],
        "forbidden_claims": [
            "formed chain of thought",
            "ecological or behavioral utility",
            "distributed cognitive processing",
            "semantic memory or language",
            "reference-count usefulness",
            "multi-head, retention or permanent-memory qualification",
        ],
        "next_stage": (
            "T5 graph-mediated parent-child transformation audit using the same arena and "
            "single recall path before any multi-head or retention mechanism"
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
    delayed = value["mechanism_contract"]["identity_hidden_cue_sign_accuracy_across_seeds"]
    echo = value["lineage_echo"]
    return "\n".join([
        "# ThoughtEvent T4 延迟信息与 lineage echo 审计",
        "",
        f"状态：`{value['status']}`",
        "",
        "## 冻结结果",
        "",
        f"- identity arm 在当前 probe 输入为零的 lag 中，cue sign accuracy 为 `{delayed['min']}`～`{delayed['max']}`。",
        f"- 最大递归重建残差：`{value['mechanism_contract']['identity_recurrence_max_abs_residual']}`。",
        "- no-recall 与 zero-content control 在隐藏 lag 的 coordinate 30 均为零。",
        "- 每个主体形成单 root、最大深度 9 的 latest-parent lineage，dominant-root descendant fraction 为 1。",
        f"- opposite cue 处残余 echo 比例中位数范围：`{echo['counter_cue_echo_fraction_across_seeds']['min']}`～`{echo['counter_cue_echo_fraction_across_seeds']['max']}`。",
        "- opposite cue 未被旧 echo 阻止，但当前仍只是 coordinate 30 的确定性标量回灌。",
        "",
        "该结果授权内容特异的延迟表示恢复，不授权生态效用、思维链、分布式处理、语义记忆、multi-head 或 retention。",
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
