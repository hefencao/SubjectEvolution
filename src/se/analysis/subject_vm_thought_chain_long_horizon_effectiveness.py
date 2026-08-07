"""Assess the sharded 1920-tick ordered thought-chain effectiveness panel."""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path
from typing import Any, Iterable

import numpy as np

from .. import __version__
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..experiments.subject_vm_thought_chain_action_prerequisite import ARMS
from ..experiments.subject_vm_thought_chain_long_horizon_effectiveness import (
    BRANCH_SCHEMA,
    STUDY_SCHEMA,
    load_registry,
)
from ..experiments.subject_vm_thought_chain_temporal_contingency_prerequisite import CONDITIONS

ASSESSMENT_SCHEMA = "se-subject-vm-thought-chain-long-horizon-effectiveness-assessment-v1"


def _load(path: str | Path) -> dict[str, Any]:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"expected JSON object: {path}")
    return payload


def _validate_canonical(payload: dict[str, Any], field: str, label: str) -> None:
    recorded = str(payload.get(field, ""))
    unsigned = dict(payload)
    unsigned.pop(field, None)
    if not recorded or recorded != _canonical_sha256(unsigned):
        raise ValueError(f"{label} checksum mismatch")


def _q(values: Iterable[float]) -> dict[str, float | None]:
    array = np.asarray(list(values), dtype=np.float64)
    if array.size == 0:
        return {"min": None, "median": None, "max": None}
    return {
        "min": float(np.min(array)),
        "median": float(np.median(array)),
        "max": float(np.max(array)),
    }


def _branch_index(study: dict[str, Any]) -> dict[tuple[int, str, str], dict[str, Any]]:
    result: dict[tuple[int, str, str], dict[str, Any]] = {}
    for branch in study["branches"]:
        if branch.get("schema") != BRANCH_SCHEMA:
            raise ValueError("unsupported long-horizon branch schema")
        _validate_canonical(branch, "branch_record_sha256", "long-horizon branch")
        key = (int(branch["seed"]), str(branch["condition"]), str(branch["arm"]))
        if key in result:
            raise ValueError(f"duplicate branch: {key}")
        result[key] = branch
    return result


def _episode_index(branch: dict[str, Any]) -> dict[int, dict[str, Any]]:
    result = {int(item["task_index"]): item for item in branch["episodes"]}
    if len(result) != len(branch["episodes"]):
        raise ValueError("duplicate task index in branch")
    return result


def _outcomes_by_slot(episode: dict[str, Any]) -> dict[int, dict[str, Any]]:
    result = {int(item["slot"]): item for item in episode["outcomes"]}
    if len(result) != len(episode["outcomes"]):
        raise ValueError("duplicate reservoir slot in episode")
    return result


def _reactive_health(
    branch: dict[str, Any], registry: dict[str, Any]
) -> tuple[bool, list[dict[str, Any]]]:
    contract = registry["validity_contract"]["reactive_each_formal_checkpoint"]
    checks: list[dict[str, Any]] = []
    passed = True
    for metrics in branch["checkpoint_records"]:
        item = {
            "relative_tick": int(metrics["relative_tick"]),
            "alive_count_met": int(metrics["alive"]) >= int(contract["alive_count_floor"]),
            "alive_fraction_met": float(metrics["alive_fraction_to_initial"])
            >= float(contract["alive_fraction_floor"]),
            "births_met": float(metrics["cumulative_births_per_initial"])
            >= float(contract["births_per_initial_floor"]),
            "living_descendants_met": float(metrics["living_descendants_per_initial"])
            >= float(contract["living_descendants_per_initial_floor"]),
            "mean_generation_met": float(metrics["mean_generation"])
            >= float(contract["mean_generation_floor"]),
            "founder_fraction_met": float(metrics["founder_alive_fraction"])
            <= float(contract["founder_fraction_ceiling"]),
        }
        item["ready"] = all(
            bool(value) for key, value in item.items() if key not in {"relative_tick", "ready"}
        )
        passed &= bool(item["ready"])
        checks.append(item)
    return passed, checks


def _delayed_health(
    branch: dict[str, Any], registry: dict[str, Any]
) -> tuple[bool, list[dict[str, Any]]]:
    contract = registry["validity_contract"]
    checks: list[dict[str, Any]] = []
    passed = True
    for metrics in branch["checkpoint_records"]:
        item = {
            "relative_tick": int(metrics["relative_tick"]),
            "alive_fraction_noncollapse": float(metrics["alive_fraction_to_initial"])
            >= float(contract["delayed_each_checkpoint_alive_fraction_noncollapse_floor"]),
        }
        item["ready"] = bool(item["alive_fraction_noncollapse"])
        passed &= bool(item["ready"])
        checks.append(item)
    final = branch["final_metrics"]
    final_check = {
        "relative_tick": int(final["relative_tick"]),
        "birth_turnover": float(final["cumulative_births_per_initial"])
        >= float(contract["delayed_final_births_per_initial_floor"]),
        "living_descendants": float(final["living_descendants_per_initial"])
        >= float(contract["delayed_final_living_descendants_per_initial_floor"]),
        "mean_generation": float(final["mean_generation"])
        >= float(contract["delayed_final_mean_generation_floor"]),
        "founder_fraction": float(final["founder_alive_fraction"])
        <= float(contract["delayed_final_founder_fraction_ceiling"]),
    }
    final_check["ready"] = all(
        bool(value) for key, value in final_check.items() if key not in {"relative_tick", "ready"}
    )
    passed &= bool(final_check["ready"])
    checks.append(final_check)
    return passed, checks


def _paired_support_and_mechanism(
    study: dict[str, Any], registry: dict[str, Any], branches: dict[tuple[int, str, str], dict[str, Any]]
) -> tuple[dict[str, Any], dict[int, dict[str, dict[str, list[bool]]]]]:
    panel = registry["formal_panel"]
    task_ticks = [int(v) for v in panel["task_ticks"]]
    tasks_per_block = int(panel["tasks_per_block"])
    minimum = int(registry["validity_contract"]["every_episode_common_support_floor"])
    common_records: list[dict[str, Any]] = []
    correctness: dict[int, dict[str, dict[str, list[bool]]]] = {
        block: {
            condition: {arm: [] for arm in panel["arms"]}
            for condition in panel["conditions"]
        }
        for block in range(int(panel["task_blocks"]))
    }
    minimum_observed = int(registry["shared_source_contract"]["reservoir_count"])
    all_passed = True
    for seed in registry["source_panel"]:
        episode_indexes = {
            (condition, arm): _episode_index(branches[(int(seed), str(condition), str(arm))])
            for condition in panel["conditions"]
            for arm in panel["arms"]
        }
        for task_index, relative_tick in enumerate(task_ticks):
            slot_sets = [
                set(int(v) for v in episode_indexes[(condition, arm)][task_index]["completed_reservoir_slots"])
                for condition in panel["conditions"]
                for arm in panel["arms"]
            ]
            common = set.intersection(*slot_sets) if slot_sets else set()
            count = len(common)
            minimum_observed = min(minimum_observed, count)
            passed = count >= minimum
            all_passed &= passed
            common_records.append(
                {
                    "seed": int(seed),
                    "task_index": task_index,
                    "relative_tick": relative_tick,
                    "common_slots": sorted(common),
                    "common_support_count": count,
                    "support_floor": minimum,
                    "passed": passed,
                }
            )
            block = task_index // tasks_per_block
            for condition in panel["conditions"]:
                for arm in panel["arms"]:
                    outcomes = _outcomes_by_slot(episode_indexes[(condition, arm)][task_index])
                    correctness[block][condition][arm].extend(
                        bool(outcomes[slot]["correct"]) for slot in sorted(common)
                    )
    return (
        {
            "every_episode_common_support_passed": all_passed,
            "minimum_common_support_observed": minimum_observed,
            "required_floor": minimum,
            "episode_records": common_records,
        },
        correctness,
    )


def _mechanism_contract(
    correctness: dict[int, dict[str, dict[str, list[bool]]]], registry: dict[str, Any]
) -> dict[str, Any]:
    contract = registry["mechanism_qualification_per_480_block"]
    blocks: list[dict[str, Any]] = []
    passed = True
    for block, by_condition in sorted(correctness.items()):
        fractions = {
            condition: {
                arm: (
                    float(np.mean(np.asarray(values, dtype=np.float64))) if values else 0.0
                )
                for arm, values in by_arm.items()
            }
            for condition, by_arm in by_condition.items()
        }
        reactive = fractions["reactive-current-visible"]
        delayed = fractions["delayed-single-cue"]
        reactive_all = all(
            value >= float(contract["reactive_all_arms_correct_fraction_floor"])
            for value in reactive.values()
        )
        delayed_intact = delayed["intact-chain"] >= float(
            contract["delayed_intact_correct_fraction_floor"]
        )
        intact_minus_shuffled = (
            delayed["intact-chain"] - delayed["shuffled-chain-equal-cost"]
        )
        contrast_passed = intact_minus_shuffled >= float(
            contract["delayed_intact_minus_shuffled_floor"]
        )
        reactive_contrast = reactive["intact-chain"] - reactive["shuffled-chain-equal-cost"]
        interaction = intact_minus_shuffled - reactive_contrast
        interaction_passed = interaction >= float(
            contract["delayed_minus_reactive_intact_minus_shuffled_interaction_floor"]
        )
        block_passed = reactive_all and delayed_intact and contrast_passed and interaction_passed
        passed &= block_passed
        blocks.append(
            {
                "block": block + 1,
                "correct_choice_fraction": fractions,
                "reactive_all_arms_passed": reactive_all,
                "delayed_intact_passed": delayed_intact,
                "delayed_intact_minus_shuffled": intact_minus_shuffled,
                "delayed_intact_minus_shuffled_passed": contrast_passed,
                "delayed_minus_reactive_interaction": interaction,
                "interaction_passed": interaction_passed,
                "passed": block_passed,
            }
        )
    return {"all_four_blocks_passed": passed, "blocks": blocks}


def _cost_contract(study: dict[str, Any], registry: dict[str, Any], branches: dict[tuple[int, str, str], dict[str, Any]]) -> dict[str, Any]:
    scale = float(registry["formal_panel"]["study_only_thought_compute_energy_scale"])
    exact = True
    no_thought_zero = True
    cut_bounded = True
    energy_exact = True
    records: list[dict[str, Any]] = []
    for seed in registry["source_panel"]:
        for condition in registry["formal_panel"]["conditions"]:
            episodes = {
                arm: _episode_index(branches[(int(seed), str(condition), str(arm))])
                for arm in registry["formal_panel"]["arms"]
            }
            for task_index in range(len(registry["formal_panel"]["task_ticks"])):
                costs = {
                    arm: int(episodes[arm][task_index]["thought_cost_units_per_subject"])
                    for arm in registry["formal_panel"]["arms"]
                }
                energies = {
                    arm: float(episodes[arm][task_index]["thought_energy_per_subject"])
                    for arm in registry["formal_panel"]["arms"]
                }
                equal = (
                    costs["intact-chain"]
                    == costs["shuffled-chain-equal-cost"]
                    == costs["zero-content-equal-cost"]
                )
                no_zero = costs["no-thought-no-cost"] == 0 and energies["no-thought-no-cost"] == 0.0
                cut_ok = 0 <= costs["cut-chain"] <= costs["intact-chain"]
                formula = all(abs(energies[arm] - costs[arm] * scale) <= 1.0e-12 for arm in costs)
                exact &= equal
                no_thought_zero &= no_zero
                cut_bounded &= cut_ok
                energy_exact &= formula
                records.append(
                    {
                        "seed": int(seed),
                        "condition": str(condition),
                        "task_index": task_index,
                        "cost_units_per_subject": costs,
                        "intact_shuffle_zero_exact": equal,
                        "no_thought_zero": no_zero,
                        "cut_bounded": cut_ok,
                        "energy_formula_exact": formula,
                    }
                )
    return {
        "intact_shuffle_zero_cost_exact": exact,
        "no_thought_zero_cost_exact": no_thought_zero,
        "cut_cost_bounded": cut_bounded,
        "energy_formula_exact": energy_exact,
        "energy_per_cost_unit": scale,
        "records": records,
        "passed": exact and no_thought_zero and cut_bounded and energy_exact,
    }


def _environment_contract(study: dict[str, Any]) -> dict[str, Any]:
    branches = study["branches"]
    return {
        "task_resource_bundle_injected": any(bool(item["task_resource_bundle_injected"]) for item in branches),
        "single_resource_feedback_used": any(bool(item["single_resource_feedback_used"]) for item in branches),
        "entity_or_lineage_feedback_used": any(bool(item["entity_or_lineage_feedback_used"]) for item in branches),
        "communication_enabled": any(bool(item["communication_enabled"]) for item in branches),
        "secondary_two_cue_environment_enabled": any(
            bool(item["secondary_two_cue_environment_enabled"]) for item in branches
        ),
        "passed": all(
            not bool(item["task_resource_bundle_injected"])
            and not bool(item["single_resource_feedback_used"])
            and not bool(item["entity_or_lineage_feedback_used"])
            and not bool(item["communication_enabled"])
            and not bool(item["secondary_two_cue_environment_enabled"])
            for item in branches
        ),
    }


def _ecological_consequence(registry: dict[str, Any], branches: dict[tuple[int, str, str], dict[str, Any]]) -> dict[str, Any]:
    records = []
    passed = True
    for seed in registry["source_panel"]:
        damage = {
            arm: float(branches[(int(seed), "delayed-single-cue", arm)]["final_metrics"]["task_integrity_damage_total"])
            for arm in registry["formal_panel"]["arms"]
        }
        lower_than_shuffled = damage["intact-chain"] < damage["shuffled-chain-equal-cost"]
        lower_than_zero = damage["intact-chain"] < damage["zero-content-equal-cost"]
        passed &= lower_than_shuffled and lower_than_zero
        records.append(
            {
                "seed": int(seed),
                "task_integrity_damage": damage,
                "intact_lower_than_shuffled": lower_than_shuffled,
                "intact_lower_than_zero": lower_than_zero,
                "passed": lower_than_shuffled and lower_than_zero,
            }
        )
    return {"passed": passed, "per_source": records}


def _outcome_summary(registry: dict[str, Any], branches: dict[tuple[int, str, str], dict[str, Any]]) -> dict[str, Any]:
    scalar_fields = (
        "alive",
        "births_total",
        "deaths_total",
        "living_descendants_per_initial",
        "mean_generation",
        "founder_alive_fraction",
        "integrity_sum",
        "integrity_mean",
        "energy_sum",
        "energy_mean",
        "task_integrity_damage_total",
        "task_thought_energy_total",
    )
    grouped: dict[str, Any] = {}
    for condition in registry["formal_panel"]["conditions"]:
        grouped[condition] = {}
        for arm in registry["formal_panel"]["arms"]:
            finals = [
                branches[(int(seed), str(condition), str(arm))]["final_metrics"]
                for seed in registry["source_panel"]
            ]
            grouped[condition][arm] = {
                field: _q(float(item[field]) for item in finals) for field in scalar_fields
            }
            grouped[condition][arm]["harvested_resources"] = [
                _q(float(item["harvested_resources"][channel]) for item in finals)
                for channel in range(4)
            ]
            grouped[condition][arm]["requested_harvest_resources"] = [
                _q(float(item["requested_harvest_resources"][channel]) for item in finals)
                for channel in range(4)
            ]
    paired: list[dict[str, Any]] = []
    for seed in registry["source_panel"]:
        intact = branches[(int(seed), "delayed-single-cue", "intact-chain")]["final_metrics"]
        for control in ("cut-chain", "shuffled-chain-equal-cost", "zero-content-equal-cost", "no-thought-no-cost"):
            other = branches[(int(seed), "delayed-single-cue", control)]["final_metrics"]
            paired.append(
                {
                    "seed": int(seed),
                    "contrast": f"intact-minus-{control}",
                    "differences": {
                        field: float(intact[field]) - float(other[field]) for field in scalar_fields
                    },
                    "harvested_resource_differences": [
                        float(intact["harvested_resources"][channel])
                        - float(other["harvested_resources"][channel])
                        for channel in range(4)
                    ],
                    "requested_resource_differences": [
                        float(intact["requested_harvest_resources"][channel])
                        - float(other["requested_harvest_resources"][channel])
                        for channel in range(4)
                    ],
                }
            )
    return {
        "group_ranges": grouped,
        "paired_delayed_differences": paired,
        "scalar_composite_score_used": False,
        "demographic_direction_required": False,
        "resource_direction_required": False,
    }


def assess(
    study_report: str | Path,
    registry_path: str | Path,
) -> dict[str, Any]:
    study_path = Path(study_report).resolve()
    registry_path = Path(registry_path).resolve()
    study = _load(study_path)
    registry = load_registry(registry_path)
    if study.get("schema") != STUDY_SCHEMA:
        raise ValueError("unsupported long-horizon study schema")
    _validate_canonical(study, "study_sha256", "long-horizon study")
    if str(study["registry_sha256"]) != str(registry["registry_sha256"]):
        raise ValueError("study/registry identity mismatch")
    if int(study["source_count"]) != 6 or int(study["branch_count"]) != 60:
        raise ValueError("formal study panel is incomplete")
    branches = _branch_index(study)
    expected = {
        (int(seed), str(condition), str(arm))
        for seed in registry["source_panel"]
        for condition in registry["formal_panel"]["conditions"]
        for arm in registry["formal_panel"]["arms"]
    }
    if set(branches) != expected:
        raise ValueError("formal branch identity panel mismatch")

    support, correctness = _paired_support_and_mechanism(study, registry, branches)
    mechanism = _mechanism_contract(correctness, registry)
    cost = _cost_contract(study, registry, branches)
    environment = _environment_contract(study)

    reactive_checks = []
    delayed_checks = []
    reactive_passed = True
    delayed_passed = True
    for key, branch in sorted(branches.items()):
        if key[1] == "reactive-current-visible":
            ready, checks = _reactive_health(branch, registry)
            reactive_passed &= ready
            reactive_checks.append({"seed": key[0], "arm": key[2], "ready": ready, "checks": checks})
        else:
            ready, checks = _delayed_health(branch, registry)
            delayed_passed &= ready
            delayed_checks.append({"seed": key[0], "arm": key[2], "ready": ready, "checks": checks})
    validity = {
        "reactive_required_count": 30,
        "reactive_ready_count": sum(int(item["ready"]) for item in reactive_checks),
        "reactive_all_ready": reactive_passed,
        "delayed_required_count": 30,
        "delayed_ready_count": sum(int(item["ready"]) for item in delayed_checks),
        "delayed_all_ready": delayed_passed,
        "reactive_checks": reactive_checks,
        "delayed_checks": delayed_checks,
        "alive_is_outcome_not_equalized_across_delayed_arms": True,
    }
    ecological = _ecological_consequence(registry, branches)
    outcomes = _outcome_summary(registry, branches)

    passed = bool(
        support["every_episode_common_support_passed"]
        and mechanism["all_four_blocks_passed"]
        and cost["passed"]
        and environment["passed"]
        and reactive_passed
        and delayed_passed
        and ecological["passed"]
    )
    status = (
        "qualified-1920-tick-ordered-thought-chain-ecological-effectiveness"
        if passed
        else "long-horizon-ordered-thought-chain-effectiveness-not-qualified"
    )
    payload: dict[str, Any] = {
        "schema": ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "passed": passed,
        "status": status,
        "study_sha256": study["study_sha256"],
        "registry_sha256": registry["registry_sha256"],
        "authorization_source": registry["authorization_source"],
        "source_count": 6,
        "branch_count": 60,
        "paired_support_contract": support,
        "mechanism_contract": mechanism,
        "cost_contract": cost,
        "environment_contract": environment,
        "causal_validity_contract": validity,
        "registered_ecological_consequence": ecological,
        "ecological_outcomes": outcomes,
        "authorized_claims": [
            "ordered own ThoughtEvent chains have a preregistered task-demand-specific effect across all four 480-tick blocks if and only if this assessment passes",
            "task integrity consequences and ecological outcomes are reported separately without scalarization",
        ],
        "forbidden_claims": [
            "fitness, natural selection, general intelligence, language or value",
            "communication benefit or two-cue compositional reasoning",
            "a universal demographic or resource-acquisition direction",
            "runtime default changes based on this study alone",
        ],
        "communication_panel_authorized": False,
        "secondary_two_cue_panel_authorized": False,
        "runtime_default_change_authorized": False,
        "next_stage": (
            "Freeze the formal evidence boundary and separately qualify SignalEvent mapping before any communication factorial."
            if passed
            else
            "Do not tune resources, seeds, hazard, support or thought cost after observation; inspect the preregistered failed gate."
        ),
    }
    payload["assessment_sha256"] = _canonical_sha256(payload)
    return payload


def summary_markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# 1920-tick ordered thought-chain effectiveness",
        "",
        f"- status: `{payload['status']}`",
        f"- passed: `{str(payload['passed']).lower()}`",
        f"- study SHA-256: `{payload['study_sha256']}`",
        f"- assessment SHA-256: `{payload['assessment_sha256']}`",
        "",
        "## Formal gates",
        "",
        f"- paired support minimum: `{payload['paired_support_contract']['minimum_common_support_observed']}`",
        f"- all four mechanism blocks: `{str(payload['mechanism_contract']['all_four_blocks_passed']).lower()}`",
        f"- reactive validity: `{payload['causal_validity_contract']['reactive_ready_count']}/30`",
        f"- delayed continuation: `{payload['causal_validity_contract']['delayed_ready_count']}/30`",
        f"- cost contract: `{str(payload['cost_contract']['passed']).lower()}`",
        f"- registered integrity consequence: `{str(payload['registered_ecological_consequence']['passed']).lower()}`",
        "",
        "Ecological outcomes are reported as separate families; no scalar composite score is used.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-report", required=True)
    parser.add_argument("--registry", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--summary-output")
    args = parser.parse_args()
    result = assess(args.study_report, args.registry)
    _write_json(Path(args.output), result)
    if args.summary_output:
        Path(args.summary_output).write_text(summary_markdown(result), encoding="utf-8")
    print(
        json.dumps(
            {
                "passed": result["passed"],
                "status": result["status"],
                "assessment_sha256": result["assessment_sha256"],
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
