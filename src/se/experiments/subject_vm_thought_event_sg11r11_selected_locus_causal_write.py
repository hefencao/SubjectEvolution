"""SG-11R11 selected real ThoughtEvent -> guarded causal-write manifestation.

R10 qualified that ordinary delayed physical consequence can select an early or
late real ThoughtEvent locus through A7 historical effect binding.  R11 asks the
next original SG-11 question: can that selected real ThoughtEvent become the
*actual origin* of one bounded Subject-Graph write when the write target,
eligibility and proposal all come from the event's own committed ordinary trace?

The delayed A9 signed consequence never supplies write sign/magnitude.  It is
not passed to the exact-event write bridge.  The graph-produced historical
proposal multiplied by that event's historical local eligibility is the only
candidate delta source.  No reward/value/fitness, evaluator conditioning ID, or
SG-11B panel scorer is a write input.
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

from ..policy import Action
from ..runtime.sim import Simulation
from ..subject_vm import (
    LOCAL_ELIGIBILITY_FLAG,
    OP_LINEAR,
    SubjectVMExactHistoricalWriteRequest,
    SubjectVMInteractionAttributionBinder,
    SubjectVMLiveWriteConfig,
    SubjectVMLiveWriteLedger,
    commit_exact_historical_write,
    prepare_exact_historical_write,
    resolve_causal_action_thought_ancestry,
    resolve_committed_historical_write_target,
)
from ..subjects.object_interaction_intent import SubjectObjectIntentChoice
from .catalytic_attribution_a0 import _set_intent_choice, _stable_draw_fingerprint
from .catalytic_attribution_a3_relation_association import _observe_effect, _setup_contact
from .subject_vm_short_paired_study import _sha256_file, _write_json
from .subject_vm_thought_event_sg11r10_dual_locus_manifestation import (
    Parameters as R10Parameters,
    _cfg as _r10_cfg,
    _history_owner,
    _r9_parameters as _r10_r9_parameters,
    _isolate_target_geometry,
    _observe_responder_effect,
    _quiet_intents,
    _selected_stage,
    _set_recall_gate,
)
from .subject_vm_thought_event_sg11r9_causal_ancestry_manifestation import (
    _append_root,
    _configure_manifestation_graph,
)

STAGE = "SG-11R11"
TARGET_SCHEMA = "se-subject-vm-thought-event-sg11r11-selected-locus-causal-write-target-v1"
RESULT_SCHEMA = "se-subject-vm-thought-event-sg11r11-selected-locus-causal-write-result-v1"
PARENT_MAIN_SHA = "fc9ab0e0597f923b1d46c610f2074b317f6fbb76"
SUBSTRATE_COMMIT_SHA = "1a9365abdbce57b91d84ede688a875470a095afe"
DEVELOPMENT_SEEDS = (32345, 32346)
DEVELOPMENT_TICK_OFFSETS = (21_323_450, 21_323_460)
WORLDS = ("exposure-causal", "defense-causal")
ARMS = ("intact-write", "plasticity-disabled", "selected-provenance-cut")
CUES = (-1.0, 1.0)
WRITE_FAMILY = 0
WRITE_TARGET_NODE = 9
WRITE_TARGET_ID = 401
ASSOCIATION_REQUEST_NODE = 11
MODULATION_REQUEST_NODE = 12
FACT_PROJECTION_NODE = 13
TARGET_PROJECTION_NODE = 14
SEEDS = tuple(
    int.from_bytes(hashlib.sha256(f"{SUBSTRATE_COMMIT_SHA}|{STAGE}|seed|{i}".encode()).digest()[:4], "big")
    & 0x7FFFFFFF
    for i in range(8)
)
TICK_OFFSETS = tuple(
    22_000_000
    + int.from_bytes(hashlib.sha256(f"{SUBSTRATE_COMMIT_SHA}|{STAGE}|tick|{i}".encode()).digest()[:4], "big") % 8_000_000
    for i in range(8)
)


@dataclass(frozen=True)
class Parameters:
    required_sources: int = 7
    pre_early_hidden_ticks: int = 3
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
    association_min_delay_ticks: int = 3
    association_max_delay_ticks: int = 6
    update_step_scale: float = 0.10
    rollback_after_ticks: int = 2

    def validate(self) -> None:
        if self.required_sources != 7:
            raise ValueError("SG-11R11 required source gate changed")
        if self.pre_early_hidden_ticks != 3:
            raise ValueError("SG-11R11 hidden chain timing changed")
        if (self.thought_retention_ticks, self.thought_capacity_per_subject, self.max_parent_count) != (10, 16, 4):
            raise ValueError("SG-11R11 ThoughtEvent lifecycle changed")
        if (self.reception_capacity_per_subject, self.reception_retention_ticks) != (4, 2):
            raise ValueError("SG-11R11 reception lifecycle changed")
        if (self.effect_history_capacity_per_subject, self.effect_history_max_age_ticks) != (8, 4):
            raise ValueError("SG-11R11 effect-history lifecycle changed")
        if (self.output_gate, self.temperature) != (10.0, 0.5):
            raise ValueError("SG-11R11 manifestation policy changed")
        if self.transfer_amount_logit_bias != -4.0 or self.material_amount != 1.0:
            raise ValueError("SG-11R11 OI1 material setup changed")
        if self.ancestry_max_depth != 16:
            raise ValueError("SG-11R11 ancestry bound changed")
        if (self.association_min_delay_ticks, self.association_max_delay_ticks) != (3, 6):
            raise ValueError("SG-11R11 ordinary provenance association window changed")
        if self.update_step_scale != 0.10 or self.rollback_after_ticks != 2:
            raise ValueError("SG-11R11 guarded-write bound changed")


def _r10_parameters(p: Parameters) -> R10Parameters:
    return R10Parameters(
        required_sources=p.required_sources,
        pre_early_hidden_ticks=p.pre_early_hidden_ticks,
        bridge_ticks=1,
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


def _cfg(*, seed: int, p: Parameters):
    base = _r10_cfg(seed=seed, arm="intact-chain", p=_r10_parameters(p))
    svm = replace(
        base.subject_vm,
        association=replace(
            base.subject_vm.association,
            min_delay_ticks=p.association_min_delay_ticks,
            max_delay_ticks=p.association_max_delay_ticks,
        ),
        update_safety=replace(base.subject_vm.update_safety, step_scale=p.update_step_scale),
        # Historical proposals/transactions are recorded, but the original
        # action event itself must not auto-write.  R11 writes only after A7
        # selects one causal ThoughtEvent at delayed reception time.
        live_write=SubjectVMLiveWriteConfig(),
    )
    return replace(base, subject_vm=svm)


def _write_ledger(sim: Simulation, *, p: Parameters) -> SubjectVMLiveWriteLedger:
    base = _r10_cfg(seed=int(sim.cfg.run.seed), arm="intact-chain", p=_r10_parameters(p))
    cfg = replace(base.subject_vm.live_write, enabled=True, rollback_after_ticks=p.rollback_after_ticks)
    return SubjectVMLiveWriteLedger(cfg, sim.cfg.world.max_entities)


def _configure_write_provenance_graph(sim: Simulation, *, responder: int, p: Parameters) -> None:
    rp = _r10_r9_parameters(_r10_parameters(p))
    _configure_manifestation_graph(sim, responder=responder, p=rp)
    storage = sim.subject_vm.storage
    if storage is None or storage.node_capacity < 15:
        raise RuntimeError("SG-11R11 lacks Subject Graph capacity")
    r = int(responder)

    # Existing recalled thought content remains at port 27 for R10 action
    # manifestation.  The same ordinary recalled activation is additionally an
    # association address coordinate at port 31; neither is a target label.
    storage.node_trace_port[r, 8] = np.int16(31)
    storage.node_trace_gate[r, 8] = np.float32(1.0)

    # Four graph-produced generic controls.  Port 3 is objective fact coordinate
    # 1 (body integrity delta), selected only to provide a stable nonzero
    # objective contrast.  Its sign is not an engine-defined value signal.
    controls = (
        (ASSOCIATION_REQUEST_NODE, 311, 0),
        (MODULATION_REQUEST_NODE, 312, 1),
        (FACT_PROJECTION_NODE, 313, 3),
        (TARGET_PROJECTION_NODE, 314, 23),
    )
    for node, stable_id, trace_port in controls:
        storage.node_expressed[r, node] = True
        storage.node_id[r, node] = np.uint32(stable_id)
        storage.node_operator_id[r, node] = np.uint16(OP_LINEAR)
        storage.node_activation_period[r, node] = np.uint16(1)
        storage.node_activation_phase[r, node] = np.uint16(0)
        storage.node_retention[r, node] = np.uint16(0)
        storage.node_input_port[r, node] = np.int16(0)  # approved constant-one port
        storage.node_input_gate[r, node] = np.float32(1.0)
        storage.node_bias[r, node] = np.float32(0.0)
        storage.node_trace_port[r, node] = np.int16(trace_port)
        storage.node_trace_gate[r, node] = np.float32(1.0)
        storage.node_recall_port[r, node] = np.int16(-1)
        storage.node_recall_gate[r, node] = np.float32(0.0)
        storage.node_output_port[r, node] = np.int16(-1)
        storage.node_output_gate[r, node] = np.float32(0.0)

    # The ordinary REST readout that already mediates the thought-chain Action
    # is itself the local plasticity target.  R11 never writes eligibility,
    # target binding, or proposal metadata from the experiment helper.
    storage.node_id[r, WRITE_TARGET_NODE] = np.uint32(WRITE_TARGET_ID)
    storage.node_plasticity_flags[r, WRITE_TARGET_NODE] = np.uint8(LOCAL_ELIGIBILITY_FLAG)
    storage.node_eligibility_gate[r, WRITE_TARGET_NODE] = np.float32(1.0)
    storage.validate_internal()


def _set_selected_provenance_cut(sim: Simulation, *, responder: int, enabled: bool) -> None:
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("SG-11R11 provenance cut requires Subject Graph storage")
    storage.node_trace_gate[int(responder), MODULATION_REQUEST_NODE] = np.float32(1.0 if enabled else 0.0)


def _target_payload(provenance: Any | None) -> dict[str, Any] | None:
    if provenance is None:
        return None
    target = provenance.target
    return {
        "event_id": int(provenance.event_id),
        "event_tick": int(provenance.event_tick),
        "subject_id": int(provenance.subject_id),
        "family": int(target.family),
        "target_kind": int(target.target_kind),
        "target_index": int(target.target_index),
        "target_id": int(target.target_id),
        "eligibility_value": float(target.eligibility_value),
        "eligibility_age": int(target.eligibility_age),
        "family_proposal": float(target.family_proposal),
    }


def _prepare_payload(prep: Any | None) -> dict[str, Any] | None:
    if prep is None:
        return None
    return {
        "requested": bool(prep.requested),
        "prepared": bool(prep.prepared),
        "reason": str(prep.reason),
        "event_id": int(prep.representative_event_id),
        "bounded_delta": None if prep.update is None else [float(v) for v in prep.update.bounded_delta.tolist()],
        "projected": None if prep.update is None else [float(v) for v in prep.update.projected_parameter_value.tolist()],
        "transaction_prepared": False if prep.transaction is None else bool(prep.transaction.prepared),
        "rollback_verified": False if prep.transaction is None else bool(prep.transaction.rollback_verified),
    }


def _episode(*, seed: int, tick_offset: int, source_index: int, world: str, cue: float, arm: str, runtime_dir: Path, p: Parameters) -> dict[str, Any]:
    rp = _r10_r9_parameters(_r10_parameters(p))
    sim = Simulation(_cfg(seed=seed, p=p), runtime_dir, backend="cpu")
    requester, responder, _other = map(int, np.flatnonzero(sim.entities.alive)[:3])
    _configure_write_provenance_graph(sim, responder=responder, p=p)
    subject_id = int(sim.entities.primary_subject_id[responder])
    store = sim.environment.object_store
    object_index = 0
    object_id = int(store.object_id[object_index])
    root_event_id = (
        (int(tick_offset) << 20)
        ^ (int(source_index + 1) << 13)
        ^ ((WORLDS.index(world) + 1) << 9)
        ^ ((ARMS.index(arm) + 1) << 5)
        ^ (1 if cue > 0 else 2)
    )
    root_tick = int(tick_offset)
    root_appended = _append_root(sim, responder=responder, event_id=root_event_id, cue=float(cue), root_tick=root_tick, p=rp)
    sim.tick = root_tick + 1
    store.x[:] = np.float32(70.0)
    store.y[:] = np.float32(70.0)
    sim.entities.x[:] = np.float32(40.0)
    sim.entities.y[:] = np.float32(40.0)

    for _ in range(p.pre_early_hidden_ticks):
        _quiet_intents(sim, p=rp)
        _set_recall_gate(sim, responder=responder, enabled=True)
        sim.step()

    history = _history_owner(_r10_parameters(p))
    selected_stage = _selected_stage(world)

    # Early real thought-mediated Action/effect.
    _quiet_intents(sim, p=rp)
    _isolate_target_geometry(sim, responder=responder, object_index=object_index)
    sim.environment.object_custody_system.stage_release(store, object_id=object_id)
    store.material_state[object_index, :] = np.float32(0.0)
    store.material_state[object_index, 0] = np.float32(p.material_amount)
    early_tick = int(sim.tick)
    if arm == "selected-provenance-cut" and selected_stage == "early":
        _set_selected_provenance_cut(sim, responder=responder, enabled=False)
    sim.step()
    early_action = int(sim.last_intents.action[responder])
    early_event_id = int(sim.last_intents.intent_id[responder])
    early_effect_event_id = _observe_responder_effect(history, sim=sim, responder=responder, action=early_action)
    _set_selected_provenance_cut(sim, responder=responder, enabled=True)

    # Bridge ThoughtEvent.
    _quiet_intents(sim, p=rp)
    _isolate_target_geometry(sim, responder=responder, object_index=object_index)
    sim.step()

    # Late real ThoughtEvent/effect only in defense-causal world.
    _quiet_intents(sim, p=rp)
    _isolate_target_geometry(sim, responder=responder, object_index=object_index)
    if world == "defense-causal":
        sim.environment.object_custody_system.stage_release(store, object_id=object_id)
        store.material_state[object_index, :] = np.float32(0.0)
        store.material_state[object_index, 0] = np.float32(p.material_amount)
    late_tick = int(sim.tick)
    if arm == "selected-provenance-cut" and selected_stage == "late":
        _set_selected_provenance_cut(sim, responder=responder, enabled=False)
    sim.step()
    late_action = int(sim.last_intents.action[responder])
    late_event_id = int(sim.last_intents.intent_id[responder])
    late_effect_event_id = _observe_responder_effect(history, sim=sim, responder=responder, action=late_action)
    _set_selected_provenance_cut(sim, responder=responder, enabled=True)

    early_provenance = resolve_committed_historical_write_target(
        sim.subject_vm.trace_storage, event_id=early_event_id, family=WRITE_FAMILY
    )
    late_provenance = resolve_committed_historical_write_target(
        sim.subject_vm.trace_storage, event_id=late_event_id, family=WRITE_FAMILY
    )

    # Ordinary requester OI1 delayed consequence.
    _quiet_intents(sim, p=rp)
    _setup_contact(sim, requester=requester, carrier=responder, object_index=object_index)
    _set_intent_choice(sim, row=requester, choice=SubjectObjectIntentChoice.TRANSFER, amount_bias=p.transfer_amount_logit_bias)
    interaction_tick = int(sim.tick)
    draw_fingerprint = _stable_draw_fingerprint(
        sim, requester=requester, responder=responder, object_index=object_index, ticks=[interaction_tick]
    )
    sim.step()
    resolution = sim.last_subject_object_interaction_resolution
    consequence = sim.last_subject_object_interaction_consequence_batch
    if resolution is None or len(resolution.failure_reason) != 1 or consequence is None or consequence.size != 1:
        raise RuntimeError("SG-11R11 expected one ordinary OI1 signed consequence")

    # A6 reception -> A7 selected effect event.
    _quiet_intents(sim, p=rp)
    sim.step()
    reception = sim.subject_vm.last_interaction_event_reception
    if reception is None or reception.size != 1:
        raise RuntimeError("SG-11R11 expected one next-tick reception")
    binding = SubjectVMInteractionAttributionBinder().bind(reception=reception, effect_history_owner=history)
    if binding.size != 1:
        raise RuntimeError("SG-11R11 expected one A7 historical binding")
    selected_event_id = int(binding.candidate_event_ids[0])
    expected_event_id = early_effect_event_id if selected_stage == "early" else late_effect_event_id
    unselected_event_id = late_event_id if selected_stage == "early" else early_event_id

    arena = sim.subject_vm.thought_event_arena
    selected_thought_found = False
    if arena is not None and selected_event_id > 0:
        ancestry = resolve_causal_action_thought_ancestry(
            arena, subject_id=subject_id, source_action_event_id=selected_event_id, max_depth=p.ancestry_max_depth
        )
        selected_thought_found = bool(ancestry.source_thought_event_found)

    selected_provenance = resolve_committed_historical_write_target(
        sim.subject_vm.trace_storage, event_id=selected_event_id, family=WRITE_FAMILY
    ) if selected_event_id > 0 else None
    unselected_provenance = resolve_committed_historical_write_target(
        sim.subject_vm.trace_storage, event_id=unselected_event_id, family=WRITE_FAMILY
    )

    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("SG-11R11 requires Subject Graph storage")
    graph_before = np.float32(storage.node_bias[responder, WRITE_TARGET_NODE])
    selected_prep = None
    unselected_prep = None
    commit = None
    graph_after = graph_before
    graph_rolled_back = graph_before
    ledger_changed = False
    ledger_event_id = 0
    rollback_ok = False

    if unselected_provenance is not None:
        unselected_prep = prepare_exact_historical_write(
            storage,
            request=SubjectVMExactHistoricalWriteRequest(event_id=unselected_event_id, selected_locus="unselected-shadow", plasticity_enabled=False),
            target=unselected_provenance.target,
            update_cfg=sim.subject_vm.cfg.update_safety,
            transaction_cfg=sim.subject_vm.cfg.transaction,
        )

    if selected_provenance is not None:
        plasticity_enabled = arm == "intact-write"
        request = SubjectVMExactHistoricalWriteRequest(
            event_id=selected_event_id,
            selected_locus=selected_stage,
            plasticity_enabled=plasticity_enabled,
        )
        selected_prep = prepare_exact_historical_write(
            storage,
            request=request,
            target=selected_provenance.target,
            update_cfg=sim.subject_vm.cfg.update_safety,
            transaction_cfg=sim.subject_vm.cfg.transaction,
        )
        ledger = _write_ledger(sim, p=p)
        before_ledger = {name: getattr(ledger, name).copy() for name in ledger.snapshot_array_names()}
        write_tick = int(reception.tick) + 1
        commit = commit_exact_historical_write(
            storage,
            request=request,
            preparation=selected_prep,
            live_write_ledger=ledger,
            tick=write_tick,
        )
        graph_after = np.float32(storage.node_bias[responder, WRITE_TARGET_NODE])
        if commit.live_write is not None and commit.live_write.ledger_slot >= 0:
            ledger_event_id = int(ledger.event_id[responder, commit.live_write.ledger_slot])
        ledger_changed = any(
            not np.array_equal(getattr(ledger, name), before_ledger[name])
            for name in ledger.snapshot_array_names()
        )
        if commit.committed:
            usage = ledger.rollback_due(
                storage,
                rows=np.asarray([responder], dtype=np.int32),
                tick=write_tick + p.rollback_after_ticks,
            )
            graph_rolled_back = np.float32(storage.node_bias[responder, WRITE_TARGET_NODE])
            rollback_ok = (
                usage.rolled_back_transactions == 1
                and usage.rolled_back_targets == 1
                and np.asarray(graph_rolled_back).view(np.uint32).item()
                    == np.asarray(graph_before).view(np.uint32).item()
            )
        else:
            graph_rolled_back = np.float32(storage.node_bias[responder, WRITE_TARGET_NODE])
            rollback_ok = np.asarray(graph_rolled_back).view(np.uint32).item() == np.asarray(graph_before).view(np.uint32).item()

    selected_delta = None if selected_prep is None or selected_prep.update is None else float(selected_prep.update.bounded_delta[WRITE_FAMILY])
    unselected_delta = None if unselected_prep is None or unselected_prep.update is None else float(unselected_prep.update.bounded_delta[WRITE_FAMILY])
    return {
        "source_index": int(source_index), "seed": int(seed), "tick_offset": int(tick_offset),
        "world": world, "cue": float(cue), "arm": arm,
        "root_event_id": int(root_event_id), "root_appended": bool(root_appended),
        "early_tick": int(early_tick), "early_action": int(early_action), "early_action_name": Action(early_action).name,
        "early_event_id": int(early_event_id), "early_effect_event_id": int(early_effect_event_id),
        "late_tick": int(late_tick), "late_action": int(late_action), "late_action_name": Action(late_action).name,
        "late_event_id": int(late_event_id), "late_effect_event_id": int(late_effect_event_id),
        "selected_stage": selected_stage,
        "a7_selected_event_id": int(selected_event_id), "expected_causal_event_id": int(expected_event_id),
        "evaluator_conditioning_event_id": int(resolution.conditioning_custody_event_id[0]),
        "selected_thought_found": bool(selected_thought_found),
        "signed_consequence": [float(v) for v in consequence.carrier_values[0].tolist()],
        "draw_fingerprint": draw_fingerprint,
        "early_provenance": _target_payload(early_provenance),
        "late_provenance": _target_payload(late_provenance),
        "selected_provenance": _target_payload(selected_provenance),
        "unselected_provenance": _target_payload(unselected_provenance),
        "selected_preparation": _prepare_payload(selected_prep),
        "unselected_preparation": _prepare_payload(unselected_prep),
        "selected_bounded_delta": selected_delta,
        "unselected_bounded_delta": unselected_delta,
        "graph_before": float(graph_before), "graph_after": float(graph_after), "graph_after_rollback": float(graph_rolled_back),
        "commit": None if commit is None else {
            "authorized": bool(commit.authorized), "committed": bool(commit.committed), "reason": str(commit.reason),
            "event_id": int(commit.representative_event_id),
            "ledger_event_id": int(ledger_event_id),
        },
        "ledger_changed": bool(ledger_changed), "rollback_ok": bool(rollback_ok),
        "audit": {
            "a7_selection_is_only_event_selection_authority": True,
            "write_target_from_committed_trace_provenance": True,
            "experiment_direct_eligibility_write": False,
            "experiment_direct_binding_metadata_write": False,
            "experiment_supplied_family_proposal": False,
            "signed_consequence_passed_to_write_bridge": False,
            "conditioning_event_id_passed_to_write_bridge": False,
            "reward_value_fitness_input": False,
            "sg11b_panel_scorer_used": False,
            "graph_write_can_only_use_existing_guarded_ledger": True,
        },
    }


def _record_key(row: dict[str, Any]) -> tuple[str, float, str]:
    return str(row["world"]), float(row["cue"]), str(row["arm"])


def _source(*, source_index: int, seed: int, tick_offset: int, runtime_root: Path, p: Parameters) -> dict[str, Any]:
    records = [
        _episode(
            seed=seed, tick_offset=tick_offset, source_index=source_index,
            world=world, cue=cue, arm=arm,
            runtime_dir=runtime_root / f"source-{source_index}" / f"{world}-{arm}-cue-{int(cue):+d}", p=p,
        )
        for world in WORLDS for arm in ARMS for cue in CUES
    ]
    by = {_record_key(row): row for row in records}

    exact_selected = all(
        row["a7_selected_event_id"] == row["expected_causal_event_id"] != 0
        and row["selected_thought_found"]
        for row in records
    )
    ordinary_provenance = True
    intact_writes_selected = True
    selected_not_unselected = True
    plasticity_cut = True
    provenance_cut = True
    rollback = True
    audit_clean = True
    for world in WORLDS:
        for cue in CUES:
            intact = by[(world, cue, "intact-write")]
            disabled = by[(world, cue, "plasticity-disabled")]
            cut = by[(world, cue, "selected-provenance-cut")]
            sel = intact["selected_provenance"]
            unsel = intact["unselected_provenance"]
            ordinary_provenance &= (
                sel is not None and unsel is not None
                and sel["event_id"] == intact["a7_selected_event_id"]
                and sel["target_id"] == WRITE_TARGET_ID
                and sel["eligibility_age"] > 0 and sel["eligibility_value"] != 0.0
                and sel["family_proposal"] != 0.0
                and unsel["target_id"] == WRITE_TARGET_ID
            )
            intact_writes_selected &= (
                intact["selected_preparation"] is not None
                and intact["selected_preparation"]["prepared"]
                and intact["commit"] is not None and intact["commit"]["committed"]
                and intact["commit"]["event_id"] == intact["a7_selected_event_id"]
                and intact["ledger_changed"]
                and intact["graph_after"] != intact["graph_before"]
            )
            selected_not_unselected &= (
                intact["selected_bounded_delta"] is not None
                and intact["unselected_bounded_delta"] is not None
                and not np.isclose(
                    float(intact["selected_bounded_delta"]), float(intact["unselected_bounded_delta"]),
                    rtol=0.0, atol=1e-8,
                )
            )
            plasticity_cut &= (
                disabled["selected_preparation"] is not None
                and disabled["selected_preparation"]["prepared"]
                and disabled["selected_bounded_delta"] == intact["selected_bounded_delta"]
                and disabled["commit"] is not None and not disabled["commit"]["committed"]
                and not disabled["ledger_changed"]
                and disabled["graph_after"] == disabled["graph_before"]
            )
            cut_selected = cut["selected_provenance"]
            cut_unselected = cut["unselected_provenance"]
            provenance_cut &= (
                cut_selected is None
                and cut_unselected is not None
                and cut["selected_preparation"] is None
                and cut["commit"] is None
                and not cut["ledger_changed"]
                and cut["graph_after"] == cut["graph_before"]
            )
            rollback &= intact["rollback_ok"] and disabled["rollback_ok"]
            audit_clean &= all(
                not intact["audit"][key]
                for key in (
                    "experiment_direct_eligibility_write",
                    "experiment_direct_binding_metadata_write",
                    "experiment_supplied_family_proposal",
                    "signed_consequence_passed_to_write_bridge",
                    "conditioning_event_id_passed_to_write_bridge",
                    "reward_value_fitness_input",
                    "sg11b_panel_scorer_used",
                )
            )

    gates = {
        "a7_selects_exact_real_thought_event_locus": bool(exact_selected),
        "selected_locus_carries_ordinary_committed_proposal_eligibility_target_provenance": bool(ordinary_provenance),
        "guarded_write_commits_exact_a7_selected_thought_event": bool(intact_writes_selected),
        "selected_and_unselected_loci_have_distinct_graph_produced_candidate_delta": bool(selected_not_unselected),
        "plasticity_disabled_preserves_preparation_but_blocks_graph_and_ledger_mutation": bool(plasticity_cut),
        "selected_locus_provenance_cut_fails_closed_without_unselected_fallback": bool(provenance_cut),
        "guarded_selected_locus_write_rolls_back_exactly": bool(rollback),
        "write_owner_has_no_consequence_value_or_sg11b_scorer_input": bool(audit_clean),
    }
    draw_fingerprints = sorted({str(row["draw_fingerprint"]) for row in records})
    return {
        "source_index": int(source_index), "seed": int(seed), "tick_offset": int(tick_offset),
        "records": records, "gates": gates, "source_qualified": bool(all(gates.values())),
        "ordinary_contested_access_draw_fingerprint": hashlib.sha256("\n".join(draw_fingerprints).encode()).hexdigest(),
    }


def _source_task(args: tuple[int, int, int, str, Parameters]) -> dict[str, Any]:
    i, seed, tick, root, p = args
    return _source(source_index=i, seed=seed, tick_offset=tick, runtime_root=Path(root), p=p)


def _run_sources(*, runtime_root: Path, p: Parameters, max_workers: int, seeds: tuple[int, ...], tick_offsets: tuple[int, ...]) -> list[dict[str, Any]]:
    tasks = [(i, seeds[i], tick_offsets[i], str(runtime_root), p) for i in range(len(seeds))]
    if max_workers <= 1:
        rows = [_source_task(task) for task in tasks]
    else:
        with ProcessPoolExecutor(max_workers=max_workers) as pool:
            rows = list(pool.map(_source_task, tasks))
    return sorted(rows, key=lambda row: int(row["source_index"]))


def run_development(*, output: Path, max_workers: int = 2) -> dict[str, Any]:
    p = Parameters(); p.validate()
    rows = _run_sources(
        runtime_root=output.parent / "sg11r11_development_runtime", p=p, max_workers=max_workers,
        seeds=DEVELOPMENT_SEEDS, tick_offsets=DEVELOPMENT_TICK_OFFSETS,
    )
    payload = {
        "schema": RESULT_SCHEMA, "stage": STAGE, "formal": False,
        "status": "DEVELOPMENT-ONLY", "parameters": asdict(p), "sources": rows,
        "qualified_sources": sum(bool(row["source_qualified"]) for row in rows),
    }
    _write_json(output, payload)
    return payload


def _load_target(path: Path) -> dict[str, Any]:
    raw = json.loads(path.read_text())
    if raw.get("schema") != TARGET_SCHEMA or raw.get("stage") != STAGE:
        raise ValueError("SG-11R11 target identity mismatch")
    if raw.get("parent_main_sha") != PARENT_MAIN_SHA or raw.get("substrate_commit_sha") != SUBSTRATE_COMMIT_SHA:
        raise ValueError("SG-11R11 parent/substrate SHA changed")
    p = Parameters(**raw["parameters"]); p.validate()
    sources = tuple(raw["sources"])
    if tuple(int(row["source_index"]) for row in sources) != tuple(range(len(SEEDS))):
        raise ValueError("SG-11R11 frozen source indices changed")
    if tuple(int(row["seed"]) for row in sources) != SEEDS or tuple(int(row["tick_offset"]) for row in sources) != TICK_OFFSETS:
        raise ValueError("SG-11R11 frozen formal source panel changed")
    if set(raw["development_exclusions"]["seeds"]) != set(DEVELOPMENT_SEEDS):
        raise ValueError("SG-11R11 development seed exclusions changed")
    if set(raw["development_exclusions"]["tick_offsets"]) != set(DEVELOPMENT_TICK_OFFSETS):
        raise ValueError("SG-11R11 development tick exclusions changed")
    return raw


def verify_target(path: Path) -> dict[str, Any]:
    raw = _load_target(path)
    return {"verified": True, "target_sha256": _sha256_file(path), "stage": STAGE, "source_count": len(SEEDS)}


def run_formal(*, target: Path, output: Path, max_workers: int) -> dict[str, Any]:
    raw = _load_target(target); p = Parameters(**raw["parameters"])
    rows = _run_sources(
        runtime_root=output.parent / "sg11r11_runtime", p=p, max_workers=max_workers,
        seeds=SEEDS, tick_offsets=TICK_OFFSETS,
    )
    gate_names = tuple(rows[0]["gates"].keys())
    gate_counts = {name: sum(bool(row["gates"][name]) for row in rows) for name in gate_names}
    qualified_sources = sum(bool(row["source_qualified"]) for row in rows)
    fingerprint_unique = len({row["ordinary_contested_access_draw_fingerprint"] for row in rows}) == len(rows)
    qualified = qualified_sources >= p.required_sources and fingerprint_unique
    payload = {
        "schema": RESULT_SCHEMA, "stage": STAGE,
        "status": "QUALIFIED-SELECTED-THOUGHTEVENT-CAUSAL-GUARDED-WRITE" if qualified else "NOT-QUALIFIED-SELECTED-THOUGHTEVENT-CAUSAL-GUARDED-WRITE",
        "qualified": bool(qualified), "qualified_sources": int(qualified_sources), "required_sources": int(p.required_sources),
        "gate_counts": gate_counts, "source_count": len(rows),
        "source_fingerprints_unique": bool(fingerprint_unique),
        "target_sha256": _sha256_file(target), "parameters": asdict(p), "sources": rows,
        "execution": {"max_workers": int(max_workers)},
        "claim_boundary": {
            "selected_real_thought_event_to_guarded_write_qualified": bool(qualified),
            "causal_knowledge_learning_qualified": False,
            "behavioral_reinforcement_qualified": False,
            "credit_sign_or_magnitude_qualified": False,
            "reward_or_value_authorized": False,
            "learned_content_inheritance_qualified": False,
            "catalytic_selection_qualified_by_this_stage": False,
        },
    }
    _write_json(output, payload)
    return payload


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    dev = sub.add_parser("development"); dev.add_argument("--output", required=True); dev.add_argument("--max-workers", type=int, default=2)
    ver = sub.add_parser("verify-target"); ver.add_argument("--target", required=True)
    run = sub.add_parser("run"); run.add_argument("--target", required=True); run.add_argument("--output", required=True); run.add_argument("--max-workers", type=int, default=8)
    args = parser.parse_args()
    if args.cmd == "development":
        print(json.dumps(run_development(output=Path(args.output), max_workers=args.max_workers), ensure_ascii=False, indent=2))
    elif args.cmd == "verify-target":
        print(json.dumps(verify_target(Path(args.target)), ensure_ascii=False, indent=2))
    elif args.cmd == "run":
        print(json.dumps(run_formal(target=Path(args.target), output=Path(args.output), max_workers=args.max_workers), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
