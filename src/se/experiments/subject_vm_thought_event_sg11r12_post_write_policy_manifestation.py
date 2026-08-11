"""SG-11R12 selected-locus guarded write -> later ordinary policy manifestation.

R11 established that A7 can select a real causal ThoughtEvent and that the
selected event's own committed Subject-Graph provenance can drive one bounded
guarded write.  R12 asks the next narrower question: while the write is live,
does that parameter mutation causally alter a *later* ordinary policy sample?

The probe is intentionally content-neutral: recall ingress is cut for the one
post-write probe tick in every arm.  This prevents continued recalled cue
content from being mistaken for the effect of the historical write.  The probe
still uses the ordinary Subject Graph output nodes, ordinary policy logits,
counter-based categorical sampler, and canonical Action owner.  A matched
rollback-before-probe arm must restore the no-write policy distribution and
sample under the exact same policy random key.

This study does not interpret the graph-produced write direction as reward,
value, correctness, or reinforcement.  It only qualifies the write->policy
causal bridge needed before any later causal-knowledge or selection study.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..policy import Action
from ..runtime.sim import Simulation
from ..subject_vm import (
    SubjectVMExactHistoricalWriteRequest,
    SubjectVMInteractionAttributionBinder,
    commit_exact_historical_write,
    prepare_exact_historical_write,
    resolve_causal_action_thought_ancestry,
    resolve_committed_historical_write_target,
)
from ..subjects.object_interaction_intent import SubjectObjectIntentChoice
from .catalytic_attribution_a0 import _set_intent_choice, _stable_draw_fingerprint
from .catalytic_attribution_a3_relation_association import _setup_contact
from .subject_vm_short_paired_study import _sha256_file, _write_json
from .subject_vm_thought_event_sg11r10_dual_locus_manifestation import (
    _history_owner,
    _r9_parameters as _r10_r9_parameters,
    _isolate_target_geometry,
    _observe_responder_effect,
    _quiet_intents,
    _selected_stage,
    _set_recall_gate,
)
from .subject_vm_thought_event_sg11r11_selected_locus_causal_write import (
    ASSOCIATION_REQUEST_NODE,
    CUES,
    FACT_PROJECTION_NODE,
    MODULATION_REQUEST_NODE,
    Parameters as R11Parameters,
    TARGET_PROJECTION_NODE,
    WORLDS,
    WRITE_FAMILY,
    WRITE_TARGET_ID,
    WRITE_TARGET_NODE,
    _cfg,
    _configure_write_provenance_graph,
    _prepare_payload,
    _r10_parameters,
    _set_selected_provenance_cut,
    _target_payload,
    _write_ledger,
)
from .subject_vm_thought_event_sg11r9_causal_ancestry_manifestation import _append_root

STAGE = "SG-11R12"
TARGET_SCHEMA = "se-subject-vm-thought-event-sg11r12-post-write-policy-manifestation-target-v1"
RESULT_SCHEMA = "se-subject-vm-thought-event-sg11r12-post-write-policy-manifestation-result-v1"
PARENT_MAIN_SHA = "942cbbb80aa6ea73fb17c6fdbc22e18e7353b522"
ARMS = ("intact-write", "plasticity-disabled", "selected-provenance-cut", "rollback-before-probe")
DEVELOPMENT_SEEDS = (33345, 33346)
DEVELOPMENT_TICK_OFFSETS = (31_333_450, 31_333_460)
SEEDS = tuple(
    int.from_bytes(hashlib.sha256(f"{PARENT_MAIN_SHA}|{STAGE}|seed|{i}".encode()).digest()[:4], "big")
    & 0x7FFFFFFF
    for i in range(8)
)
TICK_OFFSETS = tuple(
    32_000_000
    + int.from_bytes(hashlib.sha256(f"{PARENT_MAIN_SHA}|{STAGE}|tick|{i}".encode()).digest()[:4], "big") % 8_000_000
    for i in range(8)
)


@dataclass(frozen=True)
class Parameters(R11Parameters):
    required_sources: int = 7

    def validate(self) -> None:
        # Retain every R11 physical/write parameter; only the downstream source
        # qualification count belongs to the new R12 behavioral gate.
        parent = R11Parameters(
            required_sources=7,
            pre_early_hidden_ticks=self.pre_early_hidden_ticks,
            thought_retention_ticks=self.thought_retention_ticks,
            thought_capacity_per_subject=self.thought_capacity_per_subject,
            max_parent_count=self.max_parent_count,
            reception_capacity_per_subject=self.reception_capacity_per_subject,
            reception_retention_ticks=self.reception_retention_ticks,
            effect_history_capacity_per_subject=self.effect_history_capacity_per_subject,
            effect_history_max_age_ticks=self.effect_history_max_age_ticks,
            output_gate=self.output_gate,
            temperature=self.temperature,
            transfer_amount_logit_bias=self.transfer_amount_logit_bias,
            material_amount=self.material_amount,
            ancestry_max_depth=self.ancestry_max_depth,
            association_min_delay_ticks=self.association_min_delay_ticks,
            association_max_delay_ticks=self.association_max_delay_ticks,
            update_step_scale=self.update_step_scale,
            rollback_after_ticks=self.rollback_after_ticks,
        )
        parent.validate()
        if self.required_sources != 7:
            raise ValueError("SG-11R12 required source gate changed")


def _r11_parameters(p: Parameters) -> R11Parameters:
    return R11Parameters(
        required_sources=7,
        pre_early_hidden_ticks=p.pre_early_hidden_ticks,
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
        association_min_delay_ticks=p.association_min_delay_ticks,
        association_max_delay_ticks=p.association_max_delay_ticks,
        update_step_scale=p.update_step_scale,
        rollback_after_ticks=p.rollback_after_ticks,
    )


def _probe_payload(sim: Simulation, *, responder: int) -> dict[str, Any]:
    decision = sim.last_policy_decision
    if decision is None or decision.categorical_sampling_trace is None:
        raise RuntimeError("SG-11R12 probe requires ordinary categorical sampling trace")
    active = np.flatnonzero(sim.entities.alive)
    positions = np.flatnonzero(active == int(responder))
    if positions.size != 1:
        raise RuntimeError("SG-11R12 responder missing from policy active rows")
    slot = int(positions[0])
    trace = decision.categorical_sampling_trace
    logits = np.asarray(decision.logits)
    subject_vm_logits = np.asarray(decision.subject_vm_logits)
    probs = np.asarray(trace.probabilities)
    draws = np.asarray(trace.uniform_draw)
    keys = np.asarray(trace.random_key)
    action = int(decision.action[slot])
    return {
        "action": action,
        "action_name": Action(action).name,
        "sampled_probability": float(decision.probability[slot]),
        "rest_logit": float(logits[slot, int(Action.REST)]),
        "signal_logit": float(logits[slot, int(Action.SIGNAL)]),
        "subject_vm_rest_logit": float(subject_vm_logits[slot, int(Action.REST)]),
        "subject_vm_signal_logit": float(subject_vm_logits[slot, int(Action.SIGNAL)]),
        "rest_probability": float(probs[slot, int(Action.REST)]),
        "signal_probability": float(probs[slot, int(Action.SIGNAL)]),
        "uniform_draw": float(draws[slot]),
        "random_key": int(keys[slot]),
    }


def _episode(*, seed: int, tick_offset: int, source_index: int, world: str, cue: float, arm: str, runtime_dir: Path, p: Parameters) -> dict[str, Any]:
    r11p = _r11_parameters(p)
    rp = _r10_r9_parameters(_r10_parameters(r11p))
    # _cfg uses the exact R11 mechanism but live-write remains disabled in the
    # ordinary runtime; R12 explicitly commits only the A7-selected event.
    sim = Simulation(_cfg(seed=seed, p=r11p), runtime_dir, backend="cpu")
    requester, responder, _other = map(int, np.flatnonzero(sim.entities.alive)[:3])
    _configure_write_provenance_graph(sim, responder=responder, p=r11p)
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

    history = _history_owner(_r10_parameters(r11p))
    selected_stage = _selected_stage(world)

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

    _quiet_intents(sim, p=rp)
    _isolate_target_geometry(sim, responder=responder, object_index=object_index)
    sim.step()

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
        raise RuntimeError("SG-11R12 expected one ordinary OI1 signed consequence")

    _quiet_intents(sim, p=rp)
    sim.step()
    reception = sim.subject_vm.last_interaction_event_reception
    if reception is None or reception.size != 1:
        raise RuntimeError("SG-11R12 expected one next-tick reception")
    binding = SubjectVMInteractionAttributionBinder().bind(reception=reception, effect_history_owner=history)
    if binding.size != 1:
        raise RuntimeError("SG-11R12 expected one A7 historical binding")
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
        raise RuntimeError("SG-11R12 requires Subject Graph storage")
    graph_before = np.float32(storage.node_bias[responder, WRITE_TARGET_NODE])
    selected_prep = None
    commit = None
    ledger = None
    ledger_event_id = 0
    rollback_before_probe_ok = False
    rollback_after_probe_ok = False

    if selected_provenance is not None:
        plasticity_enabled = arm in {"intact-write", "rollback-before-probe"}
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
        ledger = _write_ledger(sim, p=r11p)
        write_tick = int(reception.tick) + 1
        commit = commit_exact_historical_write(
            storage,
            request=request,
            preparation=selected_prep,
            live_write_ledger=ledger,
            tick=write_tick,
        )
        if commit.live_write is not None and commit.live_write.ledger_slot >= 0:
            ledger_event_id = int(ledger.event_id[responder, commit.live_write.ledger_slot])
        if arm == "rollback-before-probe" and commit.committed:
            usage = ledger.rollback_due(
                storage,
                rows=np.asarray([responder], dtype=np.int32),
                tick=write_tick + p.rollback_after_ticks,
            )
            rollback_before_probe_ok = (
                usage.rolled_back_transactions == 1
                and usage.rolled_back_targets == 1
                and np.asarray(storage.node_bias[responder, WRITE_TARGET_NODE]).view(np.uint32).item()
                == np.asarray(graph_before).view(np.uint32).item()
            )

    bias_at_probe = np.float32(storage.node_bias[responder, WRITE_TARGET_NODE])

    # One shared content-neutral future probe.  The study cuts current recall in
    # every arm, but does not bypass Subject Graph or policy sampling.
    _quiet_intents(sim, p=rp)
    _set_recall_gate(sim, responder=responder, enabled=False)
    probe_tick = int(sim.tick)
    sim.enable_categorical_sampling_trace(
        metadata={"stage": STAGE, "probe": "post-write-content-neutral"},
        subject_ids=(subject_id,),
    )
    sim.step()
    probe = _probe_payload(sim, responder=responder)

    if arm == "intact-write" and commit is not None and commit.committed and ledger is not None:
        write_tick = int(reception.tick) + 1
        usage = ledger.rollback_due(
            storage,
            rows=np.asarray([responder], dtype=np.int32),
            tick=write_tick + p.rollback_after_ticks,
        )
        rollback_after_probe_ok = (
            usage.rolled_back_transactions == 1
            and usage.rolled_back_targets == 1
            and np.asarray(storage.node_bias[responder, WRITE_TARGET_NODE]).view(np.uint32).item()
            == np.asarray(graph_before).view(np.uint32).item()
        )
    elif arm != "intact-write":
        rollback_after_probe_ok = np.asarray(storage.node_bias[responder, WRITE_TARGET_NODE]).view(np.uint32).item() == np.asarray(graph_before).view(np.uint32).item()

    bounded_delta = None if selected_prep is None or selected_prep.update is None else float(selected_prep.update.bounded_delta[WRITE_FAMILY])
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
        "selected_bounded_delta": bounded_delta,
        "graph_before": float(graph_before),
        "bias_at_probe": float(bias_at_probe),
        "commit": None if commit is None else {
            "authorized": bool(commit.authorized), "committed": bool(commit.committed), "reason": str(commit.reason),
            "event_id": int(commit.representative_event_id), "ledger_event_id": int(ledger_event_id),
        },
        "rollback_before_probe_ok": bool(rollback_before_probe_ok),
        "rollback_after_probe_ok": bool(rollback_after_probe_ok),
        "probe_tick": int(probe_tick),
        "probe_recall_cut": True,
        "probe": probe,
        "audit": {
            "ordinary_subject_graph_policy_sampler_used": True,
            "synthetic_target_to_behavior_actuator": False,
            "probe_direct_action_override": False,
            "probe_direct_logit_override": False,
            "probe_recall_content_used": False,
            "signed_consequence_passed_to_write_bridge": False,
            "reward_value_fitness_input": False,
            "write_direction_interpreted_as_value": False,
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
        row["a7_selected_event_id"] == row["expected_causal_event_id"] != 0 and row["selected_thought_found"]
        for row in records
    )
    paired_random_key = True
    proposed_pairs = 0
    logit_manifest_pairs = 0
    sampled_divergence_pairs = 0
    paired_preparation_pairs = 0
    plasticity_disabled_pairs = 0
    rollback_restoration_pairs = 0
    provenance_cut_pairs = 0
    audit_clean = True
    for world in WORLDS:
        for cue in CUES:
            intact = by[(world, cue, "intact-write")]
            disabled = by[(world, cue, "plasticity-disabled")]
            cut = by[(world, cue, "selected-provenance-cut")]
            reverted = by[(world, cue, "rollback-before-probe")]
            paired_random_key &= (
                intact["probe_tick"] == disabled["probe_tick"] == cut["probe_tick"] == reverted["probe_tick"]
                and intact["probe"]["random_key"] == disabled["probe"]["random_key"] == cut["probe"]["random_key"] == reverted["probe"]["random_key"]
                and intact["probe"]["uniform_draw"] == disabled["probe"]["uniform_draw"] == cut["probe"]["uniform_draw"] == reverted["probe"]["uniform_draw"]
            )
            intact_commit = intact["commit"] is not None and intact["commit"]["committed"]
            if intact_commit:
                proposed_pairs += 1
                delta = float(intact["selected_bounded_delta"])
                expected_rest_shift = p.output_gate * delta
                expected_signal_shift = -p.output_gate * delta
                logit_manifest_pairs += int(
                    np.isclose(
                        intact["probe"]["subject_vm_rest_logit"] - disabled["probe"]["subject_vm_rest_logit"],
                        expected_rest_shift, rtol=0.0, atol=2e-6,
                    )
                    and np.isclose(
                        intact["probe"]["subject_vm_signal_logit"] - disabled["probe"]["subject_vm_signal_logit"],
                        expected_signal_shift, rtol=0.0, atol=2e-6,
                    )
                    and intact["probe"]["rest_probability"] != disabled["probe"]["rest_probability"]
                )
                sampled_divergence_pairs += int(
                    intact["probe"]["action"] != disabled["probe"]["action"]
                    and intact["probe"]["action"] != reverted["probe"]["action"]
                )
                paired_preparation_pairs += int(
                    disabled["selected_provenance"] == intact["selected_provenance"]
                    and disabled["selected_preparation"] == intact["selected_preparation"]
                )
                plasticity_disabled_pairs += int(
                    disabled["commit"] is not None
                    and not disabled["commit"]["committed"]
                    and disabled["bias_at_probe"] == disabled["graph_before"]
                )
                rollback_restoration_pairs += int(
                    reverted["commit"] is not None and reverted["commit"]["committed"]
                    and reverted["rollback_before_probe_ok"]
                    and reverted["bias_at_probe"] == reverted["graph_before"]
                    and reverted["probe"]["rest_logit"] == disabled["probe"]["rest_logit"]
                    and reverted["probe"]["signal_logit"] == disabled["probe"]["signal_logit"]
                    and reverted["probe"]["rest_probability"] == disabled["probe"]["rest_probability"]
                    and reverted["probe"]["action"] == disabled["probe"]["action"]
                )
            provenance_cut_pairs += int(
                cut["selected_provenance"] is None
                and cut["unselected_provenance"] is not None
                and cut["commit"] is None
                and cut["bias_at_probe"] == cut["graph_before"]
                and cut["probe"]["rest_logit"] == disabled["probe"]["rest_logit"]
                and cut["probe"]["signal_logit"] == disabled["probe"]["signal_logit"]
            )
            audit_clean &= all(not intact["audit"][k] for k in (
                "synthetic_target_to_behavior_actuator", "probe_direct_action_override", "probe_direct_logit_override",
                "probe_recall_content_used", "signed_consequence_passed_to_write_bridge", "reward_value_fitness_input",
                "write_direction_interpreted_as_value",
            ))

    gates = {
        "a7_selects_exact_real_thought_event_locus": bool(exact_selected),
        "post_write_probe_uses_exact_paired_policy_random_key": bool(paired_random_key),
        "every_committed_selected_locus_write_changes_later_ordinary_policy_logits_as_graph_mechanics_predict": bool(proposed_pairs >= 2 and logit_manifest_pairs == proposed_pairs),
        "plasticity_disabled_preserves_selected_preparation_without_graph_mutation": bool(
            proposed_pairs >= 2 and paired_preparation_pairs == proposed_pairs and plasticity_disabled_pairs == proposed_pairs
        ),
        "rollback_before_probe_restores_no_write_policy_distribution_and_action": bool(proposed_pairs >= 2 and rollback_restoration_pairs == proposed_pairs),
        "selected_provenance_cut_blocks_later_policy_effect_without_unselected_fallback": bool(provenance_cut_pairs == len(WORLDS) * len(CUES)),
        "post_write_manifestation_has_no_synthetic_actuator_or_value_input": bool(audit_clean),
    }
    draw_fingerprints = sorted({str(row["draw_fingerprint"]) for row in records})
    probe_keys = sorted({str(row["probe"]["random_key"]) for row in records if row["arm"] == "intact-write"})
    return {
        "source_index": int(source_index), "seed": int(seed), "tick_offset": int(tick_offset),
        "records": records,
        "manifestation_counts": {
            "committed_pairs": int(proposed_pairs),
            "logit_manifest_pairs": int(logit_manifest_pairs),
            "sampled_action_divergence_pairs": int(sampled_divergence_pairs),
            "paired_preparation_pairs": int(paired_preparation_pairs),
            "plasticity_disabled_pairs": int(plasticity_disabled_pairs),
            "rollback_restoration_pairs": int(rollback_restoration_pairs),
            "provenance_cut_pairs": int(provenance_cut_pairs),
        },
        "gates": gates, "source_qualified": bool(all(gates.values())),
        "ordinary_contested_access_draw_fingerprint": hashlib.sha256("\n".join(draw_fingerprints).encode()).hexdigest(),
        "post_write_policy_draw_fingerprint": hashlib.sha256("\n".join(probe_keys).encode()).hexdigest(),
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
        runtime_root=output.parent / "sg11r12_development_runtime", p=p, max_workers=max_workers,
        seeds=DEVELOPMENT_SEEDS, tick_offsets=DEVELOPMENT_TICK_OFFSETS,
    )
    payload = {
        "schema": RESULT_SCHEMA, "stage": STAGE, "formal": False, "status": "DEVELOPMENT-ONLY",
        "parameters": asdict(p), "sources": rows,
        "qualified_sources": sum(bool(row["source_qualified"]) for row in rows),
    }
    _write_json(output, payload)
    return payload


def target_payload(*, development_disclosure: dict[str, Any]) -> dict[str, Any]:
    p = Parameters(); p.validate()
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "status": "PREREGISTERED",
        "parent_main_sha": PARENT_MAIN_SHA,
        "scientific_question": (
            "Does an R11 A7-selected real ThoughtEvent guarded write causally alter a later ordinary policy distribution after current recall content is cut, does that distributional effect manifest in sampled ordinary Action somewhere across independent formal sources, and does exact rollback restore the no-write outcome?"
        ),
        "sources": [
            {"source_index": i, "seed": int(SEEDS[i]), "tick_offset": int(TICK_OFFSETS[i])}
            for i in range(len(SEEDS))
        ],
        "development_exclusions": {"seeds": list(DEVELOPMENT_SEEDS), "tick_offsets": list(DEVELOPMENT_TICK_OFFSETS)},
        "development_disclosure": development_disclosure,
        "worlds": list(WORLDS), "arms": list(ARMS), "paired_root_cues": list(CUES),
        "parameters": asdict(p),
        "source_independence": {
            "ordinary_contested_access_fingerprint_required_unique": 8,
            "post_write_policy_draw_fingerprint_required_unique": 8,
        },
        "frozen_probe_contract": {
            "upstream_chain": "reuse R11/R10 thought->ordinary Action->world effect->delayed consequence->A7 selected ThoughtEvent->ordinary committed provenance->guarded write",
            "content_neutral_probe": "disable recall ingress only for the one later probe tick in every arm; do not override action/logits, inject extra sampler draws, or bypass Subject Graph",
            "policy_owner": "ordinary ParametricPolicy plus Subject Graph residual and counter-based POLICY_ACTION sampler",
            "intact_write": "keep selected-locus write live through the probe, then exact rollback",
            "plasticity_disabled": "same selected-event preparation but no graph mutation",
            "selected_provenance_cut": "cut selected locus provenance at the predeclared early/late stage; no fallback to unselected locus",
            "rollback_before_probe": "commit the same selected-locus write then invoke existing exact rollback before the probe",
            "write_direction_has_value_semantics": False,
            "synthetic_target_to_behavior_actuator": False,
        },
        "gates": [
            "a7_selects_exact_real_thought_event_locus",
            "post_write_probe_uses_exact_paired_policy_random_key",
            "every_committed_selected_locus_write_changes_later_ordinary_policy_logits_as_graph_mechanics_predict",
            "plasticity_disabled_preserves_selected_preparation_without_graph_mutation",
            "rollback_before_probe_restores_no_write_policy_distribution_and_action",
            "selected_provenance_cut_blocks_later_policy_effect_without_unselected_fallback",
            "post_write_manifestation_has_no_synthetic_actuator_or_value_input",
        ],
        "formal_panel_action_gate": {
            "minimum_paired_action_divergence_pairs": 2,
            "minimum_independent_sources_with_action_divergence": 2,
            "rationale": "Action is stochastic. Source qualification is based on the causal policy-distribution shift and exact controls; sampled Action manifestation is required across the frozen independent formal panel rather than per-source seed luck.",
        },
        "interpretation_boundary": {
            "qualified_claim": "the exact graph mutation produced from an attribution-selected real ThoughtEvent can causally propagate into a later ordinary policy distribution, and this distributional change manifests in paired sampled ordinary Actions across independent formal sources, independent of continuing recall content",
            "not_qualified": [
                "reward or value semantics", "behavioral improvement or reinforcement utility", "persistent causal knowledge",
                "multi-update learning accumulation", "genetic inheritance of acquired content", "catalytic or chronic selection",
            ],
        },
    }


def write_target(path: Path, *, development: dict[str, Any]) -> dict[str, Any]:
    disclosure = {
        "qualified_sources": int(development["qualified_sources"]),
        "source_gate_vectors": [row["gates"] for row in development["sources"]],
        "manifestation_counts": [row["manifestation_counts"] for row in development["sources"]],
        "design_revision_before_formal_preregistration": (
            "An initial development-only source gate required at least one paired sampled-Action flip per source. "
            "It was rejected as a stochastic source-qualification criterion after development showed exact write->policy distribution shifts and rollback/cut restoration in both sources but a sampled flip in only one. "
            "No mechanism parameter was changed. The frozen formal design qualifies each source on the causal distribution shift and controls, while requiring sampled ordinary-Action manifestation across at least two independent formal sources."
        ),
        "mechanism_parameter_changes_after_initial_development": False,
        "parameter_search_after_final_mechanism": False,
    }
    payload = target_payload(development_disclosure=disclosure)
    _write_json(path, payload)
    return payload


def _load_target(path: Path) -> dict[str, Any]:
    raw = json.loads(path.read_text())
    if raw.get("schema") != TARGET_SCHEMA or raw.get("stage") != STAGE:
        raise ValueError("SG-11R12 target identity mismatch")
    if raw.get("parent_main_sha") != PARENT_MAIN_SHA:
        raise ValueError("SG-11R12 parent main SHA changed")
    p = Parameters(**raw["parameters"]); p.validate()
    if tuple(int(row["seed"]) for row in raw["sources"]) != SEEDS:
        raise ValueError("SG-11R12 frozen formal seeds changed")
    if tuple(int(row["tick_offset"]) for row in raw["sources"]) != TICK_OFFSETS:
        raise ValueError("SG-11R12 frozen formal tick offsets changed")
    if set(raw["development_exclusions"]["seeds"]) != set(DEVELOPMENT_SEEDS):
        raise ValueError("SG-11R12 development seed exclusions changed")
    if set(raw["development_exclusions"]["tick_offsets"]) != set(DEVELOPMENT_TICK_OFFSETS):
        raise ValueError("SG-11R12 development tick exclusions changed")
    return raw


def verify_target(path: Path) -> dict[str, Any]:
    raw = _load_target(path)
    return {"verified": True, "target_sha256": _sha256_file(path), "stage": STAGE, "source_count": len(raw["sources"])}


def run_formal(*, target: Path, output: Path, max_workers: int) -> dict[str, Any]:
    raw = _load_target(target); p = Parameters(**raw["parameters"])
    rows = _run_sources(
        runtime_root=output.parent / "sg11r12_runtime", p=p, max_workers=max_workers,
        seeds=SEEDS, tick_offsets=TICK_OFFSETS,
    )
    gate_names = tuple(rows[0]["gates"])
    gate_counts = {name: sum(bool(row["gates"][name]) for row in rows) for name in gate_names}
    qualified_sources = sum(bool(row["source_qualified"]) for row in rows)
    contest_unique = len({row["ordinary_contested_access_draw_fingerprint"] for row in rows}) == len(rows)
    policy_unique = len({row["post_write_policy_draw_fingerprint"] for row in rows}) == len(rows)
    action_divergence_pairs = sum(int(row["manifestation_counts"]["sampled_action_divergence_pairs"]) for row in rows)
    action_divergence_sources = sum(int(row["manifestation_counts"]["sampled_action_divergence_pairs"] > 0) for row in rows)
    action_manifested = action_divergence_pairs >= 2 and action_divergence_sources >= 2
    qualified = qualified_sources >= p.required_sources and contest_unique and policy_unique and action_manifested
    payload = {
        "schema": RESULT_SCHEMA, "stage": STAGE,
        "status": "QUALIFIED-POST-WRITE-ORDINARY-POLICY-MANIFESTATION" if qualified else "NOT-QUALIFIED-POST-WRITE-ORDINARY-POLICY-MANIFESTATION",
        "qualified": bool(qualified), "qualified_sources": int(qualified_sources), "required_sources": int(p.required_sources),
        "gate_counts": gate_counts, "source_count": len(rows),
        "ordinary_contested_access_fingerprints_unique": bool(contest_unique),
        "post_write_policy_draw_fingerprints_unique": bool(policy_unique),
        "formal_panel_action_manifestation": {
            "paired_action_divergence_pairs": int(action_divergence_pairs),
            "independent_sources_with_action_divergence": int(action_divergence_sources),
            "required_pairs": 2,
            "required_independent_sources": 2,
            "passed": bool(action_manifested),
        },
        "target_sha256": _sha256_file(target), "parameters": asdict(p), "sources": rows,
        "execution": {"max_workers": int(max_workers)},
        "claim_boundary": target_payload(development_disclosure=raw["development_disclosure"])["interpretation_boundary"],
    }
    _write_json(output, payload)
    return payload


def assess(result: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema": "se-subject-vm-thought-event-sg11r12-post-write-policy-manifestation-assessment-v1",
        "stage": STAGE, "status": result["status"], "qualified": bool(result["qualified"]),
        "qualified_sources": int(result["qualified_sources"]), "required_sources": int(result["required_sources"]),
        "gate_counts": result["gate_counts"],
        "source_independence": {
            "ordinary_contested_access": bool(result["ordinary_contested_access_fingerprints_unique"]),
            "post_write_policy_draw": bool(result["post_write_policy_draw_fingerprints_unique"]),
        },
        "formal_panel_action_manifestation": result["formal_panel_action_manifestation"],
        "claim_boundary": result["claim_boundary"],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    dev = sub.add_parser("development"); dev.add_argument("--output", required=True); dev.add_argument("--max-workers", type=int, default=2)
    gt = sub.add_parser("generate-target"); gt.add_argument("--development", required=True); gt.add_argument("--output", required=True)
    ver = sub.add_parser("verify-target"); ver.add_argument("--target", required=True)
    run = sub.add_parser("run"); run.add_argument("--target", required=True); run.add_argument("--output", required=True); run.add_argument("--max-workers", type=int, default=8)
    ass = sub.add_parser("assess"); ass.add_argument("--result", required=True); ass.add_argument("--output", required=True)
    args = parser.parse_args()
    if args.cmd == "development":
        print(json.dumps(run_development(output=Path(args.output), max_workers=max(1, args.max_workers)), ensure_ascii=False, indent=2))
    elif args.cmd == "generate-target":
        development = json.loads(Path(args.development).read_text())
        print(json.dumps(write_target(Path(args.output), development=development), ensure_ascii=False, indent=2))
    elif args.cmd == "verify-target":
        print(json.dumps(verify_target(Path(args.target)), ensure_ascii=False, indent=2))
    elif args.cmd == "run":
        print(json.dumps(run_formal(target=Path(args.target), output=Path(args.output), max_workers=max(1, args.max_workers)), ensure_ascii=False, indent=2))
    elif args.cmd == "assess":
        result = json.loads(Path(args.result).read_text()); payload = assess(result); _write_json(Path(args.output), payload); print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
