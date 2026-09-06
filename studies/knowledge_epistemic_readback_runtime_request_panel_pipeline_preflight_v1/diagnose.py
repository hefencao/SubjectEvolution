"""Development-only diagnostic for the v0.649 exact-F1 request-panel pipeline preflight."""
from __future__ import annotations

import argparse
from dataclasses import replace
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import numpy as np

import se.experiments.catalytic_feedback_network_incubation_f1 as f1
from studies.knowledge_epistemic_readback_activation_composition_preflight_v1.preflight import (
    compose_f1_epistemic,
)

HERE = Path(__file__).resolve().parent
SEED = 5201
ARM = f1.ARMS[0]


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _joint_newborn(simulation: Any) -> tuple[int, int] | None:
    allocation = simulation.last_birth_allocation
    storage = simulation.subject_vm.storage
    if allocation is None or storage is None or allocation.size == 0:
        return None
    found: list[tuple[int, int]] = []
    for row, entity_id in zip(
        np.asarray(allocation.slots, dtype=np.int32).tolist(),
        np.asarray(allocation.offspring_entity_ids, dtype=np.uint64).tolist(),
        strict=True,
    ):
        if not bool(simulation.entities.alive[row]):
            continue
        expressed = np.asarray(storage.node_expressed[row], dtype=bool)
        query = bool(np.any(expressed & (storage.node_epistemic_query_port[row] >= 0)))
        request = bool(
            np.any(expressed & (storage.node_epistemic_request_gate[row] != 0.0))
        )
        if query and request:
            found.append((int(entity_id), int(row)))
    return min(found) if found else None


def diagnose(*, composed: bool) -> dict[str, Any]:
    parameters = f1.Parameters()
    original_formal = f1._formal_cfg
    original_step = f1.Simulation.step
    state: dict[str, Any] = {
        "phase_step_calls": 0,
        "first_joint_newborn_entity_id": 0,
        "first_joint_newborn_birth_phase_step": 0,
    }

    def composed_formal(*, seed: int, p: f1.Parameters):
        if p != f1.Parameters():
            raise RuntimeError("v0.649 diagnostic requires default F1 parameters")
        cfg = compose_f1_epistemic(
            outer_mutation_probability=float(p.ecological_topology_mutation_probability)
        )
        return replace(cfg, run=replace(cfg.run, seed=int(seed)))

    def step_wrapper(simulation: Any, *args: Any, **kwargs: Any):
        phase_step = int(state["phase_step_calls"]) + 1
        state["phase_step_calls"] = phase_step
        try:
            result = original_step(simulation, *args, **kwargs)
        except ValueError as exc:
            if "working-set objective-item target identity is stale" not in str(exc):
                raise
            owner = simulation.subject_vm.entity_relation_working_set_owner
            if owner is None:
                raise RuntimeError("stale-target failure has no working-set owner") from exc
            live = {
                int(simulation.entities.entity_id[row]): int(
                    simulation.entities.primary_subject_id[row]
                )
                for row in np.flatnonzero(simulation.entities.alive).tolist()
            }
            stale_items: list[dict[str, int | None]] = []
            for row, slot in np.argwhere(owner.objective_item_valid).tolist():
                target_entity = int(owner.objective_item_target_entity_id[row, slot])
                target_subject = int(owner.objective_item_target_subject_id[row, slot])
                if target_entity != 0 and live.get(target_entity) != target_subject:
                    stale_items.append(
                        {
                            "owner_entity_id": int(owner.owner_entity_id[row]),
                            "owner_subject_id": int(owner.owner_subject_id[row]),
                            "objective_item_slot": int(slot),
                            "objective_item_id": int(owner.objective_item_identity[row, slot]),
                            "parent_item_id": int(
                                owner.objective_item_parent_identity[row, slot]
                            ),
                            "target_entity_id": target_entity,
                            "target_subject_id": target_subject,
                            "live_target_subject_id": live.get(target_entity),
                        }
                    )
            deaths = [
                {
                    "row": int(row),
                    "entity_id": int(entity_id),
                    "subject_id": int(subject_id),
                }
                for row, entity_id, subject_id in zip(
                    simulation.last_death_events.entity_indices.tolist(),
                    simulation.last_death_events.entity_ids.tolist(),
                    simulation.last_death_events.primary_subject_ids.tolist(),
                    strict=True,
                )
            ]
            death_pairs = {
                (record["entity_id"], record["subject_id"]) for record in deaths
            }
            state.update(
                {
                    "status": "BLOCKED_STALE_OBJECTIVE_ITEM_TARGET_AFTER_SAME_STEP_DEATH",
                    "failure_phase_step": phase_step,
                    "failure_sim_tick_after_increment": int(simulation.tick),
                    "error": str(exc),
                    "same_step_deaths": deaths,
                    "stale_objective_items": stale_items,
                    "all_stale_targets_are_same_step_deaths": bool(stale_items)
                    and all(
                        (int(item["target_entity_id"]), int(item["target_subject_id"]))
                        in death_pairs
                        for item in stale_items
                    ),
                }
            )
            raise
        if (
            composed
            and int(state["first_joint_newborn_entity_id"]) == 0
            and phase_step <= 191
        ):
            focus = _joint_newborn(simulation)
            if focus is not None:
                state["first_joint_newborn_entity_id"] = int(focus[0])
                state["first_joint_newborn_birth_phase_step"] = phase_step
        return result

    f1._formal_cfg = composed_formal if composed else original_formal
    f1.Simulation.step = step_wrapper
    completed = False
    try:
        with TemporaryDirectory(prefix="se-v0649-f1-pipeline-") as td:
            try:
                f1._run_arm(
                    seed=SEED,
                    arm=ARM,
                    output_root=Path(td),
                    p=parameters,
                )
                completed = True
            except ValueError as exc:
                if "working-set objective-item target identity is stale" not in str(exc):
                    raise
    finally:
        f1._formal_cfg = original_formal
        f1.Simulation.step = original_step

    if completed:
        state["status"] = "COMPLETE_NO_STALE_TARGET_FAILURE"
    result = {
        "schema": "se-v0649-runtime-request-pipeline-development-diagnostic-v1",
        "seed": SEED,
        "arm": ARM,
        "readback_composed": bool(composed),
        "formal_or_fresh_science": False,
        **state,
    }
    result["canonical_sha256"] = canonical_sha256(result)
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("baseline", "composed"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = diagnose(composed=args.mode == "composed")
    args.output.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                key: result[key]
                for key in (
                    "status",
                    "phase_step_calls",
                    "failure_phase_step",
                    "first_joint_newborn_entity_id",
                    "all_stale_targets_are_same_step_deaths",
                    "canonical_sha256",
                )
                if key in result
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
