"""CAT-W1A ordinary-policy observable-cue shortcut audit.

This stage is an early hard-stop before ecological turnover or chronic feedback
selection.  CAT-W0R already established that containment has objective physical
leverage when the world is in contest versus quiet conditions.  W1A asks a more
basic identifiability question: if that condition is represented by the ordinary
runtime's already-existing local ``partner_exists`` feature, can a fixed inherited
memoryless policy reproduce the context-sensitive containment schedule without
Subject Graph feedback, knowledge, memory updates, or learning?

If yes, the candidate context is rejected as a feedback-selection task.  The
result does not reject feedback learning generally; it rejects only this cheap
observable-cue formulation before any long-run selection experiment is run.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..cfg import load_config, validate_config
from ..env.object_custody import ObjectCustodyTransition
from ..policy import Action
from ..runtime.sim import Simulation
from ..subjects.object_custody_action import (
    SUBJECT_OBJECT_CUSTODY_ACTION_SCHEMA,
    build_subject_object_custody_action_request,
)
from .subject_vm_short_paired_study import _sha256_file, _write_json

STAGE = "CAT-W1A"
TARGET_SCHEMA = "se-catalytic-custody-w1-observable-cue-shortcut-target-v1"
RESULT_SCHEMA = "se-catalytic-custody-w1-observable-cue-shortcut-result-v1"
PARENT_MAIN_SHA = "373b6d8cbc3c5ce28267bb34bd01e30a19c4d020"
W0R_TARGET_SHA256 = "6a5dfe670c222369b5db2e7b4f030a533e0588e98661cdcdcdf7d0ad1b610c0a"
W0R_RESULT_SHA256 = "58ffdfa06874f563d5a52ffc98b757dc805b1ff10d91866c924197ac3cf2f825"
BASE_CONFIG = "configs/mvp_short_object_custody_contested_access_v1.json"
SEEDS = (
    1145506213,
    751759370,
    918874337,
    1231965039,
    1192464338,
    1200162823,
    577654220,
    413564935,
)
POLICIES = ("memoryless-cue", "always-contained", "always-exposed", "frozen-random")
RECODINGS = ("rest-contained", "signal-contained")


def _derived_seeds() -> tuple[int, ...]:
    return tuple(
        int.from_bytes(
            hashlib.sha256(
                f"{PARENT_MAIN_SHA[:8]}|{STAGE}|observable-cue-shortcut|{index}".encode("ascii")
            ).digest()[:4],
            "big",
        )
        & 0x7FFFFFFF
        for index in range(8)
    )


if SEEDS != _derived_seeds():
    raise RuntimeError("CAT-W1A frozen seeds do not match derivation")


@dataclass(frozen=True)
class Parameters:
    episodes: int = 64
    cue_period: int = 2
    cue_phase: int = 0
    partner_samples: int = 4
    cue_entity_count: int = 10
    required_shortcut_sources: int = 7
    required_memoryless_correct_episodes: int = 64
    signal_cost: float = 0.0

    def validate(self) -> None:
        if self.episodes != 64 or (self.cue_period, self.cue_phase) != (2, 0):
            raise ValueError("CAT-W1A frozen context schedule changed")
        if (self.partner_samples, self.cue_entity_count) != (4, 10):
            raise ValueError("CAT-W1A frozen observable-cue geometry changed")
        if self.required_shortcut_sources != 7 or self.required_memoryless_correct_episodes != 64:
            raise ValueError("CAT-W1A frozen shortcut gate changed")
        if self.signal_cost != 0.0:
            raise ValueError("CAT-W1A REST/SIGNAL base-cost equivalence changed")


def _action_map(recoding: str) -> tuple[int, ...]:
    values = [int(ObjectCustodyTransition.NONE)] * len(Action)
    if recoding == "rest-contained":
        values[int(Action.REST)] = int(ObjectCustodyTransition.ATTACHED_CONTAINED)
        values[int(Action.SIGNAL)] = int(ObjectCustodyTransition.ATTACHED_EXPOSED)
    elif recoding == "signal-contained":
        values[int(Action.REST)] = int(ObjectCustodyTransition.ATTACHED_EXPOSED)
        values[int(Action.SIGNAL)] = int(ObjectCustodyTransition.ATTACHED_CONTAINED)
    else:
        raise ValueError(f"unknown CAT-W1A recoding {recoding!r}")
    return tuple(values)


def _formal_cfg(*, seed: int, recoding: str, p: Parameters):
    base = load_config(BASE_CONFIG)
    cfg = replace(
        base,
        run=replace(base.run, seed=int(seed), ticks=1),
        world=replace(base.world, initial_entities=1 + p.cue_entity_count, max_entities=1 + p.cue_entity_count),
        entities=replace(base.entities, signal_cost=float(p.signal_cost)),
        information=replace(
            base.information,
            channel_loss=0.0,
            receiver_noise=0.0,
            classification_error=0.0,
        ),
        policy=replace(
            base.policy,
            partner_samples=int(p.partner_samples),
            subject_object_custody_action_schema=SUBJECT_OBJECT_CUSTODY_ACTION_SCHEMA,
            subject_object_custody_action_map=_action_map(recoding),
        ),
    )
    validate_config(cfg)
    return cfg


def _set_strategy(sim: Simulation, *, row: int, policy: str, recoding: str) -> None:
    strategy = sim.entities.genotype[
        row, sim.policy.STRATEGY_START : sim.policy.STRATEGY_STOP
    ].reshape(len(Action), sim.policy.STRATEGY_FEATURES)
    strategy[:] = np.float32(0.0)
    strategy[:, 0] = np.float32(-40.0)
    amap = _action_map(recoding)
    contained_action = int(next(i for i, value in enumerate(amap) if value == int(ObjectCustodyTransition.ATTACHED_CONTAINED)))
    exposed_action = int(next(i for i, value in enumerate(amap) if value == int(ObjectCustodyTransition.ATTACHED_EXPOSED)))

    if policy == "memoryless-cue":
        # feature 0 = bias; feature 9 = ordinary runtime partner_exists.
        # No memory, knowledge, Subject Graph, event history, outcome, or tick
        # coordinate participates in this classifier.
        strategy[contained_action, 0] = np.float32(-16.0)
        strategy[contained_action, 9] = np.float32(32.0)
        strategy[exposed_action, 0] = np.float32(16.0)
        strategy[exposed_action, 9] = np.float32(-32.0)
    elif policy == "always-contained":
        strategy[contained_action, 0] = np.float32(24.0)
    elif policy == "always-exposed":
        strategy[exposed_action, 0] = np.float32(24.0)
    elif policy == "frozen-random":
        strategy[contained_action, 0] = np.float32(0.0)
        strategy[exposed_action, 0] = np.float32(0.0)
    else:
        raise ValueError(f"unknown CAT-W1A policy {policy!r}")


def _stage_geometry(sim: Simulation, *, cue_present: bool, carrier: int, object_index: int) -> None:
    cfg = sim.cfg
    entities = sim.entities
    store = sim.environment.object_store
    custody = sim.environment.object_custody_system
    cell_w = float(cfg.world.width) / int(cfg.world.grid_x)
    cell_h = float(cfg.world.height) / int(cfg.world.grid_y)
    cx = int(cfg.world.grid_x // 2)
    cy = int(cfg.world.grid_y // 2)
    entities.x[carrier] = np.float32((cx + 0.5) * cell_w)
    entities.y[carrier] = np.float32((cy + 0.5) * cell_h)
    entities.energy[:] = np.float32(cfg.entities.max_energy)
    entities.integrity[:] = np.float32(1.0)
    entities.fertility[:] = np.float32(0.0)

    if cue_present:
        offsets = (
            (-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0),
            (-1, 1), (0, 1), (1, 1), (0, 0), (0, 0),
        )
        for row, (dx, dy) in enumerate(offsets, start=1):
            entities.x[row] = np.float32(((cx + dx) % cfg.world.grid_x + 0.5) * cell_w)
            entities.y[row] = np.float32(((cy + dy) % cfg.world.grid_y + 0.5) * cell_h)
    else:
        for row in range(1, entities.alive.size):
            entities.x[row] = np.float32(1.5 * cell_w)
            entities.y[row] = np.float32(1.5 * cell_h)

    oid = int(store.object_id[object_index])
    if int(store.carrier_entity_id[object_index]) != 0:
        custody.stage_release(store, object_id=oid)
    store.x[object_index] = entities.x[carrier]
    store.y[object_index] = entities.y[carrier]
    for other in range(store.count):
        if other != object_index:
            store.x[other] = np.float32(0.5 * cell_w)
            store.y[other] = np.float32(0.5 * cell_h)
    custody.stage_attach(
        store,
        object_id=oid,
        carrier_entity_id=int(entities.entity_id[carrier]),
        contained=False,
    )
    sim.environment.sync_object_custody(entities)


def _observe_and_request(
    sim: Simulation, *, policy: str, recoding: str, episode: int, cue_present: bool
) -> dict[str, Any]:
    carrier = 0
    object_index = 0
    _stage_geometry(sim, cue_present=cue_present, carrier=carrier, object_index=object_index)
    _set_strategy(sim, row=carrier, policy=policy, recoding=recoding)
    sim.tick = int(episode)

    active = sim.spatial.build(sim.entities.x, sim.entities.y, sim.entities.alive)
    cells = sim.spatial.entity_cells[active]
    partners = sim.spatial.sample_partners(
        active,
        sim.entities.entity_id,
        sim.cfg.run.seed,
        int(episode),
        sim.cfg.policy.partner_samples,
    )
    info = sim.information.observe(
        active=active,
        stable_ids=sim.entities.entity_id,
        cell_ids=cells,
        partners=partners,
        energy=sim.entities.energy,
        group_id=sim.social.group_id,
        sensor_quality=sim.entities.sensor_quality(),
        run_seed=sim.cfg.run.seed,
        tick=int(episode),
    )
    sim._attach_environment_observation(info=info, active=active, cell_ids=cells)
    zeros = np.zeros(sim.entities.alive.size, dtype=np.float32)
    decision = sim.policy.decide(
        active=active,
        stable_ids=sim.entities.entity_id,
        energy=sim.entities.energy,
        integrity=sim.entities.integrity,
        fertility=sim.entities.fertility,
        genotype=sim.entities.genotype,
        memory=sim.entities.memory,
        local_resources=sim.environment.cell_values(cells),
        resource_gradient=(zeros, zeros),
        danger_gradient=(zeros, zeros),
        group_direction=(zeros, zeros),
        partners=partners,
        info=info,
        run_seed=sim.cfg.run.seed,
        tick=int(episode),
        knowledge_plan=None,
        position_x=sim.entities.x,
        position_y=sim.entities.y,
        subject_vm_potentials=None,
    )
    request = build_subject_object_custody_action_request(
        system=sim.subject_object_custody_action_system,
        decision=decision,
        # REST and zero-cost SIGNAL are both unconditional successful base
        # resolutions in the ordinary resolver.  A separate regression test
        # freezes that exact equivalence; no outcome-conditioned gate is used.
        base_action_success=np.ones(active.size, dtype=bool),
        observation=info.environment_observation,
        contact_radius=sim.cfg.environment.environment_subject_object_contact_radius,
    )
    carrier_pos = int(np.flatnonzero(active == carrier)[0])
    partner_exists = bool(np.asarray(info.partner_mask[carrier_pos], dtype=bool).any())
    transition = int(request.transition[carrier_pos])
    expected = int(
        ObjectCustodyTransition.ATTACHED_CONTAINED
        if cue_present
        else ObjectCustodyTransition.ATTACHED_EXPOSED
    )
    return {
        "cue_present": bool(cue_present),
        "partner_exists": partner_exists,
        "action": int(decision.action[carrier_pos]),
        "transition": transition,
        "expected_transition": expected,
        "correct_transition": transition == expected,
        "settlement_eligible": bool(request.settlement_eligible[carrier_pos]),
        "knowledge_plan_used": False,
        "subject_vm_potentials_used": False,
        "memory_updated": False,
    }


def _source(*, seed: int, source_index: int, runtime_root: Path, p: Parameters) -> dict[str, Any]:
    recodings: dict[str, Any] = {}
    for recoding in RECODINGS:
        policies: dict[str, Any] = {}
        for policy in POLICIES:
            cfg = _formal_cfg(seed=seed, recoding=recoding, p=p)
            sim = Simulation(
                cfg, runtime_root / f"source_{source_index}_{seed}" / recoding / policy, backend="cpu"
            )
            records = [
                _observe_and_request(
                    sim,
                    policy=policy,
                    recoding=recoding,
                    episode=episode,
                    cue_present=(episode % p.cue_period == p.cue_phase),
                )
                for episode in range(p.episodes)
            ]
            policies[policy] = {
                "correct_transitions": int(sum(bool(x["correct_transition"]) for x in records)),
                "cue_observable_matches": int(sum(bool(x["partner_exists"]) == bool(x["cue_present"]) for x in records)),
                "contained_transitions": int(sum(int(x["transition"]) == int(ObjectCustodyTransition.ATTACHED_CONTAINED) for x in records)),
                "exposed_transitions": int(sum(int(x["transition"]) == int(ObjectCustodyTransition.ATTACHED_EXPOSED) for x in records)),
                "all_settlement_eligible": all(bool(x["settlement_eligible"]) for x in records),
                "records": records,
            }
        recodings[recoding] = policies

    memoryless_a = recodings[RECODINGS[0]]["memoryless-cue"]
    memoryless_b = recodings[RECODINGS[1]]["memoryless-cue"]
    transitions_a = [int(x["transition"]) for x in memoryless_a["records"]]
    transitions_b = [int(x["transition"]) for x in memoryless_b["records"]]
    shortcut = bool(
        int(memoryless_a["correct_transitions"]) >= p.required_memoryless_correct_episodes
        and int(memoryless_b["correct_transitions"]) >= p.required_memoryless_correct_episodes
        and int(memoryless_a["cue_observable_matches"]) == p.episodes
        and int(memoryless_b["cue_observable_matches"]) == p.episodes
        and transitions_a == transitions_b
    )
    return {
        "seed": int(seed),
        "recodings": recodings,
        "memoryless_shortcut_detected": shortcut,
        "action_recode_transition_schedule_invariant": transitions_a == transitions_b,
    }


def verify_target(path: Path) -> dict[str, Any]:
    p = Parameters()
    p.validate()
    payload = json.loads(path.read_text(encoding="utf-8"))
    checks = {
        "schema": payload.get("schema") == TARGET_SCHEMA,
        "status": payload.get("status") == "PREREGISTERED_SHORTCUT_HARD_STOP",
        "parent_main": payload.get("parent_main_sha") == PARENT_MAIN_SHA,
        "w0r_target": payload.get("w0r_target_sha256") == W0R_TARGET_SHA256,
        "w0r_result": payload.get("w0r_result_sha256") == W0R_RESULT_SHA256,
        "seeds": tuple(int(x) for x in payload.get("seeds", ())) == SEEDS,
        "seeds_derived": SEEDS == _derived_seeds(),
        "parameters": payload.get("parameters") == asdict(p),
        "policies": tuple(payload.get("policies", ())) == POLICIES,
        "recodings": tuple(payload.get("recodings", ())) == RECODINGS,
        "no_scalar_reward": payload.get("no_scalar_reward") is True,
        "no_learning": payload.get("learning_or_memory_update_enabled") is False,
        "feedback_claim": payload.get("feedback_selection_claim_authorized") is False,
        "turnover_gate": payload.get("ecological_turnover_run_authorized_if_shortcut_detected") is False,
    }
    return {"valid": all(checks.values()), "checks": checks, "target_sha256": _sha256_file(path)}


def run(*, target_path: Path, output: Path) -> dict[str, Any]:
    p = Parameters()
    p.validate()
    verified = verify_target(target_path)
    if not verified["valid"]:
        raise ValueError(f"CAT-W1A target invalid: {verified}")
    runtime_root = output.parent / f"{output.stem}_runtime"
    sources = [
        _source(seed=seed, source_index=index, runtime_root=runtime_root, p=p)
        for index, seed in enumerate(SEEDS)
    ]
    shortcut_sources = int(sum(bool(source["memoryless_shortcut_detected"]) for source in sources))
    recode_invariant_sources = int(sum(bool(source["action_recode_transition_schedule_invariant"]) for source in sources))
    shortcut_detected = bool(
        shortcut_sources >= p.required_shortcut_sources
        and recode_invariant_sources == len(SEEDS)
    )
    result = {
        "schema": RESULT_SCHEMA,
        "stage": STAGE,
        "status": (
            "REJECTED-FEEDBACK-IDENTIFIABILITY-MEMORYLESS-SHORTCUT"
            if shortcut_detected
            else "NO-MEMORYLESS-SHORTCUT-DETECTED"
        ),
        "candidate_rejected_for_chronic_feedback_selection": shortcut_detected,
        "shortcut_sources": shortcut_sources,
        "required_shortcut_sources": p.required_shortcut_sources,
        "action_recode_invariant_sources": recode_invariant_sources,
        "source_count": len(SEEDS),
        "ordinary_policy_feature_used": "partner_exists",
        "feature_index": 9,
        "candidate_actions": [Action.REST.name, Action.SIGNAL.name],
        "signal_cost": p.signal_cost,
        "no_subject_graph": True,
        "no_knowledge_plan": True,
        "no_memory_update": True,
        "no_feedback_event_consumer": True,
        "no_scalar_reward": True,
        "w0r_physical_leverage_parent": W0R_RESULT_SHA256,
        "target_sha256": verified["target_sha256"],
        "sources": sources,
        "interpretation": (
            "The immediately observable partner-presence cue is a cheap inherited memoryless classifier input; "
            "therefore this cue formulation is not eligible for a chronic feedback-dependent selection experiment."
        ),
        "claims_not_authorized": [
            "feedback learning failed",
            "feedback-dependent behavior is impossible",
            "ecological turnover under catalytic custody is qualified",
            "fitness advantage is established",
        ],
        "next_boundary": (
            "design a role-neutral physical context whose currently relevant action cannot be solved from the "
            "same-tick inherited policy feature vector, but whose persistent state can be inferred from ordinary "
            "action-consequence feedback; re-run cheap static/memoryless and action-recoding controls before turnover"
        ),
    }
    _write_json(output, result)
    return result


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="CAT-W1A observable-cue shortcut audit")
    sub = parser.add_subparsers(dest="command", required=True)
    verify = sub.add_parser("verify-target")
    verify.add_argument("--target", type=Path, required=True)
    execute = sub.add_parser("run")
    execute.add_argument("--target", type=Path, required=True)
    execute.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.command == "verify-target":
        print(json.dumps(verify_target(args.target), ensure_ascii=False, indent=2))
    else:
        print(json.dumps(run(target_path=args.target, output=args.output), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
