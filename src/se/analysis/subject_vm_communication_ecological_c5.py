"""Assess C5 instrumented ecological communication bridge.

C5 is a local-run prerequisite/ecological bridge.  The fixed C4b protocol is
scientific instrumentation, not an evolved language.  Assessment is target
bound and compares mechanism outcomes only on pair slots simultaneously
available in all twelve branches of a seed/task episode.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..experiments.subject_vm_communication_causal_c4 import CONDITIONS
from ..experiments.subject_vm_communication_causal_c4b import ARMS
from ..experiments.subject_vm_communication_ecological_c5 import (
    BRANCH_SCHEMA,
    SEEDS,
    SOURCE_SCHEMA,
    STUDY_SCHEMA,
    load_target,
)
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from .subject_vm_thought_event_t14_turnover import CHECKPOINT_CONTRACT

ASSESSMENT_SCHEMA = "se-subject-vm-communication-ecological-c5-assessment-v1"


def _verify_record(record: dict[str, Any], *, schema: str, sha_key: str) -> None:
    if record.get("schema") != schema:
        raise ValueError(f"unsupported C5 record schema: {record.get('schema')}")
    unsigned = dict(record)
    expected = str(unsigned.pop(sha_key))
    if expected != _canonical_sha256(unsigned):
        raise ValueError(f"C5 {schema} checksum mismatch")


def _episode_map(branch: dict[str, Any]) -> dict[int, dict[str, Any]]:
    return {int(item["task_index"]): item for item in branch["episodes"]}


def _outcome_map(episode: dict[str, Any]) -> dict[int, dict[str, Any]]:
    return {int(item["pair_slot"]): item for item in episode["outcomes"]}


def _reactive_health(branch: dict[str, Any]) -> tuple[bool, list[dict[str, Any]]]:
    passed = True
    details: list[dict[str, Any]] = []
    for metric in branch["checkpoint_records"]:
        tick = int(metric["tick"])
        if tick not in CHECKPOINT_CONTRACT:
            raise ValueError(f"C5 reactive checkpoint tick {tick} is not in the frozen T14 contract")
        alive, fraction, births, descendants, generation, founder = CHECKPOINT_CONTRACT[tick]
        item = {
            "tick": tick,
            "alive_count_met": int(metric["alive"]) >= alive,
            "alive_fraction_met": float(metric["alive_fraction_to_initial"]) >= fraction,
            "birth_turnover_met": float(metric["cumulative_births_per_initial"]) >= births,
            "living_descendants_met": float(metric["living_descendants_per_initial"]) >= descendants,
            "mean_generation_met": float(metric["mean_generation"]) >= generation,
            "founder_fraction_met": float(metric["founder_alive_fraction"]) <= founder,
        }
        item["ready"] = all(value for key, value in item.items() if key not in {"tick", "ready"})
        passed &= bool(item["ready"])
        details.append(item)
    return bool(passed), details


def _asymmetric_continuation(branch: dict[str, Any], target: dict[str, Any]) -> tuple[bool, list[dict[str, Any]]]:
    contract = target["validity_contract"]
    floor = float(contract["asymmetric_checkpoint_alive_fraction_noncollapse_floor"])
    passed = True
    details: list[dict[str, Any]] = []
    for metric in branch["checkpoint_records"]:
        item = {
            "tick": int(metric["tick"]),
            "alive_fraction_noncollapse": float(metric["alive_fraction_to_initial"]) >= floor,
        }
        item["ready"] = bool(item["alive_fraction_noncollapse"])
        passed &= item["ready"]
        details.append(item)
    final = branch["final_metrics"]
    checks = {
        "birth_turnover": float(final["cumulative_births_per_initial"]) >= float(contract["asymmetric_final_births_per_initial_floor"]),
        "living_descendants": float(final["living_descendants_per_initial"]) >= float(contract["asymmetric_final_living_descendants_per_initial_floor"]),
        "mean_generation": float(final["mean_generation"]) >= float(contract["asymmetric_final_mean_generation_floor"]),
        "founder_fraction": float(final["founder_alive_fraction"]) <= float(contract["asymmetric_final_founder_fraction_ceiling"]),
    }
    final_ready = all(checks.values())
    passed &= final_ready
    details.append({"tick": int(final["tick"]), "final_continuation": checks, "ready": final_ready})
    return bool(passed), details


def _q(values: list[float]) -> dict[str, float]:
    x = np.asarray(values, dtype=np.float64)
    return {"min": float(np.min(x)), "median": float(np.median(x)), "max": float(np.max(x))}


def assess(study_report: str | Path, target_path: str | Path) -> dict[str, Any]:
    study_path = Path(study_report).expanduser().resolve()
    study = json.loads(study_path.read_text(encoding="utf-8"))
    if study.get("schema") != STUDY_SCHEMA:
        raise ValueError("unsupported C5 study schema")
    unsigned = dict(study)
    study_sha = str(unsigned.pop("study_sha256"))
    if study_sha != _canonical_sha256(unsigned):
        raise ValueError("C5 study checksum mismatch")
    target = load_target(target_path)
    seeds = tuple(int(v) for v in target["seed_panel"])
    if str(study["target_registry_sha256"]) != str(target["registry_sha256"]):
        raise ValueError("C5 study/target identity mismatch")

    sources: dict[int, dict[str, Any]] = {}
    for source in study["source_records"]:
        _verify_record(source, schema=SOURCE_SCHEMA, sha_key="source_record_sha256")
        seed = int(source["seed"])
        if seed in sources:
            raise ValueError("duplicate C5 source seed")
        sources[seed] = source
    if set(sources) != set(seeds):
        raise ValueError("C5 source panel mismatch")
    source_contract_exact = True
    source_contract_records: list[dict[str, Any]] = []
    for seed, source in sorted(sources.items()):
        reservoirs = source["reservoirs"]
        sender = [item for item in reservoirs if item["role"] == "sender"]
        receiver = [item for item in reservoirs if item["role"] == "receiver"]
        registered = [int(value) for item in reservoirs for value in item["lineage_ids"]]
        background = [int(value) for value in source["background_lineages"]]
        exact = bool(
            int(source["initial_alive"]) == int(target["source_contract"]["initial_population"])
            and len(sender) == int(target["source_contract"]["sender_reservoir_count"])
            and len(receiver) == int(target["source_contract"]["receiver_reservoir_count"])
            and all(len(item["lineage_ids"]) == int(target["source_contract"]["lineages_per_reservoir"]) for item in reservoirs)
            and sorted(int(item["pair_slot"]) for item in sender) == list(range(12))
            and sorted(int(item["pair_slot"]) for item in receiver) == list(range(12))
            and len(registered) == int(target["source_contract"]["registered_founder_lineages"])
            and len(set(registered)) == len(registered)
            and len(background) == int(target["source_contract"]["background_founder_lineages"])
            and set(registered).isdisjoint(background)
            and bool(source["reservoir_assignment_result_independent"])
            and not bool(source["resource_or_lineage_feedback_used"])
        )
        source_contract_exact &= exact
        source_contract_records.append({"seed": seed, "exact": exact})

    branches: dict[tuple[int, str, str], dict[str, Any]] = {}
    for branch in study["branch_records"]:
        _verify_record(branch, schema=BRANCH_SCHEMA, sha_key="branch_record_sha256")
        key = (int(branch["seed"]), str(branch["condition"]), str(branch["arm"]))
        if key in branches:
            raise ValueError("duplicate C5 branch")
        source = sources[key[0]]
        if str(branch["source_record_sha256"]) != str(source["source_record_sha256"]):
            raise ValueError("C5 branch/source identity mismatch")
        branches[key] = branch
    expected = {(seed, condition, arm) for seed in seeds for condition in CONDITIONS for arm in ARMS}
    if set(branches) != expected:
        raise ValueError("C5 branch panel mismatch")

    # Validity: reactive must preserve full T14 substrate health.  Asymmetric
    # demographic divergence remains an outcome, so only non-collapse and real
    # turnover continuation are validity requirements.
    reactive_checks = []
    asymmetric_checks = []
    reactive_ready = 0
    asymmetric_ready = 0
    for seed in seeds:
        for arm in ARMS:
            ready, details = _reactive_health(branches[(seed, "receiver-current-visible", arm)])
            reactive_ready += int(ready)
            reactive_checks.append({"seed": seed, "arm": arm, "ready": ready, "checks": details})
            ready, details = _asymmetric_continuation(branches[(seed, "sender-only-asymmetric", arm)], target)
            asymmetric_ready += int(ready)
            asymmetric_checks.append({"seed": seed, "arm": arm, "ready": ready, "checks": details})
    validity_passed = reactive_ready == 36 and asymmetric_ready == 36

    # Branch/task accounting must reconstruct from the recorded pair outcomes.
    # This prevents aggregate final metrics from being accepted if pair-level
    # task consequences were lost or rewritten during a local run.
    accounting_exact = True
    accounting_records: list[dict[str, Any]] = []
    registered_damage = float(target["formal_panel"]["wrong_choice_integrity_consequence"])
    expected_task_ticks = [int(v) for v in target["formal_panel"]["task_ticks"]]
    expected_checkpoints = [int(v) for v in target["formal_panel"]["checkpoint_ticks"]]
    for key, branch in branches.items():
        seed, condition, arm = key
        episodes = sorted(branch["episodes"], key=lambda item: int(item["task_index"]))
        episode_shape_exact = bool(
            len(episodes) == len(expected_task_ticks)
            and [int(item["task_index"]) for item in episodes] == list(range(len(expected_task_ticks)))
            and [int(item["relative_tick"]) for item in episodes] == expected_task_ticks
            and [int(item["task_seed"]) for item in episodes]
            == [seed * 100 + index + 1 for index in range(len(expected_task_ticks))]
            and all(str(item["condition"]) == condition and str(item["arm"]) == arm for item in episodes)
            and all(bool(item["fixed_c4b_protocol_is_study_instrument"]) for item in episodes)
        )
        checkpoint_shape_exact = bool(
            [int(item["relative_tick"]) for item in branch["checkpoint_records"]] == expected_checkpoints
            and int(branch["relative_horizon_ticks"]) == int(target["formal_panel"]["horizon_ticks"])
        )
        completed_total = 0
        correct_total = 0
        energy_total = 0.0
        damage_total = 0.0
        pair_exact = True
        for episode in episodes:
            outcomes = episode["outcomes"]
            outcome_slots = [int(item["pair_slot"]) for item in outcomes]
            episode_exact = bool(
                len(set(outcome_slots)) == len(outcome_slots)
                and sorted(outcome_slots) == sorted(int(v) for v in episode["completed_pair_slots"])
                and int(episode["completed_count"]) == len(outcomes)
                and int(episode["correct_count"]) == sum(int(item["correct"]) for item in outcomes)
                and all(slot in set(int(v) for v in episode["available_pair_slots"]) for slot in outcome_slots)
            )
            for item in outcomes:
                correct_item = bool(item["correct"])
                damage = float(item["receiver_integrity_damage"])
                debit = float(item["sender_energy_debit"])
                expected_damage = 0.0 if correct_item else registered_damage
                episode_exact &= bool(
                    abs(damage - expected_damage) <= 1.0e-12
                    and debit >= 0.0
                    and abs((float(item["sender_energy_before"]) - float(item["sender_energy_after"])) - debit) <= 3.0e-6
                    and abs((float(item["receiver_integrity_before"]) - float(item["receiver_integrity_after"])) - damage) <= 3.0e-6
                )
            pair_exact &= episode_exact
            completed_total += len(outcomes)
            correct_total += sum(int(item["correct"]) for item in outcomes)
            energy_total += sum(float(item["sender_energy_debit"]) for item in outcomes)
            damage_total += sum(float(item["receiver_integrity_damage"]) for item in outcomes)
        final = branch["final_metrics"]
        totals_exact = bool(
            int(final["task_completed_total"]) == completed_total
            and int(final["task_correct_total"]) == correct_total
            and abs(float(final["task_sender_energy_debit_total"]) - energy_total) <= 1.0e-9
            and abs(float(final["task_receiver_integrity_damage_total"]) - damage_total) <= 1.0e-9
        )
        branch_exact = bool(episode_shape_exact and checkpoint_shape_exact and pair_exact and totals_exact)
        accounting_exact &= branch_exact
        accounting_records.append({
            "seed": seed, "condition": condition, "arm": arm,
            "episode_shape_exact": episode_shape_exact,
            "checkpoint_shape_exact": checkpoint_shape_exact,
            "pair_consequence_exact": pair_exact,
            "aggregate_totals_exact": totals_exact,
            "ready": branch_exact,
        })

    # Common pair support and mechanism accuracy.  Each seed/task uses the same
    # pair-slot intersection across all 12 branches, preventing arm-specific
    # attrition from changing the comparison sample.
    task_count = len(target["formal_panel"]["task_ticks"])
    minimum_support = 10**9
    support_records: list[dict[str, Any]] = []
    correct = defaultdict(int)
    denominators = defaultdict(int)
    energy_exact = True
    energy_records: list[dict[str, Any]] = []
    equal_cost_arms = (
        "intact-communication",
        "balanced-opposite-content-equal-cost",
        "zero-content-equal-cost",
        "transport-cut-equal-sender-cost",
        "receiver-cut-equal-sender-transport",
    )
    for seed in seeds:
        episodes = {
            (condition, arm): _episode_map(branches[(seed, condition, arm)])
            for condition in CONDITIONS
            for arm in ARMS
        }
        for task_index in range(task_count):
            completed_sets = [
                set(int(v) for v in episodes[(condition, arm)][task_index]["completed_pair_slots"])
                for condition in CONDITIONS
                for arm in ARMS
            ]
            common = set.intersection(*completed_sets)
            minimum_support = min(minimum_support, len(common))
            support_records.append({"seed": seed, "task_index": task_index, "common_pair_slots": sorted(common), "common_pair_support": len(common)})
            for condition in CONDITIONS:
                for arm in ARMS:
                    outcomes = _outcome_map(episodes[(condition, arm)][task_index])
                    correct[(condition, arm)] += sum(int(outcomes[slot]["correct"]) for slot in common)
                    denominators[(condition, arm)] += len(common)

                # Equal sender energy debit is checked pair-by-pair on the same
                # common support slots, not only by aggregate totals.
                maps = {arm: _outcome_map(episodes[(condition, arm)][task_index]) for arm in equal_cost_arms}
                task_energy_exact = True
                for slot in common:
                    values = [float(maps[arm][slot]["sender_energy_debit"]) for arm in equal_cost_arms]
                    if not np.allclose(values, values[0], rtol=0.0, atol=1.0e-12):
                        task_energy_exact = False
                        break
                energy_exact &= task_energy_exact
                energy_records.append({"seed": seed, "task_index": task_index, "condition": condition, "common_support": len(common), "equal_sender_energy_debit_exact": task_energy_exact})

    support_floor = int(target["validity_contract"]["minimum_common_pair_support"])
    support_passed = minimum_support >= support_floor
    fractions = {
        condition: {
            arm: (correct[(condition, arm)] / denominators[(condition, arm)] if denominators[(condition, arm)] else 0.0)
            for arm in ARMS
        }
        for condition in CONDITIONS
    }
    mechanism_target = target["mechanism_contract"]
    reactive_mechanism = all(
        fractions["receiver-current-visible"][arm] >= float(mechanism_target["reactive_all_arms_common_support_correct_fraction_floor"])
        for arm in ARMS
    )
    asymmetric_intact = fractions["sender-only-asymmetric"]["intact-communication"] >= float(mechanism_target["asymmetric_intact_common_support_correct_fraction_floor"])
    asymmetric_opposite = fractions["sender-only-asymmetric"]["balanced-opposite-content-equal-cost"] <= float(mechanism_target["asymmetric_balanced_opposite_common_support_correct_fraction_ceiling"])
    mechanism_passed = bool(reactive_mechanism and asymmetric_intact and asymmetric_opposite and energy_exact)

    # Registered ecological consequence: compare only the task damage explicitly
    # caused by the instrument.  Broader demographics/resource outcomes below
    # are descriptive and never scalarized into this gate.
    consequence_per_seed = []
    consequence_passed = True
    for seed in seeds:
        damage = {
            arm: float(branches[(seed, "sender-only-asymmetric", arm)]["final_metrics"]["task_receiver_integrity_damage_total"])
            for arm in ARMS
        }
        seed_passed = bool(
            damage["intact-communication"] < damage["zero-content-equal-cost"]
            and damage["intact-communication"] < damage["transport-cut-equal-sender-cost"]
            and damage["intact-communication"] < damage["no-direct-communication-no-projection-cost"]
        )
        consequence_passed &= seed_passed
        consequence_per_seed.append({"seed": seed, "damage_by_arm": damage, "registered_direction_passed": seed_passed})

    # Outcome reporting.  No required direction is imposed on these families.
    scalar_metrics = (
        "alive", "births_total", "deaths_total", "cumulative_births_per_initial",
        "living_descendants_per_initial", "mean_generation", "founder_alive_fraction",
        "energy_mean", "energy_sum", "integrity_mean", "integrity_sum",
        "task_sender_energy_debit_total", "task_receiver_integrity_damage_total",
    )
    ecological_outcomes: dict[str, Any] = {}
    for condition in CONDITIONS:
        ecological_outcomes[condition] = {}
        for arm in ARMS:
            finals = [branches[(seed, condition, arm)]["final_metrics"] for seed in seeds]
            item = {name: _q([float(value[name]) for value in finals]) for name in scalar_metrics}
            item["harvested_resources"] = [
                _q([float(value["harvested_resources"][index]) for value in finals]) for index in range(4)
            ]
            item["requested_harvest_resources"] = [
                _q([float(value["requested_harvest_resources"][index]) for value in finals]) for index in range(4)
            ]
            ecological_outcomes[condition][arm] = item

    # Report a task-demand difference-in-difference using the intact vs no-direct
    # contrast; it is descriptive, not an extra preregistered pass/fail gate.
    did = (
        fractions["sender-only-asymmetric"]["intact-communication"]
        - fractions["sender-only-asymmetric"]["no-direct-communication-no-projection-cost"]
        - (
            fractions["receiver-current-visible"]["intact-communication"]
            - fractions["receiver-current-visible"]["no-direct-communication-no-projection-cost"]
        )
    )

    study_contract = bool(
        study["c4b_fixed_protocol_used_only_as_study_instrument"]
        and study["sender_receiver_roles_are_study_only_reservoir_slots"]
        and not study["task_resource_bundle_injected"]
        and not study["single_resource_feedback_used"]
        and not study["entity_or_lineage_feedback_used"]
        and not study["communication_evolved_or_learned_in_study"]
        and not study["language_claim_authorized"]
        and not study["fitness_or_natural_selection_claim_authorized"]
        and all(not branch["task_resource_bundle_injected"] for branch in branches.values())
        and all(not branch["single_resource_feedback_used"] for branch in branches.values())
        and all(not branch["entity_or_lineage_feedback_used"] for branch in branches.values())
        and all(not branch["fixed_sender_receiver_role_inherited"] for branch in branches.values())
        and all(not branch["language_claim_authorized"] for branch in branches.values())
    )

    passed = bool(
        source_contract_exact
        and accounting_exact
        and validity_passed
        and support_passed
        and mechanism_passed
        and consequence_passed
        and study_contract
    )
    status = (
        "qualified-c5-instrumented-ecological-communication-bridge"
        if passed else "c5-instrumented-ecological-communication-bridge-not-qualified"
    )
    result: dict[str, Any] = {
        "schema": ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "passed": passed,
        "status": status,
        "study_sha256": study_sha,
        "target_registry_sha256": target["registry_sha256"],
        "source_count": len(seeds),
        "branch_count": len(branches),
        "source_contract": {
            "passed": source_contract_exact,
            "per_seed": source_contract_records,
        },
        "task_accounting_contract": {
            "passed": accounting_exact,
            "branch_records": accounting_records,
        },
        "validity_contract": {
            "reactive_required_branch_count": 36,
            "reactive_ready_branch_count": reactive_ready,
            "reactive_T14_health_passed": reactive_ready == 36,
            "asymmetric_required_branch_count": 36,
            "asymmetric_ready_branch_count": asymmetric_ready,
            "asymmetric_continuation_passed": asymmetric_ready == 36,
            "reactive_checks": reactive_checks,
            "asymmetric_checks": asymmetric_checks,
        },
        "paired_support_contract": {
            "required_minimum_common_pair_support": support_floor,
            "observed_minimum_common_pair_support": minimum_support,
            "every_episode_meets_common_support": support_passed,
            "support_records": support_records,
        },
        "mechanism_contract": {
            "correct_fraction_on_common_support": fractions,
            "reactive_all_arms_at_least_floor": reactive_mechanism,
            "asymmetric_intact_at_least_floor": asymmetric_intact,
            "asymmetric_balanced_opposite_at_most_ceiling": asymmetric_opposite,
            "equal_sender_energy_debit_exact": energy_exact,
            "energy_records": energy_records,
            "reactive_vs_asymmetric_intact_minus_no_direct_difference_in_difference": did,
            "passed": mechanism_passed,
        },
        "registered_ecological_consequence": {
            "all_sources_intact_receiver_task_damage_lower_than_zero_transport_no_direct": consequence_passed,
            "per_seed": consequence_per_seed,
        },
        "ecological_outcomes": ecological_outcomes,
        "study_contract": {
            "passed": study_contract,
            "fixed_C4b_protocol_only_scientific_instrument": True,
            "sender_receiver_roles_study_only": True,
            "task_resource_bundle_injected": False,
            "single_resource_feedback_used": False,
            "entity_or_lineage_feedback_used": False,
            "communication_evolved_or_learned_in_study": False,
            "scalar_composite_score_used": False,
        },
        "authorized_claims": ([
            "the qualified C4b causal communication instrument can be embedded into a real 256-founder birth/death turnover world while preserving preregistered paired support, sender physical debit and receiver task-consequence accounting",
            "under the fixed scientific-instrument protocol, asymmetric receivers retain the C4b communication-dependent action effect while reactive receivers remain correct without depending on communication content",
            "registered receiver task integrity damage is lower for intact communication than zero-content, transport-cut and no-direct controls on every qualified source",
        ] if passed else []),
        "forbidden_claims": [
            "the fixed C4b carrier protocol is an evolved or learned language",
            "sender/receiver roles evolved or are inherited",
            "communication improved general fitness or was naturally selected",
            "demographic or resource differences are a scalar communication value",
            "structured sensory ingress or ST-0 is implemented",
            "object reference, syntax or compositional language is qualified",
        ],
        "ecological_communication_bridge_qualified": passed,
        "evolved_communication_claim_authorized": False,
        "fitness_or_natural_selection_claim_authorized": False,
        "language_claim_authorized": False,
        "next_stage": (
            "If independently replicated or otherwise preregistered, separate fixed-instrument ecological consequence from evolution of sender/receiver signaling behavior; do not treat C5 as evolved communication."
            if passed else
            "Freeze the failed C5 boundary; do not tune support, hazard, carrier, receiver threshold, sender cost or resources after observing the panel."
        ),
    }
    result["assessment_sha256"] = _canonical_sha256(result)
    return result


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--study-report", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--summary-output")
    a = p.parse_args()
    result = assess(a.study_report, a.target)
    _write_json(Path(a.output), result)
    if a.summary_output:
        Path(a.summary_output).write_text(
            "# COMM-C5 ecological communication bridge\n\n"
            f"- status: `{result['status']}`\n"
            f"- passed: `{str(result['passed']).lower()}`\n"
            f"- common pair support minimum: `{result['paired_support_contract']['observed_minimum_common_pair_support']}`\n"
            f"- reactive valid branches: `{result['validity_contract']['reactive_ready_branch_count']}/36`\n"
            f"- asymmetric valid branches: `{result['validity_contract']['asymmetric_ready_branch_count']}/36`\n",
            encoding="utf-8",
        )
    print(json.dumps({
        "passed": result["passed"],
        "status": result["status"],
        "assessment_sha256": result["assessment_sha256"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
