"""SG-11D matched next-episode locus-specific behavioral rewrite smoke.

The experiment reuses SG-11A/B/C credit and guarded-write provenance.  It does
not infer attribution from behavior.  Instead, after SG-11C commits an exact
historical target, SG-11D reads that same live target before the configured
rollback and routes the binary readout into one frozen physical actuator:

* target 101 -> custody exposure choice (exposed vs contained),
* target 102 -> one-step defensive avoidance displacement.

These mappings are experiment protocol fixtures, not world semantics or claims
that the subject has independently invented pockets or defense.  They qualify
only the write->behavior causal bridge.  The next matched episode is evaluated
at tick 101 and the original graph parameter is rolled back at tick 102.
"""
from __future__ import annotations

import argparse
from dataclasses import replace
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..cfg import load_config
from ..env.object_custody import ObjectCustodyMode
from ..runtime.sim import Simulation
from ..subject_vm import LOCAL_ELIGIBILITY_FLAG, SubjectVMRuntime, snapshot_pre_activation_target_candidates
from ..subject_vm.attribution_behavior import audit_payload as behavior_audit, read_binary_behavior_from_target
from ..subject_vm.attribution_credit import select_historical_credit_locus
from ..subject_vm.attribution_episode import ATTRIBUTION_CONTROL_MODES
from ..subject_vm.attribution_live_write import (
    SubjectVMHistoricalWriteTarget,
    capture_historical_write_target,
    commit_selected_historical_write,
    prepare_selected_historical_write,
)
from .subject_vm_thought_event_sg11a_attribution_episode import _separating_tick
from .subject_vm_thought_event_sg11b_historical_credit import _build_panel
from .subject_vm_thought_event_sg11c_guarded_live_write import _vm_cfg

SG11D_SMOKE_SCHEMA = "se-subject-vm-thought-event-sg11d-behavioral-rewrite-smoke-v1"
EARLY_TARGET_ID = 101
LATE_TARGET_ID = 102
NEXT_EPISODE_TICK = 101
ROLLBACK_TICK = 102
BEHAVIOR_DRAW = 0.5
BEHAVIOR_GAIN = 8.0


def _runtime() -> SubjectVMRuntime:
    runtime = SubjectVMRuntime.initialize(
        _vm_cfg(), entity_capacity=1, active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([5001], dtype=np.uint64), subject_ids=np.asarray([7001], dtype=np.uint64),
    )
    assert runtime.storage is not None
    storage = runtime.storage
    storage.node_expressed[0, :2] = True
    storage.node_id[0, 0] = np.uint32(EARLY_TARGET_ID)
    storage.node_id[0, 1] = np.uint32(LATE_TARGET_ID)
    # Both behavior-causal targets straddle the same neutral actuator boundary
    # under the existing +0.2 SG-11C bounded write.
    storage.node_bias[0, :2] = np.float32(-0.10)
    return runtime


def _historical_targets(runtime: SubjectVMRuntime, event_ids: tuple[int, ...]) -> dict[int, SubjectVMHistoricalWriteTarget]:
    assert runtime.storage is not None
    storage = runtime.storage
    storage.node_plasticity_flags[0, :2] = np.uint8(LOCAL_ELIGIBILITY_FLAG)
    result: dict[int, SubjectVMHistoricalWriteTarget] = {}
    for event_id in event_ids:
        original_early = int(event_id) % 2 == 1
        storage.node_eligibility_value[0, :2] = np.float32(0.0)
        storage.node_eligibility_age[0, :2] = np.uint16(0)
        slot = 0 if original_early else 1
        storage.node_eligibility_value[0, slot] = np.float32(0.5)
        storage.node_eligibility_age[0, slot] = np.uint16(2)
        candidates = snapshot_pre_activation_target_candidates(
            storage, rows=np.asarray([0], dtype=np.int32), tick=50 + int(event_id), cfg=runtime.cfg.target_binding,
        )
        result[int(event_id)] = capture_historical_write_target(
            event_id=int(event_id), row=0, candidates=candidates, candidate_row=0,
            family=0, family_proposal=1.0,
        )
    return result


def _physical_sim(root: Path, output: Path) -> Simulation:
    cfg = load_config(root / "configs/mvp_short_object_custody_contested_access_v1.json")
    cfg = replace(cfg, world=replace(cfg.world, initial_entities=32, max_entities=64), run=replace(cfg.run, ticks=4))
    sim = Simulation(cfg, output, backend="cpu")
    actor, carrier = 0, 1
    sim.entities.genotype[actor, 0] = np.float32(1.0)
    sim.entities.information_store[actor] = np.float32(1.0)
    sim.entities.genotype[[actor, carrier], 5] = np.float32(0.0)
    sim.entities.energy[[actor, carrier]] = np.float32(sim.cfg.entities.max_energy)
    sim.entities.integrity[[actor, carrier]] = np.float32(1.0)
    return sim


def _exposure_episode(root: Path, output: Path, *, before_active: bool, after_active: bool) -> dict[str, Any]:
    sim = _physical_sim(root, output)
    custody = sim.environment.object_custody_system
    store = sim.environment.object_store
    oid = int(store.object_id[0]); actor, carrier = 0, 1
    actor_id = int(sim.entities.entity_id[actor]); carrier_id = int(sim.entities.entity_id[carrier])
    base = dict(cfg=sim.cfg, entities=sim.entities, actor_row=actor, carrier_row=carrier, object_id=oid)
    exposed0 = custody.contested_access(mode=int(ObjectCustodyMode.ATTACHED_EXPOSED), tick=1, **base)
    contained0 = custody.contested_access(mode=int(ObjectCustodyMode.ATTACHED_CONTAINED), tick=1, **base)
    tick = _separating_tick(
        custody, actor_id=actor_id, carrier_id=carrier_id, object_id=oid,
        low=contained0.probability, high=exposed0.probability,
    )
    def outcome(active: bool) -> dict[str, Any]:
        mode = int(ObjectCustodyMode.ATTACHED_CONTAINED if active else ObjectCustodyMode.ATTACHED_EXPOSED)
        result = custody.contested_access(mode=mode, tick=tick, **base)
        return {
            "contained": bool(active), "mode": mode, "detected": result.detected,
            "access_allowed": result.allowed, "access_probability": result.probability,
            "draw": result.draw,
        }
    before = outcome(before_active); after = outcome(after_active)
    return {
        "actuator": "custody-exposure-choice",
        "experiment_actuator_only": True,
        "same_contest_draw": before["draw"] == after["draw"],
        "separating_tick": tick,
        "before": before,
        "after": after,
    }


def _defense_episode(root: Path, output: Path, *, before_active: bool, after_active: bool) -> dict[str, Any]:
    sim = _physical_sim(root, output)
    actor, carrier = 0, 1
    radius = float(sim.cfg.environment.environment_subject_object_contact_radius)
    # Matched initial state sits barely inside contact.  The active actuator is
    # one ordinary base-speed step directly away from the actor.
    sim.entities.x[actor] = np.float32(10.0); sim.entities.y[actor] = np.float32(10.0)
    sim.entities.x[carrier] = np.float32(10.0 + radius - 0.10); sim.entities.y[carrier] = np.float32(10.0)
    gene = float(np.clip(sim.entities.genotype[carrier, 5], -1.0, 1.0))
    step = 0.35 + 0.10 * gene
    oid = int(sim.environment.object_store.object_id[0])
    custody = sim.environment.object_custody_system
    actor_id = int(sim.entities.entity_id[actor]); carrier_id = int(sim.entities.entity_id[carrier])
    # Freeze one matched next-episode tick where an in-contact exposed contest
    # would succeed.  The post-write arm uses the same tick but may remove the
    # contact opportunity through the behavioral displacement.
    contest_tick = _separating_tick(
        custody, actor_id=actor_id, carrier_id=carrier_id, object_id=oid, low=0.0, high=0.5
    )
    def outcome(active: bool) -> dict[str, Any]:
        cx = float(sim.entities.x[carrier]) + (step if active else 0.0)
        cy = float(sim.entities.y[carrier])
        distance = float(np.hypot(cx - float(sim.entities.x[actor]), cy - float(sim.entities.y[actor])))
        contact = distance <= radius + 1e-12
        access = False
        probability = None
        draw = None
        if contact:
            result = custody.contested_access(
                cfg=sim.cfg, entities=sim.entities, actor_row=actor, carrier_row=carrier,
                object_id=oid, mode=int(ObjectCustodyMode.ATTACHED_EXPOSED), tick=contest_tick,
            )
            access = bool(result.allowed); probability = float(result.probability); draw = float(result.draw)
        return {
            "avoidance": bool(active), "distance": distance, "contact": bool(contact),
            "access_allowed": bool(access), "access_probability": probability, "draw": draw,
        }
    return {
        "actuator": "one-step-defensive-avoidance",
        "experiment_actuator_only": True,
        "contact_radius": radius,
        "base_speed_step": step,
        "contest_tick": contest_tick,
        "before": outcome(before_active),
        "after": outcome(after_active),
    }


def _mode_result(*, root: Path, output: Path, world: str, mode: str) -> dict[str, Any]:
    records, token_lookup, _specs, _arena, _episode_ledger = _build_panel(
        root=root, world=world, output=output, control_mode=mode,
    )
    selection = select_historical_credit_locus(
        records, token_lookup=lambda event_id: token_lookup[event_id],
        min_score=0.50, min_margin=0.20, min_samples=4,
    )
    runtime = _runtime(); assert runtime.storage is not None and runtime.live_write_ledger is not None
    storage = runtime.storage; ledger = runtime.live_write_ledger
    event_ids = tuple(sorted({int(r.early_event_id) for r in records} | {int(r.late_event_id) for r in records}))
    targets = _historical_targets(runtime, event_ids)
    prep = prepare_selected_historical_write(
        storage, selection=selection, target_lookup=targets.__getitem__,
        update_cfg=runtime.cfg.update_safety, transaction_cfg=runtime.cfg.transaction,
    )
    target = prep.consensus_target
    before = None if target is None else read_binary_behavior_from_target(
        storage, target=target, draw=BEHAVIOR_DRAW, gain=BEHAVIOR_GAIN,
    )
    commit = commit_selected_historical_write(
        storage, selection=selection, preparation=prep, live_write_ledger=ledger, tick=100,
    )
    after = None if target is None else read_binary_behavior_from_target(
        storage, target=target, draw=BEHAVIOR_DRAW, gain=BEHAVIOR_GAIN,
    )
    physical = None
    if target is not None and before is not None and after is not None:
        if int(target.target_id) == EARLY_TARGET_ID:
            physical = _exposure_episode(root, output / f"{world}-{mode}-exposure", before_active=before.active, after_active=after.active)
        elif int(target.target_id) == LATE_TARGET_ID:
            physical = _defense_episode(root, output / f"{world}-{mode}-defense", before_active=before.active, after_active=after.active)
        else:
            raise RuntimeError("SG-11D unrecognized behavior target id")
    rollback = None
    if commit.committed:
        usage = ledger.rollback_due(storage, rows=np.asarray([0], dtype=np.int32), tick=ROLLBACK_TICK)
        rollback = {
            "rolled_back_transactions": usage.rolled_back_transactions,
            "rolled_back_targets": usage.rolled_back_targets,
            "failed_transactions": usage.failed_transactions,
        }
    return {
        "selection": {
            "selected": selection.selected, "selected_locus": selection.selected_locus,
            "selected_event_ids": list(selection.selected_event_ids), "plasticity_enabled": selection.plasticity_enabled,
            "early_score": selection.early_score, "late_score": selection.late_score,
        },
        "target_id": None if target is None else int(target.target_id),
        "commit": {"committed": commit.committed, "authorized": commit.authorized, "reason": commit.reason},
        "behavior_before": None if before is None else before.__dict__,
        "behavior_after": None if after is None else after.__dict__,
        "behavior_changed": bool(before is not None and after is not None and before.active != after.active),
        "physical_next_episode": physical,
        "rollback": rollback,
    }


def run_smoke(*, output: Path) -> dict[str, Any]:
    root = Path(__file__).resolve().parents[3]
    output.mkdir(parents=True, exist_ok=True)
    worlds = {
        world: {mode: _mode_result(root=root, output=output, world=world, mode=mode) for mode in ATTRIBUTION_CONTROL_MODES}
        for world in ("exposure-causal", "defense-causal")
    }
    report = {
        "schema": SG11D_SMOKE_SCHEMA,
        "stage": "SG-11D",
        "formal_evidence": False,
        "behavior_readout": behavior_audit(),
        "worlds": worlds,
        "credit_selection_executed": True,
        "guarded_live_write_executed": True,
        "matched_next_episode_readout_executed": True,
        "ordinary_runtime_behavior_owner": False,
        "persistent_learning_authorized": False,
        "general_causal_reasoning_authorized": False,
        "claim_boundary": "temporary exact-write to matched next-episode experiment-actuator behavior bridge only; no ordinary-runtime endogenous behavior or persistence qualification",
    }
    (output / "sg11d_smoke_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    smoke = sub.add_parser("smoke"); smoke.add_argument("--output", required=True)
    args = parser.parse_args()
    if args.cmd == "smoke":
        print(json.dumps(run_smoke(output=Path(args.output)), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
