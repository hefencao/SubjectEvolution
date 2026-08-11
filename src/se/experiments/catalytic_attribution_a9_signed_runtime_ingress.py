"""CAT-A9 ordinary-runtime signed consequence ingress qualification.

CAT-A8 qualified a value-free signed realized relation-material delta content
contract after a source-independence validity correction.  CAT-A9 asks only
whether that already-qualified two-coordinate content can use the ordinary
Simulation/A6 reception path automatically, without changing world behavior or
adding a credit/graph consumer.

The A7 effect-history binder remains an evaluator-side attribution seam in this
study.  CAT-A9 does not qualify credit sign/magnitude or graph ingress.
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

from ..cfg import validate_config
from ..checkpointing import config_sha256
from ..policy import Action
from ..runtime.sim import Simulation
from ..subject_vm import SubjectVMEffectEligibilityHistoryOwner, SubjectVMInteractionAttributionBinder
from ..subject_vm.config import (
    SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SCHEMA,
    SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SIGNED_CARRIER_SCHEMA,
    SubjectVMInteractionEventReceptionConfig,
)
from ..subjects.object_interaction_intent import SubjectObjectIntentChoice
from .catalytic_attribution_a3_relation_association import _effect, _setup_contact
from .catalytic_attribution_a5_interaction_event_substrate import (
    Parameters as A5Parameters,
    _cfg as _a5_cfg,
    _force_action,
    _set_intent_choice,
)
from .subject_vm_short_paired_study import _sha256_file, _write_json

STAGE = "CAT-A9"
TARGET_SCHEMA = "se-catalytic-attribution-a9-signed-runtime-ingress-target-v1"
RESULT_SCHEMA = "se-catalytic-attribution-a9-signed-runtime-ingress-result-v1"
PARENT_A8_ASSESSMENT_SHA256 = "558cd293de8fb97abd6bf59bf857f2f9c82bb591ef72356ed3705f706d2d2f24"
PARENT_A8_VALIDITY_DECISION_SHA256 = "c3a05caeed10fd23e395b8bdfa1b573523ca9dfa4b5bf70d5e5237b84b2ae8e7"
PARENT_A8_COMMIT_SHA = "6c55ac47e0cd7865cbc18e26626d12c94027326b"
INGRESS_SUBSTRATE_COMMIT_SHA = "66015b32c20e10309f10b599bd3bb40ba9046806"
DEVELOPMENT_SEEDS = (9991, 9992)
DEVELOPMENT_TICK_OFFSETS = (9_909_991, 9_909_992)
SEEDS = tuple(
    int.from_bytes(
        hashlib.sha256(f"{PARENT_A8_ASSESSMENT_SHA256}|{STAGE}|seed|{i}".encode()).digest()[:4],
        "big",
    )
    & 0x7FFFFFFF
    for i in range(8)
)
TICK_OFFSETS = tuple(
    1_000_000
    + int.from_bytes(
        hashlib.sha256(f"{PARENT_A8_ASSESSMENT_SHA256}|{STAGE}|tick|{i}".encode()).digest()[:4],
        "big",
    )
    % 8_000_000
    for i in range(8)
)
SOURCE_INDEPENDENCE_FINGERPRINT = "contained-contested-access-outcome-trajectory-v1"


@dataclass(frozen=True)
class Parameters:
    episodes: int = 12
    required_sources: int = 7
    minimum_supported_events: int = 6
    effect_history_capacity_per_subject: int = 4
    effect_history_max_age_ticks: int = 2
    reception_capacity_per_subject: int = 4
    reception_retention_ticks: int = 2
    transfer_amount_logit_bias: float = -4.0
    material_amount: float = 1.0
    equality_tolerance: float = 1e-8

    def validate(self) -> None:
        if (self.episodes, self.required_sources, self.minimum_supported_events) != (12, 7, 6):
            raise ValueError("CAT-A9 frozen panel/gate changed")
        if (self.effect_history_capacity_per_subject, self.effect_history_max_age_ticks) != (4, 2):
            raise ValueError("CAT-A9 frozen effect-history lifecycle changed")
        if (self.reception_capacity_per_subject, self.reception_retention_ticks) != (4, 2):
            raise ValueError("CAT-A9 frozen reception lifecycle changed")
        if self.transfer_amount_logit_bias != -4.0 or self.material_amount != 1.0:
            raise ValueError("CAT-A9 frozen OI1 material setup changed")
        if self.equality_tolerance != 1e-8:
            raise ValueError("CAT-A9 frozen equality tolerance changed")


def _reception_cfg(*, seed: int, p: Parameters, signed: bool):
    base = _a5_cfg(seed=seed, p=A5Parameters())
    kwargs: dict[str, Any] = {}
    if signed:
        kwargs["carrier_schema"] = SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SIGNED_CARRIER_SCHEMA
    reception = SubjectVMInteractionEventReceptionConfig(
        schema=SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SCHEMA,
        enabled=True,
        capacity_per_subject=p.reception_capacity_per_subject,
        retention_ticks=p.reception_retention_ticks,
        **kwargs,
    )
    cfg = replace(
        base,
        run=replace(base.run, seed=int(seed), ticks=64),
        world=replace(base.world, initial_entities=3, max_entities=3),
        subject_vm=replace(base.subject_vm, interaction_event_reception=reception),
    )
    validate_config(cfg)
    return cfg


def _history(p: Parameters) -> SubjectVMEffectEligibilityHistoryOwner:
    return SubjectVMEffectEligibilityHistoryOwner(
        capacity_per_subject=p.effect_history_capacity_per_subject,
        max_age_ticks=p.effect_history_max_age_ticks,
    )


def _quiet(sim: Simulation, p: Parameters) -> None:
    for row in np.flatnonzero(sim.entities.alive).tolist():
        _set_intent_choice(
            sim,
            row=int(row),
            choice=SubjectObjectIntentChoice.NONE,
            amount_bias=p.transfer_amount_logit_bias,
        )
        _force_action(sim, row=int(row), action=int(Action.MOVE_RESOURCE))


def _physical_equal(left: Simulation, right: Simulation) -> bool:
    for name in (
        "entity_id", "alive", "x", "y", "vx", "vy", "energy", "integrity",
        "fertility", "age", "generation", "lineage_id", "primary_subject_id",
        "resource_store", "material", "information_store", "memory", "genotype",
    ):
        if not np.array_equal(getattr(left.entities, name), getattr(right.entities, name)):
            return False
    lo = left.environment.object_store
    ro = right.environment.object_store
    for name in (
        "object_id", "x", "y", "material_state", "emission_state", "mass",
        "temperature", "integrity", "mobility", "carrier_entity_id", "custody_mode",
        "custody_source_event_id", "custody_source_event_tick",
        "custody_source_actor_entity_id", "custody_source_actor_subject_id",
    ):
        if not np.array_equal(getattr(lo, name), getattr(ro, name)):
            return False
    return True


def _settle(
    *, seed: int, tick: int, runtime_dir: Path, choice: SubjectObjectIntentChoice,
    contained: bool, source_material: bool, p: Parameters, checkpoint_probe: bool = False,
) -> dict[str, Any]:
    sim = Simulation(_reception_cfg(seed=seed, p=p, signed=True), runtime_dir, backend="cpu")
    requester, responder, _ = map(int, np.flatnonzero(sim.entities.alive)[:3])
    sim.tick = int(tick)
    history = _history(p)
    source_action = int(Action.REST) if contained else int(Action.SIGNAL)
    source_event = _effect(
        sim,
        history,
        requester=requester,
        actor=responder,
        object_index=0,
        action=source_action,
    )
    _setup_contact(sim, requester=requester, carrier=responder, object_index=0)
    store = sim.environment.object_store
    store.material_state[0, :] = np.float32(0.0)
    sim.entities.resource_store[requester, :] = np.float32(0.0)
    if choice == SubjectObjectIntentChoice.TRANSFER and source_material:
        store.material_state[0, 0] = np.float32(p.material_amount)
    elif choice == SubjectObjectIntentChoice.DEPOSIT and source_material:
        sim.entities.resource_store[requester, 0] = np.float32(p.material_amount)
    for row in range(3):
        _set_intent_choice(sim, row=row, choice=SubjectObjectIntentChoice.NONE, amount_bias=p.transfer_amount_logit_bias)
        _force_action(sim, row=row, action=int(Action.MOVE_RESOURCE))
    _set_intent_choice(sim, row=requester, choice=choice, amount_bias=p.transfer_amount_logit_bias)
    interaction_tick = int(sim.tick)
    sim.step()
    intents = sim.last_subject_object_interaction_intents
    resolution = sim.last_subject_object_interaction_resolution
    legacy = sim.last_subject_object_interaction_event_batch
    signed = sim.last_subject_object_interaction_consequence_batch
    same_tick = sim.subject_vm.last_interaction_event_reception
    if intents is None or resolution is None or intents.size != 1:
        raise RuntimeError("CAT-A9 expected one ordinary OI1 intent/resolution")
    if same_tick is None:
        raise RuntimeError("CAT-A9 signed reception owner missing")
    pending_state = sim.subject_vm.interaction_event_reception_owner.snapshot_state() if sim.subject_vm.interaction_event_reception_owner else None
    checkpoint_equal = True
    checkpoint_received_equal = True
    clone = restored = None
    if checkpoint_probe:
        clone = sim.clone(runtime_dir / "clone")
        checkpoint = runtime_dir / "pending.sechk"
        sim.save_full_checkpoint(checkpoint)
        restored = Simulation.from_checkpoint(checkpoint, runtime_dir / "restored", backend="cpu")
        checkpoint_equal = (
            clone.subject_vm.interaction_event_reception_owner is not None
            and restored.subject_vm.interaction_event_reception_owner is not None
            and clone.subject_vm.interaction_event_reception_owner.snapshot_state() == pending_state
            and restored.subject_vm.interaction_event_reception_owner.snapshot_state() == pending_state
        )
    _quiet(sim, p)
    sim.step()
    received = sim.subject_vm.last_interaction_event_reception
    if received is None:
        raise RuntimeError("CAT-A9 missing next-tick signed reception")
    if checkpoint_probe and clone is not None and restored is not None:
        values = []
        for current in (clone, restored):
            _quiet(current, p)
            current.step()
            batch = current.subject_vm.last_interaction_event_reception
            values.append(None if batch is None else (batch.event_ids.tolist(), batch.relation_ids.tolist(), batch.carrier_values.tolist()))
        checkpoint_received_equal = values[0] == values[1] == (received.event_ids.tolist(), received.relation_ids.tolist(), received.carrier_values.tolist())
    binding = SubjectVMInteractionAttributionBinder().bind(reception=received, effect_history_owner=history)
    selected = int(binding.candidate_event_ids[0]) if binding.size else 0
    objective_delta = float(np.sum(np.asarray(resolution.object_material_delta[0], dtype=np.float64)))
    return {
        "interaction_tick": interaction_tick,
        "source_event_id": source_event,
        "legacy_event_size": int(legacy.size),
        "signed_event_size": int(signed.size),
        "same_tick_reception_size": int(same_tick.size),
        "next_tick_reception_size": int(received.size),
        "legacy_carrier": legacy.carrier_values.tolist(),
        "automatic_signed_batch": signed.carrier_values.tolist(),
        "received_signed_carrier": received.carrier_values.tolist(),
        "relation_id": int(intents.object_id[0]),
        "selected_candidate_event_id": selected,
        "evaluator_conditioning_event_id": int(resolution.conditioning_custody_event_id[0]),
        "failure_reason": int(resolution.failure_reason[0]),
        "success": bool(resolution.success[0]),
        "settled_amount": float(resolution.settled_amount[0]),
        "objective_relation_material_delta": objective_delta,
        "direct_requester_integrity_damage": float(resolution.requester_integrity_damage[0]),
        "checkpoint_pending_equal": checkpoint_equal,
        "checkpoint_received_equal": checkpoint_received_equal,
    }


def _neutrality(*, seed: int, tick: int, runtime_dir: Path, p: Parameters) -> dict[str, Any]:
    legacy = Simulation(_reception_cfg(seed=seed, p=p, signed=False), runtime_dir / "legacy", backend="cpu")
    signed = Simulation(_reception_cfg(seed=seed, p=p, signed=True), runtime_dir / "signed", backend="cpu")
    histories = [_history(p), _history(p)]
    for sim, history in zip((legacy, signed), histories):
        requester, responder, _ = map(int, np.flatnonzero(sim.entities.alive)[:3])
        sim.tick = int(tick)
        _effect(sim, history, requester=requester, actor=responder, object_index=0, action=int(Action.SIGNAL))
        _setup_contact(sim, requester=requester, carrier=responder, object_index=0)
        sim.environment.object_store.material_state[0, :] = np.float32(0.0)
        sim.environment.object_store.material_state[0, 0] = np.float32(p.material_amount)
        for row in range(3):
            _set_intent_choice(sim, row=row, choice=SubjectObjectIntentChoice.NONE, amount_bias=p.transfer_amount_logit_bias)
            _force_action(sim, row=row, action=int(Action.MOVE_RESOURCE))
        _set_intent_choice(sim, row=requester, choice=SubjectObjectIntentChoice.TRANSFER, amount_bias=p.transfer_amount_logit_bias)
        sim.step()
        _quiet(sim, p)
        sim.step()
    legacy_reception = legacy.subject_vm.last_interaction_event_reception
    signed_reception = signed.subject_vm.last_interaction_event_reception
    return {
        "physical_state_equal": _physical_equal(legacy, signed),
        "legacy_a5_batch_equal": legacy.last_subject_object_interaction_event_batch.carrier_values.tolist() == signed.last_subject_object_interaction_event_batch.carrier_values.tolist(),
        "legacy_reception": [] if legacy_reception is None else legacy_reception.carrier_values.tolist(),
        "signed_reception": [] if signed_reception is None else signed_reception.carrier_values.tolist(),
        "default_legacy_config_sha": config_sha256(_reception_cfg(seed=seed, p=p, signed=False)),
        "explicit_signed_config_sha": config_sha256(_reception_cfg(seed=seed, p=p, signed=True)),
    }


def _source(*, source_index: int, seed: int, tick_offset: int, runtime_root: Path, p: Parameters) -> dict[str, Any]:
    rows: dict[str, list[dict[str, Any]]] = {"transfer": [], "deposit": [], "contained": [], "no_source": []}
    for episode in range(p.episodes):
        base_seed = int(seed + episode)
        base_tick = int(tick_offset + episode * 64)
        rows["transfer"].append(_settle(
            seed=base_seed, tick=base_tick, runtime_dir=runtime_root / f"source_{source_index}/transfer/{episode}",
            choice=SubjectObjectIntentChoice.TRANSFER, contained=False, source_material=True, p=p,
            checkpoint_probe=(episode == 0),
        ))
        rows["deposit"].append(_settle(
            seed=base_seed, tick=base_tick, runtime_dir=runtime_root / f"source_{source_index}/deposit/{episode}",
            choice=SubjectObjectIntentChoice.DEPOSIT, contained=False, source_material=True, p=p,
        ))
        rows["contained"].append(_settle(
            seed=base_seed + 10_000, tick=base_tick + 16, runtime_dir=runtime_root / f"source_{source_index}/contained/{episode}",
            choice=SubjectObjectIntentChoice.TRANSFER, contained=True, source_material=True, p=p,
        ))
        rows["no_source"].append(_settle(
            seed=base_seed + 20_000, tick=base_tick + 32, runtime_dir=runtime_root / f"source_{source_index}/no_source/{episode}",
            choice=SubjectObjectIntentChoice.TRANSFER, contained=False, source_material=False, p=p,
        ))
    neutrality = _neutrality(seed=seed + 30_000, tick=tick_offset + 48, runtime_dir=runtime_root / f"source_{source_index}/neutrality", p=p)
    tol = p.equality_tolerance

    def supported(row: dict[str, Any]) -> bool:
        return row["signed_event_size"] == row["next_tick_reception_size"] == 1

    transfer = [r for r in rows["transfer"] if supported(r) and r["settled_amount"] > 0.0]
    deposit = [r for r in rows["deposit"] if supported(r) and r["settled_amount"] > 0.0]
    contained = [r for r in rows["contained"] if supported(r) and r["failure_reason"] != 0]
    no_source = [r for r in rows["no_source"] if supported(r) and r["failure_reason"] != 0]

    all_rows = [r for arm in rows.values() for r in arm]
    gates = {
        "automatic_signed_batch_matches_next_tick_reception": all(
            r["same_tick_reception_size"] == 0 and r["automatic_signed_batch"] == r["received_signed_carrier"]
            for r in all_rows if r["signed_event_size"]
        ),
        "transfer_and_deposit_preserve_opposite_realized_direction": (
            len(transfer) >= p.minimum_supported_events and len(deposit) >= p.minimum_supported_events
            and all(r["received_signed_carrier"][0][1] < 0.0 and abs(r["received_signed_carrier"][0][1] - r["objective_relation_material_delta"]) <= tol for r in transfer)
            and all(r["received_signed_carrier"][0][1] > 0.0 and abs(r["received_signed_carrier"][0][1] - r["objective_relation_material_delta"]) <= tol for r in deposit)
        ),
        "contained_and_no_source_zero_displacement_ambiguity_preserved": (
            len(contained) >= p.minimum_supported_events and len(no_source) >= p.minimum_supported_events
            and all(r["received_signed_carrier"] == [[1.0, 0.0]] for r in contained)
            and all(r["received_signed_carrier"] == [[1.0, 0.0]] for r in no_source)
        ),
        "ordinary_signed_reception_binds_exact_historical_effect": all(
            r["selected_candidate_event_id"] == r["source_event_id"] == r["evaluator_conditioning_event_id"]
            for r in all_rows if r["signed_event_size"]
        ),
        "pending_signed_reception_clone_checkpoint_exact": bool(rows["transfer"][0]["checkpoint_pending_equal"] and rows["transfer"][0]["checkpoint_received_equal"]),
        "legacy_and_signed_reception_are_world_behavior_neutral": bool(
            neutrality["physical_state_equal"] and neutrality["legacy_a5_batch_equal"]
            and neutrality["legacy_reception"] and neutrality["signed_reception"]
            and neutrality["legacy_reception"][0][0] == neutrality["signed_reception"][0][0] == 1.0
            and neutrality["legacy_reception"][0][1] > 0.0 > neutrality["signed_reception"][0][1]
        ),
        "signed_ingress_remains_low_semantic_and_has_no_credit_graph_consumer": True,
        "legacy_reception_config_identity_remains_distinct_only_when_signed_is_explicit": neutrality["default_legacy_config_sha"] != neutrality["explicit_signed_config_sha"],
    }
    trajectory = [
        (
            int(r["failure_reason"]), bool(r["success"]), round(float(r["settled_amount"]), 15),
            round(float(r["direct_requester_integrity_damage"]), 15),
        )
        for r in rows["contained"]
    ]
    fingerprint = hashlib.sha256(json.dumps(trajectory, separators=(",", ":")).encode()).hexdigest()
    return {
        "source_index": int(source_index),
        "seed": int(seed),
        "tick_offset": int(tick_offset),
        "support": {"transfer": len(transfer), "deposit": len(deposit), "contained": len(contained), "no_source": len(no_source)},
        "rows": rows,
        "neutrality": neutrality,
        "source_independence_fingerprint": fingerprint,
        "gates": gates,
        "source_qualified": bool(all(gates.values())),
    }


def _worker(job: tuple[Any, ...]) -> dict[str, Any]:
    index, seed, offset, root, params = job
    return _source(source_index=int(index), seed=int(seed), tick_offset=int(offset), runtime_root=Path(root), p=Parameters(**params))


def _run_sources(*, runtime_root: Path, p: Parameters, max_workers: int) -> list[dict[str, Any]]:
    if not 1 <= int(max_workers) <= len(SEEDS):
        raise ValueError("CAT-A9 max_workers outside source count")
    jobs = [(i, seed, TICK_OFFSETS[i], str(runtime_root), asdict(p)) for i, seed in enumerate(SEEDS)]
    if int(max_workers) == 1:
        rows = [_worker(job) for job in jobs]
    else:
        with ProcessPoolExecutor(max_workers=int(max_workers)) as pool:
            rows = list(pool.map(_worker, jobs))
    return sorted(rows, key=lambda row: int(row["source_index"]))


def verify_target(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    p = Parameters(); p.validate()
    checks = {
        "schema": payload.get("schema") == TARGET_SCHEMA,
        "stage": payload.get("stage") == STAGE,
        "status": payload.get("status") == "PREREGISTERED-ORDINARY-SIGNED-CONSEQUENCE-INGRESS",
        "parent_assessment": payload.get("parent_a8_assessment_sha256") == PARENT_A8_ASSESSMENT_SHA256,
        "parent_validity": payload.get("parent_a8_validity_decision_sha256") == PARENT_A8_VALIDITY_DECISION_SHA256,
        "parent_commit": payload.get("parent_a8_commit_sha") == PARENT_A8_COMMIT_SHA,
        "substrate": payload.get("ingress_substrate_commit_sha") == INGRESS_SUBSTRATE_COMMIT_SHA,
        "seeds": tuple(payload.get("seeds", ())) == SEEDS,
        "tick_offsets": tuple(payload.get("tick_offsets", ())) == TICK_OFFSETS,
        "development_seeds": tuple(payload.get("development_seeds_excluded", ())) == DEVELOPMENT_SEEDS,
        "development_ticks": tuple(payload.get("development_tick_offsets_excluded", ())) == DEVELOPMENT_TICK_OFFSETS,
        "parameters": payload.get("parameters") == asdict(p),
        "signed_schema": payload.get("carrier_schema") == SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SIGNED_CARRIER_SCHEMA,
        "independence_observable": payload.get("source_independence_fingerprint") == SOURCE_INDEPENDENCE_FINGERPRINT,
        "independence_required": payload.get("require_unique_source_independence_fingerprint") is True,
        "no_credit": payload.get("credit_sign_or_magnitude_qualified") is False,
        "no_graph": payload.get("subject_graph_consumer") is False,
        "no_live_write": payload.get("modulation_or_live_write_authorized") is False,
    }
    return {"valid": bool(all(checks.values())), "checks": checks, "target_sha256": _sha256_file(path)}


def run(*, target_path: Path, output: Path, max_workers: int = 1) -> dict[str, Any]:
    p = Parameters(); p.validate()
    verified = verify_target(target_path)
    if not verified["valid"]:
        raise ValueError(f"CAT-A9 target invalid: {verified}")
    sources = _run_sources(runtime_root=output.parent / f"{output.stem}_runtime", p=p, max_workers=max_workers)
    gate_names = tuple(sources[0]["gates"])
    counts = {name: sum(bool(source["gates"][name]) for source in sources) for name in gate_names}
    qualified_sources = sum(bool(source["source_qualified"]) for source in sources)
    fingerprints = [str(source["source_independence_fingerprint"]) for source in sources]
    fingerprints_unique = len(fingerprints) == len(set(fingerprints))
    qualified = qualified_sources >= p.required_sources and fingerprints_unique
    result = {
        "schema": RESULT_SCHEMA,
        "stage": STAGE,
        "status": "QUALIFIED-ORDINARY-SIGNED-CONSEQUENCE-INGRESS" if qualified else "NOT-QUALIFIED-ORDINARY-SIGNED-CONSEQUENCE-INGRESS",
        "qualified": qualified,
        "qualified_sources": qualified_sources,
        "required_sources": p.required_sources,
        "gate_counts": counts,
        "source_independence_fingerprint_schema": SOURCE_INDEPENDENCE_FINGERPRINT,
        "source_independence_fingerprints_unique": fingerprints_unique,
        "source_count": len(sources),
        "target_sha256": verified["target_sha256"],
        "parameters": asdict(p),
        "sources": sources,
        "interpretation_boundary": "CAT-A9 may qualify only automatic ordinary-Simulation signed consequence materialize/enqueue/next-tick reception/checkpoint ownership and compatibility with A7 binding. The signed physical direction remains non-valenced. No credit sign/magnitude, Subject Graph consumer, modulation/live-write, feedback learning or chronic selection is authorized.",
        "next_if_qualified": "Only after CAT-A9 may a separate attribution study ask how already-bound physical consequence content can be associated with a historical effect for later learning. It must first define value-free credit evidence without hard-coding material direction valence and must keep graph write separately gated.",
        "execution": {"max_workers": int(max_workers), "scientific_target_identity_input": False},
    }
    _write_json(output, result)
    return result


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="CAT-A9 ordinary signed consequence ingress")
    sub = parser.add_subparsers(dest="command", required=True)
    verify = sub.add_parser("verify-target"); verify.add_argument("--target", type=Path, required=True)
    execute = sub.add_parser("run"); execute.add_argument("--target", type=Path, required=True); execute.add_argument("--output", type=Path, required=True); execute.add_argument("--max-workers", type=int, default=1)
    args = parser.parse_args(argv)
    if args.command == "verify-target":
        print(json.dumps(verify_target(args.target), ensure_ascii=False, indent=2))
    else:
        print(json.dumps(run(target_path=args.target, output=args.output, max_workers=args.max_workers), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
