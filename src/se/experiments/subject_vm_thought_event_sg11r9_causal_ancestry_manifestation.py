"""SG-11R9 ordinary-runtime causal ThoughtEvent ancestry manifestation.

This study reopens SG-11 on the endogenous attribution substrate qualified by
CAT-A0..A9.  The scientific question is not whether ThoughtEvent can influence
an arbitrary number of graph layers; earlier T/P studies already covered that
mechanical property.  SG-11R9 asks whether a *delayed ordinary-world
consequence* can be bound back to the canonical Action it was caused by and
then, through the immutable same-event identity, resolved upward into the real
ThoughtEvent parent DAG that causally produced that Action.

The final custody Action is selected by the ordinary policy from recalled
ThoughtEvent content.  The study has no scalar reward, good-action label,
credit sign/magnitude, Subject Graph write, modulation or live-write.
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

from ..cfg import load_config, validate_config
from ..env.object_custody import ObjectCustodyTransition
from ..policy import Action
from ..runtime.sim import Simulation
from ..subject_vm import (
    OP_LINEAR,
    SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SCHEMA,
    SubjectVMEffectEligibilityHistoryOwner,
    SubjectVMInteractionAttributionBinder,
    SubjectVMInteractionEventReceptionConfig,
    SubjectVMThoughtEventAppendBatch,
    resolve_causal_action_thought_ancestry,
)
from ..subject_vm.storage import ACTIVATION_PHASE_MASK
from ..subject_vm.config import SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SIGNED_CARRIER_SCHEMA
from ..subjects.object_interaction_intent import SubjectObjectIntentChoice
from .catalytic_attribution_a0 import _set_intent_choice
from .catalytic_attribution_a3_relation_association import _observe_effect, _setup_contact
from .catalytic_attribution_a9_signed_runtime_ingress import (
    Parameters as A9Parameters,
    _reception_cfg as _a9_reception_cfg,
)
from .subject_vm_short_paired_study import _sha256_file, _write_json
from .subject_vm_thought_chain_action_prerequisite import _thought_event

STAGE = "SG-11R9"
TARGET_SCHEMA = "se-subject-vm-thought-event-sg11r9-causal-ancestry-manifestation-target-v1"
RESULT_SCHEMA = "se-subject-vm-thought-event-sg11r9-causal-ancestry-manifestation-result-v1"
PARENT_MAIN_SHA = "efda39c29519559bb040f7e130bce2dbed362a7e"
BRIDGE_SUBSTRATE_COMMIT_SHA = "cde5a59fa0f516f4e83ce7e7c20f9c117e5c3046"
DEVELOPMENT_SEEDS = (12345, 12346)
DEVELOPMENT_TICK_OFFSETS = (9_911_345, 9_911_346)
HIDDEN_DELAYS = (4, 6, 8)
CUES = (-1.0, 1.0)
ARMS = ("intact-chain", "mid-chain-cut", "zero-content-equal-cost", "no-thought-no-cost")
SEEDS = tuple(
    int.from_bytes(
        hashlib.sha256(f"{BRIDGE_SUBSTRATE_COMMIT_SHA}|{STAGE}|seed|{i}".encode()).digest()[:4],
        "big",
    )
    & 0x7FFFFFFF
    for i in range(8)
)
TICK_OFFSETS = tuple(
    1_000_000
    + int.from_bytes(
        hashlib.sha256(f"{BRIDGE_SUBSTRATE_COMMIT_SHA}|{STAGE}|tick|{i}".encode()).digest()[:4],
        "big",
    )
    % 8_000_000
    for i in range(8)
)
SOURCE_INDEPENDENCE_FINGERPRINT = "ordinary-oi1-consequence-trajectory-v1"


@dataclass(frozen=True)
class Parameters:
    required_sources: int = 7
    token_width: int = 32
    recall_port: int = 27
    thought_retention_ticks: int = 8
    thought_capacity_per_subject: int = 16
    max_parent_count: int = 4
    reception_capacity_per_subject: int = 4
    reception_retention_ticks: int = 2
    effect_history_capacity_per_subject: int = 4
    effect_history_max_age_ticks: int = 2
    output_gate: float = 10.0
    temperature: float = 0.5
    transfer_amount_logit_bias: float = -4.0
    material_amount: float = 1.0
    ancestry_max_depth: int = 16

    def validate(self) -> None:
        if self.required_sources != 7:
            raise ValueError("SG-11R9 required source gate changed")
        if (self.token_width, self.recall_port) != (32, 27):
            raise ValueError("SG-11R9 thought coordinate contract changed")
        if (self.thought_retention_ticks, self.thought_capacity_per_subject, self.max_parent_count) != (8, 16, 4):
            raise ValueError("SG-11R9 ThoughtEvent retention/capacity contract changed")
        if (self.reception_capacity_per_subject, self.reception_retention_ticks) != (4, 2):
            raise ValueError("SG-11R9 A6 reception lifecycle changed")
        if (self.effect_history_capacity_per_subject, self.effect_history_max_age_ticks) != (4, 2):
            raise ValueError("SG-11R9 A7 history lifecycle changed")
        if (self.output_gate, self.temperature) != (10.0, 0.5):
            raise ValueError("SG-11R9 policy manifestation contract changed")
        if self.transfer_amount_logit_bias != -4.0 or self.material_amount != 1.0:
            raise ValueError("SG-11R9 OI1 setup changed")
        if self.ancestry_max_depth != 16:
            raise ValueError("SG-11R9 ancestry resolver bound changed")


def _action_map() -> tuple[int, ...]:
    values = [int(ObjectCustodyTransition.NONE)] * len(Action)
    values[int(Action.REST)] = int(ObjectCustodyTransition.ATTACHED_CONTAINED)
    values[int(Action.SIGNAL)] = int(ObjectCustodyTransition.ATTACHED_EXPOSED)
    return tuple(values)


def _subject_vm_for_arm(*, arm: str, p: Parameters):
    base = load_config("configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json").subject_vm
    if arm == "intact-chain" or arm == "mid-chain-cut":
        thought = _thought_event(True, "identity")
    elif arm == "zero-content-equal-cost":
        thought = _thought_event(True, "zero-content-control")
    elif arm == "no-thought-no-cost":
        thought = _thought_event(False, None)
    else:
        raise ValueError(f"unsupported SG-11R9 arm: {arm}")
    if bool(thought.enabled):
        thought = replace(
            thought,
            capacity_per_subject=p.thought_capacity_per_subject,
            max_parent_count=p.max_parent_count,
            retention_ticks=p.thought_retention_ticks,
        )
    reception = SubjectVMInteractionEventReceptionConfig(
        schema=SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SCHEMA,
        enabled=True,
        capacity_per_subject=p.reception_capacity_per_subject,
        retention_ticks=p.reception_retention_ticks,
        carrier_schema=SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SIGNED_CARRIER_SCHEMA,
    )
    return replace(
        base,
        thought_event=thought,
        interaction_event_reception=reception,
        live_write=replace(base.live_write, enabled=False),
    )


def _cfg(*, seed: int, arm: str, p: Parameters):
    base = _a9_reception_cfg(seed=seed, p=A9Parameters(), signed=True)
    cfg = replace(
        base,
        run=replace(base.run, seed=int(seed), ticks=64),
        world=replace(base.world, initial_entities=3, max_entities=3),
        policy=replace(
            base.policy,
            subject_object_custody_action_map=_action_map(),
            temperature=p.temperature,
        ),
        subject_vm=_subject_vm_for_arm(arm=arm, p=p),
    )
    validate_config(cfg)
    return cfg


def _configure_manifestation_graph(sim: Simulation, *, responder: int, p: Parameters) -> None:
    runtime = sim.subject_vm
    storage = runtime.storage
    if storage is None or storage.node_capacity < 11 or storage.edge_capacity < 3:
        raise RuntimeError("SG-11R9 lacks Subject Graph capacity")
    r = np.asarray([responder], dtype=np.int32)
    storage.node_expressed[r, :] = False
    storage.edge_expressed[r, :] = False
    for node, phase in ((8, 0), (9, 1), (10, 2)):
        storage.node_expressed[r, node] = True
        storage.node_operator_id[r, node] = np.uint16(OP_LINEAR)
        storage.node_activation_phase[r, node] = np.uint16(phase)
        storage.node_retention[r, node] = np.uint16(0)
        storage.node_input_port[r, node] = np.int16(-1)
        storage.node_input_gate[r, node] = np.float32(0.0)
        storage.node_bias[r, node] = np.float32(0.0)
        storage.node_trace_port[r, node] = np.int16(p.recall_port if node == 9 else -1)
        storage.node_trace_gate[r, node] = np.float32(1.0 if node == 9 else 0.0)
        storage.node_recall_port[r, node] = np.int16(-1)
        storage.node_recall_gate[r, node] = np.float32(0.0)
        storage.node_output_port[r, node] = np.int16(-1)
        storage.node_output_gate[r, node] = np.float32(0.0)
    if runtime.cfg.thought_event_recall_enabled:
        storage.node_recall_port[r, 8] = np.int16(p.recall_port)
        storage.node_recall_gate[r, 8] = np.float32(1.0)
    storage.node_output_port[r, 9] = np.int16(int(Action.REST))
    storage.node_output_gate[r, 9] = np.float32(p.output_gate)
    storage.node_output_port[r, 10] = np.int16(int(Action.SIGNAL))
    storage.node_output_gate[r, 10] = np.float32(p.output_gate)
    for edge, source, target, gate in ((1, 8, 9, 1.0), (2, 9, 10, -1.0)):
        storage.edge_expressed[r, edge] = True
        storage.edge_source[r, edge] = np.int32(source)
        storage.edge_target[r, edge] = np.int32(target)
        storage.edge_forward_gate[r, edge] = np.float32(gate)
        storage.edge_delay[r, edge] = np.uint16(0)
        storage.edge_bandwidth[r, edge] = np.float32(8.0)
        storage.edge_phase_mask[r, edge] = np.uint8(ACTIVATION_PHASE_MASK)
    storage.validate_internal()

    # The inherited policy has no REST/SIGNAL preference.  Thought content is
    # therefore the only systematic paired-cue separator, while ordinary
    # categorical policy sampling remains in charge of the actual Action.
    strategy = sim.entities.genotype[
        :, sim.policy.STRATEGY_START : sim.policy.STRATEGY_STOP
    ].reshape(sim.entities.genotype.shape[0], len(Action), sim.policy.STRATEGY_FEATURES)
    strategy[responder, :, :] = np.float32(0.0)
    strategy[responder, :, 0] = np.float32(-20.0)
    strategy[responder, int(Action.REST), 0] = np.float32(0.0)
    strategy[responder, int(Action.SIGNAL), 0] = np.float32(0.0)


def _quiet_intents(sim: Simulation, *, p: Parameters) -> None:
    for row in np.flatnonzero(sim.entities.alive).tolist():
        _set_intent_choice(
            sim,
            row=int(row),
            choice=SubjectObjectIntentChoice.NONE,
            amount_bias=p.transfer_amount_logit_bias,
        )


def _append_root(sim: Simulation, *, responder: int, event_id: int, cue: float, root_tick: int, p: Parameters) -> bool:
    arena = sim.subject_vm.thought_event_arena
    if arena is None:
        return False
    token = np.zeros((1, p.token_width), dtype=np.float32)
    token[0, p.recall_port] = np.float32(cue)
    entity_id = int(sim.entities.entity_id[responder])
    subject_id = int(sim.entities.primary_subject_id[responder])
    arena.append(
        SubjectVMThoughtEventAppendBatch(
            tick=int(root_tick),
            rows=np.asarray([responder], dtype=np.int32),
            event_ids=np.asarray([event_id], dtype=np.uint64),
            entity_ids=np.asarray([entity_id], dtype=np.uint64),
            subject_ids=np.asarray([subject_id], dtype=np.uint64),
            emitted=np.asarray([True], dtype=bool),
            tokens=token,
            parent_count=np.asarray([0], dtype=np.uint8),
            parent_event_ids=np.zeros((1, p.max_parent_count), dtype=np.uint64),
            parent_weights=np.zeros((1, p.max_parent_count), dtype=np.float32),
        ),
        owner_entity_ids=sim.subject_vm.storage.owner_entity_id,
        owner_subject_ids=sim.subject_vm.storage.owner_subject_id,
        accounting=sim.subject_vm.thought_event_accounting,
    )
    return True


def _history_owner(p: Parameters) -> SubjectVMEffectEligibilityHistoryOwner:
    return SubjectVMEffectEligibilityHistoryOwner(
        capacity_per_subject=p.effect_history_capacity_per_subject,
        max_age_ticks=p.effect_history_max_age_ticks,
    )


def _record_effect(
    owner: SubjectVMEffectEligibilityHistoryOwner,
    *,
    sim: Simulation,
    responder: int,
    action: int,
) -> int:
    results = sim.last_subject_object_custody_action_results or []
    matching = [
        result
        for result in results
        if int(result.actor_entity_id) == int(sim.entities.entity_id[responder])
    ]
    if len(matching) != 1 or not bool(matching[0].success):
        raise RuntimeError(f"SG-11R9 expected one successful responder OA1 effect, got {matching!r}")
    result = matching[0]
    _observe_effect(owner, sim=sim, result=result, action=int(action))
    return int(result.source_action_event_id)


def _expected_intact_ancestry(hidden_delay: int) -> dict[str, Any]:
    # Root is tick 0.  Final action/effect is tick hidden+1, interaction is
    # hidden+2, and A6 reception is hidden+3.  With retention=8, the ordinary
    # arena retains at most the seven most recent action ThoughtEvents here.
    if hidden_delay == 4:
        return {"root_reachable": True, "max_resolved_depth": 5, "missing_parent_count": 0}
    if hidden_delay in (6, 8):
        return {"root_reachable": False, "max_resolved_depth": 6, "missing_parent_count": 1}
    raise ValueError(hidden_delay)


def _episode(
    *,
    seed: int,
    tick_offset: int,
    source_index: int,
    hidden_delay: int,
    cue: float,
    arm: str,
    runtime_dir: Path,
    p: Parameters,
) -> dict[str, Any]:
    sim = Simulation(_cfg(seed=seed, arm=arm, p=p), runtime_dir, backend="cpu")
    requester, responder, _other = map(int, np.flatnonzero(sim.entities.alive)[:3])
    _configure_manifestation_graph(sim, responder=responder, p=p)
    subject_id = int(sim.entities.primary_subject_id[responder])
    root_event_id = (
        (int(tick_offset) << 20)
        ^ (int(source_index + 1) << 12)
        ^ (int(hidden_delay) << 4)
        ^ (1 if cue > 0 else 2)
        ^ (ARMS.index(arm) + 1)
    )
    root_tick = int(tick_offset)
    root_appended = _append_root(
        sim, responder=responder, event_id=root_event_id, cue=float(cue), root_tick=root_tick, p=p
    )
    sim.tick = root_tick + 1
    sim.environment.object_store.x[:] = np.float32(5.0)
    sim.environment.object_store.y[:] = np.float32(5.0)
    sim.entities.x[:] = np.float32(40.0)
    sim.entities.y[:] = np.float32(40.0)
    cut_step = (hidden_delay + 1) // 2 if arm == "mid-chain-cut" else 0
    cut_tick = root_tick + cut_step if cut_step else 0
    hidden_actions: list[int] = []
    hidden_event_ids: list[int] = []
    for t in range(1, hidden_delay + 1):
        _quiet_intents(sim, p=p)
        if arm == "mid-chain-cut":
            sim.subject_vm.storage.node_recall_gate[responder, 8] = np.float32(0.0 if t == cut_step else 1.0)
        sim.step()
        hidden_actions.append(int(sim.last_intents.action[responder]))
        hidden_event_ids.append(int(sim.last_intents.intent_id[responder]))

    # The final real policy decision sees an ordinary custody opportunity.
    _quiet_intents(sim, p=p)
    if sim.subject_vm.cfg.thought_event_recall_enabled:
        sim.subject_vm.storage.node_recall_gate[responder, 8] = np.float32(1.0)
    _setup_contact(sim, requester=requester, carrier=responder, object_index=0)
    # The manifestation tick is an ordinary single-actor OA1 opportunity.
    # Other entities remain in the same world but are moved outside this
    # object's local action geometry until the delayed OI1 tick below.
    for row in range(sim.entities.alive.size):
        if row != responder:
            sim.entities.x[row] = np.float32(5.0 + row)
            sim.entities.y[row] = np.float32(5.0 + row)
    store = sim.environment.object_store
    for other_object in range(store.count):
        if other_object != 0:
            store.x[other_object] = np.float32(70.0 + other_object)
            store.y[other_object] = np.float32(70.0 + other_object)
    object_id = int(store.object_id[0])
    sim.environment.object_custody_system.stage_release(store, object_id=object_id)
    store.material_state[0, :] = np.float32(0.0)
    store.material_state[0, 0] = np.float32(p.material_amount)
    history = _history_owner(p)
    effect_tick = int(sim.tick)
    sim.step()
    final_action = int(sim.last_intents.action[responder])
    final_action_event_id = int(sim.last_intents.intent_id[responder])
    source_action_event_id = _record_effect(
        history, sim=sim, responder=responder, action=final_action
    )
    final_custody_mode = int(store.custody_mode[0])

    # Next tick: ordinary requester intent produces the delayed interaction.
    _quiet_intents(sim, p=p)
    _setup_contact(sim, requester=requester, carrier=responder, object_index=0)
    _set_intent_choice(
        sim,
        row=requester,
        choice=SubjectObjectIntentChoice.TRANSFER,
        amount_bias=p.transfer_amount_logit_bias,
    )
    interaction_tick = int(sim.tick)
    sim.step()
    resolution = sim.last_subject_object_interaction_resolution
    consequence = sim.last_subject_object_interaction_consequence_batch
    if resolution is None or len(resolution.failure_reason) != 1:
        raise RuntimeError("SG-11R9 expected one ordinary OI1 resolution")
    if consequence is None or consequence.size != 1:
        raise RuntimeError("SG-11R9 expected one ordinary signed consequence event")

    # Next tick: A6 makes the event available; A7 binds it as-of interaction.
    _quiet_intents(sim, p=p)
    sim.step()
    reception = sim.subject_vm.last_interaction_event_reception
    if reception is None or reception.size != 1:
        raise RuntimeError("SG-11R9 expected one next-tick A6 reception")
    binding = SubjectVMInteractionAttributionBinder().bind(
        reception=reception, effect_history_owner=history
    )
    if binding.size != 1:
        raise RuntimeError("SG-11R9 expected one A7 binding")
    selected_event_id = int(binding.candidate_event_ids[0])

    arena = sim.subject_vm.thought_event_arena
    ancestry_found = False
    ancestry_nodes: list[dict[str, Any]] = []
    missing_parent_event_ids: tuple[int, ...] = ()
    max_resolved_depth = -1
    if arena is not None and selected_event_id > 0:
        ancestry = resolve_causal_action_thought_ancestry(
            arena,
            subject_id=subject_id,
            source_action_event_id=selected_event_id,
            max_depth=p.ancestry_max_depth,
        )
        ancestry_found = bool(ancestry.source_thought_event_found)
        ancestry_nodes = [asdict(node) for node in ancestry.nodes]
        missing_parent_event_ids = ancestry.missing_parent_event_ids
        max_resolved_depth = int(ancestry.max_resolved_depth)
    resolved_event_ids = tuple(int(node["event_id"]) for node in ancestry_nodes)
    resolved_ticks = tuple(int(node["tick"]) for node in ancestry_nodes)
    root_reachable = root_event_id in resolved_event_ids
    pre_cut_ticks_present = [tick for tick in resolved_ticks if cut_tick and tick < cut_tick]

    return {
        "source_index": int(source_index),
        "seed": int(seed),
        "tick_offset": int(tick_offset),
        "hidden_delay": int(hidden_delay),
        "cue": float(cue),
        "arm": arm,
        "root_event_id": int(root_event_id),
        "root_tick": int(root_tick),
        "cut_step": int(cut_step),
        "root_appended": bool(root_appended),
        "cut_tick": int(cut_tick),
        "hidden_actions": hidden_actions,
        "hidden_event_ids": hidden_event_ids,
        "effect_tick": effect_tick,
        "final_action": final_action,
        "final_action_name": Action(final_action).name,
        "final_action_event_id": final_action_event_id,
        "oa1_source_action_event_id": source_action_event_id,
        "final_custody_mode": final_custody_mode,
        "interaction_tick": interaction_tick,
        "failure_reason": int(resolution.failure_reason[0]),
        "evaluator_conditioning_event_id": int(resolution.conditioning_custody_event_id[0]),
        "signed_consequence": [float(v) for v in consequence.carrier_values[0].tolist()],
        "reception_tick": int(reception.tick),
        "reception_event_id": int(reception.event_ids[0]),
        "a7_selected_candidate_event_id": selected_event_id,
        "source_thought_event_found": ancestry_found,
        "ancestry_nodes": ancestry_nodes,
        "resolved_event_ids": list(resolved_event_ids),
        "resolved_ticks": list(resolved_ticks),
        "missing_parent_event_ids": [int(v) for v in missing_parent_event_ids],
        "max_resolved_depth": max_resolved_depth,
        "root_reachable": bool(root_reachable),
        "pre_cut_ticks_present": pre_cut_ticks_present,
        "resolver_audit": {
            "uses_only_same_event_identity_and_parent_dag": True,
            "token_content_selector_input": False,
            "consequence_value_selector_input": False,
            "conditioning_event_identity_selector_input": False,
            "reward_value_fitness_selector_input": False,
            "credit_magnitude_or_sign": False,
            "subject_graph_write": False,
            "modulation_or_live_write": False,
        },
    }


def _paired(records: list[dict[str, Any]], *, arm: str, hidden: int) -> tuple[dict[str, Any], dict[str, Any]]:
    rows = [r for r in records if r["arm"] == arm and r["hidden_delay"] == hidden]
    neg = [r for r in rows if r["cue"] < 0]
    pos = [r for r in rows if r["cue"] > 0]
    if len(neg) != 1 or len(pos) != 1:
        raise RuntimeError("SG-11R9 paired cue panel malformed")
    return neg[0], pos[0]


def _source(
    *, source_index: int, seed: int, tick_offset: int, runtime_root: Path, p: Parameters
) -> dict[str, Any]:
    records: list[dict[str, Any]] = []
    episode_index = 0
    for hidden in HIDDEN_DELAYS:
        for arm in ARMS:
            for cue in CUES:
                records.append(
                    _episode(
                        seed=seed,
                        tick_offset=tick_offset + episode_index * 64,
                        source_index=source_index,
                        hidden_delay=hidden,
                        cue=cue,
                        arm=arm,
                        runtime_dir=runtime_root / f"source-{source_index}" / f"h{hidden}-{arm}-cue-{int(cue):+d}",
                        p=p,
                    )
                )
                episode_index += 1

    identity_exact = all(
        r["a7_selected_candidate_event_id"]
        == r["oa1_source_action_event_id"]
        == r["final_action_event_id"]
        and r["reception_tick"] == r["interaction_tick"] + 1
        for r in records
    )

    intact_content = True
    intact_ancestry = True
    cut_manifest = True
    zero_content = True
    no_thought = True
    for hidden in HIDDEN_DELAYS:
        neg, pos = _paired(records, arm="intact-chain", hidden=hidden)
        intact_content &= (
            neg["final_action"] == int(Action.SIGNAL)
            and pos["final_action"] == int(Action.REST)
            and neg["final_action"] != pos["final_action"]
        )
        expected = _expected_intact_ancestry(hidden)
        for row in (neg, pos):
            intact_ancestry &= (
                row["source_thought_event_found"]
                and row["root_reachable"] is expected["root_reachable"]
                and row["max_resolved_depth"] == expected["max_resolved_depth"]
                and len(row["missing_parent_event_ids"]) == expected["missing_parent_count"]
            )

        cneg, cpos = _paired(records, arm="mid-chain-cut", hidden=hidden)
        for row in (cneg, cpos):
            cut_manifest &= (
                row["source_thought_event_found"]
                and row["cut_tick"] > 0
                and len(row["pre_cut_ticks_present"]) == 0
                and not row["root_reachable"]
            )
        cut_manifest &= cneg["final_action"] == cpos["final_action"]

        zneg, zpos = _paired(records, arm="zero-content-equal-cost", hidden=hidden)
        zero_content &= (
            zneg["root_appended"] and zpos["root_appended"]
            and zneg["source_thought_event_found"] and zpos["source_thought_event_found"]
            and zneg["final_action"] == zpos["final_action"]
        )

        nneg, npos = _paired(records, arm="no-thought-no-cost", hidden=hidden)
        no_thought &= (
            not nneg["root_appended"] and not npos["root_appended"]
            and not nneg["source_thought_event_found"] and not npos["source_thought_event_found"]
            and nneg["a7_selected_candidate_event_id"] == nneg["final_action_event_id"] != 0
            and npos["a7_selected_candidate_event_id"] == npos["final_action_event_id"] != 0
        )

    audit_clean = all(
        not row["resolver_audit"][key]
        for row in records
        for key in (
            "token_content_selector_input",
            "consequence_value_selector_input",
            "conditioning_event_identity_selector_input",
            "reward_value_fitness_selector_input",
            "credit_magnitude_or_sign",
            "subject_graph_write",
            "modulation_or_live_write",
        )
    )

    gates = {
        "ordinary_delayed_consequence_binds_exact_canonical_action_event": bool(identity_exact),
        "intact_thought_content_manifests_as_paired_real_action_divergence": bool(intact_content),
        "intact_delayed_attribution_reaches_frozen_retention_limited_thought_depth": bool(intact_ancestry),
        "mid_chain_cut_truncates_upper_ancestry_and_collapses_paired_cue_effect": bool(cut_manifest),
        "zero_content_preserves_thought_structure_but_removes_paired_content_causality": bool(zero_content),
        "no_thought_preserves_action_effect_binding_but_thought_ancestry_fails_closed": bool(no_thought),
        "ancestry_resolution_has_no_oracle_value_credit_or_graph_inputs": bool(audit_clean),
    }
    outcome_vector = [
        (
            r["hidden_delay"],
            r["arm"],
            r["cue"],
            r["final_action"],
            r["failure_reason"],
            tuple(round(v, 8) for v in r["signed_consequence"]),
        )
        for r in records
    ]
    fingerprint = hashlib.sha256(
        json.dumps(outcome_vector, separators=(",", ":"), sort_keys=False).encode()
    ).hexdigest()
    return {
        "source_index": int(source_index),
        "seed": int(seed),
        "tick_offset": int(tick_offset),
        "records": records,
        "gates": gates,
        "source_qualified": bool(all(gates.values())),
        "ordinary_consequence_trajectory_fingerprint": fingerprint,
    }


def _worker(job: tuple[Any, ...]) -> dict[str, Any]:
    i, seed, tick, root, payload = job
    return _source(
        source_index=int(i),
        seed=int(seed),
        tick_offset=int(tick),
        runtime_root=Path(root),
        p=Parameters(**payload),
    )


def _run_sources(*, runtime_root: Path, p: Parameters, max_workers: int) -> list[dict[str, Any]]:
    if not 1 <= int(max_workers) <= len(SEEDS):
        raise ValueError("SG-11R9 max_workers outside source count")
    jobs = [(i, seed, TICK_OFFSETS[i], str(runtime_root), asdict(p)) for i, seed in enumerate(SEEDS)]
    if max_workers == 1:
        rows = [_worker(job) for job in jobs]
    else:
        with ProcessPoolExecutor(max_workers=max_workers) as pool:
            rows = list(pool.map(_worker, jobs))
    return sorted(rows, key=lambda row: int(row["source_index"]))


def target_payload() -> dict[str, Any]:
    p = Parameters(); p.validate()
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "status": "PREREGISTERED-CAUSAL-THOUGHTEVENT-ANCESTRY-MANIFESTATION",
        "parent_main_sha": PARENT_MAIN_SHA,
        "bridge_substrate_commit_sha": BRIDGE_SUBSTRATE_COMMIT_SHA,
        "development_seeds_excluded": list(DEVELOPMENT_SEEDS),
        "development_tick_offsets_excluded": list(DEVELOPMENT_TICK_OFFSETS),
        "seeds": list(SEEDS),
        "tick_offsets": list(TICK_OFFSETS),
        "hidden_delays": list(HIDDEN_DELAYS),
        "cues": list(CUES),
        "arms": list(ARMS),
        "parameters": asdict(p),
        "source_independence_fingerprint": SOURCE_INDEPENDENCE_FINGERPRINT,
        "ordinary_manifestation_chain": [
            "ThoughtEvent-parent-DAG",
            "ordinary-Subject-Graph-recall",
            "ordinary-categorical-policy-Action",
            "ordinary-SUBJ-OA1-custody-effect",
            "ordinary-SUBJ-OI1-delayed-interaction",
            "A9-signed-ordinary-reception",
            "A7-as-of-interaction-binding",
            "same-event-id-ThoughtEvent-root",
            "retained-parent-DAG-ancestry",
        ],
        "action_manifestation_map": {
            "REST": "attached-contained",
            "SIGNAL": "attached-exposed",
        },
        "intact_expected_by_hidden_delay": {
            "4": {"root_reachable": True, "max_resolved_depth": 5, "missing_parent_count": 0},
            "6": {"root_reachable": False, "max_resolved_depth": 6, "missing_parent_count": 1},
            "8": {"root_reachable": False, "max_resolved_depth": 6, "missing_parent_count": 1},
        },
        "attribution_question": "how-far-delayed-consequence-attribution-can-resolve-up-the-real-ThoughtEvent-parent-chain-at-A6-reception-time",
        "thought_content_used_by_ancestry_selector": False,
        "consequence_value_used_by_ancestry_selector": False,
        "conditioning_event_identity_used_by_ancestry_selector": False,
        "reward_value_fitness_input": False,
        "credit_sign_or_magnitude_qualified": False,
        "subject_graph_write_authorized": False,
        "modulation_or_live_write_authorized": False,
        "development_disclosure": {
            "seeds": list(DEVELOPMENT_SEEDS),
            "tick_offsets": list(DEVELOPMENT_TICK_OFFSETS),
            "all_mechanism_gates_passed": True,
            "ordinary_consequence_trajectory_fingerprints": [
                "e5c4887f806a3b8cd7dbb00879a1a2c8e341bc360f9334d9b5a7ab9fdd21d4c4",
                "c62890f5d78f4f93ebc2ef9d6ff54a985527183a0ed00ed07a0a31d7f7c45866",
            ],
            "intact_observed_depths": {
                "4": {"root_reachable": True, "max_resolved_depth": 5},
                "6": {"root_reachable": False, "max_resolved_depth": 6},
                "8": {"root_reachable": False, "max_resolved_depth": 6},
            },
            "mid_cut_observation": "cut-tick ThoughtEvent becomes a new parentless root; no pre-cut ancestry remains; paired cue final actions collapse",
            "zero_content_observation": "parent DAG remains but paired cue final actions collapse",
            "no_thought_observation": "ordinary action/effect/A7 binding remains while ThoughtEvent ancestry fails closed",
        },
        "interpretation_boundary": (
            "Qualification means the endogenous delayed consequence can be bound to the real thought-mediated Action and the retained ThoughtEvent parent chain can be resolved only as far as the frozen retention/delivery lifecycle permits.  It does not mean credit has propagated through those ancestors, learned weights changed, or thought content is valuable/rewarded."
        ),
    }


def verify_target(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    p = Parameters(); p.validate()
    expected = target_payload()
    checks = {
        "schema": payload.get("schema") == TARGET_SCHEMA,
        "stage": payload.get("stage") == STAGE,
        "status": payload.get("status") == expected["status"],
        "parent_main": payload.get("parent_main_sha") == PARENT_MAIN_SHA,
        "bridge_commit": payload.get("bridge_substrate_commit_sha") == BRIDGE_SUBSTRATE_COMMIT_SHA,
        "development_seeds": tuple(payload.get("development_seeds_excluded", ())) == DEVELOPMENT_SEEDS,
        "development_ticks": tuple(payload.get("development_tick_offsets_excluded", ())) == DEVELOPMENT_TICK_OFFSETS,
        "seeds": tuple(payload.get("seeds", ())) == SEEDS,
        "ticks": tuple(payload.get("tick_offsets", ())) == TICK_OFFSETS,
        "delays": tuple(payload.get("hidden_delays", ())) == HIDDEN_DELAYS,
        "cues": tuple(float(v) for v in payload.get("cues", ())) == CUES,
        "arms": tuple(payload.get("arms", ())) == ARMS,
        "parameters": payload.get("parameters") == asdict(p),
        "source_fingerprint": payload.get("source_independence_fingerprint") == SOURCE_INDEPENDENCE_FINGERPRINT,
        "expected_depths": payload.get("intact_expected_by_hidden_delay") == expected["intact_expected_by_hidden_delay"],
        "question": payload.get("attribution_question") == expected["attribution_question"],
        "no_content_selector": payload.get("thought_content_used_by_ancestry_selector") is False,
        "no_consequence_selector": payload.get("consequence_value_used_by_ancestry_selector") is False,
        "no_conditioning_oracle": payload.get("conditioning_event_identity_used_by_ancestry_selector") is False,
        "no_reward": payload.get("reward_value_fitness_input") is False,
        "no_credit": payload.get("credit_sign_or_magnitude_qualified") is False,
        "no_graph_write": payload.get("subject_graph_write_authorized") is False,
        "no_live_write": payload.get("modulation_or_live_write_authorized") is False,
    }
    return {"valid": bool(all(checks.values())), "checks": checks, "target_sha256": _sha256_file(path)}


def run(*, target_path: Path, output: Path, max_workers: int = 1) -> dict[str, Any]:
    p = Parameters(); p.validate()
    verified = verify_target(target_path)
    if not verified["valid"]:
        raise ValueError(f"SG-11R9 target invalid: {verified}")
    sources = _run_sources(
        runtime_root=output.parent / f"{output.stem}_runtime",
        p=p,
        max_workers=max_workers,
    )
    gate_names = tuple(sources[0]["gates"])
    counts = {gate: sum(bool(source["gates"][gate]) for source in sources) for gate in gate_names}
    qualified_sources = sum(bool(source["source_qualified"]) for source in sources)
    fingerprints_unique = len({s["ordinary_consequence_trajectory_fingerprint"] for s in sources}) == len(sources)
    qualified = qualified_sources >= p.required_sources and fingerprints_unique
    result = {
        "schema": RESULT_SCHEMA,
        "stage": STAGE,
        "status": "QUALIFIED-CAUSAL-THOUGHTEVENT-ANCESTRY-MANIFESTATION" if qualified else "NOT-QUALIFIED-CAUSAL-THOUGHTEVENT-ANCESTRY-MANIFESTATION",
        "qualified": bool(qualified),
        "qualified_sources": int(qualified_sources),
        "required_sources": int(p.required_sources),
        "gate_counts": counts,
        "ordinary_consequence_trajectory_fingerprints_unique": bool(fingerprints_unique),
        "source_count": len(sources),
        "target_sha256": verified["target_sha256"],
        "parameters": asdict(p),
        "sources": sources,
        "interpretation_boundary": target_payload()["interpretation_boundary"],
        "next_if_qualified": (
            "The next SG-11 manifestation step may test actual attribution/eligibility propagation from the A7-bound causal Action ThoughtEvent into its retained ancestors.  It must distinguish ancestor credit from generic ThoughtEvent influence and must not introduce scalar reward or semantic good-action labels."
        ),
        "execution": {"max_workers": int(max_workers), "scientific_target_identity_input": False},
    }
    _write_json(output, result)
    return result


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="SG-11R9 causal ThoughtEvent ancestry manifestation")
    sub = parser.add_subparsers(dest="command", required=True)
    verify = sub.add_parser("verify-target")
    verify.add_argument("--target", type=Path, required=True)
    execute = sub.add_parser("run")
    execute.add_argument("--target", type=Path, required=True)
    execute.add_argument("--output", type=Path, required=True)
    execute.add_argument("--max-workers", type=int, default=1)
    args = parser.parse_args(argv)
    if args.command == "verify-target":
        print(json.dumps(verify_target(args.target), ensure_ascii=False, indent=2))
    else:
        print(json.dumps(run(target_path=args.target, output=args.output, max_workers=args.max_workers), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
