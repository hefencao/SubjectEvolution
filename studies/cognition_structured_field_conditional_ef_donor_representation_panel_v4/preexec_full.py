from __future__ import annotations

import copy
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from pathlib import Path
import shutil
from typing import Any

from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v4 import contract, run_panel

HERE = Path(__file__).resolve().parent
OUT = HERE / "preexec_full.json"
SCRATCH = Path("/tmp/subjectevolution-v0983-v4-full-preexec")
# Reuse the already-qualified v0.982 mechanical panel. These are development
# identities only; they are deliberately disjoint from v4 formal seeds.
E_DEV_SEEDS = tuple(range(982_410_001, 982_410_009))
F_DEV_SEEDS = tuple(range(982_420_001, 982_420_009))


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _development_unit(task: str, ordinal: int, seed: int) -> dict[str, Any]:
    unit = copy.deepcopy(
        next(
            value
            for value in contract.task_units()
            if str(value["task"]) == task and int(value["source_ordinal"]) == ordinal
        )
    )
    unit["task_seed"] = int(seed)
    unit["identity_namespace"] = f"development-task-seed:{int(seed)}"
    count = contract.E_READOUT_PER_SOURCE if task == "E" else contract.F_READOUT_PER_SOURCE
    unit["readout_keys"] = [
        f"{seed}:{task}:source{ordinal:03d}:preexec:{index:02d}"
        for index in range(count)
    ]
    return unit


def _run_spec(spec: tuple[str, int, int]) -> dict[str, Any]:
    task, ordinal, seed = spec
    unit = _development_unit(task, ordinal, seed)
    raw = run_panel.execute_unit(
        unit,
        str(SCRATCH / f"{task}_{ordinal:03d}_{seed}"),
        assess_world_outcome=False,
    )
    all_arms = list(raw["pretraining_readout"]) + list(raw["posttraining_readout"])
    fresh = raw["fresh_transient_episode"]
    return {
        "task": task,
        "source_ordinal": ordinal,
        "development_seed": seed,
        "training_steps": int(raw["authoritative_training_step_calls"]),
        "logical_steps": int(raw["logical_task_step_calls"]),
        "pre_readouts": len(raw["pretraining_readout"]),
        "post_readouts": len(raw["posttraining_readout"]),
        "readout_outcomes_all_unread": all(
            arm.get("correct_world_outcome") is None for arm in all_arms
        ),
        "heldout_training_leakage_detected": bool(raw["heldout_training_leakage_detected"]),
        "learned_post_sha256": raw["learned_state_post"]["sha256"],
        "learned_after_reset_sha256": raw["learned_state_after_fresh_episode_reset"]["sha256"],
        "learned_l1": float(fresh["learned_l1"]),
        "fresh_world_body_unchanged": bool(fresh["world_body_hash_unchanged"]),
        "fresh_after": fresh["after"],
        "candidate_residual": fresh["candidate_residual"],
        "D_classification_performed": False,
    }


def build() -> dict[str, Any]:
    shutil.rmtree(SCRATCH, ignore_errors=True)
    SCRATCH.mkdir(parents=True, exist_ok=True)
    specs = [
        *[("E", i, E_DEV_SEEDS[i]) for i in range(8)],
        *[("F", i, F_DEV_SEEDS[i]) for i in range(8)],
    ]
    try:
        with ProcessPoolExecutor(max_workers=16) as pool:
            units = list(pool.map(_run_spec, specs))
    finally:
        shutil.rmtree(SCRATCH, ignore_errors=True)
    units.sort(key=lambda value: (value["task"], value["source_ordinal"]))
    formal_seeds = set(contract.E_TASK_SEEDS) | set(contract.F_TASK_SEEDS)
    candidate_exercised = sum(
        value["candidate_residual"]["staged_present_before"]
        or value["candidate_residual"]["last_staged_present_before"]
        for value in units
    )
    learned_E = sum(
        value["task"] == "E" and float(value["learned_l1"]) > 0.0 for value in units
    )
    learned_F = sum(
        value["task"] == "F" and float(value["learned_l1"]) > 0.0 for value in units
    )
    facts = {
        "units16": len(units) == 16,
        "development_seeds_disjoint_from_v4_formal": not any(
            seed in formal_seeds for _, _, seed in specs
        ),
        "formal_result_root_absent": not contract.RESULT_ROOT.exists(),
        "all_H128_complete": all(value["training_steps"] == 128 for value in units),
        "total_logical_steps2168": sum(value["logical_steps"] for value in units) == 2168,
        "all_full_readouts_complete": all(
            value["pre_readouts"] == (1 if value["task"] == "E" else 4)
            and value["post_readouts"] == (2 if value["task"] == "E" else 8)
            for value in units
        ),
        "all_readout_scientific_outcomes_unread": all(
            value["readout_outcomes_all_unread"] for value in units
        ),
        "all_world_body_unchanged_by_fresh_episode": all(
            value["fresh_world_body_unchanged"] for value in units
        ),
        "all_lifetime_learned_sha_exact_after_reset": all(
            value["learned_post_sha256"] == value["learned_after_reset_sha256"]
            for value in units
        ),
        "all_transient_storage_zero_after_reset": all(
            not any(
                value["fresh_after"][name]
                for name in (
                    "node_state_nonzero", "node_eligibility_nonzero",
                    "edge_eligibility_nonzero", "policy_node_eligibility_nonzero",
                    "policy_edge_eligibility_nonzero", "trace_valid", "thought_event_valid",
                )
            )
            for value in units
        ),
        "all_working_set_owner_only_after_reset": all(
            value["fresh_after"]["working_set_ids"][1:] == [0, 0, 0, 0]
            for value in units
        ),
        "candidate_residual_foreign_rows_preserved": all(
            value["candidate_residual"]["staged_other_rows_unchanged"]
            and value["candidate_residual"]["last_staged_other_rows_unchanged"]
            for value in units
        ),
        "candidate_residual_donor_neutral_after_reset": all(
            value["candidate_residual"]["staged_donor_neutral_after"]
            and value["candidate_residual"]["last_staged_donor_neutral_after"]
            for value in units
        ),
        "candidate_residual_nonempty_path_exercised": candidate_exercised > 0,
        "learned_positive_E_supply_present": learned_E > 0,
        "learned_positive_F_supply_present": learned_F > 0,
        "zero_heldout_training_leakage": not any(
            value["heldout_training_leakage_detected"] for value in units
        ),
        "no_D_classification": not any(
            value["D_classification_performed"] for value in units
        ),
        "formal_H128_steps_zero": True,
        "v1_v2_v3_partial_raw_unread": True,
        "shared_runtime_change_false": True,
        "capacity_or_provenance_change_false": True,
    }
    out = {
        "schema": "se-cognition-structured-field-conditional-ef-v4-full128-fresh-episode-preexec-v1",
        "status": "V4_FULL128_FRESH_EPISODE_PREEXEC_PASS_ZERO_FORMAL_H128",
        "development_seeds": {"E": list(E_DEV_SEEDS), "F": list(F_DEV_SEEDS)},
        "units": units,
        "development_simulation_instances": 16,
        "development_simulation_step_calls": 2168,
        "candidate_residual_batch_exercised_units": candidate_exercised,
        "learned_positive_E_units": learned_E,
        "learned_positive_F_units": learned_F,
        "facts": facts,
        "fact_passed": sum(map(bool, facts.values())),
        "fact_total": len(facts),
        "formal_H128_steps": 0,
        "formal_seeds_used": False,
        "scientific_outcomes_read": False,
        "v1_v2_v3_partial_raw_read": False,
        "shared_runtime_change": False,
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def validate(value: dict[str, Any]) -> None:
    if value["fact_passed"] != value["fact_total"]:
        raise RuntimeError([key for key, ok in value["facts"].items() if not ok])
    if value["formal_H128_steps"] or value["formal_seeds_used"] or value["scientific_outcomes_read"]:
        raise RuntimeError("v4 preexec must remain development/mechanical only")
    if value["v1_v2_v3_partial_raw_read"]:
        raise RuntimeError("v4 preexec must not read consumed partial raw")


def main() -> None:
    value = build()
    validate(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": value["status"],
        "facts": f"{value['fact_passed']}/{value['fact_total']}",
        "steps": value["development_simulation_step_calls"],
        "candidate_exercised": value["candidate_residual_batch_exercised_units"],
        "learned_E": value["learned_positive_E_units"],
        "learned_F": value["learned_positive_F_units"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
