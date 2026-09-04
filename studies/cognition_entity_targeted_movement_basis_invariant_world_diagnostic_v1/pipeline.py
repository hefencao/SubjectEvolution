from __future__ import annotations

import hashlib
import io
import sys
import zipfile
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
CORE = PROJECT / "studies/heredity_joint_reproduction_descendant_ancestry_fitness_v2"
sys.path[:0] = [str(PROJECT / "src"), str(CORE)]

import runner_core as RC
from se.cfg import validate_config
from se.experiments.catalytic_feedback_network_incubation_f1 import Parameters, _subject_vm_config
from se.experiments.subject_vm_feedback_mixing_standing_variation import prime_role_free_mixing_standing_variation
from se.runtime.sim import Simulation
from se.subject_vm import SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA, SubjectVMRuntime, validate_subject_vm_config
from se.subject_vm.activation import execute_activation
from se.subject_vm.ports import subject_vm_input_port_names
from se.subject_vm.profiles import unified_subject_vm_capability_config

TRANSACTION_SCHEMA = "local-reciprocal-joint-birth-v1"
ENABLED_NATAL_SCHEMA = "inherited-energy-costed-isotropic-natal-dispersal-v1"
NATAL_MAX_DISTANCE = 4.0
NATAL_ENERGY_PER_DISTANCE = 0.01 / 0.35
ENABLED_MOVEMENT_SCHEMA = "current-observed-entity-targeted-move-social-v1"
STANDING_GENERATIONS = 3
STANDING_ENTITY_BASE = 426400001
STANDING_SUBJECT_BASE = 426500001
LINEAGES_PER_SOURCE = 24
SLOTS = (1, 2, 3, 4)
HORIZON = 8
SAMPLE_LIMIT = 24


def _topology_profile(profile: str):
    base = _subject_vm_config(Parameters(), plasticity_enabled=True, mutation_profile=profile)
    topology = replace(
        base.topology_evolution,
        node_input_address_mutation_schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,
        node_input_disable_probability=0.0,
        node_input_presence_probability=0.65,
    )
    return topology, base.node_local_mutation_linkage


def subject_vm_profile(profile: str):
    topology, linkage = _topology_profile(profile)
    cfg = replace(unified_subject_vm_capability_config(), topology_evolution=topology, node_local_mutation_linkage=linkage)
    validate_subject_vm_config(cfg)
    return cfg


def world_config(seed: int, ticks: int):
    base = RC.build_config(seed, ticks=ticks, transaction_schema=TRANSACTION_SCHEMA)
    cfg = replace(
        base,
        entities=replace(
            base.entities,
            natal_dispersal_schema=ENABLED_NATAL_SCHEMA,
            natal_dispersal_max_distance=NATAL_MAX_DISTANCE,
            natal_dispersal_energy_per_distance=NATAL_ENERGY_PER_DISTANCE,
        ),
        policy=replace(base.policy, subject_entity_targeted_movement_mediation_schema=ENABLED_MOVEMENT_SCHEMA),
        subject_vm=subject_vm_profile("ecological"),
    )
    validate_config(cfg)
    return cfg


def standing_identity(source_index: int, generation: int, row: int) -> tuple[int, int]:
    if not 0 <= source_index < 32 or not 1 <= generation <= 3 or not 0 <= row < 24:
        raise ValueError("standing identity coordinate outside frozen range")
    offset = source_index * 72 + (generation - 1) * 24 + row
    return STANDING_ENTITY_BASE + offset, STANDING_SUBJECT_BASE + offset


def prime_standing(sim: Simulation, rows: np.ndarray, *, seed: int, source_index: int) -> dict[str, Any]:
    rows = np.asarray(rows, dtype=np.int32)
    count = int(rows.size)
    if count != LINEAGES_PER_SOURCE:
        raise RuntimeError(f"standing founder count drift: {count}")
    parent = np.arange(count, dtype=np.int32)
    child = np.arange(count, count * 2, dtype=np.int32)
    entity_ids = np.zeros(count * 2, dtype=np.uint64)
    subject_ids = np.zeros(count * 2, dtype=np.uint64)
    entity_ids[parent] = sim.entities.entity_id[rows]
    subject_ids[parent] = sim.entities.primary_subject_id[rows]
    runtime = SubjectVMRuntime.initialize(subject_vm_profile("standing"), entity_capacity=count * 2, active_rows=parent, entity_ids=entity_ids, subject_ids=subject_ids)
    bootstrap = prime_role_free_mixing_standing_variation(runtime, parent, seed=seed)
    generations = []
    for generation in range(1, STANDING_GENERATIONS + 1):
        for local_row, child_row in enumerate(child.tolist()):
            entity, subject = standing_identity(source_index, generation, local_row)
            entity_ids[child_row] = np.uint64(entity)
            subject_ids[child_row] = np.uint64(subject)
        before = asdict(runtime.topology_evolution_accounting)
        runtime.inherit_births(parent, child, entity_ids, subject_ids)
        after = asdict(runtime.topology_evolution_accounting)
        generations.append({
            "generation": generation,
            "topology_delta": {key: int(after[key]) - int(before[key]) for key in before if isinstance(before[key], int)},
        })
        storage = runtime.storage
        assert storage is not None
        runtime.release_deaths(parent, storage.owner_entity_id.copy(), storage.owner_subject_id.copy())
        entity_ids[parent] = 0
        subject_ids[parent] = 0
        parent, child = child, parent
    source = runtime.storage
    destination = sim.subject_vm.storage
    assert source is not None and destination is not None
    if tuple(source.structural_array_names()) != tuple(destination.structural_array_names()):
        raise RuntimeError("standing/ecological structural surface drift")
    for name in destination.structural_array_names():
        getattr(destination, name)[rows] = getattr(source, name)[parent]
    destination.validate_internal()
    dynamic_zero = bool(
        np.all(destination.node_state[rows] == 0.0)
        and np.all(destination.node_learned_bias_delta[rows] == 0.0)
        and np.all(destination.edge_learned_forward_gate_delta[rows] == 0.0)
    )
    if not dynamic_zero:
        raise RuntimeError("standing structural copy contaminated world dynamic state")
    return {
        "bootstrap_schema": str(bootstrap["schema"]),
        "generations": generations,
        "topology_accounting": {k: int(v) if isinstance(v, int) else v for k, v in asdict(runtime.topology_evolution_accounting).items()},
        "dynamic_state_zero_after_copy": True,
    }


def sample_rows(sim: Simulation, seed: int) -> np.ndarray:
    alive = np.flatnonzero(sim.entities.alive).astype(np.int32)
    ids = np.asarray(sim.entities.entity_id[alive], dtype=np.uint64)
    order = sorted(range(alive.size), key=lambda index: hashlib.sha256(f"{seed}|{int(ids[index])}".encode()).digest())
    return alive[np.asarray(order[: min(SAMPLE_LIMIT, len(order))], dtype=np.int32)]


def snapshot_arrays(sim: Simulation, rows: np.ndarray) -> dict[str, np.ndarray]:
    storage = sim.subject_vm.storage
    assert storage is not None
    arrays = {name: np.asarray(getattr(storage, name)[rows]).copy() for name in storage.structural_array_names()}
    arrays["__owner_entity_id"] = storage.owner_entity_id[rows].copy()
    arrays["__owner_subject_id"] = storage.owner_subject_id[rows].copy()
    return arrays


def deterministic_npz_bytes(arrays: dict[str, np.ndarray]) -> bytes:
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in sorted(arrays):
            buffer = io.BytesIO()
            np.lib.format.write_array(buffer, np.asarray(arrays[name]), allow_pickle=False)
            info = zipfile.ZipInfo(f"{name}.npy", (1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o600 << 16
            archive.writestr(info, buffer.getvalue(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return output.getvalue()


def load_npz(blob: bytes) -> dict[str, np.ndarray]:
    with np.load(io.BytesIO(blob), allow_pickle=False) as archive:
        return {name: np.asarray(archive[name]).copy() for name in archive.files}


def _restore_one(arrays: dict[str, np.ndarray], index: int) -> SubjectVMRuntime:
    entity = np.asarray(arrays["__owner_entity_id"][index : index + 1], dtype=np.uint64)
    subject = np.asarray(arrays["__owner_subject_id"][index : index + 1], dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(subject_vm_profile("ecological"), entity_capacity=1, active_rows=np.asarray([0], np.int32), entity_ids=entity, subject_ids=subject)
    storage = runtime.storage
    assert storage is not None
    expected = set(storage.structural_array_names())
    actual = set(arrays) - {"__owner_entity_id", "__owner_subject_id"}
    if actual != expected:
        raise RuntimeError("snapshot structural surface drift")
    for name in storage.structural_array_names():
        getattr(storage, name)[0:1] = np.asarray(arrays[name][index : index + 1], dtype=getattr(storage, name).dtype)
    storage.validate_internal()
    return runtime


def _input_port(slot: int) -> int:
    return int(subject_vm_input_port_names(subject_vm_profile("ecological").activation).index(f"entity-reference-{slot}-observed-current"))


def trajectory(arrays: dict[str, np.ndarray], index: int, slot: int | None) -> np.ndarray:
    runtime = _restore_one(arrays, index)
    storage = runtime.storage
    assert storage is not None
    names = subject_vm_input_port_names(storage.cfg.activation)
    trace = []
    for tick in range(HORIZON):
        values = np.zeros((1, len(names)), dtype=np.float32)
        if tick == 0 and slot is not None:
            values[0, _input_port(slot)] = 1.0
        result = execute_activation(storage, rows=np.asarray([0], np.int32), input_values=values, tick=tick, output_width=8, enable_learning_writes=False)
        if result.thought_tokens is None:
            raise RuntimeError("missing full trace token surface")
        trace.append(np.asarray(result.thought_tokens.tokens[0], dtype=np.float64))
    return np.stack(trace)


def causal_carrier(arrays: dict[str, np.ndarray], index: int) -> np.ndarray:
    control = trajectory(arrays, index, None)
    return np.stack([(trajectory(arrays, index, slot) - control).reshape(-1) for slot in SLOTS])


def close(sim: Simulation) -> None:
    sim.metrics.close(); sim.evolution_progress.close(); sim.knowledge.close()
