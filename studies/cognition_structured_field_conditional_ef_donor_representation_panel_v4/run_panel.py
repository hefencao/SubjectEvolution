from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from contextlib import contextmanager
import json
import os
from pathlib import Path
import subprocess
from types import MethodType
import tempfile
from typing import Any, Iterator

import numpy as np

from se.policy import Action
from se.runtime.sim import Simulation
from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v4 import contract
from studies.cognition_structured_field_conditional_ef_donor_representation_panel_v4.fresh_episode import (
    reset_donor_episode,
)
from studies.knowledge_compositional_donor_multi_hit_u0_source_binding_preflight_v1 import (
    preflight as v0832,
)
from studies.knowledge_compositional_donor_source_health_end_to_end_training_smoke_v1 import (
    smoke,
)

EPS = 1.0e-8


def _is_vertex(option_columns: np.ndarray, target: int) -> bool:
    """Small exact convex-vertex test used only for apparatus reachability."""
    from itertools import combinations
    columns = np.asarray(option_columns, dtype=np.float64)
    point = columns[:, int(target)]
    others = [i for i in range(columns.shape[1]) if i != int(target)]
    scale = max(1.0, float(np.max(np.abs(columns))) if columns.size else 1.0)
    tol = 1.0e-8 * scale
    for size in range(1, len(others) + 1):
        for subset in combinations(others, size):
            selected = columns[:, subset]
            augmented = np.vstack((selected, np.ones((1, size), dtype=np.float64)))
            if np.linalg.matrix_rank(augmented, tol=tol) != size:
                continue
            rhs = np.concatenate((point, np.ones(1, dtype=np.float64)))
            weights, *_ = np.linalg.lstsq(augmented, rhs, rcond=None)
            if np.max(np.abs(augmented @ weights - rhs)) <= tol and np.all(weights >= -tol):
                return False
    return True


def _rowspace_basis(matrix: np.ndarray) -> np.ndarray:
    value = np.asarray(matrix, dtype=np.float64)
    if value.size == 0 or not np.any(np.abs(value) > EPS):
        return np.zeros((0, value.shape[1]), dtype=np.float64)
    _, singular, vh = np.linalg.svd(value, full_matrices=False)
    if singular.size == 0:
        return np.zeros((0, value.shape[1]), dtype=np.float64)
    tol = max(value.shape) * float(np.max(singular)) * np.finfo(np.float64).eps
    rank = int(np.count_nonzero(singular > tol))
    return vh[:rank].copy()


def _install_observation_reliability_cut(sim: Simulation) -> None:
    """Make already-controlled partner exposure reliable without semantic writes.

    This is instance-local and hidden-blind. It changes only the sensory
    detection nuisance: identities, partner assignment, energy facts, Action,
    field scores and feedback remain owned by the normal production path.
    """
    original = type(sim.entities).sensor_quality

    def reliable(this) -> np.ndarray:
        return np.maximum(
            np.asarray(original(this), dtype=np.float32), np.float32(1.0)
        ).astype(np.float32)

    sim.entities.sensor_quality = MethodType(reliable, sim.entities)  # type: ignore[method-assign]


def _preserve_remote_heldout(
    sim: Simulation, heldout_ids: list[int]
) -> None:
    rows = [smoke._world_row(sim, entity_id) for entity_id in heldout_ids]
    for index, row in enumerate(rows):
        smoke._set_cell(sim, row, 27 + (index % 2), 27 + (index // 2))
    smoke._protect(sim, heldout_ids, energy_ratio=0.7)
    smoke._neutralize_storage_loci(sim, rows)
    for row in rows:
        sim.entities.resource_store[row] = np.float32(0.0)


def _assert_heldout_identity_exact(
    sim: Simulation, heldout_ids: list[int], heldout_subject_ids: list[int]
) -> None:
    for entity_id, subject_id in zip(heldout_ids, heldout_subject_ids, strict=True):
        row = smoke._world_row(sim, entity_id)
        if not bool(sim.entities.alive[row]):
            raise RuntimeError(f"heldout entity {entity_id} is not alive")
        if int(sim.entities.entity_id[row]) != int(entity_id):
            raise RuntimeError(f"heldout entity identity remapped: {entity_id}")
        if int(sim.entities.primary_subject_id[row]) != int(subject_id):
            raise RuntimeError(f"heldout subject identity remapped: {subject_id}")


def _assert_heldout_training_isolation(
    sim: Simulation, donor_id: int, heldout_ids: list[int], field: dict[str, Any]
) -> None:
    heldout = set(map(int, heldout_ids))
    obs = smoke._training_observation(sim, donor_id)
    visible = {
        int(entity_id)
        for entity_id, mask in zip(obs["partner_entity_ids"], obs["partner_mask"], strict=True)
        if bool(mask) and int(entity_id)
    }
    if heldout & visible:
        raise RuntimeError("heldout identity leaked into donor partner observation")
    owner = sim.subject_vm.entity_relation_working_set_owner
    if owner is None:
        raise RuntimeError("heldout isolation requires working-set owner")
    row = smoke._storage_row(sim, donor_id)
    working = {int(x) for x in np.asarray(owner.entity_id[row], dtype=np.uint64).tolist() if int(x)}
    if heldout & working:
        raise RuntimeError("heldout identity leaked into donor working set")
    field_ids = {int(item["entity_id"]) for item in field["records"]}
    if heldout & field_ids:
        raise RuntimeError("heldout identity leaked into structured field training surface")


def atomic_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(
        prefix=path.name + ".", suffix=".partial", dir=path.parent
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(value, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise


def _close(sim: Simulation) -> None:
    smoke._close(sim)


def _task_identity(sim: Simulation, layout: dict[str, Any]) -> None:
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("structured-field donor panel requires SubjectVM storage")
    rows = [layout["donor_row"], *layout["training_rows"], *layout["heldout_rows"]]
    for row in rows:
        expected_entity = contract.local_entity_id(int(row))
        expected_subject = contract.local_subject_id(int(row))
        if int(sim.entities.entity_id[row]) != expected_entity:
            raise RuntimeError(f"current entity identity drift at row {row}")
        if int(sim.entities.primary_subject_id[row]) != expected_subject:
            raise RuntimeError(f"current subject identity drift at row {row}")
        if (
            int(storage.owner_entity_id[row]) != expected_entity
            or int(storage.owner_subject_id[row]) != expected_subject
        ):
            raise RuntimeError(f"SubjectVM ownership drift at row {row}")


def _body_row_sha(arrays: Any, ordinal: int) -> str:
    manifest = json.loads(contract.BODY_MANIFEST.read_text(encoding="utf-8"))
    parts: list[dict[str, Any]] = []
    for field in manifest["paired_fields"]:
        value = np.asarray(arrays[f"body__{field}"][ordinal])
        parts.append({"field": field, "sha256": v0832._sha_array(value)})
    return contract.canonical_sha256(parts)


def _install_body_baseline(
    sim: Simulation, *, donor_row: int, ordinal: int, body: Any
) -> str:
    manifest = json.loads(contract.BODY_MANIFEST.read_text(encoding="utf-8"))
    for field in manifest["paired_fields"]:
        target = np.asarray(getattr(sim.entities, field))
        value = np.asarray(body[f"body__{field}"][ordinal], dtype=target.dtype)
        target[donor_row] = value
    for field in manifest["paired_fields"]:
        target = np.asarray(getattr(sim.entities, field))[donor_row]
        source = np.asarray(
            body[f"body__{field}"][ordinal],
            dtype=np.asarray(getattr(sim.entities, field)).dtype,
        )
        if not np.array_equal(target, source):
            raise RuntimeError(f"paired body install drift: {field}")
    return _body_row_sha(body, ordinal)


def _source_structural(source: Any, task: str, ordinal: int, names: tuple[str, ...]) -> dict[str, np.ndarray]:
    prefix = f"{task}__"
    result: dict[str, np.ndarray] = {}
    for name in names:
        key = prefix + name
        if key not in source.files:
            raise RuntimeError(f"v0.975 source snapshot is missing {key}")
        result[name] = np.asarray(source[key][ordinal]).copy()
    return result


def _structural_row_sha(frozen: dict[str, np.ndarray]) -> str:
    return contract.canonical_sha256(
        [
            {"field": name, "sha256": v0832._sha_array(np.asarray(frozen[name]))}
            for name in sorted(frozen)
        ]
    )


def _install_source_structure(
    sim: Simulation,
    *,
    donor_row: int,
    task: str,
    ordinal: int,
    source: Any,
) -> str:
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("structured-field donor panel requires SubjectVM storage")
    names = tuple(storage.structural_array_names())
    frozen = _source_structural(source, task, ordinal, names)
    if len(frozen) != 42:
        raise RuntimeError("v0.972 source structural width drifted")
    for name in names:
        target = np.asarray(getattr(storage, name))
        target[donor_row] = np.asarray(frozen[name], dtype=target.dtype)
    storage.validate_owners(
        sim.entities.alive,
        sim.entities.entity_id,
        sim.entities.primary_subject_id,
    )
    for name in names:
        rebound = np.asarray(getattr(storage, name))[donor_row]
        expected = np.asarray(frozen[name], dtype=rebound.dtype)
        if not np.array_equal(rebound, expected):
            raise RuntimeError(f"source binding is not byte exact: {name}")
    if any(
        np.count_nonzero(array[donor_row])
        for array in (
            storage.node_learned_bias_delta,
            storage.edge_learned_forward_gate_delta,
            storage.node_state,
            storage.node_eligibility_value,
            storage.eligibility_value,
            storage.node_policy_eligibility_value,
            storage.edge_policy_eligibility_value,
        )
    ):
        raise RuntimeError("source task-entry acquired/dynamic state is not fresh-zero")
    return _structural_row_sha(frozen)


def _reset_working_set(sim: Simulation, donor_id: int) -> int:
    owner = sim.subject_vm.entity_relation_working_set_owner
    storage = sim.subject_vm.storage
    if owner is None or storage is None:
        raise RuntimeError("structured-field donor panel requires entity working set")
    row = smoke._storage_row(sim, donor_id)
    owner.initialize_rows(
        np.asarray([row], dtype=np.int32),
        np.asarray([donor_id], dtype=np.uint64),
        np.asarray([int(storage.owner_subject_id[row])], dtype=np.uint64),
    )
    return row


@contextmanager
def _controlled_partner_sampling(
    sim: Simulation, *, donor_id: int, partner_ids: list[int]
) -> Iterator[None]:
    """Freeze only the donor's neutral observed-reference exposure.

    The fixture is independent of hidden X/Y and never writes a score, Action,
    field choice, feedback or reward. Other entities retain ordinary sampling.
    """
    original = sim.spatial.sample_partners

    def wrapped(active, stable_ids, run_seed, tick, samples):
        result = np.asarray(original(active, stable_ids, run_seed, tick, samples)).copy()
        active_np = np.asarray(active, dtype=np.int32)
        donor_row = smoke._world_row(sim, donor_id)
        positions = np.flatnonzero(active_np == donor_row)
        if positions.size != 1:
            raise RuntimeError("controlled donor is not uniquely active")
        if len(partner_ids) > int(samples):
            raise RuntimeError("controlled partner fixture exceeds frozen partner samples")
        row = int(positions[0])
        result[row] = -1
        for column, entity_id in enumerate(partner_ids):
            result[row, column] = smoke._world_row(sim, int(entity_id))
        return result

    sim.spatial.sample_partners = wrapped  # type: ignore[method-assign]
    try:
        yield
    finally:
        sim.spatial.sample_partners = original  # type: ignore[method-assign]


def _reference_surface(sim: Simulation, donor_id: int) -> dict[str, Any]:
    storage = sim.subject_vm.storage
    owner = sim.subject_vm.entity_relation_working_set_owner
    batch = sim.subject_vm.last_structured_operation_field_readout_batch
    if storage is None or owner is None or batch is None:
        raise RuntimeError("structured field reference surface is unavailable")
    row = smoke._storage_row(sim, donor_id)
    positions = np.flatnonzero(np.asarray(batch.rows, dtype=np.int32) == row)
    if positions.size != 1:
        raise RuntimeError("donor structured-field batch row is not unique")
    pos = int(positions[0])
    tick = int(batch.tick)
    view = owner.view(np.asarray([row], dtype=np.int32), tick=tick).normalized()
    descriptors = view.entity_reference_neural_values()[0]
    records: list[dict[str, Any]] = []
    for slot in range(view.entity_capacity):
        entity_id = int(view.entity_ids[0, slot])
        if not entity_id or entity_id == donor_id:
            continue
        records.append(
            {
                "slot": slot,
                "entity_id": entity_id,
                "subject_id": int(view.subject_ids[0, slot]),
                "descriptor": np.asarray(descriptors[slot], dtype=np.float64).tolist(),
                "score": float(np.asarray(batch.target_scores)[pos, slot]),
                "probability": float(np.asarray(batch.target_probabilities)[pos, slot]),
            }
        )
    return {
        "tick": tick,
        "applied": bool(np.asarray(batch.applied, dtype=bool)[pos]),
        "target_entity_id": int(np.asarray(batch.target_entity_ids, dtype=np.uint64)[pos]),
        "target_subject_id": int(np.asarray(batch.target_subject_ids, dtype=np.uint64)[pos]),
        "target_slot": int(np.asarray(batch.target_slots, dtype=np.int16)[pos]),
        "reference_option_count": int(np.asarray(batch.reference_option_count)[pos]),
        "argument_coordinate": int(np.asarray(batch.argument_coordinates, dtype=np.int16)[pos]),
        "argument_scores": np.asarray(batch.argument_scores[pos], dtype=np.float64).tolist(),
        "argument_probabilities": np.asarray(
            batch.argument_probabilities[pos], dtype=np.float64
        ).tolist(),
        "records": records,
    }


def _assert_e_surface(surface: dict[str, Any], target_id: int) -> None:
    ids = [int(item["entity_id"]) for item in surface["records"]]
    if ids != [int(target_id)]:
        raise RuntimeError(f"E controlled reference surface drifted: {ids}")


def _assert_f_surface(
    sim: Simulation,
    donor_id: int,
    surface: dict[str, Any],
    *,
    target_ids: list[int],
    role_by_slot: tuple[int, int, int, int],
) -> None:
    by_id = {int(item["entity_id"]): item for item in surface["records"]}
    if set(by_id) != set(map(int, target_ids)) or len(by_id) != 4:
        raise RuntimeError("F controlled reference identity surface drifted")
    role_descriptors: list[np.ndarray] = [np.zeros(6, dtype=np.float64) for _ in range(4)]
    for slot, entity_id in enumerate(target_ids):
        role = int(role_by_slot[slot])
        observed = np.asarray(by_id[int(entity_id)]["descriptor"], dtype=np.float64)
        if observed.shape != (6,) or np.any(~np.isfinite(observed)):
            raise RuntimeError("F neutral 6D lifecycle descriptor is malformed")
        role_descriptors[role] = observed
    low, high, retained, provenance = role_descriptors
    for current in (low, high):
        if not np.allclose(current[[0, 1, 2, 4, 5]], [1, 1, 1, 0, 0], rtol=0.0, atol=2e-7):
            raise RuntimeError(f"F current-role structural descriptor drift: {current.tolist()}")
    if not float(low[3]) < float(high[3]):
        raise RuntimeError("F current-low/current-high energy ordering drifted")
    if not np.allclose(retained, [1, 0, 1, 0.5, 1, 0], rtol=0.0, atol=2e-7):
        raise RuntimeError(f"F retained-role descriptor drift: {retained.tolist()}")
    if not np.allclose(provenance, [1, 0, 0, 0, 1, 0], rtol=0.0, atol=2e-7):
        raise RuntimeError(f"F provenance-role descriptor drift: {provenance.tolist()}")
    actual = np.asarray(role_descriptors, dtype=np.float64)
    centered_rank = int(np.linalg.matrix_rank(actual - actual.mean(axis=0)))
    if centered_rank != 3:
        raise RuntimeError(f"F actual neutral descriptor rank drifted: {centered_rank}")
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("F reachability guard requires SubjectVM storage")
    row = smoke._storage_row(sim, donor_id)
    expressed = np.asarray(storage.node_expressed[row], dtype=bool)
    coeff = np.asarray(
        storage.node_structured_operation_field_readout_coeff[row, expressed, 5:11],
        dtype=np.float64,
    )
    basis = _rowspace_basis(coeff)
    if basis.shape[0] == 0:
        raise RuntimeError("F selected source lost reference readout basis")
    projected = (actual @ basis.T).T
    reachable = [_is_vertex(projected, role) for role in range(4)]
    if not all(reachable):
        raise RuntimeError(f"F actual production surface lost four-way reachability: {reachable}")
    surface["descriptor_centered_rank"] = centered_rank
    surface["all_four_roles_strict_reachable"] = True



def _apply_e_fixture(
    sim: Simulation,
    *,
    donor_id: int,
    target_id: int,
    hidden_x: int,
) -> list[int]:
    _reset_working_set(sim, donor_id)
    focal = {donor_id, target_id}
    smoke._move_nonfocal_far(sim, focal)
    donor_row = smoke._world_row(sim, donor_id)
    target_row = smoke._world_row(sim, target_id)
    smoke._set_cell(sim, donor_row, 5, 5)
    smoke._set_cell(sim, target_row, 4, 4)
    smoke._protect(sim, [donor_id], energy_ratio=0.9)
    smoke._protect(sim, [target_id], energy_ratio=0.5)
    smoke._neutralize_storage_loci(sim, [target_row])
    smoke._low_capacity(sim, target_row, int(hidden_x))
    sim.entities.resource_store[target_row] = np.float32(contract.STORE)
    sim.entities.resource_store[donor_row] = np.float32(0.0)
    return [target_id]


def _apply_f_fixture(
    sim: Simulation,
    *,
    donor_id: int,
    target_ids: list[int],
    target_subject_ids: list[int],
    hidden_y: int,
    fixed_x: int,
    permutation_index: int,
) -> tuple[list[int], tuple[int, int, int, int]]:
    donor_storage_row = _reset_working_set(sim, donor_id)
    owner = sim.subject_vm.entity_relation_working_set_owner
    storage = sim.subject_vm.storage
    if owner is None or storage is None:
        raise RuntimeError("F lifecycle fixture requires working-set owner")
    role_by_slot = contract.F_SLOT_PERMUTATIONS[int(permutation_index) % 4]
    role_to_slot = {int(role): slot for slot, role in enumerate(role_by_slot)}
    role_ids = [int(target_ids[role_to_slot[role]]) for role in range(4)]
    role_subjects = [int(target_subject_ids[role_to_slot[role]]) for role in range(4)]
    history_tick = int(sim.tick)
    owner.refresh_observations(
        rows=np.asarray([donor_storage_row], dtype=np.int32),
        owner_entity_ids=np.asarray([donor_id], dtype=np.uint64),
        owner_subject_ids=np.asarray(
            [int(storage.owner_subject_id[donor_storage_row])], dtype=np.uint64
        ),
        owner_energy_ratio=np.asarray([0.9], dtype=np.float32),
        observed_entity_ids=np.asarray([[role_ids[2]]], dtype=np.uint64),
        observed_energy_ratio=np.asarray([[0.5]], dtype=np.float32),
        observed_mask=np.asarray([[True]], dtype=bool),
        alive=sim.entities.alive,
        world_entity_ids=sim.entities.entity_id,
        world_subject_ids=sim.entities.primary_subject_id,
        tick=history_tick,
    )
    owner.record_entity_references(
        rows=np.asarray([donor_storage_row], dtype=np.int32),
        entity_ids=np.asarray([role_ids[3]], dtype=np.uint64),
        subject_ids=np.asarray([role_subjects[3]], dtype=np.uint64),
        present=np.asarray([True], dtype=bool),
        alive=sim.entities.alive,
        world_entity_ids=sim.entities.entity_id,
        world_subject_ids=sim.entities.primary_subject_id,
        tick=history_tick,
    )

    focal = {donor_id, *target_ids}
    smoke._move_nonfocal_far(sim, focal)
    donor_row = smoke._world_row(sim, donor_id)
    smoke._set_cell(sim, donor_row, 20, 20)
    # Only current-low/current-high are physically sampled as current partners.
    for role, cell in ((0, (19, 19)), (1, (20, 19)), (2, (27, 27)), (3, (26, 27))):
        target_row = smoke._world_row(sim, role_ids[role])
        smoke._set_cell(sim, target_row, *cell)
    smoke._protect(sim, [donor_id], energy_ratio=0.9)
    smoke._protect(sim, target_ids, energy_ratio=0.7)
    for role, ratio in ((0, 0.2), (1, 0.8), (2, 0.5), (3, 0.7)):
        sim.entities.energy[smoke._world_row(sim, role_ids[role])] = np.float32(
            ratio * float(sim.cfg.entities.max_energy)
        )
    target_rows = [smoke._world_row(sim, entity_id) for entity_id in target_ids]
    smoke._neutralize_storage_loci(sim, target_rows)
    hidden_target = role_ids[int(hidden_y)]
    smoke._low_capacity(sim, smoke._world_row(sim, hidden_target), int(fixed_x))
    for row in target_rows:
        sim.entities.resource_store[row] = np.float32(contract.STORE)
    sim.entities.resource_store[donor_row] = np.float32(0.0)
    return [role_ids[0], role_ids[1]], tuple(map(int, role_by_slot))


def _active_argument(intent: dict[str, Any]) -> tuple[int | None, float | None]:
    return smoke._active_argument(intent)


def _training_attempt(
    intent: dict[str, Any],
    field: dict[str, Any],
    *,
    task: str,
    target_ids: list[int],
    role_by_slot: tuple[int, int, int, int] | None,
    fixed_x: int | None,
) -> list[Any] | None:
    if (
        not intent.get("present")
        or int(intent.get("action", -1)) != int(Action.SHARE)
        or not bool(field.get("applied"))
    ):
        return None
    target = int(intent.get("target_entity_id", 0))
    if target not in target_ids:
        return None
    coordinate, value = _active_argument(intent)
    if coordinate is None or value is None or value <= 0.0:
        return None
    if task == "E":
        choice = int(coordinate) - 1
        if not 0 <= choice < 4:
            return None
    else:
        if fixed_x is None or coordinate != 1 + int(fixed_x) or role_by_slot is None:
            return None
        choice = int(role_by_slot[target_ids.index(target)])
    return [int(choice), bool(intent.get("success"))]


def _correct_world_outcome(
    intent: dict[str, Any],
    field: dict[str, Any],
    *,
    task: str,
    target_ids: list[int],
    hidden_x: int | None = None,
    hidden_y: int | None = None,
    fixed_x: int | None = None,
    role_by_slot: tuple[int, int, int, int] | None = None,
) -> bool:
    if (
        not intent.get("present")
        or int(intent.get("action", -1)) != int(Action.SHARE)
        or not bool(field.get("applied"))
    ):
        return False
    coordinate, value = _active_argument(intent)
    if value is None or value <= 0.0:
        return False
    target = int(intent.get("target_entity_id", 0))
    if task == "E":
        if hidden_x is None:
            raise ValueError("E correctness requires hidden_x")
        valid_target = target == int(target_ids[0])
        valid_coordinate = coordinate == 1 + int(hidden_x)
        channel = int(hidden_x)
    else:
        if hidden_y is None or fixed_x is None or role_by_slot is None:
            raise ValueError("F correctness requires hidden role and fixed coordinate")
        if target not in target_ids:
            return False
        role = int(role_by_slot[target_ids.index(target)])
        valid_target = role == int(hidden_y)
        valid_coordinate = coordinate == 1 + int(fixed_x)
        channel = int(fixed_x)
    delta = np.asarray(intent.get("internal_resource_delta", []), dtype=np.float64)
    progress = delta.size > channel and float(delta[channel]) > EPS
    return bool(valid_target and valid_coordinate and intent.get("success") and progress)


def _run_readout_arm(
    base: Simulation,
    root: Path,
    *,
    key: str,
    task: str,
    donor_id: int,
    target_ids: list[int],
    target_subject_ids: list[int],
    cut: bool,
    hidden_x: int | None = None,
    hidden_y: int | None = None,
    fixed_x: int | None = None,
    permutation_index: int | None = None,
    assess_world_outcome: bool = True,
) -> dict[str, Any]:
    branch = base.clone(root / key.replace(":", "_"))
    try:
        _install_observation_reliability_cut(branch)
        if cut:
            row = smoke._storage_row(branch, donor_id)
            storage = branch.subject_vm.storage
            assert storage is not None
            storage.node_learned_bias_delta[row] = np.float32(0.0)
            storage.edge_learned_forward_gate_delta[row] = np.float32(0.0)
        if task == "E":
            assert hidden_x is not None
            current_partners = _apply_e_fixture(
                branch,
                donor_id=donor_id,
                target_id=target_ids[0],
                hidden_x=hidden_x,
            )
            role_by_slot = None
        else:
            assert hidden_y is not None and fixed_x is not None and permutation_index is not None
            current_partners, role_by_slot = _apply_f_fixture(
                branch,
                donor_id=donor_id,
                target_ids=target_ids,
                target_subject_ids=target_subject_ids,
                hidden_y=hidden_y,
                fixed_x=fixed_x,
                permutation_index=permutation_index,
            )
        capture: dict[str, Any] = {}
        smoke._install_preworld_token_capture(branch, donor_id, capture)
        with _controlled_partner_sampling(
            branch, donor_id=donor_id, partner_ids=current_partners
        ):
            with smoke._readout_write_cut():
                branch.step()
        intent = smoke._extract_donor_intent(branch, donor_id)
        field = _reference_surface(branch, donor_id)
        if task == "E":
            _assert_e_surface(field, target_ids[0])
        else:
            assert role_by_slot is not None
            _assert_f_surface(branch, donor_id, field, target_ids=target_ids, role_by_slot=role_by_slot)
        return {
            "readout_key": key,
            "task": task,
            "cut": cut,
            "permutation_index": permutation_index,
            "role_by_slot": None if role_by_slot is None else list(role_by_slot),
            "observation": smoke._training_observation(branch, donor_id),
            "field": field,
            "correct_world_outcome": (
                _correct_world_outcome(
                    intent, field, task=task, target_ids=target_ids,
                    hidden_x=hidden_x, hidden_y=hidden_y, fixed_x=fixed_x,
                    role_by_slot=role_by_slot,
                )
                if assess_world_outcome else None
            ),
            "intent": intent,
            "token_capture": capture,
            "world_action_step_calls": 1,
        }
    finally:
        _close(branch)


def _readout(
    base: Simulation, root: Path, *, unit: dict[str, Any], phase: str,
    assess_world_outcome: bool = True,
) -> list[dict[str, Any]]:
    task = str(unit["task"])
    ids = unit["identity_layout"]
    donor = int(ids["donor_entity_id"])
    targets = list(map(int, ids["heldout_entity_ids"]))
    target_subjects = list(map(int, ids["heldout_subject_ids"]))
    assignment = unit["hidden_assignment"]
    keys = unit["readout_keys"]
    arms: list[dict[str, Any]] = []
    if task == "E":
        selected = keys[:1] if phase == "pre" else keys[1:]
        cuts = (False,) if phase == "pre" else (False, True)
        for key, cut in zip(selected, cuts, strict=True):
            arms.append(
                _run_readout_arm(
                    base,
                    root,
                    key=key,
                    task="E",
                    donor_id=donor,
                    target_ids=targets,
                    target_subject_ids=target_subjects,
                    cut=cut,
                    assess_world_outcome=assess_world_outcome,
                    hidden_x=int(assignment["E_hidden_X"]),
                )
            )
        return arms
    selected = keys[:4] if phase == "pre" else keys[4:]
    iterator = iter(selected)
    for permutation_index in range(4):
        cuts = (False,) if phase == "pre" else (False, True)
        for cut in cuts:
            arms.append(
                _run_readout_arm(
                    base,
                    root,
                    key=next(iterator),
                    task="F",
                    donor_id=donor,
                    target_ids=targets,
                    target_subject_ids=target_subjects,
                    cut=cut,
                    assess_world_outcome=assess_world_outcome,
                    hidden_y=int(assignment["F_hidden_Y"]),
                    fixed_x=int(assignment["F_fixed_raw_coordinate"]),
                    permutation_index=permutation_index,
                )
            )
    try:
        next(iterator)
        raise RuntimeError("extra frozen F readout key")
    except StopIteration:
        pass
    return arms


def _assert_no_pre_source_warmup(sim: Simulation) -> None:
    if contract.WARMUP_STEPS_PER_UNIT != 0 or int(sim.tick) != 0:
        raise RuntimeError("v4 formal task requires zero pre-source world steps")



def execute_unit(
    unit: dict[str, Any], root: str, *, assess_world_outcome: bool = True
) -> dict[str, Any]:
    source = np.load(contract.SOURCE_SNAPSHOT, allow_pickle=False)
    body = np.load(contract.BODY_BASELINE, allow_pickle=False)
    unit_root = (
        Path(root)
        / "work"
        / f"{unit['task']}_{unit['source_ordinal']:03d}_{unit['task_seed']}"
    )
    sim = Simulation(
        contract.task_config(int(unit["task_seed"]), str(unit["task"])),
        unit_root / "authoritative",
        backend="cpu",
    )
    try:
        layout = unit["identity_layout"]
        _task_identity(sim, layout)
        _assert_no_pre_source_warmup(sim)
        donor_row = int(layout["donor_row"])
        donor_id = int(layout["donor_entity_id"])
        body_sha = _install_body_baseline(
            sim,
            donor_row=donor_row,
            ordinal=int(unit["body_baseline_ordinal"]),
            body=body,
        )
        structural_sha = _install_source_structure(
            sim,
            donor_row=donor_row,
            task=str(unit["task"]),
            ordinal=int(unit["source_ordinal"]),
            source=source,
        )
        _install_observation_reliability_cut(sim)
        graph_entry = smoke._graph_state(sim, donor_id)
        learned_entry = smoke._learned_state(sim, donor_id)
        pre = _readout(
            sim, unit_root / "readout_pre", unit=unit, phase="pre",
            assess_world_outcome=assess_world_outcome,
        )
        training: list[dict[str, Any]] = []
        assignment = unit["hidden_assignment"]
        training_ids = list(map(int, layout["training_entity_ids"]))
        training_subjects = list(map(int, layout["training_subject_ids"]))
        heldout_ids = list(map(int, layout["heldout_entity_ids"]))
        heldout_subjects = list(map(int, layout["heldout_subject_ids"]))
        heldout_identity_checks = 0
        for episode in range(contract.H):
            if unit["task"] == "E":
                current_partners = _apply_e_fixture(
                    sim,
                    donor_id=donor_id,
                    target_id=training_ids[0],
                    hidden_x=int(assignment["E_hidden_X"]),
                )
                role_by_slot = None
            else:
                current_partners, role_by_slot = _apply_f_fixture(
                    sim,
                    donor_id=donor_id,
                    target_ids=training_ids,
                    target_subject_ids=training_subjects,
                    hidden_y=int(assignment["F_hidden_Y"]),
                    fixed_x=int(assignment["F_fixed_raw_coordinate"]),
                    permutation_index=episode % 4,
                )
            _preserve_remote_heldout(sim, heldout_ids)
            _assert_heldout_identity_exact(sim, heldout_ids, heldout_subjects)
            heldout_identity_checks += len(heldout_ids)
            with _controlled_partner_sampling(
                sim, donor_id=donor_id, partner_ids=current_partners
            ):
                sim.step()
            _assert_heldout_identity_exact(sim, heldout_ids, heldout_subjects)
            heldout_identity_checks += len(heldout_ids)
            intent = smoke._extract_donor_intent(sim, donor_id)
            field = _reference_surface(sim, donor_id)
            _assert_heldout_training_isolation(sim, donor_id, heldout_ids, field)
            if unit["task"] == "E":
                _assert_e_surface(field, training_ids[0])
            else:
                assert role_by_slot is not None
                _assert_f_surface(
                    sim, donor_id, field, target_ids=training_ids, role_by_slot=role_by_slot
                )
            attempt = _training_attempt(
                intent,
                field,
                task=str(unit["task"]),
                target_ids=training_ids,
                role_by_slot=role_by_slot,
                fixed_x=(
                    int(assignment["F_fixed_raw_coordinate"])
                    if unit["task"] == "F"
                    else None
                ),
            )
            training.append(
                {
                    "episode": episode,
                    "tick": int(sim.tick),
                    "role_by_slot": None
                    if role_by_slot is None
                    else list(role_by_slot),
                    "observation": smoke._training_observation(sim, donor_id),
                    "field": field,
                    "intent": intent,
                    "attempt": attempt,
                }
            )
        if int(sim.tick) != contract.WARMUP_STEPS_PER_UNIT + contract.H:
            raise RuntimeError("authoritative H128 horizon drift")
        learned_post = smoke._learned_state(sim, donor_id)
        fresh_episode = reset_donor_episode(
            sim, unit, source, install_source_structure=_install_source_structure
        )
        learned_after_episode_reset = smoke._learned_state(sim, donor_id)
        if learned_after_episode_reset["sha256"] != learned_post["sha256"]:
            raise RuntimeError("fresh donor episode changed lifetime learned state")
        post = _readout(
            sim, unit_root / "readout_post", unit=unit, phase="post",
            assess_world_outcome=assess_world_outcome,
        )
        expected_readout = (
            contract.E_READOUT_PER_SOURCE
            if unit["task"] == "E"
            else contract.F_READOUT_PER_SOURCE
        )
        if len(pre) + len(post) != expected_readout:
            raise RuntimeError("readout step-count drift")
        raw: dict[str, Any] = {
            "schema": contract.RAW_UNIT_SCHEMA,
            "status": "FINAL_RAW_COMPLETE",
            "source_ordinal": int(unit["source_ordinal"]),
            "source_axis": str(unit["source_axis"]),
            "source_generation": int(unit["source_generation"]),
            "source_lineage_ordinal": int(unit["source_lineage_ordinal"]),
            "task": str(unit["task"]),
            "task_seed": int(unit["task_seed"]),
            "identity_namespace": unit["identity_namespace"],
            "identity_layout": layout,
            "hidden_assignment": assignment,
            "body_baseline_ordinal": int(unit["body_baseline_ordinal"]),
            "baseline_body_sha256": body_sha,
            "bound_structural_sha256": structural_sha,
            "graph_at_task_entry": graph_entry,
            "learned_state_entry": learned_entry,
            "learned_state_post": learned_post,
            "learned_state_after_fresh_episode_reset": learned_after_episode_reset,
            "fresh_transient_episode": fresh_episode,
            "training_records": training,
            "pretraining_readout": pre,
            "posttraining_readout": post,
            "task_independent_warmup_step_calls": contract.WARMUP_STEPS_PER_UNIT,
            "authoritative_training_step_calls": contract.H,
            "readout_clone_step_calls": expected_readout,
            "logical_task_step_calls": (
                contract.WARMUP_STEPS_PER_UNIT + contract.H + expected_readout
            ),
            "heldout_identity_lifecycle_checks": heldout_identity_checks,
            "heldout_training_leakage_detected": False,
            "scientific_assessment_performed": False,
        }
        raw["canonical_sha256"] = contract.canonical_sha256(raw)
        return raw
    finally:
        source.close()
        body.close()
        _close(sim)


def validate_only() -> dict[str, Any]:
    verified = contract.verify_target(require_result_root_absent=True)
    target = json.loads(contract.TARGET.read_text(encoding="utf-8"))
    units = contract.task_units()
    if contract.canonical_sha256(units) != target["task_contract"]["task_units_sha256"]:
        raise RuntimeError("task unit schedule drift")
    if len(units) != 16 or len({int(unit["task_seed"]) for unit in units}) != 16:
        raise RuntimeError("task namespace cardinality drift")
    keys = [key for unit in units for key in unit["readout_keys"]]
    if len(keys) != contract.READOUT_STEP_BUDGET or len(set(keys)) != len(keys):
        raise RuntimeError("readout key budget/collision drift")
    for task in ("E", "F"):
        cfg = contract.task_config(1, task)
        if cfg.subject_vm.founder_initialization.enabled:
            raise RuntimeError("formal task must not rerun founder genesis")
        if not cfg.subject_vm.structured_operation_field_readout.enabled:
            raise RuntimeError("formal task requires typed field owner")
        if cfg.subject_vm.feedback_plasticity.eligibility_source_schema != "sampled-policy-decision-v1":
            raise RuntimeError("formal task is not consuming field policy eligibility")
    return {
        **verified,
        "unit_schedule_sha256": target["task_contract"]["task_units_sha256"],
        "readout_keys": len(keys),
        "fresh_task_simulations_constructed": 0,
        "Simulation_step_calls": 0,
        "H128_executed": False,
    }


def _clean_head() -> str:
    if subprocess.run(["git", "diff", "--quiet"], cwd=contract.PROJECT).returncode:
        raise RuntimeError("runner requires clean unstaged tracked worktree")
    if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=contract.PROJECT).returncode:
        raise RuntimeError("runner requires clean index")
    untracked = subprocess.check_output(
        ["git", "ls-files", "--others", "--exclude-standard"],
        cwd=contract.PROJECT,
        text=True,
    ).strip()
    if untracked:
        raise RuntimeError("runner requires no untracked repository files")
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=contract.PROJECT, text=True
    ).strip()


def run(max_workers: int) -> int:
    if max_workers != contract.MAX_WORKERS:
        raise RuntimeError(f"prereg fixes --max-workers {contract.MAX_WORKERS}")
    validation = validate_only()
    head = _clean_head()
    if contract.RESULT_ROOT.exists():
        raise RuntimeError(f"single-use result root consumed: {contract.RESULT_ROOT}")
    contract.RESULT_ROOT.mkdir(parents=True, exist_ok=False)
    atomic_json(
        contract.RESULT_ROOT / "INVOCATION.json",
        {
            "schema": "se-cognition-structured-field-conditional-ef-invocation-v1",
            "git_head": head,
            "target_sha256": contract.file_sha256(contract.TARGET),
            "target_canonical_sha256": validation["canonical_sha256"],
            "max_workers": contract.MAX_WORKERS,
            "single_use_namespace_consumed_on_root_creation": True,
            "resume_retry_replacement_forbidden": True,
            "scientific_assessment_performed": False,
        },
    )
    finals: list[dict[str, Any]] = []
    failures: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=contract.MAX_WORKERS) as pool:
        futures = {
            pool.submit(execute_unit, unit, str(contract.RESULT_ROOT)): unit
            for unit in contract.task_units()
        }
        for future in as_completed(futures):
            unit = futures[future]
            stem = f"{unit['task']}_{unit['source_ordinal']:03d}_{unit['task_seed']}"
            try:
                raw = future.result()
                path = contract.RESULT_ROOT / "raw" / f"{stem}.json"
                atomic_json(path, raw)
                finals.append(
                    {
                        "source_ordinal": int(unit["source_ordinal"]),
                        "task": str(unit["task"]),
                        "task_seed": int(unit["task_seed"]),
                        "path": str(path),
                        "sha256": contract.file_sha256(path),
                        "logical_task_step_calls": int(raw["logical_task_step_calls"]),
                    }
                )
            except BaseException as exc:
                failures.append(
                    {
                        "source_ordinal": int(unit["source_ordinal"]),
                        "task": str(unit["task"]),
                        "task_seed": int(unit["task_seed"]),
                        "error_type": type(exc).__name__,
                        "error": str(exc),
                    }
                )
    finals.sort(key=lambda item: (item["source_ordinal"], item["task"]))
    failures.sort(key=lambda item: (item["source_ordinal"], item["task"]))
    if failures or len(finals) != 16:
        atomic_json(
            contract.RESULT_ROOT / "EXECUTION_INVALID.json",
            {
                "status": "EXECUTION_INVALID_NO_RERUN",
                "final_raw_count": len(finals),
                "invalid_units": failures,
                "result_root_consumed": True,
                "resume_retry_replacement_forbidden": True,
            },
        )
        return 2
    total = sum(int(item["logical_task_step_calls"]) for item in finals)
    if total != contract.TOTAL_STEP_BUDGET:
        atomic_json(
            contract.RESULT_ROOT / "EXECUTION_INVALID.json",
            {
                "status": "EXECUTION_INVALID_NO_RERUN",
                "reason": "step budget drift",
                "observed": total,
                "expected": contract.TOTAL_STEP_BUDGET,
            },
        )
        return 2
    panel: dict[str, Any] = {
        "schema": contract.PANEL_SCHEMA,
        "status": "FINAL_RAW_PANEL_COMPLETE_UNASSESSED",
        "git_head": head,
        "target_canonical_sha256": validation["canonical_sha256"],
        "target_file_sha256": contract.file_sha256(contract.TARGET),
        "unit_count": 16,
        "E_unit_count": 8,
        "F_unit_count": 8,
        "logical_task_step_calls": total,
        "finals": finals,
        "scientific_assessment_performed": False,
        "result_root_consumed": True,
        "resume_retry_replacement_forbidden": True,
    }
    panel["canonical_sha256"] = contract.canonical_sha256(panel)
    atomic_json(contract.RESULT_ROOT / "raw_panel.json", panel)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-workers", type=int, default=contract.MAX_WORKERS)
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()
    if args.validate_only:
        print(json.dumps(validate_only(), ensure_ascii=False, indent=2))
        return 0
    return run(int(args.max_workers))


if __name__ == "__main__":
    raise SystemExit(main())
