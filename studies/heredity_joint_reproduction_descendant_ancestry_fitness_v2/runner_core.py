from __future__ import annotations

import copy
import importlib.util
import sys
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path
from typing import Any, Iterator

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / "src"))

from se.analysis.parity import _semantic_leaves
from se.cfg import load_config, validate_config
from se.checkpointing import read_checkpoint_bundle
from se.evolution.lifecycle import joint_reproduction_birth_request_indices
from se.execution import DeterministicActionConflictResolver
import se.execution as execution_module
from se.intents import Action, FailureReason
from se.runtime.reproduction_transaction import plan_joint_reproduction_birth_requests
from se.runtime.sim import Simulation

TRANSACTION_INDEPENDENT_SCHEMA = "independent-birth-v1"
TRANSACTION_JOINT_SCHEMA = "local-reciprocal-joint-birth-v1"
GENETIC_EXCHANGE_DISABLED_SCHEMA = "disabled"


def natural_module():
    path = PROJECT / "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py"
    spec = importlib.util.spec_from_file_location("joint_ancestry_v2_natural", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load frozen natural SubjectVM source")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def build_config(seed: int, *, ticks: int, transaction_schema: str = TRANSACTION_INDEPENDENT_SCHEMA):
    base = load_config(PROJECT / "configs/mvp_small.json")
    natural = natural_module()
    subject = natural.subject_vm_config()
    subject = replace(
        subject,
        thought_event=replace(subject.thought_event, capacity_per_subject=64, retention_ticks=48),
    )
    cfg = replace(
        base,
        world=replace(base.world, initial_entities=24, max_entities=64),
        run=replace(
            base.run,
            seed=int(seed),
            ticks=int(ticks),
            metrics_period=int(ticks) + 1,
            checkpoint_period=int(ticks) + 1,
        ),
        entities=replace(
            base.entities,
            reproduction_transaction_schema=str(transaction_schema),
            reproduction_genetic_exchange_schema=GENETIC_EXCHANGE_DISABLED_SCHEMA,
        ),
        subject_vm=subject,
    )
    validate_config(cfg)
    if not cfg.world.periodic or (cfg.world.grid_x, cfg.world.grid_y) != (64, 64):
        raise ValueError("frozen natural joint context geometry drift")
    if cfg.entities.reproduction_genetic_exchange_schema != GENETIC_EXCHANGE_DISABLED_SCHEMA:
        raise ValueError("old post-acceptance exchange must remain disabled")
    return cfg


def semantic_leaf_exact_report(reference: dict[str, Any], candidate: dict[str, Any]) -> dict[str, Any]:
    left = _semantic_leaves(reference)
    right = _semantic_leaves(candidate)
    left_names = [name for name, _ in left]
    right_names = [name for name, _ in right]
    if left_names != right_names:
        return {
            "passed": False,
            "reason": "semantic-leaf-path-mismatch",
            "reference_leaf_count": len(left),
            "candidate_leaf_count": len(right),
        }
    for (name, x), (_, y) in zip(left, right, strict=True):
        if isinstance(x, np.ndarray) or isinstance(y, np.ndarray):
            if not isinstance(x, np.ndarray) or not isinstance(y, np.ndarray):
                return {"passed": False, "reason": "semantic-leaf-array-type-mismatch", "path": name}
            if x.dtype != y.dtype:
                return {"passed": False, "reason": "semantic-leaf-dtype-mismatch", "path": name}
            if x.shape != y.shape:
                return {"passed": False, "reason": "semantic-leaf-shape-mismatch", "path": name}
            if not np.array_equal(x, y, equal_nan=True):
                return {"passed": False, "reason": "semantic-leaf-value-mismatch", "path": name}
            continue
        if type(x) is not type(y):
            return {"passed": False, "reason": "semantic-leaf-scalar-type-mismatch", "path": name}
        if isinstance(x, float) and np.isnan(x) and np.isnan(y):
            continue
        if x != y:
            return {"passed": False, "reason": "semantic-leaf-value-mismatch", "path": name}
    return {"passed": True, "reason": None, "semantic_leaf_count": len(left)}


def plan_payload(plan: Any) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "tick": int(plan.tick),
        "source_rows": np.asarray(plan.source_rows, dtype=np.int64).tolist(),
        "parent_indices": np.asarray(plan.parent_indices, dtype=np.int64).tolist(),
        "parent_entity_ids": [int(x) for x in np.asarray(plan.parent_entity_ids, dtype=np.uint64).tolist()],
        "parent_subject_ids": [int(x) for x in np.asarray(plan.parent_subject_ids, dtype=np.uint64).tolist()],
        "capacity_arbitration": str(plan.capacity_arbitration),
        "capacity_candidate_count": int(plan.capacity_candidate_count),
        "capacity_available_slots": int(plan.capacity_available_slots),
        "joint_participation": None,
    }
    joint = plan.joint_participation
    if joint is not None:
        payload["joint_participation"] = {
            "birth_request_indices": joint_reproduction_birth_request_indices(
                joint, expected_birth_count=plan.size
            ).astype(np.int64).tolist(),
            "participant_a_source_rows": np.asarray(joint.participant_a_source_rows, dtype=np.int64).tolist(),
            "participant_b_source_rows": np.asarray(joint.participant_b_source_rows, dtype=np.int64).tolist(),
            "participant_a_indices": np.asarray(joint.participant_a_indices, dtype=np.int64).tolist(),
            "participant_b_indices": np.asarray(joint.participant_b_indices, dtype=np.int64).tolist(),
            "participant_a_entity_ids": [int(x) for x in np.asarray(joint.participant_a_entity_ids, dtype=np.uint64).tolist()],
            "participant_b_entity_ids": [int(x) for x in np.asarray(joint.participant_b_entity_ids, dtype=np.uint64).tolist()],
            "participant_a_subject_ids": [int(x) for x in np.asarray(joint.participant_a_subject_ids, dtype=np.uint64).tolist()],
            "participant_b_subject_ids": [int(x) for x in np.asarray(joint.participant_b_subject_ids, dtype=np.uint64).tolist()],
            "compatibility_carrier_entity_ids": [int(x) for x in np.asarray(joint.compatibility_carrier_entity_ids, dtype=np.uint64).tolist()],
        }
    return payload


def resolution_payload(intents: Any, resolutions: Any) -> list[dict[str, Any]]:
    rows = np.flatnonzero(np.asarray(intents.action) == int(Action.REPRODUCE)).astype(np.int32)
    return [
        {
            "intent_row": int(row),
            "entity_id": int(np.asarray(intents.carrier_id)[row]),
            "success": bool(np.asarray(resolutions.success)[row]),
            "failure_reason": int(np.asarray(resolutions.failure_reason)[row]),
            "energy_cost": float(np.asarray(resolutions.energy_cost)[row]),
        }
        for row in rows.tolist()
    ]


def assert_builtin_resolver(simulation: Simulation) -> DeterministicActionConflictResolver:
    resolver = simulation.conflict_resolver
    if not isinstance(resolver, DeterministicActionConflictResolver):
        raise RuntimeError(f"v2 requires built-in deterministic CPU resolver, got {type(resolver).__name__}")
    return resolver


@contextmanager
def recording_resolver_step(simulation: Simulation) -> Iterator[dict[str, Any]]:
    """Record one resolver call without replacing the Simulation resolver object.

    The instance-level ``resolve`` override exists only while ``Simulation.step``
    is running.  The built-in resolver object remains installed in Simulation,
    and the instance override is removed before this context exits, so every
    full checkpoint sees the canonical built-in resolver method and identity.
    """

    resolver = assert_builtin_resolver(simulation)
    if "resolve" in resolver.__dict__:
        raise RuntimeError("resolver already has an instance-level resolve override")
    original_bound = resolver.resolve
    record: dict[str, Any] = {}
    call_count = 0

    def wrapped(snapshot: Any, intents: Any, harvest_allocator: Any):
        nonlocal call_count
        call_count += 1
        if call_count != 1:
            raise RuntimeError("resolver called more than once in one scout step")
        original_order = execution_module.order_reproduction_candidates
        calls: list[tuple[np.ndarray, np.ndarray]] = []

        def recording_order(candidates: np.ndarray, carrier_ids: np.ndarray, *, rule: str, run_seed: int, tick: int):
            ordered = original_order(
                candidates, carrier_ids, rule=rule, run_seed=run_seed, tick=tick
            )
            calls.append(
                (
                    np.asarray(candidates, dtype=np.int32).copy(),
                    np.asarray(ordered, dtype=np.int32).copy(),
                )
            )
            return ordered

        execution_module.order_reproduction_candidates = recording_order
        try:
            plan = original_bound(snapshot, intents, harvest_allocator)
        finally:
            execution_module.order_reproduction_candidates = original_order

        reproduce_rows = np.flatnonzero(
            np.asarray(intents.action) == int(Action.REPRODUCE)
        ).astype(np.int32)
        if len(calls) != (1 if reproduce_rows.size else 0):
            raise RuntimeError("reproduction capacity order call-count drift")
        candidates, ordered = (
            calls[0]
            if calls
            else (np.empty(0, dtype=np.int32), np.empty(0, dtype=np.int32))
        )
        if set(candidates.tolist()) != set(ordered.tolist()):
            raise RuntimeError("production candidate ordering changed candidate set")

        record.update(
            {
                "tick": int(intents.submit_tick),
                "candidate_intent_rows": candidates.tolist(),
                "ordered_intent_rows": ordered.tolist(),
                "ordered_entity_ids": [
                    int(np.asarray(intents.carrier_id)[row]) for row in ordered.tolist()
                ],
                "actual_plan": plan_payload(plan.birth_requests),
                "actual_reproduction_resolutions": resolution_payload(intents, plan.resolutions),
                "prospective_plan": None,
                "prospective_reproduction_resolutions": None,
                "effective_joint_event": False,
            }
        )

        if simulation.cfg.entities.reproduction_transaction_schema == TRANSACTION_INDEPENDENT_SCHEMA:
            scratch = copy.deepcopy(plan.resolutions)
            if ordered.size:
                scratch.success[ordered] = True
                scratch.failure_reason[ordered] = FailureReason.NONE
                scratch.energy_cost[ordered] = np.float32(0.0)
            joint_cfg = replace(
                simulation.cfg,
                entities=replace(
                    simulation.cfg.entities,
                    reproduction_transaction_schema=TRANSACTION_JOINT_SCHEMA,
                    reproduction_genetic_exchange_schema=GENETIC_EXCHANGE_DISABLED_SCHEMA,
                ),
            )
            prospective = plan_joint_reproduction_birth_requests(
                snapshot, intents, ordered, scratch, cfg=joint_cfg
            )
            record["prospective_plan"] = plan_payload(prospective)
            record["prospective_reproduction_resolutions"] = resolution_payload(intents, scratch)
            joint = prospective.joint_participation
            if joint is not None:
                indices = joint_reproduction_birth_request_indices(
                    joint, expected_birth_count=prospective.size
                )
                record["effective_joint_event"] = bool(indices.size)
        return plan

    resolver.resolve = wrapped  # type: ignore[method-assign]
    try:
        yield record
    finally:
        # Delete the instance override rather than storing a bound-method object.
        # This restores normal descriptor binding from the built-in class.
        if "resolve" in resolver.__dict__:
            del resolver.__dict__["resolve"]
        restored = resolver.resolve
        if getattr(restored, "__self__", None) is not resolver:
            raise RuntimeError("built-in resolver method binding was not restored")
        if getattr(restored, "__func__", None) is not getattr(original_bound, "__func__", None):
            raise RuntimeError("built-in resolver method implementation drift after observer")

    if call_count != 1 or not record:
        raise RuntimeError("recording observer did not capture exactly one resolver call")


def restore_branch(checkpoint: Path, output_dir: Path, *, schema: str, final_tick: int) -> tuple[Simulation, dict[str, Any]]:
    metadata, record = read_checkpoint_bundle(checkpoint)
    base_cfg = record["config"]
    cfg = replace(
        base_cfg,
        entities=replace(
            base_cfg.entities,
            reproduction_transaction_schema=schema,
            reproduction_genetic_exchange_schema=GENETIC_EXCHANGE_DISABLED_SCHEMA,
        ),
        run=replace(
            base_cfg.run,
            ticks=int(final_tick),
            metrics_period=int(final_tick) + 1,
            checkpoint_period=int(final_tick) + 1,
        ),
    )
    validate_config(cfg)
    simulation = Simulation(cfg, output_dir, backend="cpu")
    assert_builtin_resolver(simulation)
    simulation._restore_full_checkpoint_state(record["simulation"])
    simulation.checkpoint_lineage = copy.deepcopy(record.get("checkpoint_lineage", []))
    return simulation, metadata


def configs_equal_except_transaction(a: Simulation, b: Simulation) -> bool:
    left = replace(
        a.cfg,
        entities=replace(a.cfg.entities, reproduction_transaction_schema="__MASKED__"),
    )
    right = replace(
        b.cfg,
        entities=replace(b.cfg.entities, reproduction_transaction_schema="__MASKED__"),
    )
    return left == right
