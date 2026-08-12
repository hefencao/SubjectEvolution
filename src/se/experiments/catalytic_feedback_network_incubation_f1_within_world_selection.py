"""F1-v16 shared-world selection identifiability for lifetime plasticity.

This study deliberately does *not* change the F1-v14 SubjectVM credit substrate
or world physics.  Instead it removes a major selection-identifiability seam in
F1-v15: intact and write-cut populations previously evolved in independent
world trajectories, so early demographic drift also changed later ecological
opportunity and material throughput.

F1-v16 starts one shared world with exact matched founder pairs.  Each pair has
identical inherited genotype, initial non-identity phenotype, and SubjectVM
learning structure.  A result-blind hash assigns one lineage to lifetime-write
intact and the matched lineage to write-cut.  Both cohorts run the same ordinary
feedback-plasticity owner and pay the same update cost; only acquired learned
node/edge deltas are cleared after each world step for descendants of the cut
lineages.  Cohort identity is intervention/observer state only and is never
provided to policy, SubjectVM, environment, or random streams.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, replace
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..policy import Action
from ..runtime.sim import Simulation
from ..subject_vm.storage import LOCAL_ELIGIBILITY_FLAG
from ..env.object_custody import ObjectCustodyMode
from .catalytic_feedback_network_incubation_f1 import (
    Parameters,
    _backend_for_founders,
    _contest_slot,
    _formal_cfg,
    _h64,
    _neutralize_inherited_strategy_shortcut,
    _object_position,
    _prime_learning_standing_variation,
    _refill_once,
    _regime_high,
    _role_ids,
    _row_for_id,
    _stage_far,
    _staging_geometry_audit,
    _strategy_shortcut_audit,
)
from .subject_vm_short_paired_study import _write_json

STAGE = "FB-F1SW"
DEVELOPMENT_SCHEMA = "se-catalytic-feedback-network-incubation-f1-within-world-selection-v16"
PAIRING_SCHEMA = "f1-within-world-exact-founder-pairs-v1"
TREATMENT_SCHEMA = "f1-within-world-lineage-write-treatment-v1"
COHORTS = ("intact", "write-cut")

# These are *development-only* seeds.  Formal seeds are frozen in the separate
# preregistration/runner module and must never be used for mechanism smoke.
DEVELOPMENT_SEEDS = (1316712821, 1729301426, 1926531216)

# Entity state that can alter survival/reproduction/policy support before the
# first staged F1 response.  Stable identity/lineage fields are intentionally
# excluded: the two members remain independent lineages in one world.
_MATCHED_ENTITY_ARRAYS = (
    "x",
    "y",
    "vx",
    "vy",
    "energy",
    "integrity",
    "oxygenation",
    "tissue_condition",
    "structure_condition",
    "metabolic_fatigue",
    "mobilization_messenger",
    "maintenance_messenger",
    "messenger_precursor",
    "physiology_sensor_multiplier",
    "resource_store",
    "material",
    "information_store",
    "fertility",
    "age",
    "generation",
    "genotype",
    "working_memory_capacity",
    "knowledge_capacity_bytes",
    "relation_capacity",
    "knowledge_attention_capacity",
    "memory",
    "working_memory_q",
    "working_memory_previous_observation_q",
    "harvested_energy_total",
    "shared_energy_received_total",
    "recent_contest_pressure",
)

_DYNAMIC_SUBJECT_VM_ARRAYS = (
    "node_state",
    "node_learned_bias_delta",
    "node_eligibility_value",
    "node_eligibility_fast_value",
    "node_policy_eligibility_value",
    "node_policy_eligibility_fast_value",
    "edge_learned_forward_gate_delta",
    "eligibility_value",
    "eligibility_fast_value",
    "edge_policy_eligibility_value",
    "edge_policy_eligibility_fast_value",
)


def _cohort_assignment(seed: int, pair_index: int, donor_entity_id: int, mate_entity_id: int) -> bool:
    """Return True when the canonical donor lineage is intact for this pair."""
    return bool(
        _h64(STAGE, "pair-treatment", int(seed), int(pair_index), int(donor_entity_id), int(mate_entity_id))
        & 1
    )


def _copy_founder_entity_state(sim: Simulation, donors: np.ndarray, mates: np.ndarray) -> None:
    for name in _MATCHED_ENTITY_ARRAYS:
        values = getattr(sim.entities, name)
        values[mates] = values[donors]
    # Social effective capacity is a derived cache.  Keep it synchronized even
    # though current F1 differentiation is disabled.
    sim.social.set_effective_capacities(mates, sim.entities.relation_capacity[mates])


def _subject_vm_structure_equal(sim: Simulation, donors: np.ndarray, mates: np.ndarray) -> bool:
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("F1-v16 requires SubjectVM storage")
    return all(
        np.array_equal(getattr(storage, name)[donors], getattr(storage, name)[mates])
        for name in storage.structural_array_names()
    )


def _subject_vm_dynamic_zero(sim: Simulation, rows: np.ndarray) -> bool:
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("F1-v16 requires SubjectVM storage")
    for name in _DYNAMIC_SUBJECT_VM_ARRAYS:
        values = getattr(storage, name)[rows]
        if np.any(values != 0):
            return False
    return True


def _pair_founders(
    sim: Simulation,
    rows: np.ndarray,
    *,
    seed: int,
    p: Parameters,
) -> tuple[dict[str, Any], dict[int, str], list[dict[str, int | str]]]:
    """Create exact matched lineages before any world outcome is observed."""
    rows = np.asarray(rows, dtype=np.int32)
    if rows.size < 2 or rows.size % 2:
        raise ValueError("F1-v16 requires an even founder count")
    ordered = rows[np.argsort(sim.entities.entity_id[rows], kind="stable")]
    donors = ordered[0::2]
    mates = ordered[1::2]

    # F1's static inherited Action shortcut is still prohibited.  Pairing then
    # copies the remaining genotype/phenotype so the two treatment lineages
    # start from the same non-identity state.
    sim.entities.genotype[rows, 0] = np.float32(1.0)
    sim.entities.information_store[rows] = np.float32(1.0)
    shortcut = _neutralize_inherited_strategy_shortcut(sim, rows)
    _copy_founder_entity_state(sim, donors, mates)

    # Standing variation is generated only once per matched pair, without world
    # state/outcome, then copied structurally to the mate.  This prevents the
    # intervention label from being confounded with different learning graphs.
    standing = _prime_learning_standing_variation(sim, donors, seed=seed, p=p)
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("F1-v16 requires SubjectVM storage")
    storage.inherit_structure(
        donors,
        mates,
        sim.entities.entity_id[mates],
        sim.entities.primary_subject_id[mates],
    )
    storage.validate_internal()

    if not _subject_vm_structure_equal(sim, donors, mates):
        raise RuntimeError("F1-v16 matched founder SubjectVM structure diverged")
    if not _subject_vm_dynamic_zero(sim, ordered):
        raise RuntimeError("F1-v16 founder dynamic SubjectVM state is not zero")

    lineage_to_cohort: dict[int, str] = {}
    pair_records: list[dict[str, int | str]] = []
    assignment_words: list[str] = []
    for pair_index, (donor, mate) in enumerate(zip(donors.tolist(), mates.tolist(), strict=True)):
        donor_entity = int(sim.entities.entity_id[donor])
        mate_entity = int(sim.entities.entity_id[mate])
        donor_lineage = int(sim.entities.lineage_subject_id[donor])
        mate_lineage = int(sim.entities.lineage_subject_id[mate])
        if donor_lineage <= 0 or mate_lineage <= 0 or donor_lineage == mate_lineage:
            raise RuntimeError("F1-v16 matched founders require distinct positive lineage subjects")
        donor_intact = _cohort_assignment(seed, pair_index, donor_entity, mate_entity)
        donor_cohort = COHORTS[0] if donor_intact else COHORTS[1]
        mate_cohort = COHORTS[1] if donor_intact else COHORTS[0]
        lineage_to_cohort[donor_lineage] = donor_cohort
        lineage_to_cohort[mate_lineage] = mate_cohort
        pair_records.append(
            {
                "pair_index": int(pair_index),
                "donor_entity_id": donor_entity,
                "mate_entity_id": mate_entity,
                "donor_lineage_subject_id": donor_lineage,
                "mate_lineage_subject_id": mate_lineage,
                "donor_cohort": donor_cohort,
                "mate_cohort": mate_cohort,
            }
        )
        assignment_words.append(
            f"{pair_index}:{donor_entity}:{mate_entity}:{donor_lineage}:{mate_lineage}:{donor_cohort}:{mate_cohort}"
        )

    if len(lineage_to_cohort) != int(rows.size):
        raise RuntimeError("F1-v16 treatment assignment does not cover every founder lineage")
    counts = {cohort: sum(value == cohort for value in lineage_to_cohort.values()) for cohort in COHORTS}
    expected = int(rows.size // 2)
    if counts != {COHORTS[0]: expected, COHORTS[1]: expected}:
        raise RuntimeError("F1-v16 treatment assignment is not exactly balanced")

    # Exact entity-state equality is checked *after* standing variation because
    # standing variation touches only SubjectVM structure, not entity phenotype.
    entity_equal = all(
        np.array_equal(getattr(sim.entities, name)[donors], getattr(sim.entities, name)[mates])
        for name in _MATCHED_ENTITY_ARRAYS
    )
    if not entity_equal:
        raise RuntimeError("F1-v16 matched founder entity phenotype diverged")

    audit = {
        "schema": PAIRING_SCHEMA,
        "founders": int(rows.size),
        "pairs": int(donors.size),
        "intact_lineages": int(counts[COHORTS[0]]),
        "write_cut_lineages": int(counts[COHORTS[1]]),
        "entity_state_exact_within_pair": True,
        "subject_vm_structure_exact_within_pair": True,
        "subject_vm_dynamic_state_zero": True,
        "static_policy_shortcut_nonzero_gene_count": int(shortcut["nonzero_gene_count"]),
        "standing_variation": standing,
        "assignment_schema": "result-blind-pair-hash-v1",
        "assignment_fingerprint": hashlib.sha256("\n".join(assignment_words).encode()).hexdigest(),
        "cohort_identity_subject_visible": False,
        "cohort_identity_policy_consumer": False,
        "cohort_identity_subject_graph_consumer": False,
        "cohort_identity_environment_consumer": False,
        "cohort_identity_random_stream_consumer": False,
        "reward_or_value_semantics": False,
    }
    return audit, lineage_to_cohort, pair_records


def _rows_for_cohort(sim: Simulation, lineage_to_cohort: dict[int, str], cohort: str) -> np.ndarray:
    alive = np.flatnonzero(sim.entities.alive).astype(np.int32)
    if alive.size == 0:
        return alive
    lineages = np.asarray(sim.entities.lineage_subject_id[alive], dtype=np.uint64)
    wanted = np.asarray(
        [lineage for lineage, label in lineage_to_cohort.items() if label == cohort],
        dtype=np.uint64,
    )
    return alive[np.isin(lineages, wanted)]


def _clear_cut_acquired_write(sim: Simulation, lineage_to_cohort: dict[int, str]) -> dict[str, float | int]:
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("F1-v16 requires SubjectVM storage")
    rows = _rows_for_cohort(sim, lineage_to_cohort, COHORTS[1])
    if rows.size == 0:
        return {"rows": 0, "reverted_l1": 0.0, "post_clear_max_abs": 0.0}
    node = storage.node_learned_bias_delta[rows]
    edge = storage.edge_learned_forward_gate_delta[rows]
    reverted = float(
        np.sum(np.abs(node), dtype=np.float64) + np.sum(np.abs(edge), dtype=np.float64)
    )
    # Fancy indexing returns a copy.  Assign through the owner arrays so the
    # write-cut intervention changes authoritative storage rather than a view.
    storage.node_learned_bias_delta[rows] = np.float32(0.0)
    storage.edge_learned_forward_gate_delta[rows] = np.float32(0.0)
    post = max(
        float(np.max(np.abs(storage.node_learned_bias_delta[rows]), initial=0.0)),
        float(np.max(np.abs(storage.edge_learned_forward_gate_delta[rows]), initial=0.0)),
    )
    if post != 0.0:
        raise RuntimeError("F1-v16 write-cut cohort acquired deltas leaked after clear")
    return {"rows": int(rows.size), "reverted_l1": reverted, "post_clear_max_abs": post}


def _entity_cohort_snapshot(
    sim: Simulation, lineage_to_cohort: dict[int, str]
) -> tuple[np.ndarray, dict[int, str], dict[int, int]]:
    by_row = np.full(sim.entities.alive.shape, -1, dtype=np.int8)
    by_entity: dict[int, str] = {}
    lineage_by_entity: dict[int, int] = {}
    for row in np.flatnonzero(sim.entities.alive).tolist():
        lineage = int(sim.entities.lineage_subject_id[row])
        cohort = lineage_to_cohort.get(lineage)
        if cohort is None:
            raise RuntimeError(f"F1-v16 living lineage {lineage} has no treatment cohort")
        by_row[row] = 0 if cohort == COHORTS[0] else 1
        entity_id = int(sim.entities.entity_id[row])
        by_entity[entity_id] = cohort
        lineage_by_entity[entity_id] = lineage
    return by_row, by_entity, lineage_by_entity


def _new_cohort_accounting() -> dict[str, Any]:
    return {
        cohort: {
            "births": 0,
            "deaths": 0,
            "feedback_plasticity_rows": 0,
            "feedback_plasticity_updated_nodes": 0,
            "feedback_plasticity_updated_edges": 0,
            "feedback_plasticity_cost_units": 0,
            "feedback_plasticity_applied_l1": 0.0,
            "policy_decision_rows": 0,
            "policy_marked_causal_nodes": 0,
            "policy_marked_causal_edges": 0,
            "response_slots_high": 0,
            "response_slots_low": 0,
            "response_action_counts_high": [0] * len(Action),
            "response_action_counts_low": [0] * len(Action),
            "response_custody_modes_high": [0, 0, 0],
            "response_custody_modes_low": [0, 0, 0],
        }
        for cohort in COHORTS
    }


def _account_plasticity_and_policy(
    accounting: dict[str, Any],
    sim: Simulation,
    pre_row_cohort: np.ndarray,
) -> None:
    batch = sim.subject_vm.last_feedback_plasticity_batch
    if batch is not None:
        for index, row in enumerate(np.asarray(batch.rows, dtype=np.int32).tolist()):
            code = int(pre_row_cohort[row]) if 0 <= row < pre_row_cohort.size else -1
            if code not in (0, 1):
                continue
            bucket = accounting[COHORTS[code]]
            bucket["feedback_plasticity_rows"] += 1
            bucket["feedback_plasticity_updated_nodes"] += int(batch.updated_nodes[index])
            bucket["feedback_plasticity_updated_edges"] += int(batch.updated_edges[index])
            bucket["feedback_plasticity_cost_units"] += int(batch.cost_units[index])
            bucket["feedback_plasticity_applied_l1"] += float(batch.applied_l1_delta[index])
    policy_batch = sim.subject_vm.last_policy_decision_eligibility_batch
    if policy_batch is not None:
        for index, row in enumerate(np.asarray(policy_batch.rows, dtype=np.int32).tolist()):
            code = int(pre_row_cohort[row]) if 0 <= row < pre_row_cohort.size else -1
            if code not in (0, 1):
                continue
            bucket = accounting[COHORTS[code]]
            bucket["policy_decision_rows"] += 1
            bucket["policy_marked_causal_nodes"] += int(policy_batch.marked_causal_nodes[index])
            bucket["policy_marked_causal_edges"] += int(policy_batch.marked_causal_edges[index])


def _account_lifecycle(
    accounting: dict[str, Any],
    sim: Simulation,
    pre_entity_cohort: dict[int, str],
    pre_entity_lineage: dict[int, int],
    births_by_lineage: dict[int, int],
) -> None:
    plan = sim.last_birth_allocation
    newborn_cohort: dict[int, str] = {}
    for parent_id, child_id in zip(
        np.asarray(plan.requests.parent_entity_ids, dtype=np.uint64).tolist(),
        np.asarray(plan.offspring_entity_ids, dtype=np.uint64).tolist(),
        strict=True,
    ):
        cohort = pre_entity_cohort.get(int(parent_id))
        if cohort is None:
            raise RuntimeError("F1-v16 birth parent missing from pre-step cohort snapshot")
        accounting[cohort]["births"] += 1
        newborn_cohort[int(child_id)] = cohort
        lineage = int(pre_entity_lineage.get(int(parent_id), 0))
        if lineage <= 0:
            raise RuntimeError("F1-v16 birth parent missing founder-lineage owner")
        births_by_lineage[lineage] = int(births_by_lineage.get(lineage, 0)) + 1

    for entity_id in np.asarray(sim.last_death_events.entity_ids, dtype=np.uint64).tolist():
        cohort = pre_entity_cohort.get(int(entity_id), newborn_cohort.get(int(entity_id)))
        if cohort is not None:
            accounting[cohort]["deaths"] += 1


def _record_response_policy(
    accounting: dict[str, Any],
    sim: Simulation,
    *,
    pre_entity_ids: np.ndarray,
    responders: list[int],
    pre_entity_cohort: dict[int, str],
    high: bool,
) -> None:
    decision = sim.last_policy_decision
    if decision is None:
        return
    ids = np.asarray(pre_entity_ids, dtype=np.uint64)
    actions = np.asarray(decision.action, dtype=np.int16)
    if ids.shape != actions.shape:
        raise RuntimeError("F1-v16 policy decision/pre-step identity shape mismatch")
    by_id = {int(entity_id): int(actions[index]) for index, entity_id in enumerate(ids.tolist())}
    action_key = "response_action_counts_high" if high else "response_action_counts_low"
    slot_key = "response_slots_high" if high else "response_slots_low"
    for entity_id in responders:
        cohort = pre_entity_cohort.get(int(entity_id))
        action = by_id.get(int(entity_id))
        if cohort is None or action is None:
            continue
        accounting[cohort][slot_key] += 1
        if 0 <= action < len(Action):
            accounting[cohort][action_key][action] += 1


def _record_response_custody(
    accounting: dict[str, Any],
    sim: Simulation,
    *,
    responders: list[int],
    pre_entity_cohort: dict[int, str],
    high: bool,
) -> None:
    modes_key = "response_custody_modes_high" if high else "response_custody_modes_low"
    store = sim.environment.object_store
    for index, entity_id in enumerate(responders):
        if index >= store.count:
            break
        cohort = pre_entity_cohort.get(int(entity_id))
        if cohort is None:
            continue
        mode = int(store.custody_mode[index])
        bucket = 0
        if mode == int(ObjectCustodyMode.ATTACHED_CONTAINED):
            bucket = 1
        elif mode == int(ObjectCustodyMode.ATTACHED_EXPOSED):
            bucket = 2
        accounting[cohort][modes_key][bucket] += 1


def _run_one_step(
    sim: Simulation,
    *,
    lineage_to_cohort: dict[int, str],
    accounting: dict[str, Any],
    births_by_lineage: dict[int, int],
) -> dict[str, Any]:
    pre_row_cohort, pre_entity_cohort, pre_entity_lineage = _entity_cohort_snapshot(
        sim, lineage_to_cohort
    )
    sim.step()
    _account_plasticity_and_policy(accounting, sim, pre_row_cohort)
    _account_lifecycle(
        accounting, sim, pre_entity_cohort, pre_entity_lineage, births_by_lineage
    )
    clear = _clear_cut_acquired_write(sim, lineage_to_cohort)
    return {
        "pre_entity_cohort": pre_entity_cohort,
        "clear": clear,
    }


def _cohort_snapshot(sim: Simulation, lineage_to_cohort: dict[int, str]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for cohort in COHORTS:
        rows = _rows_for_cohort(sim, lineage_to_cohort, cohort)
        lineages = np.asarray(sim.entities.lineage_subject_id[rows], dtype=np.uint64)
        result[cohort] = {
            "alive": int(rows.size),
            "living_lineages": int(np.unique(lineages).size) if rows.size else 0,
            "energy_sum": float(np.sum(sim.entities.energy[rows], dtype=np.float64)),
            "resource_store_sum": float(np.sum(sim.entities.resource_store[rows], dtype=np.float64)),
        }
    return result


def _pair_outcomes(
    sim: Simulation,
    *,
    pair_records: list[dict[str, int | str]],
    births_by_lineage: dict[int, int],
) -> dict[str, Any]:
    living = np.asarray(sim.entities.lineage_subject_id[np.flatnonzero(sim.entities.alive)], dtype=np.uint64)
    ids, counts = np.unique(living, return_counts=True)
    alive_by_lineage = {int(lineage): int(count) for lineage, count in zip(ids.tolist(), counts.tolist(), strict=True)}
    final_alive_wins = {COHORTS[0]: 0, COHORTS[1]: 0, "ties": 0}
    birth_wins = {COHORTS[0]: 0, COHORTS[1]: 0, "ties": 0}
    pair_words: list[str] = []
    for pair in pair_records:
        donor_lineage = int(pair["donor_lineage_subject_id"])
        mate_lineage = int(pair["mate_lineage_subject_id"])
        donor_cohort = str(pair["donor_cohort"])
        mate_cohort = str(pair["mate_cohort"])
        donor_alive = int(alive_by_lineage.get(donor_lineage, 0))
        mate_alive = int(alive_by_lineage.get(mate_lineage, 0))
        donor_births = int(births_by_lineage.get(donor_lineage, 0))
        mate_births = int(births_by_lineage.get(mate_lineage, 0))
        if donor_alive > mate_alive:
            final_alive_wins[donor_cohort] += 1
        elif mate_alive > donor_alive:
            final_alive_wins[mate_cohort] += 1
        else:
            final_alive_wins["ties"] += 1
        if donor_births > mate_births:
            birth_wins[donor_cohort] += 1
        elif mate_births > donor_births:
            birth_wins[mate_cohort] += 1
        else:
            birth_wins["ties"] += 1
        pair_words.append(
            f"{pair['pair_index']}:{donor_cohort}:{donor_alive}:{donor_births}:{mate_cohort}:{mate_alive}:{mate_births}"
        )
    return {
        "final_alive_pair_wins": final_alive_wins,
        "cumulative_birth_pair_wins": birth_wins,
        "intact_minus_cut_final_alive_pair_wins": int(final_alive_wins[COHORTS[0]]) - int(final_alive_wins[COHORTS[1]]),
        "intact_minus_cut_birth_pair_wins": int(birth_wins[COHORTS[0]]) - int(birth_wins[COHORTS[1]]),
        "pair_outcome_fingerprint": hashlib.sha256("\n".join(pair_words).encode()).hexdigest(),
    }


PROGRESS_SCHEMA = "se-catalytic-feedback-network-incubation-f1-within-world-selection-progress-v1"


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def _write_atomic_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def _save_progress(
    *,
    progress_path: Path,
    sim: Simulation,
    seed: int,
    p: Parameters,
    completed_cycles: int,
    progress_identity: dict[str, Any],
    pairing: dict[str, Any],
    lineage_to_cohort: dict[int, str],
    pair_records: list[dict[str, int | str]],
    accounting: dict[str, Any],
    births_by_lineage: dict[int, int],
    initial_cohort: dict[str, Any],
    trajectory: list[dict[str, Any]],
    cut_reverted_l1: float,
    cut_post_clear_max_abs: float,
    role_words: list[str],
    material_reset_events: int,
) -> dict[str, Any]:
    checkpoint_dir = progress_path.parent / f"seed_{int(seed)}_checkpoints"
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    checkpoint = sim.save_full_checkpoint(
        checkpoint_dir / f"checkpoint_cycle_{int(completed_cycles):04d}.sechk"
    )
    payload = {
        "schema": PROGRESS_SCHEMA,
        "seed": int(seed),
        "parameters": asdict(p),
        "completed_cycles": int(completed_cycles),
        "world_tick": int(sim.tick),
        "progress_identity": progress_identity,
        "checkpoint": checkpoint.relative_to(progress_path.parent).as_posix(),
        "checkpoint_sha256": _sha256_file(checkpoint),
        "pairing": pairing,
        "lineage_to_cohort": {str(key): value for key, value in lineage_to_cohort.items()},
        "pair_records": pair_records,
        "accounting": accounting,
        "births_by_lineage": {str(key): int(value) for key, value in births_by_lineage.items()},
        "initial_cohort": initial_cohort,
        "trajectory": trajectory,
        "cut_reverted_l1": float(cut_reverted_l1),
        "cut_post_clear_max_abs": float(cut_post_clear_max_abs),
        "role_words": role_words,
        "material_reset_events": int(material_reset_events),
    }
    _write_atomic_json(progress_path, payload)
    return payload


def _load_progress(
    *,
    progress_path: Path,
    seed: int,
    p: Parameters,
    progress_identity: dict[str, Any],
) -> dict[str, Any]:
    payload = json.loads(progress_path.read_text(encoding="utf-8"))
    if payload.get("schema") != PROGRESS_SCHEMA:
        raise ValueError("F1-v16 progress schema mismatch")
    if int(payload.get("seed", -1)) != int(seed):
        raise ValueError("F1-v16 progress seed mismatch")
    if payload.get("parameters") != asdict(p):
        raise ValueError("F1-v16 progress parameter identity mismatch")
    if payload.get("progress_identity") != progress_identity:
        raise ValueError("F1-v16 progress target/source identity mismatch")
    completed_cycles = int(payload.get("completed_cycles", -1))
    if completed_cycles < 0 or completed_cycles > int(p.cycles):
        raise ValueError("F1-v16 progress completed cycle is invalid")
    if int(payload.get("world_tick", -1)) != completed_cycles * 3:
        raise ValueError("F1-v16 progress must be saved at a complete cycle boundary")
    checkpoint = progress_path.parent / str(payload.get("checkpoint", ""))
    if not checkpoint.is_file():
        raise ValueError("F1-v16 progress checkpoint is missing")
    if _sha256_file(checkpoint) != payload.get("checkpoint_sha256"):
        raise ValueError("F1-v16 progress checkpoint checksum mismatch")
    payload["checkpoint_path"] = str(checkpoint)
    return payload


def _run_world(
    *,
    seed: int,
    output_root: Path,
    p: Parameters,
    progress_path: Path | None = None,
    progress_identity: dict[str, Any] | None = None,
    checkpoint_interval_cycles: int | None = None,
) -> dict[str, Any]:
    p.validate()
    requested_backend = _backend_for_founders(p.founders)
    identity = {} if progress_identity is None else dict(progress_identity)
    if progress_path is not None and not identity:
        raise ValueError("F1-v16 resumable execution requires progress_identity")
    if checkpoint_interval_cycles is not None and int(checkpoint_interval_cycles) <= 0:
        raise ValueError("F1-v16 checkpoint interval must be positive")

    if progress_path is not None and progress_path.is_file():
        progress = _load_progress(
            progress_path=progress_path, seed=seed, p=p, progress_identity=identity
        )
        sim = Simulation.from_checkpoint(
            Path(progress["checkpoint_path"]),
            output_root / f"seed_{int(seed)}_resume",
            backend=requested_backend,
            until_tick=int(p.cycles * 3 + 8),
        )
        start_cycle = int(progress["completed_cycles"])
        pairing = progress["pairing"]
        lineage_to_cohort = {int(key): str(value) for key, value in progress["lineage_to_cohort"].items()}
        pair_records = progress["pair_records"]
        accounting = progress["accounting"]
        births_by_lineage = {int(key): int(value) for key, value in progress["births_by_lineage"].items()}
        initial_cohort = progress["initial_cohort"]
        trajectory = progress["trajectory"]
        cut_reverted_l1 = float(progress["cut_reverted_l1"])
        cut_post_clear_max_abs = float(progress["cut_post_clear_max_abs"])
        role_words = [str(value) for value in progress["role_words"]]
        material_reset_events = int(progress["material_reset_events"])
        if int(sim.tick) != start_cycle * 3:
            raise RuntimeError("F1-v16 restored checkpoint tick/cycle mismatch")
    else:
        cfg = _formal_cfg(seed=seed, p=p)
        sim = Simulation(cfg, output_root / f"seed_{int(seed)}", backend=requested_backend)
        initial = np.flatnonzero(sim.entities.alive).astype(np.int32)
        pairing, lineage_to_cohort, pair_records = _pair_founders(sim, initial, seed=seed, p=p)
        accounting = _new_cohort_accounting()
        births_by_lineage = {int(lineage): 0 for lineage in lineage_to_cohort}
        initial_cohort = _cohort_snapshot(sim, lineage_to_cohort)
        trajectory = [{"cycle": 0, "world_tick": 0, "cohorts": initial_cohort}]
        cut_reverted_l1 = 0.0
        cut_post_clear_max_abs = 0.0
        role_words: list[str] = []
        material_reset_events = 0
        start_cycle = 0

    geometry = _staging_geometry_audit(sim)
    if not bool(geometry["contact_clear"]):
        raise RuntimeError("F1-v16 helper staging point overlaps ordinary object contact geometry")
    store = sim.environment.object_store
    custody = sim.environment.object_custody_system

    for cycle in range(start_cycle, p.cycles):
        high = _regime_high(seed, cycle, p)
        responders, requesters = _role_ids(sim, seed=seed, cycle=cycle, count=p.objects_per_cycle)
        role_words.append(
            f"{cycle}:{int(high)}:R={','.join(map(str, responders))}:Q={','.join(map(str, requesters))}"
        )

        # Response phase: exactly the F1-v14 physical staging, but one shared
        # population contains both treatment cohorts.
        _stage_far(sim)
        _refill_once(sim, p)
        material_reset_events += int(store.count)
        for index in range(store.count):
            object_id = int(store.object_id[index])
            if int(store.carrier_entity_id[index]) != 0:
                custody.stage_release(store, object_id=object_id)
            x, y = _object_position(index, store.count)
            store.x[index] = np.float32(x)
            store.y[index] = np.float32(y)
        for index, entity_id in enumerate(responders):
            row = _row_for_id(sim, entity_id)
            if row is not None:
                x, y = _object_position(index, store.count)
                sim.entities.x[row] = np.float32(x)
                sim.entities.y[row] = np.float32(y)
        pre_active = np.flatnonzero(sim.entities.alive).astype(np.int32)
        pre_entity_ids = sim.entities.entity_id[pre_active].copy()
        pre_entity_cohort = _entity_cohort_snapshot(sim, lineage_to_cohort)[1]
        step = _run_one_step(
            sim,
            lineage_to_cohort=lineage_to_cohort,
            accounting=accounting,
            births_by_lineage=births_by_lineage,
        )
        cut_reverted_l1 += float(step["clear"]["reverted_l1"])
        cut_post_clear_max_abs = max(cut_post_clear_max_abs, float(step["clear"]["post_clear_max_abs"]))
        _record_response_policy(
            accounting,
            sim,
            pre_entity_ids=pre_entity_ids,
            responders=responders,
            pre_entity_cohort=pre_entity_cohort,
            high=high,
        )
        _record_response_custody(
            accounting,
            sim,
            responders=responders,
            pre_entity_cohort=pre_entity_cohort,
            high=high,
        )

        # Contest phase: preserve the current carrier and stage only scheduled
        # requesters.  Cohort identity never affects schedule or geometry.
        _stage_far(sim)
        _refill_once(sim, p)
        material_reset_events += int(store.count)
        for index, entity_id in enumerate(requesters):
            if index >= store.count:
                continue
            x = float(store.x[index])
            y = float(store.y[index])
            carrier_id = int(store.carrier_entity_id[index])
            carrier_row = _row_for_id(sim, carrier_id) if carrier_id else None
            if carrier_row is not None:
                sim.entities.x[carrier_row] = np.float32(x)
                sim.entities.y[carrier_row] = np.float32(y)
            if not _contest_slot(seed, cycle, index, p):
                continue
            row = _row_for_id(sim, entity_id)
            if row is not None:
                sim.entities.x[row] = np.float32(x)
                sim.entities.y[row] = np.float32(y)
        sim.environment.sync_object_custody(sim.entities)
        step = _run_one_step(
            sim,
            lineage_to_cohort=lineage_to_cohort,
            accounting=accounting,
            births_by_lineage=births_by_lineage,
        )
        cut_reverted_l1 += float(step["clear"]["reverted_l1"])
        cut_post_clear_max_abs = max(cut_post_clear_max_abs, float(step["clear"]["post_clear_max_abs"]))

        # Access phase: only the ordinary current object carrier is staged.
        _stage_far(sim)
        _refill_once(sim, p)
        material_reset_events += int(store.count)
        for index in range(store.count):
            carrier_id = int(store.carrier_entity_id[index])
            carrier_row = _row_for_id(sim, carrier_id) if carrier_id else None
            if carrier_row is None:
                continue
            sim.entities.x[carrier_row] = np.float32(float(store.x[index]))
            sim.entities.y[carrier_row] = np.float32(float(store.y[index]))
        sim.environment.sync_object_custody(sim.entities)
        step = _run_one_step(
            sim,
            lineage_to_cohort=lineage_to_cohort,
            accounting=accounting,
            births_by_lineage=births_by_lineage,
        )
        cut_reverted_l1 += float(step["clear"]["reverted_l1"])
        cut_post_clear_max_abs = max(cut_post_clear_max_abs, float(step["clear"]["post_clear_max_abs"]))

        if (cycle + 1) % p.diagnostic_interval_cycles == 0 or cycle + 1 == p.cycles:
            living = np.flatnonzero(sim.entities.alive).astype(np.int32)
            shortcut = _strategy_shortcut_audit(sim, living)
            if int(shortcut["nonzero_gene_count"]) != 0:
                raise RuntimeError("F1-v16 inherited static Action shortcut reappeared")
            trajectory.append(
                {
                    "cycle": int(cycle + 1),
                    "world_tick": int((cycle + 1) * 3),
                    "cohorts": _cohort_snapshot(sim, lineage_to_cohort),
                }
            )
        completed_cycles = int(cycle + 1)
        if (
            progress_path is not None
            and checkpoint_interval_cycles is not None
            and completed_cycles < int(p.cycles)
            and completed_cycles % int(checkpoint_interval_cycles) == 0
        ):
            _save_progress(
                progress_path=progress_path,
                sim=sim,
                seed=seed,
                p=p,
                completed_cycles=completed_cycles,
                progress_identity=identity,
                pairing=pairing,
                lineage_to_cohort=lineage_to_cohort,
                pair_records=pair_records,
                accounting=accounting,
                births_by_lineage=births_by_lineage,
                initial_cohort=initial_cohort,
                trajectory=trajectory,
                cut_reverted_l1=cut_reverted_l1,
                cut_post_clear_max_abs=cut_post_clear_max_abs,
                role_words=role_words,
                material_reset_events=material_reset_events,
            )

    final_cohort = _cohort_snapshot(sim, lineage_to_cohort)
    pair_outcomes = _pair_outcomes(sim, pair_records=pair_records, births_by_lineage=births_by_lineage)
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("F1-v16 requires SubjectVM storage")
    cut_rows = _rows_for_cohort(sim, lineage_to_cohort, COHORTS[1])
    intact_rows = _rows_for_cohort(sim, lineage_to_cohort, COHORTS[0])
    cut_final_l1 = float(
        np.sum(np.abs(storage.node_learned_bias_delta[cut_rows]), dtype=np.float64)
        + np.sum(np.abs(storage.edge_learned_forward_gate_delta[cut_rows]), dtype=np.float64)
    )
    intact_final_l1 = float(
        np.sum(np.abs(storage.node_learned_bias_delta[intact_rows]), dtype=np.float64)
        + np.sum(np.abs(storage.edge_learned_forward_gate_delta[intact_rows]), dtype=np.float64)
    )
    if cut_final_l1 != 0.0 or cut_post_clear_max_abs != 0.0:
        raise RuntimeError("F1-v16 write-cut acquired state leaked into final population")

    action_counts = [int(value) for value in sim.action_counts.tolist()]
    actions_observed = int(sum(value > 0 for value in action_counts))
    expected_material_reset_events = int(p.cycles * 3 * p.objects_per_cycle)
    if material_reset_events != expected_material_reset_events:
        raise RuntimeError("F1-v16 material reset count drifted from F1-v14")

    treatment_gate = {
        "schema": TREATMENT_SCHEMA,
        "shared_world": True,
        "initial_intact_alive": int(initial_cohort[COHORTS[0]]["alive"]),
        "initial_write_cut_alive": int(initial_cohort[COHORTS[1]]["alive"]),
        "cut_clear_reverted_l1": float(cut_reverted_l1),
        "cut_post_clear_max_abs": float(cut_post_clear_max_abs),
        "cut_final_acquired_l1": float(cut_final_l1),
        "intact_final_acquired_l1": float(intact_final_l1),
        "intact_plasticity_cost_units": int(accounting[COHORTS[0]]["feedback_plasticity_cost_units"]),
        "write_cut_plasticity_cost_units": int(accounting[COHORTS[1]]["feedback_plasticity_cost_units"]),
        "intact_plasticity_updated_targets": int(accounting[COHORTS[0]]["feedback_plasticity_updated_nodes"] + accounting[COHORTS[0]]["feedback_plasticity_updated_edges"]),
        "write_cut_plasticity_updated_targets": int(accounting[COHORTS[1]]["feedback_plasticity_updated_nodes"] + accounting[COHORTS[1]]["feedback_plasticity_updated_edges"]),
        "intact_policy_marked_causal_edges": int(accounting[COHORTS[0]]["policy_marked_causal_edges"]),
        "write_cut_policy_marked_causal_edges": int(accounting[COHORTS[1]]["policy_marked_causal_edges"]),
        "only_intervention_is_post_step_acquired_delta_clear": True,
        "cohort_identity_subject_visible": False,
        "cohort_identity_policy_consumer": False,
        "cohort_identity_subject_graph_consumer": False,
        "cohort_identity_environment_consumer": False,
        "cohort_identity_random_stream_consumer": False,
        "reward_or_value_semantics": False,
    }
    hard_gate = {
        "pairing_exact": bool(
            pairing["entity_state_exact_within_pair"]
            and pairing["subject_vm_structure_exact_within_pair"]
            and pairing["subject_vm_dynamic_state_zero"]
        ),
        "initial_cohort_balance_exact": bool(
            initial_cohort[COHORTS[0]]["alive"] == initial_cohort[COHORTS[1]]["alive"] == p.founders // 2
        ),
        "cut_acquired_state_zero_after_clear": cut_final_l1 == 0.0 and cut_post_clear_max_abs == 0.0,
        "both_cohorts_pay_plasticity_cost": bool(
            accounting[COHORTS[0]]["feedback_plasticity_cost_units"] > 0
            and accounting[COHORTS[1]]["feedback_plasticity_cost_units"] > 0
        ),
        "both_cohorts_receive_plasticity_updates": bool(
            treatment_gate["intact_plasticity_updated_targets"] > 0
            and treatment_gate["write_cut_plasticity_updated_targets"] > 0
        ),
        "both_cohorts_have_causal_edge_marks": bool(
            treatment_gate["intact_policy_marked_causal_edges"] > 0
            and treatment_gate["write_cut_policy_marked_causal_edges"] > 0
        ),
        "all_eight_actions_observed": actions_observed == len(Action),
        "staging_contact_clear": bool(geometry["contact_clear"]),
        "material_budget_identity": material_reset_events == expected_material_reset_events,
        "static_policy_shortcut_absent": int(_strategy_shortcut_audit(sim, np.flatnonzero(sim.entities.alive).astype(np.int32))["nonzero_gene_count"]) == 0,
    }

    return {
        "schema": DEVELOPMENT_SCHEMA,
        "stage": STAGE,
        "status": "DEVELOPMENT-NOT-FORMAL",
        "seed": int(seed),
        "parameters": asdict(p),
        "requested_backend": requested_backend,
        "execution_backend": str(sim.execution_backend),
        "pairing_audit": pairing,
        "treatment_audit": treatment_gate,
        "hard_mechanism_gate": hard_gate,
        "initial_cohorts": initial_cohort,
        "final_cohorts": final_cohort,
        "cohort_accounting": accounting,
        "pair_outcomes": pair_outcomes,
        "selection_contrast": {
            "intact_minus_cut_final_alive": int(final_cohort[COHORTS[0]]["alive"] - final_cohort[COHORTS[1]]["alive"]),
            "intact_minus_cut_living_lineages": int(final_cohort[COHORTS[0]]["living_lineages"] - final_cohort[COHORTS[1]]["living_lineages"]),
            "intact_minus_cut_cumulative_births": int(accounting[COHORTS[0]]["births"] - accounting[COHORTS[1]]["births"]),
            "intact_minus_cut_cumulative_deaths": int(accounting[COHORTS[0]]["deaths"] - accounting[COHORTS[1]]["deaths"]),
            "intact_minus_cut_final_alive_pair_wins": int(pair_outcomes["intact_minus_cut_final_alive_pair_wins"]),
            "intact_minus_cut_birth_pair_wins": int(pair_outcomes["intact_minus_cut_birth_pair_wins"]),
        },
        "action_counts": action_counts,
        "actions_observed": actions_observed,
        "trajectory": trajectory,
        "role_schedule_fingerprint": hashlib.sha256("\n".join(role_words).encode()).hexdigest(),
        "world_ticks": int(p.cycles * 3),
        "material_reset_events": int(material_reset_events),
        "claim_boundary": (
            "Shared-world selection-identifiability development only. Cohort identity is an observer/intervention label, "
            "not a subject-visible context or value signal. The study can test whether already-replicated v14 lifetime "
            "plasticity obtains a relative within-world reproductive/survival advantage under common ecological noise. "
            "It cannot by itself qualify reinforcement learning, ThoughtEvent attribution, propagated knowledge, scalar "
            "value, or inheritance of acquired parameters."
        ),
    }


def _worker(job: tuple[int, str, dict[str, Any]]) -> dict[str, Any]:
    seed, output_root, raw = job
    return _run_world(seed=int(seed), output_root=Path(output_root), p=Parameters(**raw))


def run_development(
    *,
    seeds: tuple[int, ...],
    output: Path,
    cycles: int,
    max_workers: int,
    population_scale: int = 1,
    experience_density_multiplier: int = 2,
) -> dict[str, Any]:
    if population_scale not in (1, 2, 4, 8):
        raise ValueError("F1-v16 population_scale must be 1, 2, 4 or 8")
    if experience_density_multiplier not in (1, 2):
        raise ValueError("F1-v16 experience_density_multiplier must be 1 or 2")
    if max_workers < 1:
        raise ValueError("F1-v16 max_workers must be positive")
    p = replace(
        Parameters(),
        cycles=int(cycles),
        founders=64 * int(population_scale),
        max_entities=192 * int(population_scale),
        objects_per_cycle=16 * int(population_scale) * int(experience_density_multiplier),
        material_per_channel_per_object=0.025 / int(experience_density_multiplier),
        experience_density_multiplier=int(experience_density_multiplier),
    )
    p.validate()
    runtime_root = output.parent / f"{output.stem}_runtime"
    jobs = [(int(seed), str(runtime_root), asdict(p)) for seed in seeds]
    if max_workers == 1:
        records = [_worker(job) for job in jobs]
    else:
        with ProcessPoolExecutor(max_workers=min(max_workers, len(jobs))) as pool:
            records = list(pool.map(_worker, jobs))
    records.sort(key=lambda row: int(row["seed"]))
    payload = {
        "schema": DEVELOPMENT_SCHEMA,
        "stage": STAGE,
        "status": "DEVELOPMENT-NOT-FORMAL",
        "seeds": [int(seed) for seed in seeds],
        "parameters": asdict(p),
        "records": records,
        "claim_boundary": records[0]["claim_boundary"] if records else "",
    }
    _write_json(output, payload)
    return payload


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="F1-v16 shared-world lifetime-plasticity selection development")
    sub = parser.add_subparsers(dest="command", required=True)
    development = sub.add_parser("development")
    development.add_argument("--output", type=Path, required=True)
    development.add_argument("--cycles", type=int, default=64)
    development.add_argument("--seeds", nargs="*", type=int, default=list(DEVELOPMENT_SEEDS[:2]))
    development.add_argument("--max-workers", type=int, default=1)
    development.add_argument("--population-scale", type=int, choices=(1, 2, 4, 8), default=1)
    development.add_argument("--experience-density", type=int, choices=(1, 2), default=2)
    args = parser.parse_args(argv)
    if args.command == "development":
        result = run_development(
            seeds=tuple(args.seeds),
            output=args.output,
            cycles=args.cycles,
            max_workers=args.max_workers,
            population_scale=args.population_scale,
            experience_density_multiplier=args.experience_density,
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
