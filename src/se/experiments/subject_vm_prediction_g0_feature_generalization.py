"""PRED-G0: fixed-topology feature-conditioned Objective-Fact generalization.

This experiment deliberately reuses the production PRED-P1 owner and ordinary
Subject Graph edges.  It adds no second generalization network, lookup table,
Action/value owner, or topology evolution.  Prediction error may update only
pre-existing direct linear edges whose commitment-time local derivative was
snapshotted before the consequence.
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
    SubjectVMObjectiveEventBatch,
    SubjectVMPredictionConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
)
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "PRED-G0"
TARGET_SCHEMA = "se-subject-vm-prediction-g0-target-v1"
RECORD_SCHEMA = "se-subject-vm-prediction-g0-record-v1"
REPORT_SCHEMA = "se-subject-vm-prediction-g0-development-report-v1"
PARENT_AUTHORITY = "63aca003d3cbc2c24cac1fc61ecd1f369c5756c2"
DEVELOPMENT_SEEDS = (64101, 64102, 64103, 64104, 64105, 64106, 64107, 64108)
CONTEXTS = ((-1.0, -1.0), (-1.0, 1.0), (1.0, -1.0), (1.0, 1.0))
FOLDS = tuple(range(len(CONTEXTS)))
RESOURCE0_FACT = len(OBJECTIVE_EVENT_DELTA_NAMES)


@dataclass(frozen=True)
class Parameters:
    edge_learning_rate: float = 0.25
    edge_learned_delta_clip: float = 2.0
    max_edge_write_paths: int = 2
    training_epochs: int = 48
    prediction_clip: float = 8.0
    error_clip: float = 8.0
    heldout_abs_error_max: float = 0.005
    learned_weight_abs_error_max: float = 0.005

    def validate(self) -> None:
        if self.edge_learning_rate != 0.25:
            raise ValueError("PRED-G0 edge learning rate changed")
        if self.edge_learned_delta_clip != 2.0 or self.max_edge_write_paths != 2:
            raise ValueError("PRED-G0 edge write bound/capacity changed")
        if self.training_epochs != 48:
            raise ValueError("PRED-G0 training horizon changed")
        if self.prediction_clip != 8.0 or self.error_clip != 8.0:
            raise ValueError("PRED-G0 prediction/error bounds changed")
        if self.heldout_abs_error_max != 0.005 or self.learned_weight_abs_error_max != 0.005:
            raise ValueError("PRED-G0 development thresholds changed")


def _target_value(context: tuple[float, float]) -> float:
    return 0.75 * float(context[0]) + 0.25 * float(context[1])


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
        "src/se/experiments/subject_vm_prediction_g0_feature_generalization.py",
        "tests/test_subject_vm_prediction_p1.py",
        "tests/test_subject_vm_prediction_g0.py",
        "studies/d1z_subject_vm_prediction_g0_feature_generalization_v1/run_development.py",
        "studies/d1z_subject_vm_prediction_g0_feature_generalization_v1/independent_assessment.py",
        "docs/迭代/v0.193_PRED_G0_固定拓扑特征条件客观后果泛化.md",
    )


def route_audit() -> dict[str, Any]:
    return {
        "schema": "se-subject-vm-prediction-g0-route-audit-v1",
        "production_owner": "PRED-P1 Objective-Fact prediction owner",
        "feature_carrier": "ordinary unified Subject Graph node_state",
        "learned_relation_carrier": "existing edge_learned_forward_gate_delta",
        "second_generalization_network_added": False,
        "lookup_table_added": False,
        "action_or_value_owner_added": False,
        "topology_mutation_enabled": False,
        "online_topology_edit_enabled": False,
        "edge_credit_uses_commitment_time_snapshot": True,
        "edge_credit_scope": "zero-delay direct incoming edges into linear prediction nodes only",
        "acquired_edge_delta_inherited_at_birth": False,
        "pending_edge_eligibility_checkpoint_clone_identity": True,
    }


def target_payload() -> dict[str, Any]:
    p = Parameters(); p.validate()
    context_targets = [_target_value(c) for c in CONTEXTS]
    source_means = [
        float(np.mean([value for index, value in enumerate(context_targets) if index != heldout]))
        for heldout in FOLDS
    ]
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "parent_authority": PARENT_AUTHORITY,
        "evidence_class": "DEVELOPMENT",
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "folds": list(FOLDS),
        "contexts": [list(c) for c in CONTEXTS],
        "target_relation": "y = 0.75*x1 + 0.25*x2",
        "target_values": context_targets,
        "context_independent_source_means": source_means,
        "target_fact_index": RESOURCE0_FACT,
        "parameters": asdict(p),
        "stop_conditions": [
            "Stop if PRED-G0 requires a second generalization network, context lookup, Action/value owner, or topology evolution.",
            "Stop if prediction-error edge credit reads post-consequence graph state instead of commitment-time frozen eligibility.",
            "Stop if any Action potential becomes non-zero or any learned node delta/non-prediction edge delta changes.",
            "Stop if the held-out context receives any direct outcome sample before its probe.",
            "Stop if edge-write-cut learns or predicts the held-out target, or feature-cut produces a non-zero held-out prediction.",
            "Stop if checkpoint/clone loses pending edge eligibility or birth inherits acquired edge delta/pending eligibility.",
            "Stop if any of the 8 seeds x 4 leave-one-out folds misses the frozen held-out accuracy/direction gates.",
        ],
        "support_conditions": [
            "All 32 zero-sample held-out probes have absolute error <=0.005 and correct non-zero direction.",
            "The two learned production edge deltas recover 0.75 and 0.25 within absolute error <=0.005 in every cell.",
            "Edge-write-cut remains exact-zero for learned edges and held-out prediction in every cell.",
            "Feature-cut held-out projection is exact-zero in every cell.",
            "The context-independent source mean has the opposite sign from every held-out target and cannot explain success.",
            "Action potentials, node learned deltas, and non-prediction edge learned deltas remain exact-zero.",
            "Focused lifecycle tests establish commitment-time eligibility, checkpoint/clone identity, and birth reset.",
        ],
        "a_e_competing_explanations": {
            "A_signal_exposure": "held-out context receives no direct outcome; visible features remain available at probe",
            "B_owner_or_credit": "P1 owner plus ordinary graph edges may be sufficient if commitment-time edge credit is added",
            "C_competition_or_noise": "isolated fixed graph removes unrelated competing Action/value writes",
            "D_training_distribution": "all three source contexts are observed repeatedly while the fourth context is strictly withheld",
            "E_identifiability": "three source contexts identify the frozen two-feature linear relation; source-mean direction is adversarial",
        },
        "mechanism_admission": {
            "status": "REUSE-EXISTING-MECHANISMS-NO-SECOND-OWNER",
            "new_mechanism": False,
            "reused_mechanisms": [
                "PRED-P1 Objective-Fact projection/commitment/error lifecycle",
                "ordinary Subject Graph zero-delay linear edges",
                "edge_learned_forward_gate_delta lifetime phenotype",
            ],
            "minimal_missing_operation": "snapshot direct-edge prediction derivative at commitment and apply coordinate-matched prediction error to the existing learned edge delta",
        },
        "route_audit": route_audit(),
        "claim_boundary": (
            "visible two-feature linear Objective-Fact relation generalization under fixed topology only; "
            "no Action/value control, nonlinear/open-ended generalization, topology evolution, selection/evolution, or multistep planning claim"
        ),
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
        raise ValueError("PRED-G0 target canonical SHA mismatch")
    core = target_payload()
    if {k: v for k, v in payload.items() if k not in {"canonical_sha256", "source_identity"}} != core:
        raise ValueError("PRED-G0 target scientific payload mismatch")
    for row in payload.get("source_identity", []):
        path = project / str(row["path"])
        if _sha256_file(path) != str(row["sha256"]):
            raise ValueError(f"PRED-G0 frozen source changed: {row['path']}")
    return {
        "status": "VERIFIED",
        "target_sha256": canonical,
        "source_count": len(payload.get("source_identity", [])),
    }


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=2, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _config(*, edge_write_enabled: bool) -> SubjectVMConfig:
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
            max_active_paths=2,
            prediction_clip=p.prediction_clip,
            error_clip=p.error_clip,
            learning_rate=0.5,
            learned_delta_clip=8.0,
            write_enabled=False,
            edge_write_enabled=edge_write_enabled,
            edge_learning_rate=p.edge_learning_rate if edge_write_enabled else 0.0,
            edge_learned_delta_clip=p.edge_learned_delta_clip if edge_write_enabled else 0.0,
            max_edge_write_paths=p.max_edge_write_paths if edge_write_enabled else 0,
        ),
    )


def _runtime(*, edge_write_enabled: bool) -> SubjectVMRuntime:
    runtime = SubjectVMRuntime.initialize(
        _config(edge_write_enabled=edge_write_enabled),
        entity_capacity=1,
        active_rows=np.array([0], dtype=np.int32),
        entity_ids=np.array([41], dtype=np.uint64),
        subject_ids=np.array([401], dtype=np.uint64),
    )
    assert runtime.storage is not None
    s = runtime.storage
    s.node_expressed[0, :3] = True
    s.node_operator_id[0, :3] = OP_LINEAR
    s.node_activation_phase[0, :2] = 0
    s.node_activation_phase[0, 2] = 1
    s.node_input_port[0, 0] = 0
    s.node_input_port[0, 1] = 1
    s.node_input_gate[0, :2] = np.float32(1.0)
    s.node_prediction_port[0, 2] = np.int16(RESOURCE0_FACT)
    s.node_prediction_gate[0, 2] = np.float32(1.0)
    s.edge_expressed[0, :2] = True
    s.edge_source[0, :2] = np.asarray([0, 1], dtype=np.int16)
    s.edge_target[0, :2] = np.int16(2)
    s.edge_forward_gate[0, :2] = np.float32(0.0)
    s.edge_bandwidth[0, :2] = np.float32(8.0)
    s.edge_delay[0, :2] = np.uint8(0)
    s.edge_phase_mask[0, :2] = np.uint8(ACTIVATION_PHASE_MASK)
    s.validate_internal()
    return runtime


def _activate_commit(runtime: SubjectVMRuntime, context: tuple[float, float], *, tick: int) -> tuple[float, float]:
    inputs = np.zeros((1, 16), dtype=np.float32)
    inputs[0, :2] = np.asarray(context, dtype=np.float32)
    activation = runtime.activate(
        rows=np.array([0], dtype=np.int32),
        input_values=inputs,
        tick=int(tick),
        output_width=8,
    )
    projection = runtime.commit_prediction(np.array([0], dtype=np.int32), tick=int(tick))
    return (
        float(projection.values[0, RESOURCE0_FACT]),
        float(np.max(np.abs(np.asarray(activation.action_potentials[0], dtype=np.float64)))),
    )


def _event(runtime: SubjectVMRuntime, *, y: float, tick: int, event_id: int) -> SubjectVMObjectiveEventBatch:
    assert runtime.storage is not None
    resource = np.zeros((1, 4), dtype=np.float32)
    resource[0, 0] = np.float32(y)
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
        resolution_internal_resource_delta=np.zeros((1, 4), dtype=np.float32),
        resolution_energy_cost=np.zeros(1, dtype=np.float32),
    )


def _train(
    runtime: SubjectVMRuntime,
    *,
    seed: int,
    heldout: int,
) -> tuple[dict[int, int], float]:
    p = Parameters(); p.validate()
    rng = np.random.default_rng(int(seed) * 1009 + int(heldout) * 9176)
    source = [index for index in FOLDS if index != heldout]
    direct_samples = {index: 0 for index in FOLDS}
    max_action = 0.0
    tick = 0
    event_id = 1
    for _ in range(p.training_epochs):
        order = np.asarray(source, dtype=np.int32).copy()
        rng.shuffle(order)
        for index in order.tolist():
            context = CONTEXTS[index]
            _, action_max = _activate_commit(runtime, context, tick=tick)
            max_action = max(max_action, action_max)
            runtime.commit_objective_events(
                _event(runtime, y=_target_value(context), tick=tick + 1, event_id=event_id)
            )
            direct_samples[index] += 1
            tick += 2
            event_id += 1
    return direct_samples, max_action


def run_record(*, seed: int, fold: int, target: dict[str, Any]) -> dict[str, Any]:
    if seed not in DEVELOPMENT_SEEDS or fold not in FOLDS:
        raise ValueError("PRED-G0 record outside frozen panel")
    p = Parameters(); p.validate()
    heldout_context = CONTEXTS[fold]
    heldout_target = _target_value(heldout_context)
    source_targets = [_target_value(CONTEXTS[index]) for index in FOLDS if index != fold]
    source_mean = float(np.mean(source_targets))

    intact = _runtime(edge_write_enabled=True)
    direct_samples, max_action = _train(intact, seed=seed, heldout=fold)
    feature_cut = intact.clone()
    heldout_prediction, action_max = _activate_commit(intact, heldout_context, tick=100_000 + seed + fold)
    max_action = max(max_action, action_max)
    feature_cut_prediction, feature_action = _activate_commit(feature_cut, (0.0, 0.0), tick=110_000 + seed + fold)
    max_action = max(max_action, feature_action)

    cut = _runtime(edge_write_enabled=False)
    cut_samples, cut_max_action = _train(cut, seed=seed, heldout=fold)
    cut_prediction, cut_probe_action = _activate_commit(cut, heldout_context, tick=120_000 + seed + fold)
    max_action = max(max_action, cut_max_action, cut_probe_action)

    assert intact.storage is not None and cut.storage is not None
    learned_edges = intact.storage.edge_learned_forward_gate_delta[0].astype(np.float64)
    cut_edges = cut.storage.edge_learned_forward_gate_delta[0].astype(np.float64)
    node_delta = intact.storage.node_learned_bias_delta[0].astype(np.float64)
    nonprediction_edge_nonzero = [
        int(index) for index in np.flatnonzero(learned_edges) if int(index) not in {0, 1}
    ]
    record = {
        "schema": RECORD_SCHEMA,
        "stage": STAGE,
        "target_sha256": str(target["canonical_sha256"]),
        "seed": int(seed),
        "fold": int(fold),
        "heldout_context": list(heldout_context),
        "heldout_target": float(heldout_target),
        "training_context_indices": [int(index) for index in FOLDS if index != fold],
        "direct_outcome_samples_by_context": {str(k): int(v) for k, v in direct_samples.items()},
        "edge_cut_direct_outcome_samples_by_context": {str(k): int(v) for k, v in cut_samples.items()},
        "heldout_direct_outcome_samples": int(direct_samples[fold]),
        "heldout_prediction": float(heldout_prediction),
        "heldout_abs_error": float(abs(heldout_prediction - heldout_target)),
        "heldout_direction_correct": bool(np.sign(heldout_prediction) == np.sign(heldout_target) and heldout_prediction != 0.0),
        "feature_cut_prediction": float(feature_cut_prediction),
        "edge_write_cut_prediction": float(cut_prediction),
        "context_independent_source_mean": source_mean,
        "source_mean_direction_opposes_target": bool(np.sign(source_mean) == -np.sign(heldout_target)),
        "learned_prediction_edge_delta": [float(learned_edges[0]), float(learned_edges[1])],
        "learned_prediction_edge_abs_error": [float(abs(learned_edges[0] - 0.75)), float(abs(learned_edges[1] - 0.25))],
        "edge_write_cut_nonzero_count": int(np.count_nonzero(cut_edges)),
        "node_learned_delta_nonzero_count": int(np.count_nonzero(node_delta)),
        "nonprediction_edge_nonzero_indices": nonprediction_edge_nonzero,
        "max_abs_action_potential": float(max_action),
        "prediction_accounting": asdict(intact.prediction_accounting),
        "edge_cut_prediction_accounting": asdict(cut.prediction_accounting),
    }
    record["record_sha256"] = _canonical_sha256(record)
    return record


def assess_records(records: list[dict[str, Any]], target: dict[str, Any]) -> dict[str, Any]:
    expected = {(seed, fold) for seed in DEVELOPMENT_SEEDS for fold in FOLDS}
    by_key = {(int(r["seed"]), int(r["fold"])): r for r in records}
    if set(by_key) != expected:
        raise ValueError("PRED-G0 record panel incomplete or duplicated")
    p = Parameters(); p.validate()
    per_cell: list[dict[str, Any]] = []
    supported = 0
    for seed in DEVELOPMENT_SEEDS:
        for fold in FOLDS:
            record = by_key[(seed, fold)]
            weight_errors = np.asarray(record["learned_prediction_edge_abs_error"], dtype=np.float64)
            gate = {
                "heldout_zero_direct_samples": int(record["heldout_direct_outcome_samples"]) == 0,
                "heldout_error_within_threshold": float(record["heldout_abs_error"]) <= p.heldout_abs_error_max,
                "heldout_direction_correct": bool(record["heldout_direction_correct"]),
                "weights_recover_relation": bool(np.all(weight_errors <= p.learned_weight_abs_error_max)),
                "edge_write_cut_exact_zero": int(record["edge_write_cut_nonzero_count"]) == 0 and float(record["edge_write_cut_prediction"]) == 0.0,
                "feature_cut_exact_zero": float(record["feature_cut_prediction"]) == 0.0,
                "source_mean_adversarial": bool(record["source_mean_direction_opposes_target"]),
                "action_exact_zero": float(record["max_abs_action_potential"]) == 0.0,
                "node_write_exact_zero": int(record["node_learned_delta_nonzero_count"]) == 0,
                "no_cross_ancestry_edge_write": record["nonprediction_edge_nonzero_indices"] == [],
            }
            qualified = all(gate.values())
            supported += int(qualified)
            per_cell.append({"seed": int(seed), "fold": int(fold), "qualified": qualified, "gate": gate})
    return {
        "schema": REPORT_SCHEMA,
        "stage": STAGE,
        "target_sha256": str(target["canonical_sha256"]),
        "record_count": len(records),
        "seed_count": len(DEVELOPMENT_SEEDS),
        "fold_count": len(FOLDS),
        "supported_cell_count": supported,
        "development_supported": supported == len(expected),
        "max_heldout_abs_error": max(float(r["heldout_abs_error"]) for r in records),
        "max_learned_weight_abs_error": max(max(float(v) for v in r["learned_prediction_edge_abs_error"]) for r in records),
        "all_heldout_zero_direct_samples": all(int(r["heldout_direct_outcome_samples"]) == 0 for r in records),
        "all_action_exact_zero": all(float(r["max_abs_action_potential"]) == 0.0 for r in records),
        "all_feature_cut_exact_zero": all(float(r["feature_cut_prediction"]) == 0.0 for r in records),
        "all_edge_write_cut_exact_zero": all(int(r["edge_write_cut_nonzero_count"]) == 0 and float(r["edge_write_cut_prediction"]) == 0.0 for r in records),
        "per_cell": per_cell,
        "claim_boundary": target["claim_boundary"],
    }


def assemble(*, target: Path, input_root: Path, output: Path) -> dict[str, Any]:
    target_doc = json.loads(target.read_text(encoding="utf-8"))
    records = []
    for path in sorted(input_root.glob("*.json")):
        value = json.loads(path.read_text(encoding="utf-8"))
        if value.get("schema") != RECORD_SCHEMA:
            continue
        if value.get("target_sha256") != target_doc.get("canonical_sha256"):
            raise ValueError(f"PRED-G0 stale record target: {path}")
        body = {k: v for k, v in value.items() if k != "record_sha256"}
        if _canonical_sha256(body) != value.get("record_sha256"):
            raise ValueError(f"PRED-G0 record SHA mismatch: {path}")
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
    p_run.add_argument("--fold", type=int, choices=FOLDS, required=True)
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
        record = run_record(seed=args.seed, fold=args.fold, target=target_doc)
        _write_json(Path(args.output), record)
        print(json.dumps({"status": "OK", "seed": args.seed, "fold": args.fold, "record_sha256": record["record_sha256"]}))
    elif args.command == "assemble":
        verify_target(project=project, target=Path(args.target))
        print(json.dumps(assemble(target=Path(args.target), input_root=Path(args.input_root), output=Path(args.output)), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
