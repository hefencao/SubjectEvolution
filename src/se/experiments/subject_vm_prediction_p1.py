"""PRED-P1: fixed-topology, value-free Objective-Fact prediction component.

P1 adds only an explicit neutral prediction readout plus pre-consequence
commitment/error settlement to the existing unified Subject Graph.  This study
is a small component development assay: two fixed prediction nodes learn two
Objective-Fact coordinates under repeated ordinary settlements while an
unmapped distractor coordinate remains observer-only.  Prediction owns no
Action output and no value modulation.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..subject_vm import (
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
    SubjectVMObjectiveEventBatch,
    SubjectVMPredictionConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
)
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "PRED-P1"
TARGET_SCHEMA = "se-subject-vm-prediction-p1-target-v1"
RECORD_SCHEMA = "se-subject-vm-prediction-p1-record-v1"
REPORT_SCHEMA = "se-subject-vm-prediction-p1-development-report-v1"
PARENT_AUTHORITY = "d30aea489f2c9d7fe7cdbb01a5a50b1f26500023"
DEVELOPMENT_SEEDS = (63101, 63102, 63103, 63104, 63105, 63106, 63107, 63108)
ARMS = ("prediction-intact", "prediction-write-cut", "prediction-port-cut")
TRAINING_EPISODES = 16
RESOURCE0_FACT = len(OBJECTIVE_EVENT_DELTA_NAMES)
INTERNAL2_FACT = len(OBJECTIVE_EVENT_DELTA_NAMES) + 4 + 2
ENERGY_COST_FACT = len(OBJECTIVE_EVENT_DELTA_NAMES) + 4 + 4
TARGET_FACTS = (RESOURCE0_FACT, INTERNAL2_FACT)
# Result-blind, fixed before any P1 development outcome.  Mixed signs prevent a
# positive-only bias from satisfying the component test.
CONSEQUENCES = {
    63101: (0.50, -0.40, 0.20),
    63102: (1.00, 0.70, 0.15),
    63103: (-0.75, 1.10, 0.25),
    63104: (1.50, -0.90, 0.10),
    63105: (-1.25, 0.50, 0.30),
    63106: (0.80, -1.30, 0.18),
    63107: (-0.60, 0.90, 0.22),
    63108: (1.20, 0.30, 0.12),
}


@dataclass(frozen=True)
class Parameters:
    learning_rate: float = 0.5
    prediction_clip: float = 8.0
    error_clip: float = 8.0
    learned_delta_clip: float = 8.0
    max_active_paths: int = 4
    training_episodes: int = TRAINING_EPISODES
    required_error_ratio: float = 0.01

    def validate(self) -> None:
        if self.learning_rate != 0.5:
            raise ValueError("P1 learning_rate changed")
        if (self.prediction_clip, self.error_clip, self.learned_delta_clip) != (8.0, 8.0, 8.0):
            raise ValueError("P1 prediction/error bounds changed")
        if self.max_active_paths != 4 or self.training_episodes != TRAINING_EPISODES:
            raise ValueError("P1 capacity/horizon changed")
        if self.required_error_ratio != 0.01:
            raise ValueError("P1 frozen development threshold changed")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def _source_paths() -> tuple[str, ...]:
    return (
        "src/se/subject_vm/prediction.py",
        "src/se/subject_vm/config.py",
        "src/se/subject_vm/storage.py",
        "src/se/subject_vm/runtime.py",
        "src/se/subject_vm/__init__.py",
        "src/se/experiments/subject_vm_prediction_p1.py",
        "tests/test_subject_vm_prediction_p1.py",
        "studies/d1z_subject_vm_prediction_p1_v1/run_development.py",
        "docs/迭代/v0.193_P1_固定拓扑客观后果预测组件.md",
        "studies/d1z_subject_vm_prediction_generalization_topology_p0_v1/storage_contract.json",
    )


def route_audit() -> dict[str, Any]:
    return {
        "schema": "se-subject-vm-prediction-p1-route-audit-v1",
        "unified_subject_graph_only": True,
        "prediction_target": "Objective-Fact coordinate vector",
        "objective_fact_scalarized_to_reward": False,
        "prediction_owns_action_output": False,
        "prediction_node_may_own_value_modulation": False,
        "prediction_topology_evolution_enabled": False,
        "prediction_structure_inherited_at_birth": True,
        "prediction_acquired_content_inherited_at_birth": False,
        "pending_commitment_checkpoint_clone_identity": True,
        "prediction_error_checkpoint_clone_identity": True,
        "generalization_claim": False,
        "topology_claim": False,
    }


def target_payload() -> dict[str, Any]:
    p = Parameters(); p.validate()
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "parent_authority": PARENT_AUTHORITY,
        "evidence_class": "DEVELOPMENT",
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "arms": list(ARMS),
        "consequences": {str(k): list(v) for k, v in CONSEQUENCES.items()},
        "target_fact_indices": list(TARGET_FACTS),
        "distractor_fact_index": ENERGY_COST_FACT,
        "parameters": asdict(p),
        "stop_conditions": [
            "Stop P1 if enabling the prediction readout changes Action potentials in the isolated fixture or allows a prediction node to own Action/value output.",
            "Stop P1 if realized-minus-predicted error loses Objective-Fact coordinate identity or a mapped-node update depends on an unrelated coordinate.",
            "Stop P1 if write-cut changes learned prediction state or if birth inherits acquired prediction content/pending commitment/error.",
            "Stop P1 if intact repeated settlement does not reduce both mapped-coordinate absolute errors below 1% of their pre-training values in all frozen seeds.",
        ],
        "support_conditions": [
            "All 8 seeds preserve exact-zero Action potentials before and after training in all arms.",
            "All intact records reduce resource0 and internal2 prediction absolute error to <1% of pre-training error after 16 settlements.",
            "All write-cut records keep learned prediction deltas exact zero and retain pre-training target error.",
            "All port-cut records keep prediction projection and learned deltas exact zero.",
            "Coordinate audit preserves resource0/internal2/energy-cost residual identity with no cross-coordinate write.",
            "Unit/lifecycle gates verify structural birth inheritance, acquired-content reset, and pending commitment/error checkpoint+clone identity.",
        ],
        "discriminates_explanations": [
            "HYP-P1-A-EXPOSURE",
            "HYP-P1-B-OWNER",
            "HYP-P1-E-IDENTIFIABILITY",
        ],
        "neutralized_explanations": {
            "HYP-P1-C-VALUE": "prediction is value-free and consumes Objective-Fact coordinates without reward/value scalarization",
            "HYP-P1-D-SELECTION": "component development is non-evolutionary; selection pressure is not part of P1",
        },
        "mechanism_admission": {
            "mechanism_kind": "prediction_owner",
            "status": "ADMITTED-FIXED-TOPOLOGY-P1-ONLY",
            "unexplained_observation_evidence_ids": [
                "EVID-P0-STORAGE-AUDIT",
                "EVID-SG51-CROSS-RECODING-BOUNDARY",
                "EVID-GEN-CONTROL-01-DEVELOPMENT",
            ],
            "existing_mechanisms_inadequate_reason": (
                "After KNOW/GEN controls, SubjectVM still lacks an explicit neutral prediction readout, a pre-consequence commitment owner, and coordinate-preserving prediction-error settlement. Exact-context knowledge and study-local factorization do not own this production lifecycle."
            ),
        },
        "development_success_threshold": "all 8 frozen seeds satisfy all support conditions; any stop condition holds the P1 route",
        "route_audit": route_audit(),
        "formal_evidence": False,
    }


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    payload = target_payload()
    identity: list[dict[str, str]] = []
    for rel in _source_paths():
        path = project / rel
        if not path.is_file():
            raise FileNotFoundError(path)
        identity.append({"path": rel, "sha256": _sha256_file(path)})
    payload = {**payload, "source_identity": identity}
    payload["canonical_sha256"] = _canonical_sha256(payload)
    _write_json(output, payload)
    return payload


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    payload = json.loads(target.read_text(encoding="utf-8"))
    canonical = str(payload.get("canonical_sha256", ""))
    body = {k: v for k, v in payload.items() if k != "canonical_sha256"}
    if _canonical_sha256(body) != canonical:
        raise ValueError("PRED-P1 target canonical SHA mismatch")
    core = target_payload()
    if {k: v for k, v in payload.items() if k not in {"canonical_sha256", "source_identity"}} != core:
        raise ValueError("PRED-P1 target scientific payload mismatch")
    for row in payload.get("source_identity", []):
        path = project / str(row["path"])
        if _sha256_file(path) != str(row["sha256"]):
            raise ValueError(f"PRED-P1 frozen source changed: {row['path']}")
    return {"status": "VERIFIED", "target_sha256": canonical, "source_count": len(payload.get("source_identity", []))}


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=2, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _config(*, write_enabled: bool) -> SubjectVMConfig:
    p = Parameters(); p.validate()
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
            max_active_paths=p.max_active_paths,
            prediction_clip=p.prediction_clip,
            error_clip=p.error_clip,
            learning_rate=p.learning_rate,
            learned_delta_clip=p.learned_delta_clip,
            write_enabled=write_enabled,
        ),
    )


def _runtime(*, arm: str) -> SubjectVMRuntime:
    runtime = SubjectVMRuntime.initialize(
        _config(write_enabled=arm == "prediction-intact"),
        entity_capacity=1,
        active_rows=np.array([0], dtype=np.int32),
        entity_ids=np.array([11], dtype=np.uint64),
        subject_ids=np.array([101], dtype=np.uint64),
    )
    assert runtime.storage is not None
    storage = runtime.storage
    storage.node_expressed[0, :2] = True
    storage.node_operator_id[0, :2] = OP_LINEAR
    if arm != "prediction-port-cut":
        storage.node_prediction_port[0, 0] = np.int16(RESOURCE0_FACT)
        storage.node_prediction_port[0, 1] = np.int16(INTERNAL2_FACT)
        storage.node_prediction_gate[0, :2] = np.float32(1.0)
    storage.validate_internal()
    return runtime


def _event(runtime: SubjectVMRuntime, *, tick: int, event_id: int, consequence: tuple[float, float, float]) -> SubjectVMObjectiveEventBatch:
    assert runtime.storage is not None
    resource = np.zeros((1, 4), dtype=np.float32); resource[0, 0] = np.float32(consequence[0])
    internal = np.zeros((1, 4), dtype=np.float32); internal[0, 2] = np.float32(consequence[1])
    return SubjectVMObjectiveEventBatch(
        tick=int(tick),
        rows=np.array([0], dtype=np.int32),
        event_ids=np.array([event_id], dtype=np.uint64),
        entity_ids=runtime.storage.owner_entity_id[[0]].copy(),
        subject_ids=runtime.storage.owner_subject_id[[0]].copy(),
        action_ids=np.array([0], dtype=np.int16),
        target_subject_ids=np.array([0], dtype=np.uint64),
        success=np.array([True]),
        failure_reason=np.array([0], dtype=np.uint8),
        sampled_probability=np.array([0.5], dtype=np.float32),
        objective_delta=np.zeros((1, len(OBJECTIVE_EVENT_DELTA_NAMES)), dtype=np.float32),
        resolution_resource_delta=resource,
        resolution_internal_resource_delta=internal,
        resolution_energy_cost=np.array([consequence[2]], dtype=np.float32),
    )


def _action_probe(runtime: SubjectVMRuntime, *, tick: int) -> list[float]:
    result = runtime.activate(
        rows=np.array([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=int(tick),
        output_width=8,
    )
    return [float(v) for v in result.action_potentials[0].tolist()]


def run_record(*, seed: int, arm: str, target: dict[str, Any]) -> dict[str, Any]:
    if seed not in DEVELOPMENT_SEEDS or arm not in ARMS:
        raise ValueError("PRED-P1 record outside frozen panel")
    consequence = CONSEQUENCES[int(seed)]
    runtime = _runtime(arm=arm)
    assert runtime.storage is not None
    pre_action = _action_probe(runtime, tick=0)
    pre_projection = runtime.commit_prediction(np.array([0], dtype=np.int32), tick=1)
    runtime.commit_objective_events(_event(runtime, tick=2, event_id=1, consequence=consequence))
    first_settlement = runtime.last_prediction_settlement_batch
    assert first_settlement is not None
    # The first commit is also training episode 1.  Continue for the frozen total.
    for episode in range(1, TRAINING_EPISODES):
        runtime.commit_prediction(np.array([0], dtype=np.int32), tick=2 * episode + 1)
        runtime.commit_objective_events(
            _event(runtime, tick=2 * episode + 2, event_id=episode + 1, consequence=consequence)
        )
    post_projection = runtime.commit_prediction(np.array([0], dtype=np.int32), tick=100)
    post_action = _action_probe(runtime, tick=101)
    target_realized = np.asarray([consequence[0], consequence[1]], dtype=np.float64)
    pre_values = np.asarray(pre_projection.values[0, list(TARGET_FACTS)], dtype=np.float64)
    post_values = np.asarray(post_projection.values[0, list(TARGET_FACTS)], dtype=np.float64)
    pre_error = np.abs(target_realized - pre_values)
    post_error = np.abs(target_realized - post_values)
    ratio = np.divide(post_error, pre_error, out=np.zeros_like(post_error), where=pre_error != 0.0)
    learned = runtime.storage.node_learned_bias_delta[0, :2].astype(np.float64)
    first_error = np.asarray(first_settlement.error_values[0], dtype=np.float64)
    coordinate_audit = {
        "resource0_error": float(first_error[RESOURCE0_FACT]),
        "internal2_error": float(first_error[INTERNAL2_FACT]),
        "energy_cost_error": float(first_error[ENERGY_COST_FACT]),
        "other_nonzero_error_indices": [
            int(i) for i in np.flatnonzero(first_error)
            if int(i) not in {RESOURCE0_FACT, INTERNAL2_FACT, ENERGY_COST_FACT}
        ],
    }
    record = {
        "schema": RECORD_SCHEMA,
        "stage": STAGE,
        "target_sha256": str(target["canonical_sha256"]),
        "seed": int(seed),
        "arm": arm,
        "consequence": list(consequence),
        "pre_prediction": [float(v) for v in pre_values.tolist()],
        "post_prediction": [float(v) for v in post_values.tolist()],
        "pre_abs_error": [float(v) for v in pre_error.tolist()],
        "post_abs_error": [float(v) for v in post_error.tolist()],
        "post_over_pre_error_ratio": [float(v) for v in ratio.tolist()],
        "learned_node_bias_delta": [float(v) for v in learned.tolist()],
        "pre_action_potentials": pre_action,
        "post_action_potentials": post_action,
        "coordinate_audit": coordinate_audit,
        "prediction_accounting": asdict(runtime.prediction_accounting),
    }
    record["record_sha256"] = _canonical_sha256(record)
    return record


def assess_records(records: list[dict[str, Any]], target: dict[str, Any]) -> dict[str, Any]:
    expected = {(seed, arm) for seed in DEVELOPMENT_SEEDS for arm in ARMS}
    by_key = {(int(r["seed"]), str(r["arm"])): r for r in records}
    if set(by_key) != expected:
        raise ValueError("PRED-P1 record panel incomplete or duplicated")
    p = Parameters(); p.validate()
    per_seed = []
    supported = 0
    for seed in DEVELOPMENT_SEEDS:
        intact = by_key[(seed, "prediction-intact")]
        cut = by_key[(seed, "prediction-write-cut")]
        port = by_key[(seed, "prediction-port-cut")]
        intact_ratio = np.asarray(intact["post_over_pre_error_ratio"], dtype=np.float64)
        cut_pre = np.asarray(cut["pre_abs_error"], dtype=np.float64)
        cut_post = np.asarray(cut["post_abs_error"], dtype=np.float64)
        action_zero = all(
            np.count_nonzero(np.asarray(by_key[(seed, arm)][field], dtype=np.float64)) == 0
            for arm in ARMS
            for field in ("pre_action_potentials", "post_action_potentials")
        )
        coord_ok = all(
            by_key[(seed, arm)]["coordinate_audit"]["other_nonzero_error_indices"] == []
            for arm in ARMS
        )
        gate = {
            "intact_error_ratio_below_threshold": bool(np.all(intact_ratio < p.required_error_ratio)),
            "write_cut_no_learning": bool(
                np.allclose(cut_pre, cut_post, rtol=0.0, atol=0.0)
                and np.count_nonzero(np.asarray(cut["learned_node_bias_delta"])) == 0
            ),
            "port_cut_exact_zero": bool(
                np.count_nonzero(np.asarray(port["post_prediction"])) == 0
                and np.count_nonzero(np.asarray(port["learned_node_bias_delta"])) == 0
            ),
            "action_neutral": action_zero,
            "coordinate_identity": coord_ok,
        }
        qualified = all(gate.values())
        supported += int(qualified)
        per_seed.append({"seed": seed, "qualified": qualified, "gate": gate})
    return {
        "schema": REPORT_SCHEMA,
        "stage": STAGE,
        "target_sha256": str(target["canonical_sha256"]),
        "record_count": len(records),
        "seed_count": len(DEVELOPMENT_SEEDS),
        "supported_seed_count": supported,
        "development_supported": supported == len(DEVELOPMENT_SEEDS),
        "per_seed": per_seed,
        "claim_boundary": (
            "fixed-topology, value-free Objective-Fact prediction projection/commitment/error component only; "
            "no Action ownership, no generalization, no topology evolution, no selection/evolution claim"
        ),
    }


def assemble(*, target: Path, input_root: Path, output: Path) -> dict[str, Any]:
    target_doc = json.loads(target.read_text(encoding="utf-8"))
    records = []
    for path in sorted(input_root.glob("*.json")):
        value = json.loads(path.read_text(encoding="utf-8"))
        if value.get("schema") != RECORD_SCHEMA:
            continue
        if value.get("target_sha256") != target_doc.get("canonical_sha256"):
            raise ValueError(f"PRED-P1 stale record target: {path}")
        body = {k: v for k, v in value.items() if k != "record_sha256"}
        if _canonical_sha256(body) != value.get("record_sha256"):
            raise ValueError(f"PRED-P1 record SHA mismatch: {path}")
        records.append(value)
    report = assess_records(records, target_doc)
    report["report_sha256"] = _canonical_sha256(report)
    _write_json(output, report)
    return report


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p_target = sub.add_parser("write-target")
    p_target.add_argument("--project", default=".")
    p_target.add_argument("--output", required=True)
    p_verify = sub.add_parser("verify-target")
    p_verify.add_argument("--project", default=".")
    p_verify.add_argument("--target", required=True)
    p_run = sub.add_parser("run-record")
    p_run.add_argument("--project", default=".")
    p_run.add_argument("--target", required=True)
    p_run.add_argument("--seed", type=int, required=True)
    p_run.add_argument("--arm", choices=ARMS, required=True)
    p_run.add_argument("--output", required=True)
    p_assemble = sub.add_parser("assemble")
    p_assemble.add_argument("--project", default=".")
    p_assemble.add_argument("--target", required=True)
    p_assemble.add_argument("--input-root", required=True)
    p_assemble.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    project = Path(args.project).resolve()
    if args.command == "write-target":
        print(json.dumps(write_target(project=project, output=Path(args.output)), ensure_ascii=False, indent=2))
    elif args.command == "verify-target":
        print(json.dumps(verify_target(project=project, target=Path(args.target)), ensure_ascii=False, indent=2))
    elif args.command == "run-record":
        target_doc = json.loads(Path(args.target).read_text(encoding="utf-8"))
        verify_target(project=project, target=Path(args.target))
        record = run_record(seed=args.seed, arm=args.arm, target=target_doc)
        _write_json(Path(args.output), record)
        print(json.dumps({"status": "OK", "seed": args.seed, "arm": args.arm, "record_sha256": record["record_sha256"]}))
    elif args.command == "assemble":
        verify_target(project=project, target=Path(args.target))
        print(json.dumps(assemble(target=Path(args.target), input_root=Path(args.input_root), output=Path(args.output)), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
