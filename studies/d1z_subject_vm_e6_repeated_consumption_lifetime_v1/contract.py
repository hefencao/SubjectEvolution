"""Study-local controlled repeated E6 lifecycle consumption contract.

This contract reuses the v0.265 real-activation/world seam and runs two
settlement-to-next-activation cycles.  The lifecycle support passed to
``execute_activation`` is captured separately from ordinary feedback
plasticity.  The study therefore validates repeated structural consumption,
not E6 causal learning.
"""
from __future__ import annotations

from dataclasses import replace
import hashlib
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any
import sys

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / "src"))

from se.runtime.subject_vm_trace import (
    capture_subject_vm_objective_snapshot,
    commit_subject_vm_objective_events,
)
from se.subject_vm import SubjectVMObjectiveEventBatch
import se.subject_vm.runtime as runtime_module


BASE_PATH = (
    PROJECT
    / "studies/d1z_subject_vm_e6_controlled_exposure_consumption_v1/contract.py"
)
BASE_SPEC = importlib.util.spec_from_file_location("e6_controlled_base", BASE_PATH)
if BASE_SPEC is None or BASE_SPEC.loader is None:
    raise RuntimeError("cannot load the controlled E6 base contract")
BASE = importlib.util.module_from_spec(BASE_SPEC)
sys.modules[BASE_SPEC.name] = BASE
BASE_SPEC.loader.exec_module(BASE)


STUDY_ID = "SUBJECT-NN-E6-REPEATED-CONSUMPTION-LIFETIME"
TARGET_SCHEMA = "se-subject-vm-e6-repeated-consumption-lifetime-target-v1"
REPORT_SCHEMA = "se-subject-vm-e6-repeated-consumption-lifetime-report-v1"
CONTRACT_SCHEMA = "se-subject-vm-e6-repeated-consumption-lifetime-contract-v1"
CONDITIONS = ("intact", "ordinary_feedback_cut", "lifecycle_disabled")
SETTLEMENT_TICKS = (1, 2)
CONSUMPTION_TICKS = (2, 3)
FINAL_CONSUMPTION_TICK = 3
COGNITION_ORDINAL = 1


def canonical_sha256(value: Any) -> str:
    payload = json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def target_source_paths() -> tuple[str, ...]:
    return (
        "docs/迭代/v0.267_E6重复lifecycle消费受控合同.md",
        "studies/d1z_subject_vm_e6_repeated_consumption_lifetime_v1/README.md",
        "studies/d1z_subject_vm_e6_repeated_consumption_lifetime_v1/contract.py",
        "studies/d1z_subject_vm_e6_repeated_consumption_lifetime_v1/run_controlled.py",
        "studies/d1z_subject_vm_e6_repeated_consumption_lifetime_v1/study.json",
        "studies/d1z_subject_vm_e6_repeated_consumption_lifetime_v1/test_contract.py",
        "studies/d1z_subject_vm_e6_controlled_exposure_consumption_v1/contract.py",
        "studies/d1z_subject_vm_e6_controlled_exposure_consumption_v1/run_controlled.py",
        "studies/d1z_subject_vm_e6_controlled_exposure_consumption_v1/study.json",
        "studies/d1z_subject_vm_e6_controlled_exposure_consumption_v1/target.json",
        "src/se/subject_vm/runtime.py",
        "src/se/subject_vm/activation.py",
        "src/se/subject_vm/feedback_plasticity.py",
        "src/se/subject_vm/emission_credit.py",
        "src/se/subject_vm/config.py",
        "src/se/runtime/subject_vm_trace.py",
        "src/se/runtime/share_settlement.py",
        "src/se/policy.py",
        "src/se/intents.py",
        "src/se/execution.py",
    )


def build_target(*, project: Path) -> dict[str, Any]:
    identities = [
        {"path": path, "sha256": file_sha256(project / path)}
        for path in target_source_paths()
    ]
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "DEVELOPMENT_CONTROLLED_LIFECYCLE_CONTRACT",
        "contract_schema": CONTRACT_SCHEMA,
        "conditions": list(CONDITIONS),
        "source_identity": identities,
        "protocol": {
            "rounds": 2,
            "settlement_ticks": list(SETTLEMENT_TICKS),
            "consumption_ticks": list(CONSUMPTION_TICKS),
            "cognition_ordinal": COGNITION_ORDINAL,
            "real_subject_vm_runtime_activate": True,
            "ordinary_world_settlement": True,
            "ordinary_feedback_cut_is_study_local": True,
            "result_root_policy": "project-external",
        },
        "configuration_contract": {
            "e6_runtime_owned_staging_and_consumption": True,
            "exact_serial_tick_row_ordinal_owner_checks": True,
            "one_shot_consumption": True,
            "support_capture_is_observer_only": True,
            "ordinary_feedback_and_e6_support_reported_separately": True,
            "shared_runtime_change": False,
            "natural_producer_qualification": False,
            "natural_lifetime_learning": False,
            "lifecycle_selection_qualification": False,
            "catalytic_qualification": False,
        },
        "claim_boundary": (
            "study-local controlled repeated E6 lifecycle consumption contract only; "
            "no causal E6 learning, natural producer, lifecycle selection or catalytic qualification"
        ),
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    payload = json.loads(target.read_text(encoding="utf-8"))
    if payload.get("schema") != TARGET_SCHEMA or payload.get("study_id") != STUDY_ID:
        raise ValueError("repeated E6 target schema/study mismatch")
    unsigned = {key: value for key, value in payload.items() if key != "canonical_sha256"}
    canonical = payload.get("canonical_sha256")
    if not isinstance(canonical, str) or canonical_sha256(unsigned) != canonical:
        raise ValueError("repeated E6 target canonical identity mismatch")
    if tuple(payload.get("conditions", ())) != CONDITIONS:
        raise ValueError("repeated E6 condition panel mismatch")
    for entry in payload.get("source_identity", ()):
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
            raise ValueError("repeated E6 source identity entry is invalid")
        source = project / entry["path"]
        if not source.is_file() or file_sha256(source) != entry.get("sha256"):
            raise ValueError(
                f"repeated E6 source identity mismatch: {entry.get('path')}"
            )
    return {"target_sha256": canonical, "conditions": list(CONDITIONS)}


def _simulation(runtime: object, entities: Any, *, tick: int) -> Any:
    return SimpleNamespace(
        tick=int(tick),
        entities=entities,
        subject_vm=runtime,
        cfg=SimpleNamespace(world=SimpleNamespace(periodic=False)),
        subject_vm_feedback_correspondence_ablation_enabled=False,
        subject_vm_feedback_consequence_correspondence_ablation_enabled=False,
    )


def _activate_round(
    runtime: Any, *, tick: int
) -> tuple[Any, dict[str, np.ndarray | None], Any]:
    """Run the real activation and capture only the support passed downstream."""

    captured: dict[str, np.ndarray | None] = {}
    original_execute = runtime_module.execute_activation

    def wrapped_execute(*args: Any, **kwargs: Any) -> Any:
        node = kwargs.get("emission_support_node")
        edge = kwargs.get("emission_support_edge")
        captured["node"] = None if node is None else np.asarray(node).copy()
        captured["edge"] = None if edge is None else np.asarray(edge).copy()
        return original_execute(*args, **kwargs)

    runtime_module.execute_activation = wrapped_execute
    try:
        candidates = BASE._activate(runtime, tick=int(tick))
    finally:
        runtime_module.execute_activation = original_execute
    return candidates, captured, runtime.last_feedback_plasticity_batch


def _pending_identity(pending: Any) -> dict[str, Any]:
    snapshots = pending.snapshots.normalized()
    matched_mask = pending.support_mask()
    expected_node = (
        (np.asarray(snapshots.net_node_eligibility, dtype=np.float32) != 0.0)
        .astype(np.float32)
        * matched_mask[:, None]
    )
    expected_edge = None
    if np.asarray(snapshots.net_edge_eligibility_gate).ndim == 2:
        expected_edge = (
            (np.asarray(snapshots.net_edge_eligibility_gate, dtype=np.float32) != 0.0)
            .astype(np.float32)
            * matched_mask[:, None]
        )
    return {
        "serial": int(pending.serial),
        "staged_tick": int(pending.staged_tick),
        "rows": np.asarray(snapshots.rows, dtype=np.int32).tolist(),
        "cognition_ordinals": np.asarray(
            snapshots.cognition_ordinals, dtype=np.int32
        ).tolist(),
        "matched_indices": np.asarray(pending.matched_indices, dtype=np.int32).tolist(),
        "source_event_ids": np.asarray(pending.source_event_ids, dtype=np.uint64).tolist(),
        "owner_entity_ids": np.asarray(pending.owner_entity_ids, dtype=np.uint64).tolist(),
        "owner_subject_ids": np.asarray(pending.owner_subject_ids, dtype=np.uint64).tolist(),
        "expected_node_support": expected_node.tolist(),
        "expected_edge_support": (
            None if expected_edge is None else expected_edge.tolist()
        ),
    }


def _consume_record(
    runtime: Any,
    *,
    pending_identity: dict[str, Any],
    captured: dict[str, np.ndarray | None],
    before_accounting: dict[str, int],
    tick: int,
) -> dict[str, Any]:
    actual_node = captured.get("node")
    expected_node = pending_identity["expected_node_support"]
    if actual_node is None or not np.array_equal(actual_node, expected_node):
        raise AssertionError("E6 repeated support did not preserve exact node identity")
    expected_edge = pending_identity["expected_edge_support"]
    actual_edge = captured.get("edge")
    if expected_edge is None:
        if actual_edge is not None:
            raise AssertionError("E6 repeated support unexpectedly exposed edge support")
    elif actual_edge is None or not np.array_equal(actual_edge, expected_edge):
        raise AssertionError("E6 repeated support did not preserve exact edge identity")
    after = runtime.emission_carrier_lifecycle_accounting
    if int(after["consumed_batches"]) - int(before_accounting["consumed_batches"]) != 1:
        raise AssertionError("E6 repeated carrier was not consumed exactly once")
    if int(after["consumed_rows"]) - int(before_accounting["consumed_rows"]) != 1:
        raise AssertionError("E6 repeated carrier row was not consumed exactly once")
    if runtime._staged_emission_carrier_lifecycle is not None:
        raise AssertionError("E6 repeated carrier remained pending after consumption")
    return {
        "tick": int(tick),
        "serial": int(pending_identity["serial"]),
        "staged_tick": int(pending_identity["staged_tick"]),
        "expected_consume_tick": int(pending_identity["staged_tick"]) + 1,
        "rows": pending_identity["rows"],
        "cognition_ordinals": pending_identity["cognition_ordinals"],
        "matched_indices": pending_identity["matched_indices"],
        "source_event_ids": pending_identity["source_event_ids"],
        "owner_entity_ids": pending_identity["owner_entity_ids"],
        "owner_subject_ids": pending_identity["owner_subject_ids"],
        "exact_node_support": True,
        "exact_edge_support": expected_edge is None or actual_edge is not None,
    }


def _feedback_record(
    runtime: Any,
    batch: Any,
    *,
    before_bias: np.ndarray,
    after_bias: np.ndarray,
) -> dict[str, Any]:
    changed = np.flatnonzero(np.any(after_bias != before_bias, axis=1)).tolist()
    if batch is None:
        return {
            "batch_present": False,
            "ordinary_feedback_updated_targets": 0,
            "ordinary_feedback_updated_nodes": 0,
            "ordinary_feedback_updated_edges": 0,
            "changed_rows": changed,
        }
    return {
        "batch_present": True,
        "ordinary_feedback_updated_targets": int(batch.total_updated_targets),
        "ordinary_feedback_updated_nodes": int(
            np.sum(batch.updated_nodes, dtype=np.int64)
        ),
        "ordinary_feedback_updated_edges": int(
            np.sum(batch.updated_edges, dtype=np.int64)
        ),
        "feedback_routed_rows": int(np.count_nonzero(batch.feedback_routed)),
        "changed_rows": changed,
    }


def _zero_feedback(batch: SubjectVMObjectiveEventBatch) -> SubjectVMObjectiveEventBatch:
    """Keep event identity but cut ordinary objective content only."""

    return replace(
        batch,
        objective_delta=np.zeros_like(batch.objective_delta),
        resolution_resource_delta=np.zeros_like(batch.resolution_resource_delta),
        resolution_internal_resource_delta=np.zeros_like(
            batch.resolution_internal_resource_delta
        ),
        resolution_energy_cost=np.zeros_like(batch.resolution_energy_cost),
    )


def _commit_round(
    runtime: Any,
    simulation: Any,
    snapshot: Any,
    resolutions: Any,
    *,
    feedback_cut: bool,
) -> None:
    original_commit = runtime.commit_objective_events
    if feedback_cut:
        def commit_with_cut(batch: Any, *, feedback_batch: Any = None) -> Any:
            return original_commit(batch, feedback_batch=_zero_feedback(batch))

        runtime.commit_objective_events = commit_with_cut
    try:
        commit_subject_vm_objective_events(simulation, snapshot, resolutions)
    finally:
        if feedback_cut:
            runtime.commit_objective_events = original_commit
    runtime.discard_pending_activation_metadata()


def _settle_round(
    runtime: Any,
    entities: Any,
    *,
    tick: int,
    feedback_cut: bool,
) -> dict[str, Any]:
    candidate = runtime.last_emitted_action_candidates
    if candidate is None:
        raise AssertionError("repeated E6 round has no emitted candidate")
    residual = runtime.evaluate_action_candidates(
        candidate,
        supply=np.asarray([BASE.CONTROLLED_SUPPLY], dtype=np.float32),
        demand=np.asarray([BASE.CONTROLLED_DEMAND], dtype=np.float32),
    )
    if float(residual.residuals[0]) == 0.0:
        raise AssertionError("repeated E6 round has zero evaluation residual")
    runtime.stage_candidate_residuals(residual)
    simulation = _simulation(runtime, entities, tick=tick)
    stable_ids = entities.entity_id.copy()
    intents = BASE.build_intents(
        np.asarray([BASE.OWNER_ROW], dtype=np.int32),
        stable_ids,
        BASE._decision(),
        int(tick),
        parameterized_candidates=candidate,
    )
    materialized = BASE.materialize_intent_targets(BASE._world_snapshot(entities), intents)
    resolver = BASE.DeterministicActionConflictResolver(BASE.load_config("configs/mvp_small.json"))
    plan = resolver.resolve(BASE._world_snapshot(entities), materialized, BASE._noop_harvest)
    if not bool(plan.resolutions.success[0]):
        raise AssertionError("repeated E6 ordinary SHARE did not settle")
    snapshot = capture_subject_vm_objective_snapshot(simulation, materialized)
    if snapshot is None:
        raise AssertionError("repeated E6 round has no ObjectiveEvent snapshot")
    BASE.commit_shares(
        entities=entities,
        social=None,
        social_connections_enabled=False,
        share=plan.share,
    )
    _commit_round(
        runtime,
        simulation,
        snapshot,
        plan.resolutions,
        feedback_cut=feedback_cut,
    )
    pending = runtime._staged_emission_carrier_lifecycle
    if runtime.emission_carrier_lifecycle_enabled and pending is None:
        raise AssertionError("repeated E6 round did not stage a lifecycle carrier")
    if not runtime.emission_carrier_lifecycle_enabled and pending is not None:
        raise AssertionError("lifecycle-disabled round staged a lifecycle carrier")
    return {
        "tick": int(tick),
        "success": bool(plan.resolutions.success[0]),
        "target_entity_id": int(materialized.target_entity_id[0]),
        "argument_coordinate": int(materialized.argument_coordinates[0, 0]),
        "objective_delta": float(
            np.asarray(entities.energy, dtype=np.float32)[BASE.OWNER_ROW] - 3.0
        ),
        "pending": None if pending is None else _pending_identity(pending),
        "scheduling": dict(runtime.emission_credit_scheduling_accounting),
        "lifecycle": dict(runtime.emission_carrier_lifecycle_accounting),
    }


def _run_case(condition: str) -> dict[str, Any]:
    if condition not in CONDITIONS:
        raise ValueError(f"unknown repeated E6 condition: {condition}")
    lifecycle_enabled = condition != "lifecycle_disabled"
    feedback_cut = condition == "ordinary_feedback_cut"
    runtime = BASE._runtime(lifecycle_enabled=lifecycle_enabled)
    BASE._express_graph(runtime)
    entities = BASE._entities()
    pending_identity: dict[str, Any] | None = None
    rounds: list[dict[str, Any]] = []

    for tick in SETTLEMENT_TICKS:
        before_bias = runtime.storage.node_learned_bias_delta.copy()
        before_accounting = dict(runtime.emission_carrier_lifecycle_accounting)
        candidates, captured, feedback_batch = _activate_round(runtime, tick=tick)
        after_bias = runtime.storage.node_learned_bias_delta.copy()
        consumption = None
        if pending_identity is not None:
            consumption = _consume_record(
                runtime,
                pending_identity=pending_identity,
                captured=captured,
                before_accounting=before_accounting,
                tick=tick,
            )
        elif captured.get("node") is not None:
            raise AssertionError("first repeated E6 activation unexpectedly consumed support")
        round_result = _feedback_record(
            runtime,
            feedback_batch,
            before_bias=before_bias,
            after_bias=after_bias,
        )
        round_result.update(
            {
                "activation_tick": int(tick),
                "candidate_action": int(candidates.action_ids[0]),
                "candidate_argument_coordinate": int(candidates.argument_coordinates[0, 0]),
                "consumption": consumption,
            }
        )
        settled = _settle_round(
            runtime,
            entities,
            tick=tick,
            feedback_cut=feedback_cut,
        )
        round_result["settlement"] = settled
        rounds.append(round_result)
        pending_identity = settled["pending"]

    before_bias = runtime.storage.node_learned_bias_delta.copy()
    before_accounting = dict(runtime.emission_carrier_lifecycle_accounting)
    _candidates, captured, feedback_batch = _activate_round(
        runtime, tick=FINAL_CONSUMPTION_TICK
    )
    after_bias = runtime.storage.node_learned_bias_delta.copy()
    final_consumption = None
    if pending_identity is not None:
        final_consumption = _consume_record(
            runtime,
            pending_identity=pending_identity,
            captured=captured,
            before_accounting=before_accounting,
            tick=FINAL_CONSUMPTION_TICK,
        )
    elif captured.get("node") is not None:
        raise AssertionError("lifecycle-disabled final activation exposed E6 support")
    runtime.discard_pending_activation_metadata()

    lifecycle = dict(runtime.emission_carrier_lifecycle_accounting)
    if lifecycle_enabled:
        if lifecycle["staged_batches"] != 2 or lifecycle["staged_rows"] != 2:
            raise AssertionError("repeated E6 did not stage two carrier rows")
        if lifecycle["consumed_batches"] != 2 or lifecycle["consumed_rows"] != 2:
            raise AssertionError("repeated E6 did not consume two carrier rows")
        if runtime.emission_carrier_lifecycle_serial != 2:
            raise AssertionError("repeated E6 lifecycle serial did not advance twice")
    else:
        if any(lifecycle.values()):
            raise AssertionError("lifecycle-disabled control changed E6 lifecycle accounting")

    return {
        "condition": condition,
        "round_count": len(rounds),
        "rounds": rounds,
        "final_consumption": final_consumption,
        "lifecycle": lifecycle,
        "legacy_scheduling": dict(runtime.emission_credit_scheduling_accounting),
        "ordinary_feedback_and_e6_support_separate": True,
        "natural_lifetime_learning": False,
        "lifecycle_selection_qualification": False,
        "catalytic_qualification": False,
    }


def evaluate_contract() -> dict[str, Any]:
    cases = [_run_case(condition) for condition in CONDITIONS]
    intact, feedback_cut, disabled = cases
    if intact["lifecycle"]["consumed_rows"] != 2:
        raise AssertionError("intact repeated E6 did not consume two rows")
    if feedback_cut["lifecycle"]["consumed_rows"] != 2:
        raise AssertionError("ordinary-feedback-cut repeated E6 did not consume two rows")
    if disabled["lifecycle"]["consumed_rows"] != 0:
        raise AssertionError("lifecycle-disabled control consumed E6 rows")
    return {
        "schema": CONTRACT_SCHEMA,
        "study_id": STUDY_ID,
        "controlled_only": True,
        "contract_validation_only": True,
        "round_count": 2,
        "conditions": cases,
        "ordinary_feedback_and_e6_support_separate": True,
        "natural_lifetime_learning": False,
        "lifecycle_selection_qualification": False,
        "catalytic_qualification": False,
        "observer_accounting_feed_back": False,
        "candidate_selection_or_ranking": False,
        "interpretation_boundary": (
            "Two real SubjectVMRuntime activation/settlement cycles preserve distinct "
            "E6 serials and exact next-activation support.  The ordinary-feedback-cut "
            "arm separates ordinary feedback content from the structural E6 support; "
            "the contract does not test or claim E6 causal learning, natural producer "
            "exposure, lifecycle selection or catalytic readiness."
        ),
    }


__all__ = [
    "CONDITIONS",
    "CONTRACT_SCHEMA",
    "REPORT_SCHEMA",
    "STUDY_ID",
    "TARGET_SCHEMA",
    "build_target",
    "canonical_sha256",
    "evaluate_contract",
    "file_sha256",
    "target_source_paths",
    "verify_target",
]
