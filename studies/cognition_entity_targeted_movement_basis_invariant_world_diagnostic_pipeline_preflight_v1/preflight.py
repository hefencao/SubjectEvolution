from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import sys
import tempfile
import zipfile
from dataclasses import asdict, fields, is_dataclass, replace
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
F422 = PROJECT / "studies/cognition_entity_targeted_movement_target_reference_binding_currentness_diagnostic_v1"
CORE = PROJECT / "studies/heredity_joint_reproduction_descendant_ancestry_fitness_v2"
sys.path[:0] = [str(PROJECT / "src"), str(F422), str(CORE), str(STUDY)]

import run_panel as F422_RUN
from recorder import TargetReferenceBindingCurrentnessAccumulator, record_target_reference_binding_currentness
import runner_core as RC
from repaired_bearing_cut import bearing_expression_cut
from se.cfg import validate_config
from se.experiments.catalytic_feedback_network_incubation_f1 import Parameters, _subject_vm_config
from se.experiments.subject_vm_feedback_mixing_standing_variation import prime_role_free_mixing_standing_variation
from se.intents import ActionIntentBatch
from se.policy import Action
from se.runtime.sim import Simulation
import se.runtime.entity_targeted_movement as movement_module
from se.subject_vm import SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA, SubjectVMRuntime, validate_subject_vm_config
from se.subject_vm.activation import execute_activation
from se.subject_vm.ports import subject_vm_input_port_names
from se.subject_vm.profiles import unified_subject_vm_capability_config

SCHEMA = "se-cognition-entity-targeted-movement-basis-invariant-world-diagnostic-pipeline-preflight-v1"
MECHANICAL_SEED = 5860001
WORLD_STEPS = 2
STANDING_GENERATIONS = 3
SLOTS = (1, 2, 3, 4)
HORIZON = 8
SAMPLE_LIMIT = 24
OLD_CUT_PATH = PROJECT / "studies/cognition_entity_targeted_movement_common_prehistory_causal_panel_v1/cut.py"
SOURCE_PATHS = (
    "src/se/intents.py",
    "src/se/runtime/entity_targeted_movement.py",
    "src/se/runtime/sim.py",
    "src/se/subject_vm/profiles.py",
    "src/se/subject_vm/lifecycle.py",
    "src/se/subject_vm/activation.py",
    "src/se/experiments/subject_vm_feedback_mixing_standing_variation.py",
    "studies/cognition_entity_targeted_movement_target_reference_binding_currentness_diagnostic_v1/recorder.py",
    "studies/cognition_entity_targeted_movement_common_prehistory_causal_panel_v1/cut.py",
    "studies/cognition_subject_vm_trace_basis_invariant_transfer_assay_preflight_v1/preflight.py",
    "docs/迭代/v0.585_current-observed_entity_targeted_move_social_basis_invariant_world_diagnostic_design_source-first审查.md",
    "studies/cognition_entity_targeted_movement_basis_invariant_world_diagnostic_pipeline_preflight_v1/repaired_bearing_cut.py",
    "studies/cognition_entity_targeted_movement_basis_invariant_world_diagnostic_pipeline_preflight_v1/preflight.py",
)


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def close(sim: Simulation) -> None:
    sim.metrics.close()
    sim.evolution_progress.close()
    sim.knowledge.close()


def _topology_profile(profile: str):
    base = _subject_vm_config(Parameters(), plasticity_enabled=True, mutation_profile=profile)
    return replace(
        base.topology_evolution,
        node_input_address_mutation_schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,
        node_input_disable_probability=0.0,
        node_input_presence_probability=0.65,
    ), base.node_local_mutation_linkage


def subject_vm_profile(profile: str):
    topology, linkage = _topology_profile(profile)
    cfg = replace(
        unified_subject_vm_capability_config(),
        topology_evolution=topology,
        node_local_mutation_linkage=linkage,
    )
    validate_subject_vm_config(cfg)
    return cfg


def world_config(seed: int, ticks: int):
    base = F422_RUN.build_config(seed, ticks=ticks)
    cfg = replace(base, subject_vm=subject_vm_profile("ecological"))
    validate_config(cfg)
    return base, cfg


def _flatten(value: Any, prefix: str = "") -> dict[str, str]:
    if is_dataclass(value):
        out: dict[str, str] = {}
        for item in fields(value):
            child = getattr(value, item.name)
            key = f"{prefix}.{item.name}" if prefix else item.name
            out.update(_flatten(child, key))
        return out
    return {prefix: repr(value)}


def config_contract() -> dict[str, Any]:
    base, current = world_config(MECHANICAL_SEED, WORLD_STEPS)
    old = _flatten(base)
    new = _flatten(current)
    diff = {key: [old.get(key), new.get(key)] for key in sorted(set(old) | set(new)) if old.get(key) != new.get(key)}
    outside = [key for key in diff if not key.startswith("subject_vm.")]
    names = subject_vm_input_port_names(current.subject_vm.activation)
    if len(names) != 462 or int(current.subject_vm.trace.token_width) != 24:
        raise RuntimeError("current unified ABI drift")
    if outside:
        raise RuntimeError(f"non-SubjectVM config drift: {outside}")
    if len(diff) != 35:
        raise RuntimeError(f"fresh422→current minimal diff drift: {len(diff)}")
    return {
        "input_width": len(names),
        "trace_width": int(current.subject_vm.trace.token_width),
        "full_config_diff_count": len(diff),
        "outside_subject_vm_diff_count": len(outside),
        "standing_owner_probability": float(subject_vm_profile("standing").topology_evolution.mutation_probability),
        "ecological_owner_probability": float(current.subject_vm.topology_evolution.mutation_probability),
        "input_address_schema": str(current.subject_vm.topology_evolution.node_input_address_mutation_schema),
        "input_presence_probability": float(current.subject_vm.topology_evolution.node_input_presence_probability),
        "topology_physical_cost_enabled": bool(current.subject_vm.topology_evolution.physical_cost.enabled),
        "nglk_enabled": bool(current.subject_vm.node_local_mutation_linkage.enabled),
    }


def _load_old_cut():
    spec = importlib.util.spec_from_file_location("v0586_historical_bearing_cut", OLD_CUT_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load historical bearing cut")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _intent(target_none: bool) -> ActionIntentBatch:
    return ActionIntentBatch(
        intent_id=np.asarray([1], dtype=np.uint64),
        carrier_index=np.asarray([0], dtype=np.int32),
        carrier_id=np.asarray([101], dtype=np.uint64),
        action=np.asarray([int(Action.MOVE_SOCIAL)], dtype=np.int16),
        target_index=np.asarray([-1], dtype=np.int32),
        direction_x=np.asarray([0.0], dtype=np.float32),
        direction_y=np.asarray([0.0], dtype=np.float32),
        sampled_probability=np.asarray([1.0], dtype=np.float32),
        submit_tick=0,
        target_entity_id=None if target_none else np.asarray([202], dtype=np.uint64),
    )


def _exercise_cut(module: Any, *, target_none: bool) -> dict[str, Any]:
    original = movement_module.mediate_current_observed_entity_targeted_move_social

    def fake(**kwargs):
        ordinary = kwargs["intents"]
        mediated = replace(ordinary, direction_x=np.asarray([1.0], np.float32), direction_y=np.asarray([0.0], np.float32))
        plan = SimpleNamespace(
            applied=np.asarray([True]), requested=np.asarray([True]), current_observed=np.asarray([True]), valid_target=np.asarray([True])
        )
        return mediated, SimpleNamespace(ok=True), plan

    movement_module.mediate_current_observed_entity_targeted_move_social = fake
    try:
        with module.bearing_expression_cut() as audit:
            mediated, resolutions, plan = movement_module.mediate_current_observed_entity_targeted_move_social(intents=_intent(target_none))
        return {
            "audit": audit.payload(),
            "direction_x": np.asarray(mediated.direction_x).tolist(),
            "direction_y": np.asarray(mediated.direction_y).tolist(),
            "resolution_ok": bool(resolutions.ok),
            "plan": {
                "applied": np.asarray(plan.applied).tolist(),
                "requested": np.asarray(plan.requested).tolist(),
                "current_observed": np.asarray(plan.current_observed).tolist(),
                "valid_target": np.asarray(plan.valid_target).tolist(),
            },
        }
    finally:
        movement_module.mediate_current_observed_entity_targeted_move_social = original


def observer_contract() -> dict[str, Any]:
    old = _load_old_cut()
    import repaired_bearing_cut as repaired

    old_present = _exercise_cut(old, target_none=False)
    new_present = _exercise_cut(repaired, target_none=False)
    if old_present != new_present:
        raise RuntimeError("repaired bearing cut is not exact on present target sidecar")
    old_none_failed = False
    try:
        _exercise_cut(old, target_none=True)
    except TypeError:
        old_none_failed = True
    if not old_none_failed:
        raise RuntimeError("historical optional-target failure was not reproduced")
    new_none = _exercise_cut(repaired, target_none=True)
    changed = new_none["audit"]["changed_records"]
    if len(changed) != 1 or int(changed[0]["target_entity_id"]) != 0:
        raise RuntimeError("repaired absent-target logging drift")
    if new_none["direction_x"] != [0.0] or new_none["audit"]["restored_direction_rows"] != 1:
        raise RuntimeError("repaired bearing restore drift")
    return {
        "present_target_exact_old_cut_parity": True,
        "historical_none_target_failure_reproduced": True,
        "repaired_none_target_succeeds": True,
        "repaired_none_target_changed_record_target_zero": True,
        "production_mediator_modified": False,
    }


def prime_standing(sim: Simulation, rows: np.ndarray, *, seed: int) -> dict[str, Any]:
    rows = np.asarray(rows, dtype=np.int32)
    count = int(rows.size)
    parent = np.arange(count, dtype=np.int32)
    child = np.arange(count, count * 2, dtype=np.int32)
    entity_ids = np.zeros(count * 2, dtype=np.uint64)
    subject_ids = np.zeros(count * 2, dtype=np.uint64)
    entity_ids[parent] = sim.entities.entity_id[rows]
    subject_ids[parent] = sim.entities.primary_subject_id[rows]
    runtime = SubjectVMRuntime.initialize(
        subject_vm_profile("standing"), entity_capacity=count * 2, active_rows=parent, entity_ids=entity_ids, subject_ids=subject_ids
    )
    bootstrap = prime_role_free_mixing_standing_variation(runtime, parent, seed=seed)
    generation_deltas: list[dict[str, int]] = []
    for generation in range(1, STANDING_GENERATIONS + 1):
        base = np.uint64(int(seed) * 1_000_000 + generation * 100_000)
        entity_ids[child] = base + np.arange(1, count + 1, dtype=np.uint64)
        subject_ids[child] = base + np.uint64(50_000) + np.arange(1, count + 1, dtype=np.uint64)
        before = asdict(runtime.topology_evolution_accounting)
        runtime.inherit_births(parent, child, entity_ids, subject_ids)
        after = asdict(runtime.topology_evolution_accounting)
        generation_deltas.append({key: int(after[key]) - int(before[key]) for key in before if isinstance(before[key], int)})
        storage = runtime.storage
        assert storage is not None
        owner_e = storage.owner_entity_id.copy()
        owner_s = storage.owner_subject_id.copy()
        runtime.release_deaths(parent, owner_e, owner_s)
        entity_ids[parent] = 0
        subject_ids[parent] = 0
        parent, child = child, parent
    source = runtime.storage
    destination = sim.subject_vm.storage
    assert source is not None and destination is not None
    if tuple(source.structural_array_names()) != tuple(destination.structural_array_names()):
        raise RuntimeError("standing/ecological structural ABI drift")
    for name in destination.structural_array_names():
        getattr(destination, name)[rows] = getattr(source, name)[parent]
    destination.validate_internal()
    dynamic_zero = bool(
        np.all(destination.node_state[rows] == 0.0)
        and np.all(destination.node_learned_bias_delta[rows] == 0.0)
        and np.all(destination.edge_learned_forward_gate_delta[rows] == 0.0)
    )
    if not dynamic_zero:
        raise RuntimeError("standing copy contaminated physical dynamic state")
    return {
        "bootstrap_schema": str(bootstrap["schema"]),
        "generations": STANDING_GENERATIONS,
        "topology_accounting": {k: int(v) if isinstance(v, int) else v for k, v in asdict(runtime.topology_evolution_accounting).items()},
        "generation_deltas": generation_deltas,
        "structural_array_count": len(destination.structural_array_names()),
        "dynamic_state_zero_after_copy": True,
    }


def _sample_rows(sim: Simulation, seed: int, limit: int = SAMPLE_LIMIT) -> np.ndarray:
    alive = np.flatnonzero(sim.entities.alive).astype(np.int32)
    ids = np.asarray(sim.entities.entity_id[alive], dtype=np.uint64)
    order = sorted(range(alive.size), key=lambda i: hashlib.sha256(f"{seed}|{int(ids[i])}".encode()).digest())
    return alive[np.asarray(order[: min(limit, len(order))], dtype=np.int32)]


def snapshot_arrays(sim: Simulation, rows: np.ndarray) -> dict[str, np.ndarray]:
    storage = sim.subject_vm.storage
    assert storage is not None
    out = {name: np.asarray(getattr(storage, name)[rows]).copy() for name in storage.structural_array_names()}
    out["__owner_entity_id"] = storage.owner_entity_id[rows].copy()
    out["__owner_subject_id"] = storage.owner_subject_id[rows].copy()
    return out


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
    runtime = SubjectVMRuntime.initialize(
        subject_vm_profile("ecological"), entity_capacity=1, active_rows=np.asarray([0], np.int32), entity_ids=entity, subject_ids=subject
    )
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


def _trajectory(arrays: dict[str, np.ndarray], index: int, slot: int | None) -> np.ndarray:
    runtime = _restore_one(arrays, index)
    storage = runtime.storage
    assert storage is not None
    names = subject_vm_input_port_names(storage.cfg.activation)
    trace = []
    for tick in range(HORIZON):
        values = np.zeros((1, len(names)), dtype=np.float32)
        if tick == 0 and slot is not None:
            values[0, _input_port(slot)] = 1.0
        result = execute_activation(
            storage, rows=np.asarray([0], np.int32), input_values=values, tick=tick, output_width=8, enable_learning_writes=False
        )
        if result.thought_tokens is None:
            raise RuntimeError("basis-invariant sidecar lost trace surface")
        trace.append(np.asarray(result.thought_tokens.tokens[0], dtype=np.float64))
    return np.stack(trace)


def causal_carrier(arrays: dict[str, np.ndarray], index: int) -> np.ndarray:
    control = _trajectory(arrays, index, None)
    return np.stack([(_trajectory(arrays, index, slot) - control).reshape(-1) for slot in SLOTS])


def _semantic_exact(a: Any, b: Any, label: str) -> int:
    report = RC.semantic_leaf_exact_report(a, b)
    if report.get("passed") is not True:
        raise RuntimeError(f"{label} drift: {report}")
    return int(report.get("semantic_leaf_count", 0))


def world_pipeline() -> dict[str, Any]:
    _, cfg = world_config(MECHANICAL_SEED, WORLD_STEPS)
    with tempfile.TemporaryDirectory(prefix="se-v0586-world-pipeline-") as td:
        root = Path(td)
        source = Simulation(cfg, root / "source", backend="cpu")
        RC.assert_builtin_resolver(source)
        initial = np.flatnonzero(source.entities.alive).astype(np.int32)
        standing = prime_standing(source, initial, seed=MECHANICAL_SEED)
        checkpoint = root / "standing.sechk"
        source.save_full_checkpoint(checkpoint)
        close(source)

        observed = Simulation.from_checkpoint(checkpoint, root / "observed", backend="cpu", until_tick=WORLD_STEPS)
        control = Simulation.from_checkpoint(checkpoint, root / "control", backend="cpu", until_tick=WORLD_STEPS)
        rec = TargetReferenceBindingCurrentnessAccumulator()
        try:
            pre_leaf_count = _semantic_exact(observed._full_checkpoint_state(), control._full_checkpoint_state(), "prestate")
            step_reports = []
            for tick in range(WORLD_STEPS):
                with record_target_reference_binding_currentness(rec):
                    with bearing_expression_cut() as observed_cut:
                        observed.step()
                with bearing_expression_cut() as control_cut:
                    control.step()
                if observed_cut.payload() != control_cut.payload():
                    raise RuntimeError("paired bearing audit drift")
                state_count = _semantic_exact(observed._full_checkpoint_state(), control._full_checkpoint_state(), "world state")
                _semantic_exact(observed.last_intents, control.last_intents, "intents")
                _semantic_exact(observed.last_resolutions, control.last_resolutions, "resolutions")
                _semantic_exact(observed.subject_vm.last_emitted_action_candidates, control.subject_vm.last_emitted_action_candidates, "candidates")
                _semantic_exact(observed.subject_vm.last_emitted_cognition_operation, control.subject_vm.last_emitted_cognition_operation, "operations")
                step_reports.append({"tick": tick, "state_semantic_leaf_count": state_count, "bearing_audit_exact": True})
            payload = rec.payload()
            if any(int(v) != 0 for v in payload["alignment"].values()):
                raise RuntimeError(f"target-reference recorder alignment drift: {payload['alignment']}")

            before_sidecar = observed._full_checkpoint_state()
            selected = _sample_rows(observed, MECHANICAL_SEED)
            selected_reversed = _sample_rows(observed, MECHANICAL_SEED)
            if not np.array_equal(selected, selected_reversed):
                raise RuntimeError("result-blind sample selection drift")
            arrays = snapshot_arrays(observed, selected)
            blob1 = deterministic_npz_bytes(arrays)
            blob2 = deterministic_npz_bytes(arrays)
            if blob1 != blob2:
                raise RuntimeError("endpoint snapshot bytes are not deterministic")
            decoded = load_npz(blob1)
            for name in arrays:
                if not np.array_equal(arrays[name], decoded[name]):
                    raise RuntimeError(f"snapshot roundtrip drift: {name}")
            ranks = [int(np.linalg.matrix_rank(causal_carrier(decoded, i), tol=1e-10)) for i in range(len(selected))]
            after_sidecar = observed._full_checkpoint_state()
            sidecar_leaf_count = _semantic_exact(before_sidecar, after_sidecar, "offline sidecar world neutrality")
            rank_distribution = {str(rank): ranks.count(rank) for rank in sorted(set(ranks))}
            return {
                "mechanical_simulation_instances": 3,
                "mechanical_world_step_calls": WORLD_STEPS * 2,
                "standing": standing,
                "paired_prestate_exact": True,
                "prestate_semantic_leaf_count": pre_leaf_count,
                "paired_world_state_exact_every_step": True,
                "step_reports": step_reports,
                "recorder_alignment": payload["alignment"],
                "final_alive_count": int(np.count_nonzero(observed.entities.alive)),
                "selected_endpoint_count": int(len(selected)),
                "selected_entity_ids": [int(v) for v in observed.entities.entity_id[selected].tolist()],
                "selection_rule": "sha256(mechanical_seed|stable_entity_id), first24; all if fewer",
                "snapshot_byte_exact_repeat": True,
                "snapshot_sha256": hashlib.sha256(blob1).hexdigest(),
                "snapshot_bytes": len(blob1),
                "snapshot_field_count": len(arrays),
                "snapshot_roundtrip_exact": True,
                "basis_invariant_carrier_shape": [4, HORIZON * 24],
                "basis_invariant_rank_distribution_non_scientific": rank_distribution,
                "basis_invariant_positive_endpoints_non_scientific": sum(rank >= 1 for rank in ranks),
                "offline_sidecar_world_state_exact": True,
                "offline_sidecar_state_semantic_leaf_count": sidecar_leaf_count,
            }
        finally:
            close(observed)
            close(control)


def build_preflight() -> dict[str, Any]:
    unsigned = {
        "schema": SCHEMA,
        "evidence_class": "MECHANICAL_CURRENT_UNIFIED_WORLD_DIAGNOSTIC_PIPELINE_PREFLIGHT",
        "status": "PASS",
        "mechanical_seed": MECHANICAL_SEED,
        "fresh_scientific_runs": 0,
        "fresh_scientific_world_steps": 0,
        "shared_runtime_or_config_change": False,
        "future_fresh_family_selected": False,
        "config_contract": config_contract(),
        "observer_contract": observer_contract(),
        "world_pipeline": world_pipeline(),
        "functional_result_used_as_gate": False,
        "selection_qualification": False,
        "V7_authorized": False,
        "source_identity": [{"path": path, "sha256": file_sha256(PROJECT / path)} for path in SOURCE_PATHS],
        "classification": "CURRENT_UNIFIED_STANDING_ECOLOGICAL_WORLD_ENTRY_RECORDER_BEARING_OBSERVER_AND_BASIS_INVARIANT_SIDECAR_MECHANICALLY_QUALIFIED_FRESH_PREREGISTRATION_REVIEW_NEXT",
        "next_p0": "REVIEW_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_BASIS_INVARIANT_WORLD_DIAGNOSTIC_PREREGISTRATION_SOURCE_FIRST",
        "claim_boundary": "Nonfresh mechanical qualification only. The actual rank distribution is not scientific evidence and is not a gate. This preflight does not select a fresh family, measure natural prevalence, modify the production mediator, claim movement/contact/fitness benefit, or authorize Selection/V7.",
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def main() -> None:
    value = build_preflight()
    (STUDY / "preflight.json").write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "canonical_sha256": value["canonical_sha256"],
        "selected_endpoint_count": value["world_pipeline"]["selected_endpoint_count"],
        "rank_distribution_non_scientific": value["world_pipeline"]["basis_invariant_rank_distribution_non_scientific"],
        "classification": value["classification"],
    }))


if __name__ == "__main__":
    main()
