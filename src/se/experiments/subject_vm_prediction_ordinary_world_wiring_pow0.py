"""PRED-OW0: ordinary-world wiring of the existing prediction lifecycle.

This bounded development assay tests the production seam only:
final ordinary canonical Action -> existing prediction commitment -> ordinary
ObjectiveEvent settlement -> existing Action-conditioned binding write.
It adds no selector, value/Q owner, feasibility rule, reward, planner, or topology.
"""
from __future__ import annotations

from dataclasses import asdict, replace
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..cfg import load_config, validate_config
from ..policy import Action
from ..runtime.sim import Simulation
from ..subject_vm import (
    ACTIVATION_PHASE_MASK,
    OBJECTIVE_EVENT_DELTA_NAMES,
    OP_LINEAR,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_PREDICTION_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE2_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMPredictionConfig,
    SubjectVMRegionConfig,
)
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "PRED-OW0"
TARGET_SCHEMA = "se-subject-vm-pred-ow0-target-v1"
RECORD_SCHEMA = "se-subject-vm-pred-ow0-record-v1"
REPORT_SCHEMA = "se-subject-vm-pred-ow0-development-report-v1"
DEVELOPMENT_SEEDS = (69801, 69802, 69803, 69804)
DIAGNOSTIC_SEED_FAMILY = "697xx"
BASE_CONFIG = Path("configs/mvp_short_subject_vm_stage1_smoke.json")
ENTITY_COUNT = 512
PREDICTION_FACT_PORT = 0  # ordinary objective energy delta; non-value fixture only
RESOURCE0_FACT_PORT = len(OBJECTIVE_EVENT_DELTA_NAMES)
ACTION_COUNT = len(Action)


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _record_sha(payload: dict[str, Any]) -> str:
    return _canonical_sha256(payload)


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=3, edge_capacity=3, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _subject_vm_cfg(*, action_binding_write_enabled: bool) -> SubjectVMConfig:
    return SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE2_SCHEMA,
        node_state_width=3,
        regions=_regions(),
        activation=SubjectVMActivationConfig(
            schema=SUBJECT_VM_ACTIVATION_SCHEMA,
            input_port_schema=SUBJECT_VM_INPUT_PORT_SCHEMA,
            output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
            activation_clip=8.0,
            output_clip=8.0,
        ),
        prediction=SubjectVMPredictionConfig(
            schema=SUBJECT_VM_PREDICTION_SCHEMA,
            enabled=True,
            max_active_paths=1,
            prediction_clip=8.0,
            error_clip=8.0,
            learning_rate=0.5,
            learned_delta_clip=8.0,
            write_enabled=False,
            edge_write_enabled=True,
            edge_learning_rate=0.25,
            edge_learned_delta_clip=2.0,
            max_edge_write_paths=8,
            action_conditioning_enabled=True,
            action_conditioned_shared_write_enabled=False,
            action_binding_write_enabled=bool(action_binding_write_enabled),
        ),
    )


def _cfg(*, project: Path, seed: int, action_binding_write_enabled: bool):
    base = load_config(project / BASE_CONFIG)
    cfg = replace(
        base,
        run=replace(base.run, seed=int(seed), ticks=2),
        world=replace(base.world, initial_entities=ENTITY_COUNT, max_entities=ENTITY_COUNT),
        subject_vm=_subject_vm_cfg(
            action_binding_write_enabled=action_binding_write_enabled
        ),
    )
    validate_config(cfg)
    return cfg


def _install_binding_probe(sim: Simulation) -> None:
    """Install value-free Action identity carriers feeding one prediction fact.

    Action carrier output gates are zero, so this graph cannot drive policy Action.
    Their structural output_port identities are reused only by the already-existing
    Action-conditioned prediction binding filter.
    """
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("PRED-OW0 requires SubjectVM storage")
    if storage.node_capacity < ACTION_COUNT + 1 or storage.edge_capacity < ACTION_COUNT:
        raise RuntimeError("PRED-OW0 probe capacity is insufficient")
    rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    action_nodes = np.arange(ACTION_COUNT, dtype=np.int16)
    readout = ACTION_COUNT
    storage.node_expressed[rows[:, None], action_nodes[None, :]] = True
    storage.node_operator_id[rows[:, None], action_nodes[None, :]] = OP_LINEAR
    storage.node_bias[rows[:, None], action_nodes[None, :]] = np.float32(1.0)
    storage.node_output_port[rows[:, None], action_nodes[None, :]] = action_nodes[None, :]
    storage.node_output_gate[rows[:, None], action_nodes[None, :]] = np.float32(0.0)
    storage.node_expressed[rows, readout] = True
    storage.node_operator_id[rows, readout] = OP_LINEAR
    storage.node_activation_phase[rows, readout] = np.uint8(1)
    storage.node_prediction_port[rows, readout] = np.int16(PREDICTION_FACT_PORT)
    storage.node_prediction_gate[rows, readout] = np.float32(1.0)
    edge_ids = np.arange(ACTION_COUNT, dtype=np.int16)
    storage.edge_expressed[rows[:, None], edge_ids[None, :]] = True
    storage.edge_source[rows[:, None], edge_ids[None, :]] = action_nodes[None, :]
    storage.edge_target[rows[:, None], edge_ids[None, :]] = np.int16(readout)
    storage.edge_forward_gate[rows[:, None], edge_ids[None, :]] = np.float32(0.0)
    storage.edge_bandwidth[rows[:, None], edge_ids[None, :]] = np.float32(8.0)
    storage.edge_delay[rows[:, None], edge_ids[None, :]] = np.int16(0)
    storage.edge_phase_mask[rows[:, None], edge_ids[None, :]] = np.uint8(
        ACTIVATION_PHASE_MASK
    )
    storage.validate_internal()


def _state_sha(sim: Simulation) -> str:
    h = hashlib.sha256()
    arrays = {
        "entity_id": sim.entities.entity_id,
        "alive": sim.entities.alive,
        "energy": sim.entities.energy,
        "integrity": sim.entities.integrity,
        "fertility": sim.entities.fertility,
        "x": sim.entities.x,
        "y": sim.entities.y,
        "vx": sim.entities.vx,
        "vy": sim.entities.vy,
        "information_store": sim.entities.information_store,
    }
    resource_store = getattr(sim.entities, "resource_store", None)
    if resource_store is not None:
        arrays["resource_store"] = resource_store
    for name, value in arrays.items():
        arr = np.ascontiguousarray(value)
        h.update(name.encode("utf-8"))
        h.update(str(arr.dtype).encode("ascii"))
        h.update(np.asarray(arr.shape, dtype=np.int64).tobytes())
        h.update(arr.tobytes())
    return h.hexdigest()


def _coverage(actions: np.ndarray, realized: np.ndarray) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for action in range(ACTION_COUNT):
        selected = actions == action
        rows = realized[selected]
        nonzero_any = np.any(np.abs(rows) > 1e-12, axis=1) if rows.size else np.zeros(0, dtype=bool)
        resource0 = (
            np.abs(rows[:, RESOURCE0_FACT_PORT]) > 1e-12
            if rows.size
            else np.zeros(0, dtype=bool)
        )
        result[str(action)] = {
            "row_count": int(np.count_nonzero(selected)),
            "rows_with_any_nonzero_objective_fact": int(np.count_nonzero(nonzero_any)),
            "rows_with_nonzero_resource0_fact": int(np.count_nonzero(resource0)),
            "fact_nonzero_counts": np.count_nonzero(np.abs(rows) > 1e-12, axis=0).astype(int).tolist()
            if rows.size
            else [0] * int(realized.shape[1]),
        }
    return result


def _run_arm(*, project: Path, seed: int, output_dir: Path, binding_write: bool) -> dict[str, Any]:
    sim = Simulation(
        _cfg(project=project, seed=seed, action_binding_write_enabled=binding_write),
        output_dir,
        backend="cpu",
    )
    active = np.flatnonzero(sim.entities.alive).astype(np.int32)
    # Ordinary feasibility semantics remain active.  This state only supplies
    # ordinary energy/fertility preconditions so REPRODUCE is genuinely feasible;
    # it does not alter the policy mask, logits, sampler, Action map, or outcomes.
    sim.entities.energy[active] = np.float32(sim.cfg.entities.max_energy)
    sim.entities.fertility[active] = np.float32(1.0)
    _install_binding_probe(sim)
    sim.step()
    settlement = sim.subject_vm.last_prediction_settlement_batch
    owner = sim.subject_vm.prediction_owner
    storage = sim.subject_vm.storage
    if settlement is None or owner is None or storage is None or sim.last_intents is None:
        raise RuntimeError("PRED-OW0 ordinary prediction round trip did not settle")
    actions = np.asarray(sim.last_intents.action, dtype=np.int16)
    learned = np.asarray(
        storage.edge_learned_forward_gate_delta[active, :ACTION_COUNT], dtype=np.float32
    )
    realized = np.asarray(settlement.realized_values, dtype=np.float32)
    commitment_actions = np.asarray(settlement.commitment_action_ids, dtype=np.int16)
    mismatched_nonzero = 0
    matched_nonzero_by_action = np.zeros(ACTION_COUNT, dtype=np.int64)
    for index, action in enumerate(actions.tolist()):
        nonzero = np.flatnonzero(np.abs(learned[index]) > 1e-12)
        mismatched_nonzero += int(np.count_nonzero(nonzero != int(action)))
        if abs(float(learned[index, int(action)])) > 1e-12:
            matched_nonzero_by_action[int(action)] += 1
    return {
        "binding_write_enabled": bool(binding_write),
        "action_counts": np.bincount(actions, minlength=ACTION_COUNT).astype(int).tolist(),
        "actions": actions.astype(int).tolist(),
        "commitment_action_ids": commitment_actions.astype(int).tolist(),
        "settled": np.asarray(settlement.settled, dtype=bool).tolist(),
        "realized_values": realized.astype(float).tolist(),
        "learned_binding_edges": learned.astype(float).tolist(),
        "coverage": _coverage(actions, realized),
        "matched_nonzero_binding_rows_by_action": matched_nonzero_by_action.astype(int).tolist(),
        "mismatched_nonzero_binding_edge_count": int(mismatched_nonzero),
        "pending_commitment_count": int(np.count_nonzero(owner.commitment_valid[active])),
        "prediction_accounting": asdict(sim.subject_vm.prediction_accounting),
        "world_state_sha256": _state_sha(sim),
    }


def run_record(*, project: Path, seed: int, target_sha256: str, output_root: Path) -> dict[str, Any]:
    intact = _run_arm(
        project=project,
        seed=seed,
        output_dir=output_root / f"seed_{seed}" / "intact",
        binding_write=True,
    )
    cut = _run_arm(
        project=project,
        seed=seed,
        output_dir=output_root / f"seed_{seed}" / "binding_write_cut",
        binding_write=False,
    )
    actions = np.asarray(intact["actions"], dtype=np.int16)
    realized = np.asarray(intact["realized_values"], dtype=np.float32)
    learned = np.asarray(intact["learned_binding_edges"], dtype=np.float32)
    cut_learned = np.asarray(cut["learned_binding_edges"], dtype=np.float32)
    all_actions_have_facts = all(
        int(intact["coverage"][str(a)]["rows_with_any_nonzero_objective_fact"]) > 0
        for a in range(ACTION_COUNT)
    )
    all_actions_have_matching_write = all(
        int(intact["matched_nonzero_binding_rows_by_action"][a]) > 0
        for a in range(ACTION_COUNT)
    )
    gates = {
        "all_eight_actions_sampled": bool(np.all(np.bincount(actions, minlength=ACTION_COUNT) > 0)),
        "all_rows_settled": bool(all(intact["settled"]) and len(intact["settled"]) == ENTITY_COUNT),
        "commitment_matches_final_action": intact["commitment_action_ids"] == intact["actions"],
        "no_pending_commitments": int(intact["pending_commitment_count"]) == 0,
        "all_actions_have_nonzero_objective_fact": bool(all_actions_have_facts),
        "all_actions_update_only_matching_binding_edge": bool(
            int(intact["mismatched_nonzero_binding_edge_count"]) == 0
            and all_actions_have_matching_write
        ),
        "binding_write_cut_exact_zero": bool(np.count_nonzero(cut_learned) == 0),
        "intact_cut_actions_exact": intact["actions"] == cut["actions"],
        "intact_cut_realized_facts_exact": bool(
            np.array_equal(realized, np.asarray(cut["realized_values"], dtype=np.float32))
        ),
        "intact_cut_world_state_exact": intact["world_state_sha256"] == cut["world_state_sha256"],
    }
    record = {
        "schema": RECORD_SCHEMA,
        "stage": STAGE,
        "target_sha256": target_sha256,
        "seed": int(seed),
        "entity_count": ENTITY_COUNT,
        "prediction_fact_port": PREDICTION_FACT_PORT,
        "resource0_fact_port": RESOURCE0_FACT_PORT,
        "intact": intact,
        "binding_write_cut": cut,
        "gates": gates,
        "supported": bool(all(gates.values())),
    }
    record["record_sha256"] = _record_sha(record)
    return record


SOURCE_IDENTITY_PATHS = (
    "src/se/runtime/sim.py",
    "src/se/runtime/subject_vm_activation.py",
    "src/se/runtime/subject_vm_trace.py",
    "src/se/subject_vm/prediction.py",
    "src/se/policy.py",
    "src/se/experiments/subject_vm_prediction_ordinary_world_wiring_pow0.py",
    "tests/test_subject_vm_prediction_ordinary_world_wiring.py",
    "tests/test_subject_vm_prediction_p1.py",
    "tests/test_subject_vm_prediction_bind_g0.py",
    "studies/d1z_subject_vm_prediction_ordinary_world_wiring_pow0_v1/run_development.py",
    "studies/d1z_subject_vm_prediction_ordinary_world_wiring_pow0_v1/independent_assessment.py",
    "studies/d1z_subject_vm_prediction_ordinary_world_wiring_pow0_v1/owner_audit.json",
    "studies/d1z_subject_vm_prediction_ordinary_world_wiring_pow0_v1/LOCAL_RUN_COMMANDS.md",
    "configs/mvp_short_subject_vm_stage1_smoke.json",
    "docs/迭代/v0.193_PRED_OW0_普通世界预测接线.md",
)


def target_payload() -> dict[str, Any]:
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "evidence_class": "DEVELOPMENT",
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "diagnostic_seed_family_excluded": DIAGNOSTIC_SEED_FAMILY,
        "entity_count": ENTITY_COUNT,
        "prediction_fact_port": PREDICTION_FACT_PORT,
        "protocol": {
            "route": "final ordinary canonical Action -> existing prediction commitment -> ordinary one-step ObjectiveEvent -> existing Action-conditioned binding write",
            "policy": "unchanged ordinary ParametricPolicy feasibility mask/logits/categorical sampler; no study-side Action override",
            "fixture": "set ordinary energy/fertility preconditions before the tick so REPRODUCE can be genuinely feasible; no mask/logit/value override",
            "graph": "eight zero-Action-output structural Action identity carriers -> one existing prediction readout; no Action control",
            "paired_cut": "only prediction.action_binding_write_enabled=false; same seed/world/policy",
            "fact_port": "ordinary objective energy delta is the binding-write probe; all realized Objective-Fact coordinates are retained for coverage audit",
        },
        "support_conditions": [
            "All 8 canonical Actions are sampled naturally in every fresh seed.",
            "Every row settles and committed Action identity exactly matches the final ordinary Action.",
            "Every canonical Action has at least one row with a nonzero ordinary Objective-Fact and at least one matching binding-edge write.",
            "No intact row writes a binding edge belonging to another Action.",
            "Binding-write cut is exact-zero while paired Actions, realized Objective-Facts, and ordinary entity world state are exact-identical.",
            "Independent raw-only assessor reproduces all gates for all 4/4 fresh seeds.",
        ],
        "stop_conditions": [
            "Stop if a new selector, reward/value/Q owner, feasibility rule, Action map, planner, topology mechanism, or environment owner is required.",
            "Stop if final ordinary Action identity cannot be committed after arbitration and before world mutation without same-tick influence.",
            "Stop if Action-neutral PRED-P1 semantics must be changed when action_conditioning_enabled=false.",
            "Stop if paired write-cut changes sampled Actions, realized Objective-Facts, or ordinary world state.",
            "Even if positive, do not infer all-Action value correctness, long-horizon consequence coverage, whole-policy optimality, planning, or TOPO-T0.",
        ],
        "a_e_competing_explanations": {
            "A_signal_exposure_insufficient": "test whether ordinary Actions and one-step Objective-Facts actually reach the existing prediction/binding lifecycle; long-horizon effective exposure remains separate",
            "B_owner_missing": "existing prediction commitment/settlement/binding owners exist; source audit identified a production wiring gap to test before any new owner",
            "C_value_system_absent": "no value claim; frozen upstream SG-57 value remains bounded to resource0 semantics",
            "D_selection_pressure_insufficient": "not tested here; no new selection/training pressure",
            "E_task_not_identifiable": "paired binding-write cut with exact same Actions/facts/world isolates the production learning route",
        },
        "claim_boundary": "bounded ordinary final Action -> existing prediction commitment -> ordinary one-step Objective-Fact settlement -> existing Action-conditioned binding write; no general value, delayed consequence sufficiency, whole-policy optimization, planning or topology",
        "formal_evidence": False,
    }


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    payload = target_payload()
    payload["source_identity"] = [
        {"path": path, "sha256": _sha256_file(project / path)}
        for path in SOURCE_IDENTITY_PATHS
    ]
    payload["canonical_sha256"] = _canonical_sha256(payload)
    _write_json(output, payload)
    return {
        "status": "WRITTEN",
        "target_sha256": payload["canonical_sha256"],
        "source_count": len(SOURCE_IDENTITY_PATHS),
    }


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    doc = json.loads(target.read_text(encoding="utf-8"))
    canonical = str(doc.get("canonical_sha256", ""))
    body = {key: value for key, value in doc.items() if key != "canonical_sha256"}
    if _canonical_sha256(body) != canonical:
        raise ValueError("PRED-OW0 canonical SHA mismatch")
    for key, value in target_payload().items():
        if doc.get(key) != value:
            raise ValueError(f"PRED-OW0 frozen target field changed: {key}")
    identities = doc.get("source_identity", [])
    if [item.get("path") for item in identities] != list(SOURCE_IDENTITY_PATHS):
        raise ValueError("PRED-OW0 source identity path set changed")
    for item in identities:
        if _sha256_file(project / item["path"]) != item["sha256"]:
            raise ValueError(f"PRED-OW0 frozen source changed: {item['path']}")
    return {
        "status": "VERIFIED",
        "target_sha256": canonical,
        "source_count": len(identities),
    }


def assemble(*, project: Path, target: Path, raw_root: Path, output: Path) -> dict[str, Any]:
    verification = verify_target(project=project, target=target)
    records: list[dict[str, Any]] = []
    for seed in DEVELOPMENT_SEEDS:
        path = raw_root / f"seed_{seed}.json"
        record = json.loads(path.read_text(encoding="utf-8"))
        digest = str(record.pop("record_sha256"))
        if _record_sha(record) != digest:
            raise ValueError(f"PRED-OW0 record SHA mismatch seed {seed}")
        record["record_sha256"] = digest
        if record["target_sha256"] != verification["target_sha256"]:
            raise ValueError("PRED-OW0 target identity mismatch")
        records.append(record)
    aggregate_actions = np.sum(
        np.asarray([record["intact"]["action_counts"] for record in records], dtype=np.int64),
        axis=0,
    )
    resource0_rows = np.sum(
        np.asarray(
            [
                [
                    record["intact"]["coverage"][str(action)][
                        "rows_with_nonzero_resource0_fact"
                    ]
                    for action in range(ACTION_COUNT)
                ]
                for record in records
            ],
            dtype=np.int64,
        ),
        axis=0,
    )
    report = {
        "schema": REPORT_SCHEMA,
        "stage": STAGE,
        "target_sha256": verification["target_sha256"],
        "source_count": len(records),
        "supported_source_count": int(sum(bool(r["supported"]) for r in records)),
        "all_supported": bool(all(r["supported"] for r in records)),
        "aggregate_action_counts": aggregate_actions.astype(int).tolist(),
        "minimum_seed_action_count": int(
            np.min(
                np.asarray([r["intact"]["action_counts"] for r in records], dtype=np.int64)
            )
        ),
        "aggregate_resource0_nonzero_rows_by_action": resource0_rows.astype(int).tolist(),
        "record_sha256": {str(r["seed"]): r["record_sha256"] for r in records},
        "claim_boundary": target_payload()["claim_boundary"],
    }
    _write_json(output, report)
    return report


__all__ = [
    "STAGE",
    "DEVELOPMENT_SEEDS",
    "DIAGNOSTIC_SEED_FAMILY",
    "SOURCE_IDENTITY_PATHS",
    "run_record",
    "target_payload",
    "write_target",
    "verify_target",
    "assemble",
]
