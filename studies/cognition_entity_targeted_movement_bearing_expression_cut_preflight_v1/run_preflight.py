from __future__ import annotations

import copy
import hashlib
import json
import tempfile
from contextlib import contextmanager
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any, Iterator

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
OUTPUT = STUDY / "preflight.json"

from cut import bearing_expression_cut
from se.analysis.parity import _semantic_leaves
from se.cfg import load_config, validate_config
from se.intents import ActionIntentBatch, FailureReason, empty_resolutions
from se.policy import Action, ParametricPolicy, PolicyDecision
from se.runtime.embodied import movement_cost_with_power
from se.runtime.entity_targeted_movement import (
    CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_SCHEMA,
    mediate_current_observed_entity_targeted_move_social,
)
from se.runtime.sim import Simulation
import se.runtime.sim as sim_module
from se.subject_vm.action_candidate import (
    SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
    SubjectVMActionCandidateBatch,
)

MECHANICAL_SEED = 5270001
SOURCE_PATHS = [
    "src/se/runtime/entity_targeted_movement.py",
    "src/se/runtime/sim.py",
    "src/se/runtime/checkpointing.py",
    "src/se/runtime/birth_runtime.py",
    "tests/test_entity_targeted_movement.py",
    "docs/迭代/v0.527_current-observed_entity_targeted_move_social_activation_estimand_v2_source-first审查.md",
    "studies/cognition_entity_targeted_movement_bearing_expression_cut_preflight_v1/cut.py",
    "studies/cognition_entity_targeted_movement_bearing_expression_cut_preflight_v1/run_preflight.py",
]


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical(payload: dict[str, Any]) -> str:
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    ).hexdigest()


def _semantic_exact(left: Any, right: Any, *, prefix: str) -> tuple[bool, int, str | None]:
    a = _semantic_leaves(left, prefix=prefix)
    b = _semantic_leaves(right, prefix=prefix)
    if [x[0] for x in a] != [x[0] for x in b]:
        return False, min(len(a), len(b)), "leaf-path-mismatch"
    for (name, av), (_, bv) in zip(a, b, strict=True):
        if isinstance(av, np.ndarray) or isinstance(bv, np.ndarray):
            if not np.array_equal(np.asarray(av), np.asarray(bv), equal_nan=True):
                return False, len(a), name
        elif av != bv:
            return False, len(a), name
    return True, len(a), None


def _intent(*, target_id: int = 202, target_row: int = 1) -> ActionIntentBatch:
    return ActionIntentBatch(
        intent_id=np.asarray([1001], dtype=np.uint64),
        carrier_index=np.asarray([0], dtype=np.int32),
        carrier_id=np.asarray([101], dtype=np.uint64),
        action=np.asarray([int(Action.MOVE_SOCIAL)], dtype=np.int16),
        target_index=np.asarray([target_row], dtype=np.int32),
        direction_x=np.asarray([0.0], dtype=np.float32),
        direction_y=np.asarray([1.0], dtype=np.float32),
        sampled_probability=np.ones(1, dtype=np.float32),
        submit_tick=0,
        target_entity_id=np.asarray([target_id], dtype=np.uint64),
        candidate_route=np.asarray([True], dtype=bool),
    )


def _pure_kwargs(intent: ActionIntentBatch, *, visible: bool = True, target_id: int = 202):
    return dict(
        schema=CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_SCHEMA,
        active_indices=np.asarray([0, 1], dtype=np.int32),
        partner_entity_ids=np.asarray([[target_id, 0], [101, 0]], dtype=np.uint64),
        partner_mask=np.asarray([[visible, False], [True, False]], dtype=bool),
        world_entity_ids=np.asarray([101, target_id], dtype=np.uint64),
        world_alive=np.asarray([True, True], dtype=bool),
        world_x=np.asarray([10.0, 11.0], dtype=np.float32),
        world_y=np.asarray([10.0, 10.0], dtype=np.float32),
        intents=intent,
        resolutions=empty_resolutions(intent),
        world_width=100.0,
        world_height=100.0,
        periodic=True,
    )


def _plan_equal(left: Any, right: Any) -> bool:
    return all(
        np.array_equal(np.asarray(getattr(left, name)), np.asarray(getattr(right, name)))
        for name in ("requested", "current_observed", "valid_target", "applied", "at_target")
    )


def _pure_cut_audit() -> dict[str, Any]:
    valid = _intent()
    prod_i, prod_r, prod_p = mediate_current_observed_entity_targeted_move_social(**_pure_kwargs(valid))
    import se.runtime.entity_targeted_movement as movement_module
    with bearing_expression_cut() as audit:
        ctl_i, ctl_r, ctl_p = movement_module.mediate_current_observed_entity_targeted_move_social(**_pure_kwargs(valid))
    if not _plan_equal(prod_p, ctl_p):
        raise AssertionError("bearing cut changed production plan")
    if not np.array_equal(prod_r.success, ctl_r.success) or not np.array_equal(prod_r.failure_reason, ctl_r.failure_reason):
        raise AssertionError("bearing cut changed production resolution")
    if prod_p.applied_count != 1 or audit.steering_changed_rows != 1:
        raise AssertionError("valid mechanical fixture lacks steering-changing applied row")
    if not np.allclose([prod_i.direction_x[0], prod_i.direction_y[0]], [1.0, 0.0]):
        raise AssertionError("production pure bearing drift")
    if not np.allclose([ctl_i.direction_x[0], ctl_i.direction_y[0]], [0.0, 1.0]):
        raise AssertionError("control cut did not restore ordinary direction")

    invalid = _intent()
    prod_ii, prod_ir, prod_ip = mediate_current_observed_entity_targeted_move_social(**_pure_kwargs(invalid, visible=False))
    with bearing_expression_cut() as invalid_audit:
        ctl_ii, ctl_ir, ctl_ip = movement_module.mediate_current_observed_entity_targeted_move_social(**_pure_kwargs(invalid, visible=False))
    if not _plan_equal(prod_ip, ctl_ip):
        raise AssertionError("invalid-target cut changed production plan")
    if not np.array_equal(prod_ir.success, ctl_ir.success) or not np.array_equal(prod_ir.failure_reason, ctl_ir.failure_reason):
        raise AssertionError("invalid-target cut changed production resolution")
    if int(ctl_ir.failure_reason[0]) != int(FailureReason.INVALID_TARGET) or bool(ctl_ir.success[0]):
        raise AssertionError("INVALID_TARGET no-fallback drift")
    if invalid_audit.restored_direction_rows != 0:
        raise AssertionError("invalid row was treated as physical expression")
    if not np.array_equal(prod_ii.direction_x, ctl_ii.direction_x) or not np.array_equal(prod_ii.direction_y, ctl_ii.direction_y):
        raise AssertionError("invalid row direction changed under cut")
    return {
        "valid_plan_exact": True,
        "valid_resolution_exact": True,
        "production_direction": [float(prod_i.direction_x[0]), float(prod_i.direction_y[0])],
        "control_direction": [float(ctl_i.direction_x[0]), float(ctl_i.direction_y[0])],
        "valid_cut_audit": audit.payload(),
        "invalid_plan_exact": True,
        "invalid_resolution_exact": True,
        "invalid_failure_reason": "INVALID_TARGET",
        "invalid_cut_audit": invalid_audit.payload(),
    }


def _enabled_cfg():
    base = load_config(PROJECT / "configs/mvp_small.json")
    cfg = replace(
        base,
        run=replace(
            base.run,
            seed=MECHANICAL_SEED,
            ticks=1,
            metrics_period=100,
            checkpoint_period=100,
            full_checkpoint_enabled=True,
        ),
        world=replace(base.world, initial_entities=2, max_entities=4),
        policy=replace(
            base.policy,
            subject_entity_targeted_movement_mediation_schema=CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_SCHEMA,
        ),
    )
    validate_config(cfg)
    return cfg


def _close(sim: Simulation) -> None:
    sim.metrics.close()
    sim.evolution_progress.close()
    sim.knowledge.close()


def _set_mechanical_geometry(sim: Simulation) -> tuple[int, int, int, int]:
    active = np.flatnonzero(sim.entities.alive).astype(np.int32)
    if active.size != 2:
        raise AssertionError("mechanical fixture requires exactly two alive rows")
    carrier, target = int(active[0]), int(active[1])
    sim.entities.x[carrier] = np.float32(10.0)
    sim.entities.y[carrier] = np.float32(10.0)
    sim.entities.x[target] = np.float32(11.0)
    sim.entities.y[target] = np.float32(10.0)
    sim.entities.energy[carrier] = np.float32(10.0)
    sim.entities.energy[target] = np.float32(10.0)
    return carrier, target, int(sim.entities.entity_id[carrier]), int(sim.entities.entity_id[target])


@contextmanager
def _mechanical_runtime_fixture(sim: Simulation, *, target_row: int, target_id: int) -> Iterator[None]:
    original_observe = sim.information.observe
    original_potentials = sim_module.subject_vm_action_potentials
    original_decide = sim.policy.decide

    def observe_current_target(**kwargs):
        info = original_observe(**kwargs)
        mask = np.zeros_like(info.partner_mask, dtype=bool)
        ids = np.zeros_like(info.partner_entity_id, dtype=np.uint64)
        if mask.shape[1] < 1:
            raise AssertionError("mechanical fixture requires one partner slot")
        mask[0, 0] = True
        ids[0, 0] = np.uint64(target_id)
        return replace(info, partner_mask=mask, partner_entity_id=ids)

    def emit_target_candidate(simulation, active_rows, owner_energy, local_resources, information):
        del owner_energy, local_resources, information
        simulation.subject_vm.last_emitted_action_candidates = SubjectVMActionCandidateBatch(
            schema=SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
            rows=np.asarray([active_rows[0]], dtype=np.int32),
            action_ids=np.asarray([int(Action.MOVE_SOCIAL)], dtype=np.int16),
            entity_reference_slots=np.asarray([0], dtype=np.int16),
            argument_coordinates=np.asarray([[-1]], dtype=np.int16),
            cognition_ordinals=np.asarray([1], dtype=np.int32),
            entity_reference_entity_ids=np.asarray([target_id], dtype=np.uint64),
        )
        return None

    def decide_move_social(**kwargs):
        active_rows = np.asarray(kwargs["active"], dtype=np.int32)
        n = int(active_rows.size)
        action = np.full(n, int(Action.REST), dtype=np.int16)
        action[0] = int(Action.MOVE_SOCIAL)
        direction_x = np.zeros(n, dtype=np.float32)
        direction_y = np.zeros(n, dtype=np.float32)
        direction_y[0] = np.float32(1.0)
        selected_partner = np.full(n, -1, dtype=np.int32)
        selected_partner[0] = int(target_row)
        logits = np.zeros((n, len(Action)), dtype=np.float32)
        mask = np.ones_like(logits, dtype=bool)
        return PolicyDecision(
            action=action,
            probability=np.ones(n, dtype=np.float32),
            entropy=np.zeros(n, dtype=np.float32),
            direction_x=direction_x,
            direction_y=direction_y,
            selected_partner=selected_partner,
            logits=logits,
            features=np.zeros((n, ParametricPolicy.STRATEGY_FEATURES), dtype=np.float32),
            action_mask=mask,
            genetic_logits=logits.copy(),
            knowledge_logits=logits.copy(),
        )

    sim.information.observe = observe_current_target
    sim_module.subject_vm_action_potentials = emit_target_candidate
    sim.policy.decide = decide_move_social
    try:
        yield
    finally:
        sim.information.observe = original_observe
        sim_module.subject_vm_action_potentials = original_potentials
        sim.policy.decide = original_decide


def _intent_non_direction_exact(t: ActionIntentBatch, c: ActionIntentBatch) -> tuple[bool, int, str | None]:
    masked = replace(c, direction_x=np.asarray(t.direction_x).copy(), direction_y=np.asarray(t.direction_y).copy())
    return _semantic_exact(t, masked, prefix="intents")


def _entity_noncut_exact(t: Simulation, c: Simulation, carrier: int) -> tuple[bool, list[str]]:
    failures: list[str] = []
    capacity = int(t.entities.alive.size)
    for name, left in vars(t.entities).items():
        right = getattr(c.entities, name, None)
        if not isinstance(left, np.ndarray) or not isinstance(right, np.ndarray) or left.shape != right.shape:
            continue
        if left.ndim < 1 or left.shape[0] != capacity:
            continue
        a = left.copy()
        b = right.copy()
        if name in {"x", "y", "vx", "vy"}:
            a[carrier] = b[carrier]
        if not np.array_equal(a, b, equal_nan=True):
            failures.append(name)
    return not failures, failures


def _observer_snapshot(sim: Simulation, *, carrier: int, target_id: int) -> dict[str, Any]:
    if sim.last_intents is None or sim.last_resolutions is None or sim.last_information is None:
        raise AssertionError("observer snapshot missing runtime surfaces")
    intents = sim.last_intents
    row = int(np.flatnonzero(np.asarray(intents.carrier_index, dtype=np.int32) == carrier)[0])
    observed = bool(
        np.any(
            np.asarray(sim.last_information.partner_mask[0], dtype=bool)
            & (np.asarray(sim.last_information.partner_entity_id[0], dtype=np.uint64) == np.uint64(target_id))
        )
    )
    allocation = sim.last_birth_allocation
    joint = allocation.requests.joint_participation if allocation is not None else None
    joint_pairs: list[list[int]] = []
    if joint is not None:
        for a, b in zip(
            np.asarray(joint.participant_a_entity_ids, dtype=np.uint64).tolist(),
            np.asarray(joint.participant_b_entity_ids, dtype=np.uint64).tolist(),
            strict=True,
        ):
            joint_pairs.append([int(a), int(b)])
    return {
        "candidate_route": bool(np.asarray(intents.candidate_route, dtype=bool)[row]),
        "action": int(intents.action[row]),
        "target_entity_id": int(intents.target_entity_id[row]),
        "same_tick_current_observed": observed,
        "resolution_success": bool(sim.last_resolutions.success[row]),
        "resolution_failure_reason": int(sim.last_resolutions.failure_reason[row]),
        "joint_parent_entity_id_pairs": joint_pairs,
        "birth_count": int(allocation.size) if allocation is not None else 0,
    }


def _common_prehistory_audit() -> dict[str, Any]:
    cfg = _enabled_cfg()
    with tempfile.TemporaryDirectory(prefix="se-target-bearing-cut-preflight-") as td:
        root = Path(td)
        source = Simulation(cfg, root / "source", backend="cpu")
        carrier, target, carrier_id, target_id = _set_mechanical_geometry(source)
        checkpoint = root / "tick_start.sechk"
        source.save_full_checkpoint(checkpoint)
        source_state = copy.deepcopy(source._full_checkpoint_state())
        _close(source)

        t = Simulation.from_checkpoint(checkpoint, root / "T", backend="cpu", until_tick=1)
        c = Simulation.from_checkpoint(checkpoint, root / "C", backend="cpu", until_tick=1)
        try:
            if t.cfg != c.cfg or t.cfg != cfg:
                raise AssertionError("same-enabled config drift")
            pre_exact, pre_leaves, pre_first = _semantic_exact(t._full_checkpoint_state(), c._full_checkpoint_state(), prefix="simulation")
            if not pre_exact:
                raise AssertionError(f"duplicate branch prestate drift: {pre_first}")
            source_exact, source_leaves, source_first = _semantic_exact(source_state, t._full_checkpoint_state(), prefix="simulation")
            if not source_exact:
                raise AssertionError(f"restored checkpoint drift: {source_first}")

            t_before = (float(t.entities.x[carrier]), float(t.entities.y[carrier]), float(t.entities.energy[carrier]))
            with _mechanical_runtime_fixture(t, target_row=target, target_id=target_id):
                t_stats = t.step()
            c_before = (float(c.entities.x[carrier]), float(c.entities.y[carrier]), float(c.entities.energy[carrier]))
            with _mechanical_runtime_fixture(c, target_row=target, target_id=target_id):
                with bearing_expression_cut() as cut_audit:
                    c_stats = c.step()

            if (t_stats.entity_targeted_move_social_requested, t_stats.entity_targeted_move_social_applied, t_stats.entity_targeted_move_social_invalid_target) != (1, 1, 0):
                raise AssertionError("treatment production accounting drift")
            if (c_stats.entity_targeted_move_social_requested, c_stats.entity_targeted_move_social_applied, c_stats.entity_targeted_move_social_invalid_target) != (1, 1, 0):
                raise AssertionError("control would-be production accounting drift")
            if cut_audit.would_be_applied_rows != 1 or cut_audit.restored_direction_rows != 1 or cut_audit.steering_changed_rows != 1:
                raise AssertionError("control cut did not isolate one steering-changing applied row")

            t_row = int(np.flatnonzero(np.asarray(t.last_intents.carrier_index) == carrier)[0])
            c_row = int(np.flatnonzero(np.asarray(c.last_intents.carrier_index) == carrier)[0])
            t_direction = [float(t.last_intents.direction_x[t_row]), float(t.last_intents.direction_y[t_row])]
            c_direction = [float(c.last_intents.direction_x[c_row]), float(c.last_intents.direction_y[c_row])]
            if not np.allclose(t_direction, [1.0, 0.0]):
                raise AssertionError("treatment did not express target bearing")
            if not np.allclose(c_direction, [0.0, 1.0]):
                raise AssertionError("control did not preserve ordinary direction")
            t_delta = [float(t.entities.x[carrier]) - t_before[0], float(t.entities.y[carrier]) - t_before[1]]
            c_delta = [float(c.entities.x[carrier]) - c_before[0], float(c.entities.y[carrier]) - c_before[1]]
            if not (t_delta[0] > 0.0 and abs(t_delta[1]) < 1e-6):
                raise AssertionError("treatment world displacement does not follow target bearing")
            if not (c_delta[1] > 0.0 and abs(c_delta[0]) < 1e-6):
                raise AssertionError("control world displacement does not follow ordinary direction")

            res_exact, res_leaves, res_first = _semantic_exact(t.last_resolutions, c.last_resolutions, prefix="resolutions")
            if not res_exact:
                raise AssertionError(f"T/C resolution drift: {res_first}")
            intents_exact, intent_leaves, intent_first = _intent_non_direction_exact(t.last_intents, c.last_intents)
            if not intents_exact:
                raise AssertionError(f"T/C non-direction intent drift: {intent_first}")
            noncut_exact, entity_failures = _entity_noncut_exact(t, c, carrier)
            if not noncut_exact:
                raise AssertionError(f"entity state leaked beyond movement vector/position: {entity_failures}")

            moved = np.asarray([True], dtype=bool)
            expected_cost, _ = movement_cost_with_power(moved, np.ones(1, dtype=np.float32), cfg.entities.movement_cost)
            t_energy_delta = t_before[2] - float(t.entities.energy[carrier])
            c_energy_delta = c_before[2] - float(c.entities.energy[carrier])
            if abs(t_energy_delta - c_energy_delta) > 1e-6:
                raise AssertionError("movement energy debit differs across bearing-only cut")
            if float(expected_cost[0]) <= 0.0:
                raise AssertionError("mechanical movement cost fixture is not paid")

            t_obs = _observer_snapshot(t, carrier=carrier, target_id=target_id)
            c_obs = _observer_snapshot(c, carrier=carrier, target_id=target_id)
            if t_obs != c_obs:
                raise AssertionError("observer identity surfaces drift outside physical direction")
            if not (t_obs["candidate_route"] and t_obs["same_tick_current_observed"] and t_obs["resolution_success"]):
                raise AssertionError("observer did not reconstruct natural-request prerequisites")

            return {
                "same_enabled_config": True,
                "checkpoint_tick": 0,
                "branch_prestate_semantic_exact": True,
                "branch_prestate_semantic_leaf_count": pre_leaves,
                "restored_source_semantic_exact": True,
                "restored_source_semantic_leaf_count": source_leaves,
                "carrier_entity_id": carrier_id,
                "target_entity_id": target_id,
                "ordinary_direction": [0.0, 1.0],
                "target_bearing": [1.0, 0.0],
                "treatment_last_intent_direction": t_direction,
                "control_last_intent_direction": c_direction,
                "treatment_world_displacement": t_delta,
                "control_world_displacement": c_delta,
                "treatment_would_be_accounting": {
                    "requested": int(t_stats.entity_targeted_move_social_requested),
                    "applied": int(t_stats.entity_targeted_move_social_applied),
                    "invalid": int(t_stats.entity_targeted_move_social_invalid_target),
                },
                "control_would_be_accounting": {
                    "requested": int(c_stats.entity_targeted_move_social_requested),
                    "applied": int(c_stats.entity_targeted_move_social_applied),
                    "invalid": int(c_stats.entity_targeted_move_social_invalid_target),
                },
                "control_cut_audit": cut_audit.payload(),
                "resolutions_semantic_exact": True,
                "resolutions_semantic_leaf_count": res_leaves,
                "non_direction_intents_semantic_exact": True,
                "non_direction_intents_semantic_leaf_count": intent_leaves,
                "entity_noncut_state_exact": True,
                "entity_noncut_failures": entity_failures,
                "treatment_energy_debit": t_energy_delta,
                "control_energy_debit": c_energy_delta,
                "energy_debit_exact": True,
                "ordinary_paid_movement_cost": float(expected_cost[0]),
                "observer_snapshot": t_obs,
                "mechanical_simulation_instances": 3,
                "mechanical_world_step_calls": 2,
            }
        finally:
            _close(t)
            _close(c)


def build_report() -> dict[str, Any]:
    pure = _pure_cut_audit()
    branch = _common_prehistory_audit()
    source_hashes = {path: _sha(PROJECT / path) for path in SOURCE_PATHS}
    report: dict[str, Any] = {
        "schema": "subjectevolution-current-observed-entity-targeted-move-social-bearing-expression-cut-common-prehistory-preflight-v1",
        "status": "PASS",
        "classification": "BEARING_ONLY_EXPRESSION_CUT_COMMON_PREHISTORY_MECHANICALLY_QUALIFIED_PREREGISTRATION_NEXT_NO_SCIENCE",
        "mechanical_seed": MECHANICAL_SEED,
        "mechanical_seed_is_future_panel_seed": False,
        "source_sha256": source_hashes,
        "pure_cut_contract": pure,
        "common_prehistory_contract": branch,
        "execution_boundary": {
            "fresh_scientific_runs": 0,
            "fresh_scientific_world_steps": 0,
            "scientific_assessment_performed": False,
            "fresh_panel_authorized": False,
            "shared_runtime_change": False,
            "shared_config_change": False,
            "selection_qualification": False,
            "V7_authorized": False,
        },
        "observer_contract": {
            "target_or_anchor_reads_structural_class": False,
            "target_or_anchor_reads_genotype_lineage_fitness": False,
            "candidate_route_action_target_current_detection_observable": True,
            "resolution_observable": True,
            "target_pair_contact_observable_from_stable_ids_and_positions": True,
            "reproduction_proposal_acceptance_observable": True,
            "joint_parent_entity_ids_observable_from_last_birth_allocation": True,
            "structural_class_allowed_observer_only_downstream": True,
        },
        "next_p0": "PREREGISTER_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_COMMON_PREHISTORY_CAUSAL_PANEL",
        "claim_boundary": "Mechanical/nonfresh cut and branch qualification only. No natural supply frequency, scientific contact/reproduction/fitness effect, panel seed/window/horizon/effect gate, Selection or V7 qualification is established.",
    }
    report["canonical_sha256"] = _canonical(report)
    return report


def main() -> None:
    report = build_report()
    OUTPUT.write_text(json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": report["status"],
        "classification": report["classification"],
        "canonical_sha256": report["canonical_sha256"],
        "mechanical_world_step_calls": report["common_prehistory_contract"]["mechanical_world_step_calls"],
        "next_p0": report["next_p0"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
