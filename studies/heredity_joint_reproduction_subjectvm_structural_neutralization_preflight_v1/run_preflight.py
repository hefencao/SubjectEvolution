from __future__ import annotations

import argparse
import copy
import hashlib
import json
import shutil
import struct
import sys
from pathlib import Path
from typing import Any

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
CORE = PROJECT / "studies/heredity_joint_reproduction_descendant_ancestry_fitness_v2"
sys.path.insert(0, str(PROJECT / "src"))
sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(CORE))

import runner_core as RC
from cut import apply_joint_newborn_structural_neutralization, joint_newborn_cut_bindings, snapshot_alive_structures
from se.analysis.parity import _semantic_leaves
from se.evolution.lifecycle import (
    BirthAllocationPlan,
    BirthRequestPlan,
    canonical_joint_reproduction_participation_plan,
)

CHECKPOINT = Path(
    "/home/unkloser/projects/SubjectEvolution-results/"
    "heredity_joint_reproduction_descendant_ancestry_fitness_v3/"
    "seed_412101/tick_start.sechk"
)
SEED_RESULT = CHECKPOINT.parent / "seed_result.json"
EXPECTED = {
    "fixture_seed": 412101,
    "fixture_tick": 130,
    "checkpoint_sha256": "446b06ce912049c9532278c20b4a55a84a837ac90250b16425ac495193dece54",
    "seed_result_sha256": "f27f236337f148943851f5588d0a93f9958535713f1fa8a870908751cac0f37c",
    "fixture_landmark_parent_entity_ids": [17, 29],
}
SCHEMA = "subjectevolution-joint-subjectvm-structural-neutralization-mechanical-preflight-v1"
CLASSIFICATION = "J_SH0_STRUCTURAL_CUT_MECHANICALLY_EXACT_OUTSIDE_SUBJECTVM_STRUCTURAL_ARRAYS"
NEXT = "PREREGISTER_JOINT_REPRODUCTION_THREE_ARM_SUBJECTVM_STRUCTURAL_COMPOSITION_CAUSAL_PANEL"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _verify_fixture_identity() -> dict[str, Any]:
    if sha(CHECKPOINT) != EXPECTED["checkpoint_sha256"]:
        raise ValueError("historical fixture checkpoint drift")
    if sha(SEED_RESULT) != EXPECTED["seed_result_sha256"]:
        raise ValueError("historical fixture seed-result drift")
    record = json.loads(SEED_RESULT.read_text())
    if int(record["seed"]) != EXPECTED["fixture_seed"]:
        raise ValueError("fixture seed drift")
    if int(record["first_effective_exposure_tick"]) != EXPECTED["fixture_tick"]:
        raise ValueError("fixture tick drift")
    if list(map(int, record["landmark_acting_parent_entity_ids"])) != EXPECTED["fixture_landmark_parent_entity_ids"]:
        raise ValueError("fixture landmark parent identity drift")
    return record


def _entity_state_hash(simulation: Any) -> str:
    chunks: list[bytes] = []
    capacity = int(simulation.entities.alive.size)
    for name, value in sorted(vars(simulation.entities).items()):
        if isinstance(value, np.ndarray) and value.ndim >= 1 and int(value.shape[0]) == capacity:
            chunks.extend((name.encode(), np.asarray(value).tobytes()))
    return hashlib.sha256(b"".join(chunks)).hexdigest()


def _storage_nonstructural_hash(simulation: Any) -> str:
    storage = simulation.subject_vm.storage
    if storage is None:
        raise RuntimeError("SubjectVM storage required")
    structural = set(storage.structural_array_names())
    chunks: list[bytes] = []
    for name, value in sorted(vars(storage).items()):
        if name in structural or not isinstance(value, np.ndarray):
            continue
        chunks.extend((name.encode(), np.asarray(value).tobytes()))
    return hashlib.sha256(b"".join(chunks)).hexdigest()


def _structural_row_hash(simulation: Any, row: int) -> str:
    storage = simulation.subject_vm.storage
    if storage is None:
        raise RuntimeError("SubjectVM storage required")
    return hashlib.sha256(
        b"".join(np.asarray(getattr(storage, name)[row]).tobytes() for name in storage.structural_array_names())
    ).hexdigest()


def _semantic_equal(left: dict[str, Any], right: dict[str, Any]) -> dict[str, Any]:
    return RC.semantic_leaf_exact_report(left, right)


def _semantic_state_sha256(state: dict[str, Any]) -> str:
    """Hash checkpoint-authoritative semantic leaves, excluding file metadata."""
    digest = hashlib.sha256()
    for path, value in _semantic_leaves(state):
        encoded_path = path.encode("utf-8")
        digest.update(struct.pack(">I", len(encoded_path)))
        digest.update(encoded_path)
        if isinstance(value, np.ndarray):
            array = np.ascontiguousarray(value)
            dtype = array.dtype.str.encode("ascii")
            digest.update(b"A")
            digest.update(struct.pack(">I", len(dtype)))
            digest.update(dtype)
            digest.update(struct.pack(">I", array.ndim))
            for dimension in array.shape:
                digest.update(struct.pack(">q", int(dimension)))
            payload = array.tobytes(order="C")
            digest.update(struct.pack(">Q", len(payload)))
            digest.update(payload)
        elif value is None:
            digest.update(b"N")
        elif isinstance(value, bool):
            digest.update(b"B1" if value else b"B0")
        elif isinstance(value, int):
            payload = str(value).encode("ascii")
            digest.update(b"I")
            digest.update(struct.pack(">I", len(payload)))
            digest.update(payload)
        elif isinstance(value, float):
            digest.update(b"F")
            digest.update(struct.pack(">d", float(value)))
        elif isinstance(value, str):
            payload = value.encode("utf-8")
            digest.update(b"S")
            digest.update(struct.pack(">I", len(payload)))
            digest.update(payload)
        else:
            raise TypeError(f"unsupported semantic hash leaf at {path}: {type(value).__name__}")
    return digest.hexdigest()


def _masked_structural_state(simulation: Any) -> dict[str, Any]:
    state = copy.deepcopy(simulation._full_checkpoint_state())
    storage = simulation.subject_vm.storage
    if storage is None:
        raise RuntimeError("SubjectVM storage required")
    arrays = state["subject_vm"]["storage"]["arrays"]
    for name in storage.structural_array_names():
        arrays[name] = np.zeros_like(arrays[name])
    return state


def _allocation_payload(simulation: Any) -> dict[str, Any]:
    allocation = simulation.last_birth_allocation
    requests = allocation.requests
    parentage = requests.genetic_parentage
    joint = requests.joint_participation
    ancestry = simulation.last_birth_ancestry_events
    payload: dict[str, Any] = {
        "slots": np.asarray(allocation.slots, dtype=np.int32).tolist(),
        "offspring_entity_ids": [int(v) for v in np.asarray(allocation.offspring_entity_ids, dtype=np.uint64).tolist()],
        "source_rows": np.asarray(requests.source_rows, dtype=np.int32).tolist(),
        "parent_indices": np.asarray(requests.parent_indices, dtype=np.int32).tolist(),
        "parent_entity_ids": [int(v) for v in np.asarray(requests.parent_entity_ids, dtype=np.uint64).tolist()],
        "genetic_parentage": None,
        "joint_participation": None,
        "ancestry": {
            "child_entity_ids": [int(v) for v in np.asarray(ancestry.child_entity_ids, dtype=np.uint64).tolist()],
            "genetic_parent_count": np.asarray(ancestry.genetic_parent_count, dtype=np.uint8).astype(int).tolist(),
            "genetic_parent_entity_ids": np.asarray(ancestry.genetic_parent_entity_ids, dtype=np.uint64).astype(object).tolist(),
        },
    }
    if parentage is not None:
        payload["genetic_parentage"] = {
            "request_indices": np.asarray(parentage.birth_request_indices, dtype=np.int32).tolist(),
            "parent_a_entity_ids": [int(v) for v in np.asarray(parentage.parent_a_entity_ids, dtype=np.uint64).tolist()],
            "parent_b_entity_ids": [int(v) for v in np.asarray(parentage.parent_b_entity_ids, dtype=np.uint64).tolist()],
        }
    if joint is not None:
        payload["joint_participation"] = {
            "request_indices": np.asarray(joint.birth_request_indices, dtype=np.int32).tolist(),
            "participant_a_entity_ids": [int(v) for v in np.asarray(joint.participant_a_entity_ids, dtype=np.uint64).tolist()],
            "participant_b_entity_ids": [int(v) for v in np.asarray(joint.participant_b_entity_ids, dtype=np.uint64).tolist()],
            "compatibility_carrier_entity_ids": [int(v) for v in np.asarray(joint.compatibility_carrier_entity_ids, dtype=np.uint64).tolist()],
        }
    return payload


def _parent_physical_payload(simulation: Any, parent_ids: list[int]) -> dict[str, Any]:
    ids = np.asarray(simulation.entities.entity_id, dtype=np.uint64)
    result: dict[str, Any] = {}
    for entity_id in parent_ids:
        rows = np.flatnonzero(ids == np.uint64(entity_id))
        if rows.size != 1:
            raise ValueError("fixture parent row resolution failed")
        row = int(rows[0])
        result[str(entity_id)] = {
            "energy": float(simulation.entities.energy[row]),
            "fertility": float(simulation.entities.fertility[row]),
            "alive": bool(simulation.entities.alive[row]),
        }
    return result


def _run_joint_once(output_dir: Path) -> dict[str, Any]:
    simulation, metadata = RC.restore_branch(
        CHECKPOINT,
        output_dir,
        schema=RC.TRANSACTION_JOINT_SCHEMA,
        final_tick=EXPECTED["fixture_tick"] + 8,
    )
    if int(simulation.tick) != EXPECTED["fixture_tick"] or int(metadata["tick"]) != EXPECTED["fixture_tick"]:
        raise ValueError("fixture restore tick drift")
    prebirth = snapshot_alive_structures(simulation)
    parents_before = _parent_physical_payload(simulation, EXPECTED["fixture_landmark_parent_entity_ids"])
    state_before = copy.deepcopy(simulation._full_checkpoint_state())
    with RC.recording_resolver_step(simulation) as resolver_record:
        stats = simulation.step()
    parents_after = _parent_physical_payload(simulation, EXPECTED["fixture_landmark_parent_entity_ids"])
    bindings = joint_newborn_cut_bindings(simulation.last_birth_allocation)
    if len(bindings) != 1:
        raise ValueError("fixed fixture requires exactly one committed joint newborn")
    binding = bindings[0]
    if binding.compatibility_carrier_entity_id not in EXPECTED["fixture_landmark_parent_entity_ids"]:
        raise ValueError("fixture carrier is not an acting parent")
    return {
        "simulation": simulation,
        "metadata": metadata,
        "prebirth_structures": prebirth,
        "parents_before": parents_before,
        "parents_after": parents_after,
        "state_before": state_before,
        "state_after": copy.deepcopy(simulation._full_checkpoint_state()),
        "resolver_record": resolver_record,
        "stats": stats,
        "allocation_payload": _allocation_payload(simulation),
        "binding": binding,
    }


def _inject_synthetic_postbirth_contrast(simulation: Any, child_row: int) -> dict[str, Any]:
    """Mechanical-only contrast after production commit; never part of science."""
    storage = simulation.subject_vm.storage
    if storage is None or "node_bias" not in storage.structural_array_names():
        raise RuntimeError("mechanical contrast fixture requires structural node_bias")
    before = np.asarray(storage.node_bias[child_row]).copy()
    if before.size == 0:
        raise RuntimeError("mechanical contrast fixture requires at least one node locus")
    value = float(before.reshape(-1)[0])
    replacement = np.float32(value + 0.25 if value <= 1.5 else value - 0.25)
    storage.node_bias[child_row].reshape(-1)[0] = replacement
    storage.validate_internal()
    after = np.asarray(storage.node_bias[child_row]).copy()
    changed = int(np.count_nonzero(before != after))
    if changed != 1:
        raise RuntimeError("synthetic structural contrast injection did not change exactly one value")
    return {"array": "node_bias", "changed_element_count": changed, "before": value, "after": float(replacement)}


def _sparse_binding_fixture() -> dict[str, Any]:
    joint = canonical_joint_reproduction_participation_plan(
        birth_request_indices=np.asarray([0, 2], dtype=np.int32),
        participant_a_source_rows=np.asarray([0, 4], dtype=np.int32),
        participant_b_source_rows=np.asarray([1, 5], dtype=np.int32),
        participant_a_indices=np.asarray([0, 4], dtype=np.int32),
        participant_b_indices=np.asarray([1, 5], dtype=np.int32),
        participant_a_entity_ids=np.asarray([1, 3], dtype=np.uint64),
        participant_a_subject_ids=np.asarray([11, 13], dtype=np.uint64),
        participant_b_entity_ids=np.asarray([2, 4], dtype=np.uint64),
        participant_b_subject_ids=np.asarray([12, 14], dtype=np.uint64),
        compatibility_carrier_entity_ids=np.asarray([1, 4], dtype=np.uint64),
    )
    requests = BirthRequestPlan(
        source_rows=np.asarray([0, 2, 4], dtype=np.int32),
        parent_indices=np.asarray([0, 2, 4], dtype=np.int32),
        parent_entity_ids=np.asarray([1, 9, 3], dtype=np.uint64),
        parent_subject_ids=np.asarray([11, 19, 13], dtype=np.uint64),
        tick=1,
        joint_participation=joint,
    )
    allocation = BirthAllocationPlan(
        requests=requests,
        slots=np.asarray([10, 11, 12], dtype=np.int32),
        offspring_entity_ids=np.asarray([101, 102, 103], dtype=np.uint64),
        free_pool_version=0,
    )
    bindings = joint_newborn_cut_bindings(allocation)
    return {
        "birth_count": allocation.size,
        "joint_request_indices": [b.birth_request_index for b in bindings],
        "joint_child_entity_ids": [b.child_entity_id for b in bindings],
        "singleton_request_indices": sorted(set(range(allocation.size)) - {b.birth_request_index for b in bindings}),
    }


def run_preflight(*, scratch_root: Path) -> dict[str, Any]:
    seed_record = _verify_fixture_identity()
    if scratch_root.exists():
        shutil.rmtree(scratch_root)
    scratch_root.mkdir(parents=True)

    left = _run_joint_once(scratch_root / "left")
    right = _run_joint_once(scratch_root / "right")
    exact_through_birth = _semantic_equal(left["state_after"], right["state_after"])
    if exact_through_birth.get("passed") is not True:
        raise RuntimeError(f"duplicate-J historical replay not exact: {exact_through_birth}")
    if left["resolver_record"] != right["resolver_record"] or left["allocation_payload"] != right["allocation_payload"]:
        raise RuntimeError("duplicate-J resolver/allocation payload drift")
    if left["parents_before"] != right["parents_before"] or left["parents_after"] != right["parents_after"]:
        raise RuntimeError("duplicate-J parent settlement drift")

    # Both copies receive the same explicitly synthetic post-birth contrast.
    # This occurs after production commit and is never interpreted as science.
    lb = left["binding"]
    rb = right["binding"]
    if (lb.child_entity_id, lb.child_row, lb.compatibility_carrier_entity_id) != (
        rb.child_entity_id, rb.child_row, rb.compatibility_carrier_entity_id
    ):
        raise RuntimeError("duplicate-J cut binding drift")
    synthetic_left = _inject_synthetic_postbirth_contrast(left["simulation"], lb.child_row)
    synthetic_right = _inject_synthetic_postbirth_contrast(right["simulation"], rb.child_row)
    if synthetic_left != synthetic_right:
        raise RuntimeError("synthetic contrast fixture drift")
    synthetic_exact = _semantic_equal(
        left["simulation"]._full_checkpoint_state(), right["simulation"]._full_checkpoint_state()
    )
    if synthetic_exact.get("passed") is not True:
        raise RuntimeError("synthetic common fixture not exact before cut")

    entity_hash_before = _entity_state_hash(right["simulation"])
    nonstruct_hash_before = _storage_nonstructural_hash(right["simulation"])
    masked_left = _masked_structural_state(left["simulation"])
    cut_report = apply_joint_newborn_structural_neutralization(
        right["simulation"], prebirth_structures_by_entity_id=right["prebirth_structures"]
    )
    entity_hash_after = _entity_state_hash(right["simulation"])
    nonstruct_hash_after = _storage_nonstructural_hash(right["simulation"])
    masked_right = _masked_structural_state(right["simulation"])
    outside_structural_exact = _semantic_equal(masked_left, masked_right)
    if outside_structural_exact.get("passed") is not True:
        raise RuntimeError(f"cut changed state outside structural arrays: {outside_structural_exact}")
    if entity_hash_before != entity_hash_after or nonstruct_hash_before != nonstruct_hash_after:
        raise RuntimeError("cut changed entity/nonstructural SubjectVM state")
    carrier_snapshot = right["prebirth_structures"][rb.compatibility_carrier_entity_id]
    storage = right["simulation"].subject_vm.storage
    if storage is None:
        raise RuntimeError("SubjectVM storage required")
    carrier_exact = all(
        np.array_equal(np.asarray(getattr(storage, name)[rb.child_row]), np.asarray(carrier_snapshot[name]))
        for name in storage.structural_array_names()
    )
    structural_control_hash = _structural_row_hash(left["simulation"], lb.child_row)
    structural_cut_hash = _structural_row_hash(right["simulation"], rb.child_row)
    if structural_control_hash == structural_cut_hash or not carrier_exact:
        raise RuntimeError("synthetic contrast fixture did not produce an observable structural-only cut")

    checkpoint = scratch_root / "cut_after.sechk"
    right["simulation"].save_full_checkpoint(checkpoint)
    state_after_save = copy.deepcopy(right["simulation"]._full_checkpoint_state())
    restored, _ = RC.restore_branch(
        checkpoint,
        scratch_root / "restored",
        schema=RC.TRANSACTION_JOINT_SCHEMA,
        final_tick=int(right["simulation"].cfg.run.ticks),
    )
    restored_state = restored._full_checkpoint_state()
    checkpoint_exact = _semantic_equal(state_after_save, restored_state)
    if checkpoint_exact.get("passed") is not True:
        raise RuntimeError(f"cut checkpoint restore drift: {checkpoint_exact}")
    checkpoint_state_sha = _semantic_state_sha256(state_after_save)
    if checkpoint_state_sha != _semantic_state_sha256(restored_state):
        raise RuntimeError("cut checkpoint semantic-state hash drift")

    sparse = _sparse_binding_fixture()
    if sparse["joint_request_indices"] != [0, 2] or sparse["singleton_request_indices"] != [1]:
        raise RuntimeError("sparse joint/singleton binding fixture failed")

    unsigned = {
        "schema": SCHEMA,
        "classification": CLASSIFICATION,
        "scientific_evidence": False,
        "fresh_scientific_runs": 0,
        "fresh_scientific_step_calls": 0,
        "historical_nonfresh_simulation_runs": 2,
        "historical_nonfresh_step_calls": 2,
        "formal_result_root_writes": 0,
        "formal_reassessment_performed": False,
        "fixture": {
            "selection_rule": "fixed first panel seed 412101; no heredity/outcome selection",
            "seed": EXPECTED["fixture_seed"],
            "tick": EXPECTED["fixture_tick"],
            "checkpoint_sha256": EXPECTED["checkpoint_sha256"],
            "seed_result_sha256": EXPECTED["seed_result_sha256"],
            "landmark_parent_entity_ids_from_frozen_identity_only": EXPECTED["fixture_landmark_parent_entity_ids"],
            "frozen_record_effective_exposure": bool(seed_record["effective_joint_exposure"]),
            "synthetic_post_birth_contrast_is_scientific": False,
        },
        "duplicate_joint_replay": {
            "exact_through_birth_commit": bool(exact_through_birth["passed"]),
            "semantic_leaf_count": int(exact_through_birth["semantic_leaf_count"]),
            "resolver_payload_exact": left["resolver_record"] == right["resolver_record"],
            "allocation_parentage_ancestry_exact": left["allocation_payload"] == right["allocation_payload"],
            "parent_physical_settlement_exact": left["parents_after"] == right["parents_after"],
            "actual_joint_plan": left["resolver_record"]["actual_plan"],
            "allocation": left["allocation_payload"],
        },
        "synthetic_post_birth_contrast_fixture": {
            "rule": "after production joint birth commit, mutate exactly newborn node_bias[0] identically in both copies; never used for source/event selection or science",
            "left": synthetic_left,
            "right": synthetic_right,
            "common_fixture_exact_before_cut": bool(synthetic_exact["passed"]),
        },
        "cut_result": {
            "cut_report": cut_report,
            "entity_state_exact_before_after_cut": entity_hash_before == entity_hash_after,
            "subjectvm_nonstructural_state_exact_before_after_cut": nonstruct_hash_before == nonstruct_hash_after,
            "all_state_outside_structural_arrays_exact_vs_synthetic_control": bool(outside_structural_exact["passed"]),
            "carrier_snapshot_structural_exact_after_cut": carrier_exact,
            "synthetic_control_vs_cut_structural_hash_differs": structural_control_hash != structural_cut_hash,
        },
        "sparse_binding_fixture": sparse,
        "checkpoint_restore": {
            "cut_state_checkpoint_restore_exact": bool(checkpoint_exact["passed"]),
            "semantic_leaf_count": int(checkpoint_exact["semantic_leaf_count"]),
            "semantic_state_sha256": checkpoint_state_sha,
            "file_byte_sha_recorded": False,
        },
        "preflight_contract": {
            "helper_is_study_local_only": True,
            "production_runtime_changed": False,
            "hidden_heredity_selects_source_pair_event": False,
            "every_joint_request_index_targeted": True,
            "singleton_request_indices_not_targeted": True,
            "carrier_snapshot_owner": "production compatibility carrier",
            "snapshot_timing": "tick-start/pre-birth all-alive structural snapshot",
            "cut_timing": "post-birth commit / pre-next-activation",
            "body_parentage_ancestry_cut": False,
        },
        "decision": {
            "mechanical_preflight_passed": True,
            "subjectvm_structural_cut_mechanically_admitted_for_fresh_preregistration_design": True,
            "fresh_scientific_execution_authorized": False,
            "runtime_change_authorized": False,
            "selection_qualification": False,
            "V7_authorized": False,
            "next_component": NEXT,
            "claim_boundary": "Mechanical-only historical fixture. It proves the study-local J-SH0 helper can target sparse joint newborns, leave singletons alone, preserve all state outside SubjectVM structural arrays, restore production-carrier structure, and survive checkpoint/restore. It does not estimate an effect, qualify the cut scientifically, or authorize a fresh execution before a separate preregistration.",
        },
    }
    return {**unsigned, "report_canonical_sha256": canonical(unsigned)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scratch-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = run_preflight(scratch_root=args.scratch_root.resolve())
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(
        json.dumps(
            {
                "classification": report["classification"],
                "report_canonical_sha256": report["report_canonical_sha256"],
                "file_sha256": sha(args.output),
                "historical_nonfresh_step_calls": report["historical_nonfresh_step_calls"],
                "fresh_scientific_step_calls": report["fresh_scientific_step_calls"],
                "next_component": report["decision"]["next_component"],
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
