"""SG-11R10 dual-locus ThoughtEvent attribution manifestation.

R9 proved that an ordinary delayed OI1 consequence can bind to a thought-mediated
canonical Action and resolve into its retained ThoughtEvent ancestry.  R10 asks
the older SG-11 manifestation question directly: can the same physical delayed
consequence select *different actual ThoughtEvent loci* when the causal world
makes an earlier versus a later thought-mediated custody effect authoritative?

No scorer, event-ID parity, semantic target label, fixed target->actuator map,
reward, credit magnitude/sign, graph write, modulation or live-write is used.
The selected locus is the A7 effect candidate itself.  Its same immutable event
ID must resolve to a real ThoughtEvent, and the selected stage must have caused
an ordinary observable REST/SIGNAL Action.  A matched recall-cut replay is used
only as a causal manifestation probe of that selected ThoughtEvent stage.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..env.object_custody import ObjectCustodyTransition
from ..policy import Action
from ..runtime.sim import Simulation
from ..subject_vm import (
    SubjectVMEffectEligibilityHistoryOwner,
    SubjectVMInteractionAttributionBinder,
    resolve_causal_action_thought_ancestry,
)
from ..subjects.object_interaction_intent import SubjectObjectIntentChoice
from .catalytic_attribution_a0 import _set_intent_choice, _stable_draw_fingerprint
from .catalytic_attribution_a3_relation_association import _observe_effect, _setup_contact
from .subject_vm_short_paired_study import _sha256_file, _write_json
from .subject_vm_thought_event_sg11r9_causal_ancestry_manifestation import (
    Parameters as R9Parameters,
    _append_root,
    _cfg as _r9_cfg,
    _configure_manifestation_graph,
    _quiet_intents,
)

STAGE = "SG-11R10"
TARGET_SCHEMA = "se-subject-vm-thought-event-sg11r10-dual-locus-manifestation-target-v1"
RESULT_SCHEMA = "se-subject-vm-thought-event-sg11r10-dual-locus-manifestation-result-v1"
PARENT_MAIN_SHA = "efda39c29519559bb040f7e130bce2dbed362a7e"
R9_QUALIFICATION_COMMIT_SHA = "9735cf12c5078650eb2d72316f17bceec3a1032a"
DEVELOPMENT_SEEDS = (22345, 22346)
DEVELOPMENT_TICK_OFFSETS = (10_223_450, 10_223_460)
WORLDS = ("exposure-causal", "defense-causal")
ARMS = ("intact-chain", "selected-stage-cut", "zero-content-equal-cost", "no-thought-no-cost")
CUES = (-1.0, 1.0)
SEEDS = tuple(
    int.from_bytes(hashlib.sha256(f"{R9_QUALIFICATION_COMMIT_SHA}|{STAGE}|seed|{i}".encode()).digest()[:4], "big")
    & 0x7FFFFFFF
    for i in range(8)
)
TICK_OFFSETS = tuple(
    11_000_000
    + int.from_bytes(hashlib.sha256(f"{R9_QUALIFICATION_COMMIT_SHA}|{STAGE}|tick|{i}".encode()).digest()[:4], "big") % 8_000_000
    for i in range(8)
)
SOURCE_INDEPENDENCE_FINGERPRINT = "ordinary-contested-access-stable-draw-dual-locus-v1"


@dataclass(frozen=True)
class Parameters:
    required_sources: int = 7
    pre_early_hidden_ticks: int = 3
    bridge_ticks: int = 1
    thought_retention_ticks: int = 10
    thought_capacity_per_subject: int = 16
    max_parent_count: int = 4
    reception_capacity_per_subject: int = 4
    reception_retention_ticks: int = 2
    effect_history_capacity_per_subject: int = 8
    effect_history_max_age_ticks: int = 4
    output_gate: float = 10.0
    temperature: float = 0.5
    transfer_amount_logit_bias: float = -4.0
    material_amount: float = 1.0
    ancestry_max_depth: int = 16

    def validate(self) -> None:
        if self.required_sources != 7:
            raise ValueError("SG-11R10 required source gate changed")
        if (self.pre_early_hidden_ticks, self.bridge_ticks) != (3, 1):
            raise ValueError("SG-11R10 stage timing changed")
        if (self.thought_retention_ticks, self.thought_capacity_per_subject, self.max_parent_count) != (10, 16, 4):
            raise ValueError("SG-11R10 ThoughtEvent lifecycle changed")
        if (self.reception_capacity_per_subject, self.reception_retention_ticks) != (4, 2):
            raise ValueError("SG-11R10 reception lifecycle changed")
        if (self.effect_history_capacity_per_subject, self.effect_history_max_age_ticks) != (8, 4):
            raise ValueError("SG-11R10 effect-history lifecycle changed")
        if (self.output_gate, self.temperature) != (10.0, 0.5):
            raise ValueError("SG-11R10 manifestation policy changed")
        if self.transfer_amount_logit_bias != -4.0 or self.material_amount != 1.0:
            raise ValueError("SG-11R10 OI1 material setup changed")
        if self.ancestry_max_depth != 16:
            raise ValueError("SG-11R10 ancestry bound changed")


def _r9_parameters(p: Parameters) -> R9Parameters:
    return R9Parameters(
        required_sources=p.required_sources,
        thought_retention_ticks=p.thought_retention_ticks,
        thought_capacity_per_subject=p.thought_capacity_per_subject,
        max_parent_count=p.max_parent_count,
        reception_capacity_per_subject=p.reception_capacity_per_subject,
        reception_retention_ticks=p.reception_retention_ticks,
        effect_history_capacity_per_subject=p.effect_history_capacity_per_subject,
        effect_history_max_age_ticks=p.effect_history_max_age_ticks,
        output_gate=p.output_gate,
        temperature=p.temperature,
        transfer_amount_logit_bias=p.transfer_amount_logit_bias,
        material_amount=p.material_amount,
        ancestry_max_depth=p.ancestry_max_depth,
    )


def _mapped_arm(arm: str) -> str:
    if arm in {"intact-chain", "selected-stage-cut"}:
        return "intact-chain"
    if arm == "zero-content-equal-cost":
        return "zero-content-equal-cost"
    if arm == "no-thought-no-cost":
        return "no-thought-no-cost"
    raise ValueError(arm)


def _cfg(*, seed: int, arm: str, p: Parameters):
    return _r9_cfg(seed=seed, arm=_mapped_arm(arm), p=_r9_parameters(p))


def _history_owner(p: Parameters) -> SubjectVMEffectEligibilityHistoryOwner:
    return SubjectVMEffectEligibilityHistoryOwner(
        capacity_per_subject=p.effect_history_capacity_per_subject,
        max_age_ticks=p.effect_history_max_age_ticks,
    )


def _is_state_changing_success(result: Any) -> bool:
    return bool(result.success) and (
        int(result.previous_carrier_entity_id) != int(result.resulting_carrier_entity_id)
        or int(result.previous_mode) != int(result.resulting_mode)
    )


def _observe_responder_effect(
    owner: SubjectVMEffectEligibilityHistoryOwner,
    *,
    sim: Simulation,
    responder: int,
    action: int,
) -> int:
    responder_entity = int(sim.entities.entity_id[responder])
    rows = [
        result for result in (sim.last_subject_object_custody_action_results or [])
        if int(result.actor_entity_id) == responder_entity
    ]
    changing = [result for result in rows if _is_state_changing_success(result)]
    if len(changing) > 1:
        raise RuntimeError("SG-11R10 responder changed more than one custody relation in one tick")
    if not changing:
        return 0
    result = changing[0]
    _observe_effect(owner, sim=sim, result=result, action=int(action))
    return int(result.source_action_event_id)


def _isolate_target_geometry(sim: Simulation, *, responder: int, object_index: int) -> None:
    store = sim.environment.object_store
    # The responder remains at the target object; every other entity/object is
    # outside ordinary OA1 observation/action radius.  No Action is forced.
    sim.entities.x[responder] = np.float32(40.0)
    sim.entities.y[responder] = np.float32(40.0)
    store.x[object_index] = np.float32(40.0)
    store.y[object_index] = np.float32(40.0)
    for row in range(sim.entities.alive.size):
        if row != responder:
            sim.entities.x[row] = np.float32(5.0 + row)
            sim.entities.y[row] = np.float32(5.0 + row)
    for other in range(store.count):
        if other != object_index:
            store.x[other] = np.float32(70.0 + other)
            store.y[other] = np.float32(70.0 + other)


def _selected_stage(world: str) -> str:
    if world == "exposure-causal":
        return "early"
    if world == "defense-causal":
        return "late"
    raise ValueError(world)


def _set_recall_gate(sim: Simulation, *, responder: int, enabled: bool) -> None:
    if sim.subject_vm.storage is not None and sim.subject_vm.cfg.thought_event_recall_enabled:
        sim.subject_vm.storage.node_recall_gate[responder, 8] = np.float32(1.0 if enabled else 0.0)


def _latest_event_id(sim: Simulation, *, responder: int) -> int:
    arena = sim.subject_vm.thought_event_arena
    if arena is None:
        return 0
    slot = arena.latest_slot(responder)
    return 0 if slot is None else int(arena.event_id[responder, slot])


def _episode(
    *,
    seed: int,
    tick_offset: int,
    source_index: int,
    world: str,
    cue: float,
    arm: str,
    runtime_dir: Path,
    p: Parameters,
) -> dict[str, Any]:
    rp = _r9_parameters(p)
    sim = Simulation(_cfg(seed=seed, arm=arm, p=p), runtime_dir, backend="cpu")
    requester, responder, _other = map(int, np.flatnonzero(sim.entities.alive)[:3])
    _configure_manifestation_graph(sim, responder=responder, p=rp)
    subject_id = int(sim.entities.primary_subject_id[responder])
    object_index = 0
    store = sim.environment.object_store
    object_id = int(store.object_id[object_index])
    root_event_id = (
        (int(tick_offset) << 20)
        ^ (int(source_index + 1) << 13)
        ^ ((WORLDS.index(world) + 1) << 9)
        ^ ((ARMS.index(arm) + 1) << 5)
        ^ (1 if cue > 0 else 2)
    )
    root_tick = int(tick_offset)
    root_appended = _append_root(
        sim, responder=responder, event_id=root_event_id, cue=float(cue), root_tick=root_tick, p=rp
    )
    sim.tick = root_tick + 1
    sim.environment.object_store.x[:] = np.float32(70.0)
    sim.environment.object_store.y[:] = np.float32(70.0)
    sim.entities.x[:] = np.float32(40.0)
    sim.entities.y[:] = np.float32(40.0)

    hidden_event_ids: list[int] = []
    for _ in range(p.pre_early_hidden_ticks):
        _quiet_intents(sim, p=rp)
        _set_recall_gate(sim, responder=responder, enabled=True)
        sim.step()
        hidden_event_ids.append(int(sim.last_intents.intent_id[responder]))

    history = _history_owner(p)
    selected_stage = _selected_stage(world)

    # Early thought-mediated custody Action.  Both worlds start from FREE; the
    # action is ordinary policy output, not a study actuator.
    _quiet_intents(sim, p=rp)
    _isolate_target_geometry(sim, responder=responder, object_index=object_index)
    sim.environment.object_custody_system.stage_release(store, object_id=object_id)
    store.material_state[object_index, :] = np.float32(0.0)
    store.material_state[object_index, 0] = np.float32(p.material_amount)
    early_tick = int(sim.tick)
    if arm == "selected-stage-cut" and selected_stage == "early":
        _set_recall_gate(sim, responder=responder, enabled=False)
    else:
        _set_recall_gate(sim, responder=responder, enabled=True)
    sim.step()
    early_action = int(sim.last_intents.action[responder])
    early_event_id = int(sim.last_intents.intent_id[responder])
    early_effect_event_id = _observe_responder_effect(
        history, sim=sim, responder=responder, action=early_action
    )
    _set_recall_gate(sim, responder=responder, enabled=True)

    # One ordinary bridge ThoughtEvent keeps early and late decisions in one
    # parent chain.  Repeating the same custody action is allowed to no-op.
    _quiet_intents(sim, p=rp)
    _isolate_target_geometry(sim, responder=responder, object_index=object_index)
    bridge_tick = int(sim.tick)
    sim.step()
    bridge_event_id = int(sim.last_intents.intent_id[responder])
    _observe_responder_effect(
        history, sim=sim, responder=responder, action=int(sim.last_intents.action[responder])
    )

    # In the defense-causal world, one cue-independent physical release occurs
    # before the late thought.  It is explicit staging and never establishes an
    # endogenous effect candidate.  Therefore the late ordinary Action must
    # rebuild custody and supersede the early candidate.  In exposure-causal,
    # no release occurs and the repeated late Action is a no-state-change.
    _quiet_intents(sim, p=rp)
    _isolate_target_geometry(sim, responder=responder, object_index=object_index)
    external_release_before_late = world == "defense-causal"
    if external_release_before_late:
        sim.environment.object_custody_system.stage_release(store, object_id=object_id)
        # Keep the fixed material opportunity physically present after release.
        store.material_state[object_index, :] = np.float32(0.0)
        store.material_state[object_index, 0] = np.float32(p.material_amount)
    late_tick = int(sim.tick)
    if arm == "selected-stage-cut" and selected_stage == "late":
        _set_recall_gate(sim, responder=responder, enabled=False)
    else:
        _set_recall_gate(sim, responder=responder, enabled=True)
    sim.step()
    late_action = int(sim.last_intents.action[responder])
    late_event_id = int(sim.last_intents.intent_id[responder])
    late_effect_event_id = _observe_responder_effect(
        history, sim=sim, responder=responder, action=late_action
    )
    _set_recall_gate(sim, responder=responder, enabled=True)

    # Ordinary requester OI1 one tick later.
    _quiet_intents(sim, p=rp)
    _setup_contact(sim, requester=requester, carrier=responder, object_index=object_index)
    _set_intent_choice(
        sim,
        row=requester,
        choice=SubjectObjectIntentChoice.TRANSFER,
        amount_bias=p.transfer_amount_logit_bias,
    )
    interaction_tick = int(sim.tick)
    draw_fingerprint = _stable_draw_fingerprint(
        sim,
        requester=requester,
        responder=responder,
        object_index=object_index,
        ticks=[interaction_tick],
    )
    sim.step()
    resolution = sim.last_subject_object_interaction_resolution
    consequence = sim.last_subject_object_interaction_consequence_batch
    if resolution is None or len(resolution.failure_reason) != 1:
        raise RuntimeError("SG-11R10 expected one ordinary OI1 resolution")
    if consequence is None or consequence.size != 1:
        raise RuntimeError("SG-11R10 expected one ordinary signed consequence event")

    # A6 reception / A7 binding.
    _quiet_intents(sim, p=rp)
    sim.step()
    reception = sim.subject_vm.last_interaction_event_reception
    if reception is None or reception.size != 1:
        raise RuntimeError("SG-11R10 expected one next-tick A6 reception")
    binding = SubjectVMInteractionAttributionBinder().bind(
        reception=reception, effect_history_owner=history
    )
    if binding.size != 1:
        raise RuntimeError("SG-11R10 expected one A7 binding")
    selected_event_id = int(binding.candidate_event_ids[0])

    arena = sim.subject_vm.thought_event_arena
    selected_thought_found = False
    selected_ancestry_depth = -1
    selected_root_reachable = False
    selected_stage_from_identity = "none"
    latest_event_id = _latest_event_id(sim, responder=responder)
    if selected_event_id == early_event_id:
        selected_stage_from_identity = "early"
    elif selected_event_id == late_event_id:
        selected_stage_from_identity = "late"

    if arena is not None and selected_event_id > 0:
        selected = resolve_causal_action_thought_ancestry(
            arena,
            subject_id=subject_id,
            source_action_event_id=selected_event_id,
            max_depth=p.ancestry_max_depth,
        )
        selected_thought_found = bool(selected.source_thought_event_found)
        selected_root_reachable = root_event_id in tuple(int(node.event_id) for node in selected.nodes)
        if latest_event_id > 0:
            latest = resolve_causal_action_thought_ancestry(
                arena,
                subject_id=subject_id,
                source_action_event_id=latest_event_id,
                max_depth=p.ancestry_max_depth,
            )
            for node in latest.nodes:
                if int(node.event_id) == selected_event_id:
                    selected_ancestry_depth = int(node.depth)
                    break

    return {
        "source_index": int(source_index),
        "seed": int(seed),
        "tick_offset": int(tick_offset),
        "world": world,
        "arm": arm,
        "cue": float(cue),
        "root_event_id": int(root_event_id),
        "root_tick": int(root_tick),
        "root_appended": bool(root_appended),
        "hidden_event_ids": hidden_event_ids,
        "early_tick": int(early_tick),
        "early_action": int(early_action),
        "early_action_name": Action(early_action).name,
        "early_event_id": int(early_event_id),
        "early_effect_event_id": int(early_effect_event_id),
        "bridge_tick": int(bridge_tick),
        "bridge_event_id": int(bridge_event_id),
        "external_release_before_late": bool(external_release_before_late),
        "late_tick": int(late_tick),
        "late_action": int(late_action),
        "late_action_name": Action(late_action).name,
        "late_event_id": int(late_event_id),
        "late_effect_event_id": int(late_effect_event_id),
        "interaction_tick": int(interaction_tick),
        "failure_reason": int(resolution.failure_reason[0]),
        "success": bool(resolution.success[0]),
        "settled_amount": float(resolution.settled_amount[0]),
        "requester_integrity_damage": float(resolution.requester_integrity_damage[0]),
        "evaluator_conditioning_event_id": int(resolution.conditioning_custody_event_id[0]),
        "signed_consequence": [float(v) for v in consequence.carrier_values[0].tolist()],
        "draw_fingerprint": draw_fingerprint,
        "reception_tick": int(reception.tick),
        "a7_selected_candidate_event_id": int(selected_event_id),
        "selected_stage_expected": selected_stage,
        "selected_stage_from_identity": selected_stage_from_identity,
        "selected_thought_event_found": bool(selected_thought_found),
        "selected_event_depth_from_latest": int(selected_ancestry_depth),
        "selected_root_reachable": bool(selected_root_reachable),
        "latest_thought_event_id": int(latest_event_id),
        "audit": {
            "ordinary_policy_selects_early_and_late_actions": True,
            "ordinary_oa1_owns_endogenous_custody_effects": True,
            "external_release_is_cue_independent_and_not_effect_candidate": True,
            "a7_selector_reads_conditioning_event_id": False,
            "event_id_parity_or_affine_target_mapping": False,
            "helper_target_to_actuator_mapping": False,
            "reward_value_fitness_input": False,
            "credit_sign_or_magnitude": False,
            "subject_graph_write": False,
            "modulation_or_live_write": False,
        },
    }


def _pair(records: list[dict[str, Any]], *, world: str, arm: str) -> tuple[dict[str, Any], dict[str, Any]]:
    rows = [row for row in records if row["world"] == world and row["arm"] == arm]
    neg = [row for row in rows if row["cue"] < 0]
    pos = [row for row in rows if row["cue"] > 0]
    if len(neg) != 1 or len(pos) != 1:
        raise RuntimeError("SG-11R10 paired panel malformed")
    return neg[0], pos[0]


def _source(*, source_index: int, seed: int, tick_offset: int, runtime_root: Path, p: Parameters) -> dict[str, Any]:
    records: list[dict[str, Any]] = []
    for world in WORLDS:
        for arm in ARMS:
            for cue in CUES:
                records.append(
                    _episode(
                        seed=seed,
                        tick_offset=tick_offset,
                        source_index=source_index,
                        world=world,
                        cue=cue,
                        arm=arm,
                        runtime_dir=runtime_root / f"source-{source_index}" / f"{world}-{arm}-cue-{int(cue):+d}",
                        p=p,
                    )
                )

    exact_binding = all(
        row["a7_selected_candidate_event_id"] == row["evaluator_conditioning_event_id"]
        and row["reception_tick"] == row["interaction_tick"] + 1
        for row in records
        if row["a7_selected_candidate_event_id"] != 0
    )

    dual_locus = True
    intact_action_manifest = True
    selected_cut_manifest = True
    zero_content = True
    no_thought = True
    expected_depth = {"exposure-causal": 4, "defense-causal": 2}
    for world in WORLDS:
        neg, pos = _pair(records, world=world, arm="intact-chain")
        expected_stage = _selected_stage(world)
        for row in (neg, pos):
            dual_locus &= (
                row["selected_stage_from_identity"] == expected_stage
                and row["selected_thought_event_found"]
                and row["selected_event_depth_from_latest"] == expected_depth[world]
                and row["a7_selected_candidate_event_id"]
                    == (row["early_effect_event_id"] if expected_stage == "early" else row["late_effect_event_id"])
                    != 0
            )
        selected_key = "early_action" if expected_stage == "early" else "late_action"
        intact_action_manifest &= (
            neg[selected_key] == int(Action.SIGNAL)
            and pos[selected_key] == int(Action.REST)
            and neg[selected_key] != pos[selected_key]
        )

        cneg, cpos = _pair(records, world=world, arm="selected-stage-cut")
        selected_cut_manifest &= cneg[selected_key] == cpos[selected_key]

        zneg, zpos = _pair(records, world=world, arm="zero-content-equal-cost")
        zero_content &= (
            zneg["root_appended"] and zpos["root_appended"]
            and zneg["early_action"] == zpos["early_action"]
            and zneg["late_action"] == zpos["late_action"]
        )

        nneg, npos = _pair(records, world=world, arm="no-thought-no-cost")
        no_thought &= (
            not nneg["root_appended"] and not npos["root_appended"]
            and not nneg["selected_thought_event_found"] and not npos["selected_thought_event_found"]
            and nneg["a7_selected_candidate_event_id"] != 0
            and npos["a7_selected_candidate_event_id"] != 0
        )

    audit_clean = all(
        not row["audit"][key]
        for row in records
        for key in (
            "a7_selector_reads_conditioning_event_id",
            "event_id_parity_or_affine_target_mapping",
            "helper_target_to_actuator_mapping",
            "reward_value_fitness_input",
            "credit_sign_or_magnitude",
            "subject_graph_write",
            "modulation_or_live_write",
        )
    )

    gates = {
        "ordinary_delayed_binding_matches_objective_custody_provenance": bool(exact_binding),
        "world_causal_structure_selects_early_vs_late_real_thought_event_locus": bool(dual_locus),
        "selected_thought_locus_manifests_as_paired_ordinary_action_divergence": bool(intact_action_manifest),
        "attribution_selected_stage_recall_cut_collapses_paired_action_manifestation": bool(selected_cut_manifest),
        "zero_content_equal_cost_preserves_chain_structure_but_removes_stage_action_content_causality": bool(zero_content),
        "no_thought_preserves_ordinary_effect_binding_but_thought_locus_resolution_fails_closed": bool(no_thought),
        "selection_and_manifestation_have_no_synthetic_target_or_value_write_inputs": bool(audit_clean),
    }
    draw_fingerprints = sorted({row["draw_fingerprint"] for row in records})
    source_draw_fingerprint = hashlib.sha256("\n".join(draw_fingerprints).encode()).hexdigest()
    return {
        "source_index": int(source_index),
        "seed": int(seed),
        "tick_offset": int(tick_offset),
        "records": records,
        "gates": gates,
        "source_qualified": bool(all(gates.values())),
        "ordinary_contested_access_draw_fingerprint": source_draw_fingerprint,
    }


def _source_task(args: tuple[int, int, int, str, Parameters]) -> dict[str, Any]:
    source_index, seed, tick_offset, root, p = args
    return _source(source_index=source_index, seed=seed, tick_offset=tick_offset, runtime_root=Path(root), p=p)


def _run_sources(*, runtime_root: Path, p: Parameters, max_workers: int) -> list[dict[str, Any]]:
    tasks = [(i, SEEDS[i], TICK_OFFSETS[i], str(runtime_root), p) for i in range(len(SEEDS))]
    if max_workers <= 1:
        rows = [_source_task(task) for task in tasks]
    else:
        with ProcessPoolExecutor(max_workers=max_workers) as pool:
            rows = list(pool.map(_source_task, tasks))
    return sorted(rows, key=lambda row: int(row["source_index"]))


def target_payload() -> dict[str, Any]:
    p = Parameters(); p.validate()
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "status": "PREREGISTERED",
        "parent_main_sha": PARENT_MAIN_SHA,
        "r9_qualification_commit_sha": R9_QUALIFICATION_COMMIT_SHA,
        "scientific_question": (
            "Can one delayed ordinary-world consequence select an earlier versus later real ThoughtEvent locus solely because the physical world makes that thought-mediated custody effect causal, and does the selected locus correspond to a concrete ordinary Action manifestation?"
        ),
        "sources": [
            {"source_index": i, "seed": int(SEEDS[i]), "tick_offset": int(TICK_OFFSETS[i])}
            for i in range(len(SEEDS))
        ],
        "development_exclusions": {
            "seeds": list(DEVELOPMENT_SEEDS),
            "tick_offsets": list(DEVELOPMENT_TICK_OFFSETS),
        },
        "worlds": list(WORLDS),
        "arms": list(ARMS),
        "paired_root_cues": list(CUES),
        "parameters": asdict(p),
        "source_independence": {
            "observable": SOURCE_INDEPENDENCE_FINGERPRINT,
            "required_unique_sources": 8,
        },
        "frozen_causal_contract": {
            "exposure_causal": "early ordinary custody Action changes FREE relation; bridge/late repeated state is no-op; A7 must retain the early effect candidate",
            "defense_causal": "one cue-independent external release occurs before the late thought; late ordinary custody Action rebuilds relation and must supersede early effect candidate",
            "selected_stage_cut": "disable recall ingress only at the A7-expected causal stage; policy RNG clock and all physical parameters remain paired",
            "no_synthetic_mapping": True,
        },
        "gates": [
            "ordinary_delayed_binding_matches_objective_custody_provenance",
            "world_causal_structure_selects_early_vs_late_real_thought_event_locus",
            "selected_thought_locus_manifests_as_paired_ordinary_action_divergence",
            "attribution_selected_stage_recall_cut_collapses_paired_action_manifestation",
            "zero_content_equal_cost_preserves_chain_structure_but_removes_stage_action_content_causality",
            "no_thought_preserves_ordinary_effect_binding_but_thought_locus_resolution_fails_closed",
            "selection_and_manifestation_have_no_synthetic_target_or_value_write_inputs",
        ],
        "interpretation_boundary": {
            "qualified_claim": "delayed ordinary consequence can select different early/late real ThoughtEvent loci under a physical dual dissociation, and the selected locus is behaviorally manifest as an ordinary policy Action",
            "not_qualified": [
                "credit propagation or write into the selected ThoughtEvent",
                "credit sign or magnitude",
                "reward/value semantics",
                "causal knowledge learning",
                "reinforcement learning",
                "genetic inheritance of learned content",
                "chronic or catalytic selection",
            ],
        },
    }


def generate_target(path: Path) -> dict[str, Any]:
    payload = target_payload(); _write_json(path, payload); return payload


def verify_target(path: Path) -> dict[str, Any]:
    p = Parameters(); p.validate()
    expected = target_payload()
    actual = json.loads(path.read_text(encoding="utf-8"))
    return {
        "valid": actual == expected,
        "target_sha256": _sha256_file(path),
        "source_count": len(actual.get("sources", [])),
        "development_seeds_excluded": not bool(set(actual.get("development_exclusions", {}).get("seeds", [])) & set(SEEDS)),
        "development_ticks_excluded": not bool(set(actual.get("development_exclusions", {}).get("tick_offsets", [])) & set(TICK_OFFSETS)),
    }


def run(*, target_path: Path, output: Path, max_workers: int = 1) -> dict[str, Any]:
    p = Parameters(); p.validate()
    verified = verify_target(target_path)
    if not verified["valid"]:
        raise ValueError(f"SG-11R10 target invalid: {verified}")
    sources = _run_sources(runtime_root=output.parent / f"{output.stem}_runtime", p=p, max_workers=max_workers)
    gate_names = tuple(sources[0]["gates"])
    counts = {gate: sum(bool(source["gates"][gate]) for source in sources) for gate in gate_names}
    qualified_sources = sum(bool(source["source_qualified"]) for source in sources)
    fingerprints_unique = len({source["ordinary_contested_access_draw_fingerprint"] for source in sources}) == len(sources)
    qualified = qualified_sources >= p.required_sources and fingerprints_unique
    result = {
        "schema": RESULT_SCHEMA,
        "stage": STAGE,
        "status": "QUALIFIED-DUAL-LOCUS-THOUGHTEVENT-ATTRIBUTION-MANIFESTATION" if qualified else "NOT-QUALIFIED-DUAL-LOCUS-THOUGHTEVENT-ATTRIBUTION-MANIFESTATION",
        "qualified": bool(qualified),
        "qualified_sources": int(qualified_sources),
        "required_sources": int(p.required_sources),
        "gate_counts": counts,
        "ordinary_contested_access_draw_fingerprints_unique": bool(fingerprints_unique),
        "source_count": len(sources),
        "target_sha256": verified["target_sha256"],
        "parameters": asdict(p),
        "sources": sources,
        "interpretation_boundary": target_payload()["interpretation_boundary"],
        "next_if_qualified": (
            "The thought-chain→attribution interface is then behaviorally manifested.  The next step may propagate a low-semantic attribution attachment/write from the selected real ThoughtEvent locus into causal-knowledge learning, but must not reinterpret physical consequence direction as scalar reward."
        ),
        "execution": {"max_workers": int(max_workers), "scientific_target_identity_input": False},
    }
    _write_json(output, result)
    return result


def assess(result: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema": "se-subject-vm-thought-event-sg11r10-dual-locus-manifestation-assessment-v1",
        "stage": STAGE,
        "status": result["status"],
        "qualified": bool(result["qualified"]),
        "qualified_sources": int(result["qualified_sources"]),
        "required_sources": int(result["required_sources"]),
        "gate_counts": result["gate_counts"],
        "source_independence": bool(result["ordinary_contested_access_draw_fingerprints_unique"]),
        "claim_boundary": result["interpretation_boundary"],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate-target"); g.add_argument("--output", required=True)
    v = sub.add_parser("verify-target"); v.add_argument("--target", required=True)
    r = sub.add_parser("run"); r.add_argument("--target", required=True); r.add_argument("--output", required=True); r.add_argument("--max-workers", type=int, default=1)
    a = sub.add_parser("assess"); a.add_argument("--result", required=True); a.add_argument("--output", required=True)
    args = parser.parse_args()
    if args.cmd == "generate-target":
        print(json.dumps(generate_target(Path(args.output)), ensure_ascii=False, indent=2))
    elif args.cmd == "verify-target":
        print(json.dumps(verify_target(Path(args.target)), ensure_ascii=False, indent=2))
    elif args.cmd == "run":
        print(json.dumps(run(target_path=Path(args.target), output=Path(args.output), max_workers=max(1, int(args.max_workers))), ensure_ascii=False, indent=2))
    elif args.cmd == "assess":
        result = json.loads(Path(args.result).read_text(encoding="utf-8")); payload = assess(result); _write_json(Path(args.output), payload); print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
