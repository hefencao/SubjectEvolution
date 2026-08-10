"""CAT-A7 as-of-interaction reception-to-effect binding audit.

A6 qualified next-tick bounded reception.  A7 asks whether each received A5
interaction event can be bound to the historical effect candidate that was
actually current when the interaction occurred, without consulting evaluator
conditioning-event identity or any consequence value.

The critical causal cut is same-tick post-consequence supersession: OI1 settles
before OA1.  Therefore an OA1 effect on the same relation later in the
interaction tick is future with respect to the received consequence and must
not steal attribution at t+1 reception.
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
from ..policy import Action
from ..runtime.sim import Simulation
from ..runtime.subject_object_interaction import SubjectObjectInteractionFailure
from ..subject_vm import (
    SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SCHEMA,
    SubjectVMEffectEligibilityHistoryOwner,
    SubjectVMInteractionAttributionBinder,
    SubjectVMInteractionEventReceptionConfig,
)
from ..subjects.object_interaction_intent import SubjectObjectIntentChoice
from .catalytic_attribution_a3_relation_association import (
    _action_map as _a3_action_map,
    _effect,
    _observe_effect,
    _setup_contact,
)
from .catalytic_attribution_a5_interaction_event_substrate import (
    Parameters as A5Parameters,
    _cfg as _a5_cfg,
    _force_action,
    _set_intent_choice,
)
from .subject_vm_short_paired_study import _sha256_file, _write_json

STAGE = "CAT-A7"
TARGET_SCHEMA = "se-catalytic-attribution-a7-reception-binding-target-v1"
RESULT_SCHEMA = "se-catalytic-attribution-a7-reception-binding-result-v1"
PARENT_A6_RESULT_SHA256 = "c9f39c83e84291a64215d39de7552844720ada325910b8aa3d0b88a76f68984b"
PARENT_A6_COMMIT_SHA = "64cfa86fe190be4a9fee37df23aff3d0ca7d2279"
BINDING_SUBSTRATE_COMMIT_SHA = "4f9b34e9f2b5f56e8d4ec8b7b798c0020d83067e"
DEVELOPMENT_SEEDS = (7991, 7992)
DEVELOPMENT_TICK_OFFSETS = (9_907_991, 9_907_992)
SEEDS = tuple(
    int.from_bytes(
        hashlib.sha256(f"{PARENT_A6_RESULT_SHA256}|{STAGE}|seed|{i}".encode()).digest()[:4],
        "big",
    )
    & 0x7FFFFFFF
    for i in range(8)
)
TICK_OFFSETS = tuple(
    1_000_000
    + int.from_bytes(
        hashlib.sha256(f"{PARENT_A6_RESULT_SHA256}|{STAGE}|tick|{i}".encode()).digest()[:4],
        "big",
    )
    % 8_000_000
    for i in range(8)
)
ARMS = (
    "matched-prior-effect",
    "post-consequence-same-tick-supersession",
    "pre-consequence-supersession",
    "expired-prior-effect",
    "competing-relation",
    "staging-no-candidate",
)


@dataclass(frozen=True)
class Parameters:
    episodes: int = 12
    required_sources: int = 7
    minimum_supported_consequences: int = 6
    capacity_per_subject: int = 4
    max_age_ticks: int = 2
    reception_capacity_per_subject: int = 4
    reception_retention_ticks: int = 2
    material_amount: float = 1.0
    transfer_amount_logit_bias: float = -4.0

    def validate(self) -> None:
        if (self.episodes, self.required_sources, self.minimum_supported_consequences) != (12, 7, 6):
            raise ValueError("CAT-A7 frozen panel/gate changed")
        if (self.capacity_per_subject, self.max_age_ticks) != (4, 2):
            raise ValueError("CAT-A7 frozen effect-history lifecycle changed")
        if (self.reception_capacity_per_subject, self.reception_retention_ticks) != (4, 2):
            raise ValueError("CAT-A7 frozen A6 reception lifecycle changed")
        if self.material_amount != 1.0 or self.transfer_amount_logit_bias != -4.0:
            raise ValueError("CAT-A7 frozen interaction setup changed")


def _cfg(*, seed: int, p: Parameters):
    base = _a5_cfg(seed=seed, p=A5Parameters())
    reception = SubjectVMInteractionEventReceptionConfig(
        schema=SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SCHEMA,
        enabled=True,
        capacity_per_subject=p.reception_capacity_per_subject,
        retention_ticks=p.reception_retention_ticks,
    )
    cfg = replace(
        base,
        run=replace(base.run, seed=int(seed), ticks=64),
        world=replace(base.world, initial_entities=3, max_entities=3),
        policy=replace(base.policy, subject_object_custody_action_map=_a3_action_map()),
        subject_vm=replace(base.subject_vm, interaction_event_reception=reception),
    )
    validate_config(cfg)
    return cfg


def _quiet(sim: Simulation) -> None:
    for row in np.flatnonzero(sim.entities.alive).tolist():
        _set_intent_choice(
            sim,
            row=int(row),
            choice=SubjectObjectIntentChoice.NONE,
            amount_bias=-4.0,
        )
        _force_action(sim, row=int(row), action=int(Action.MOVE_RESOURCE))


def _owner(p: Parameters) -> SubjectVMEffectEligibilityHistoryOwner:
    return SubjectVMEffectEligibilityHistoryOwner(
        capacity_per_subject=p.capacity_per_subject,
        max_age_ticks=p.max_age_ticks,
    )


def _observe_single_oa1_effect(
    owner: SubjectVMEffectEligibilityHistoryOwner,
    *,
    sim: Simulation,
    action: int,
) -> int:
    results = sim.last_subject_object_custody_action_results
    if results is None or len(results) != 1:
        raise RuntimeError(f"CAT-A7 expected one post-interaction OA1 effect, got {results!r}")
    result = results[0]
    _observe_effect(owner, sim=sim, result=result, action=int(action))
    if not bool(result.success):
        raise RuntimeError("CAT-A7 post-interaction OA1 effect failed")
    return int(result.source_action_event_id)


def _interaction_then_reception(
    *,
    sim: Simulation,
    owner: SubjectVMEffectEligibilityHistoryOwner,
    requester: int,
    responder: int,
    object_index: int,
    p: Parameters,
    post_action: int | None = None,
) -> dict[str, Any]:
    _setup_contact(sim, requester=requester, carrier=responder, object_index=object_index)
    store = sim.environment.object_store
    store.material_state[object_index, :] = np.float32(0.0)
    store.material_state[object_index, 0] = np.float32(p.material_amount)
    for row in range(3):
        _set_intent_choice(
            sim,
            row=row,
            choice=SubjectObjectIntentChoice.NONE,
            amount_bias=p.transfer_amount_logit_bias,
        )
        _force_action(sim, row=row, action=int(Action.MOVE_RESOURCE))
    _set_intent_choice(
        sim,
        row=requester,
        choice=SubjectObjectIntentChoice.TRANSFER,
        amount_bias=p.transfer_amount_logit_bias,
    )
    if post_action is not None:
        _force_action(sim, row=responder, action=int(post_action))
    interaction_tick = int(sim.tick)
    sim.step()
    intents = sim.last_subject_object_interaction_intents
    resolution = sim.last_subject_object_interaction_resolution
    event_batch = sim.last_subject_object_interaction_event_batch
    if intents is None or resolution is None or intents.size != 1:
        raise RuntimeError("CAT-A7 expected one ordinary OI1 interaction")
    post_event = 0
    if post_action is not None:
        post_event = _observe_single_oa1_effect(owner, sim=sim, action=int(post_action))
    receiver_subject = 0 if event_batch.size == 0 else int(event_batch.receiver_subject_ids[0])
    relation_id = int(intents.object_id[0])
    naive_current = owner.candidate_for_relation(
        subject_id=receiver_subject,
        tick=int(sim.tick),
        relation_kind=1,
        relation_id=relation_id,
    ) if receiver_subject > 0 else None
    _quiet(sim)
    sim.step()
    reception = sim.subject_vm.last_interaction_event_reception
    if reception is None:
        raise RuntimeError("CAT-A7 missing A6 reception batch")
    binder = SubjectVMInteractionAttributionBinder()
    binding = binder.bind(reception=reception, effect_history_owner=owner)
    selected = 0
    selected_tick = -1
    if binding.size:
        selected = int(binding.candidate_event_ids[0])
        selected_tick = int(binding.candidate_effect_ticks[0])
    return {
        "interaction_tick": interaction_tick,
        "reception_tick": int(reception.tick),
        "event_size": int(event_batch.size),
        "reception_size": int(reception.size),
        "relation_id": relation_id,
        "receiver_subject_id": receiver_subject,
        "failure_reason": int(resolution.failure_reason[0]),
        "direct_requester_integrity_damage": float(resolution.requester_integrity_damage[0]),
        "evaluator_conditioning_event_id": int(resolution.conditioning_custody_event_id[0]),
        "evaluator_conditioning_tick": int(resolution.conditioning_custody_event_tick[0]),
        "selected_candidate_event_id": selected,
        "selected_candidate_effect_tick": selected_tick,
        "naive_current_candidate_event_id": 0 if naive_current is None else int(naive_current.event_id),
        "naive_current_candidate_tick": -1 if naive_current is None else int(naive_current.tick),
        "post_effect_event_id": post_event,
        "binder_audit": binder.audit_payload(),
        "owner_audit": owner.audit_payload(),
    }


def _episode(*, seed: int, tick: int, arm: str, runtime_dir: Path, p: Parameters) -> dict[str, Any]:
    sim = Simulation(_cfg(seed=seed, p=p), runtime_dir, backend="cpu")
    requester, responder, _other = map(int, np.flatnonzero(sim.entities.alive)[:3])
    store = sim.environment.object_store
    if store.count < 2:
        raise RuntimeError("CAT-A7 requires at least two objects")
    oa, ob = 0, 1
    sim.tick = int(tick)
    owner = _owner(p)
    source_event = 0
    source_event_b = 0

    if arm == "matched-prior-effect":
        source_event = _effect(
            sim, owner, requester=requester, actor=responder, object_index=oa, action=int(Action.REST)
        )
        out = _interaction_then_reception(
            sim=sim, owner=owner, requester=requester, responder=responder,
            object_index=oa, p=p,
        )
    elif arm == "post-consequence-same-tick-supersession":
        source_event = _effect(
            sim, owner, requester=requester, actor=responder, object_index=oa, action=int(Action.REST)
        )
        out = _interaction_then_reception(
            sim=sim, owner=owner, requester=requester, responder=responder,
            object_index=oa, p=p, post_action=int(Action.SIGNAL),
        )
    elif arm == "pre-consequence-supersession":
        _effect(sim, owner, requester=requester, actor=responder, object_index=oa, action=int(Action.REST))
        _effect(sim, owner, requester=requester, actor=responder, object_index=oa, action=int(Action.SIGNAL))
        source_event = _effect(
            sim, owner, requester=requester, actor=responder, object_index=oa, action=int(Action.REST)
        )
        out = _interaction_then_reception(
            sim=sim, owner=owner, requester=requester, responder=responder,
            object_index=oa, p=p,
        )
    elif arm == "expired-prior-effect":
        source_event = _effect(
            sim, owner, requester=requester, actor=responder, object_index=oa, action=int(Action.REST)
        )
        _quiet(sim)
        sim.step()
        out = _interaction_then_reception(
            sim=sim, owner=owner, requester=requester, responder=responder,
            object_index=oa, p=p,
        )
    elif arm == "competing-relation":
        _effect(sim, owner, requester=requester, actor=responder, object_index=oa, action=int(Action.REST))
        source_event = _effect(
            sim, owner, requester=requester, actor=responder, object_index=oa, action=int(Action.SIGNAL)
        )
        source_event_b = _effect(
            sim, owner, requester=requester, actor=responder, object_index=ob, action=int(Action.REST)
        )
        out = _interaction_then_reception(
            sim=sim, owner=owner, requester=requester, responder=responder,
            object_index=ob, p=p,
        )
    elif arm == "staging-no-candidate":
        oid = int(store.object_id[oa])
        _setup_contact(sim, requester=requester, carrier=responder, object_index=oa)
        sim.environment.object_custody_system.stage_attach(
            store,
            object_id=oid,
            carrier_entity_id=int(sim.entities.entity_id[responder]),
            contained=True,
        )
        out = _interaction_then_reception(
            sim=sim, owner=owner, requester=requester, responder=responder,
            object_index=oa, p=p,
        )
    else:
        raise ValueError(arm)
    return {
        "arm": arm,
        "source_event_id": source_event,
        "source_event_b_id": source_event_b,
        **out,
    }


def _source(*, source_index: int, seed: int, tick_offset: int, runtime_root: Path, p: Parameters) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    for arm_index, arm in enumerate(ARMS):
        for episode in range(p.episodes):
            rows.append(
                _episode(
                    seed=seed + arm_index * 100_003 + episode,
                    tick=tick_offset + (arm_index * p.episodes + episode) * 32,
                    arm=arm,
                    runtime_dir=runtime_root / f"source_{source_index}" / arm / f"episode_{episode}",
                    p=p,
                )
            )
    by = {arm: [row for row in rows if row["arm"] == arm] for arm in ARMS}
    contested = lambda arm: [
        row for row in by[arm]
        if row["failure_reason"] == int(SubjectObjectInteractionFailure.CONTESTED_ACCESS_LOST)
    ]
    matched = contested("matched-prior-effect")
    post = contested("post-consequence-same-tick-supersession")
    pre = contested("pre-consequence-supersession")
    expired = contested("expired-prior-effect")
    competing = contested("competing-relation")
    staging = contested("staging-no-candidate")
    enough = lambda rows: len(rows) >= p.minimum_supported_consequences
    privileged_clean = all(
        row["binder_audit"]["conditioning_event_identity_selector_input"] is False
        and row["binder_audit"]["requester_damage_selector_input"] is False
        and row["binder_audit"]["failure_reason_selector_input"] is False
        and row["binder_audit"]["reward_value_fitness_selector_input"] is False
        and row["binder_audit"]["subject_graph_consumer"] is False
        and row["binder_audit"]["credit_magnitude_or_sign"] is False
        and row["binder_audit"]["modulation_or_live_write"] is False
        for row in rows
    )
    gates = {
        "matched_prior_effect_binds_exact_objective_ancestry": enough(matched) and all(
            row["selected_candidate_event_id"] == row["source_event_id"] == row["evaluator_conditioning_event_id"]
            and row["selected_candidate_effect_tick"] < row["interaction_tick"]
            for row in matched
        ),
        "post_consequence_same_tick_effect_cannot_steal_attribution": enough(post) and all(
            row["selected_candidate_event_id"] == row["source_event_id"] == row["evaluator_conditioning_event_id"]
            and row["post_effect_event_id"] != 0
            and row["naive_current_candidate_event_id"] == row["post_effect_event_id"]
            and row["post_effect_event_id"] != row["selected_candidate_event_id"]
            and row["naive_current_candidate_tick"] == row["interaction_tick"]
            for row in post
        ),
        "pre_consequence_supersession_binds_new_prior_effect": enough(pre) and all(
            row["selected_candidate_event_id"] == row["source_event_id"] == row["evaluator_conditioning_event_id"]
            and row["selected_candidate_effect_tick"] < row["interaction_tick"]
            for row in pre
        ),
        "expired_prior_effect_is_unbound_without_fallback": enough(expired) and all(
            row["selected_candidate_event_id"] == 0
            and row["evaluator_conditioning_event_id"] == row["source_event_id"] != 0
            for row in expired
        ),
        "competing_relation_binds_only_interaction_relation": enough(competing) and all(
            row["selected_candidate_event_id"] == row["source_event_b_id"] == row["evaluator_conditioning_event_id"]
            and row["source_event_id"] != row["source_event_b_id"]
            for row in competing
        ),
        "staging_relation_remains_unbound_and_has_no_endogenous_ancestry": enough(staging) and all(
            row["selected_candidate_event_id"] == 0
            and row["evaluator_conditioning_event_id"] == 0
            for row in staging
        ),
        "a6_reception_is_next_tick_for_all_supported_events": all(
            row["reception_size"] == 1
            and row["reception_tick"] == row["interaction_tick"] + 1
            and row["event_size"] == 1
            for row in matched + post + pre + expired + competing + staging
        ),
        "binding_has_no_oracle_value_credit_or_graph_inputs": privileged_clean,
    }
    fingerprint = hashlib.sha256(
        json.dumps(
            [
                (
                    row["arm"], row["interaction_tick"], row["relation_id"],
                    row["evaluator_conditioning_event_id"], row["post_effect_event_id"],
                )
                for row in rows
            ],
            separators=(",", ":"),
        ).encode()
    ).hexdigest()
    return {
        "source_index": source_index,
        "seed": seed,
        "tick_offset": tick_offset,
        "records": rows,
        "support": {arm: len(contested(arm)) for arm in ARMS},
        "event_fingerprint": fingerprint,
        "gates": gates,
        "source_qualified": bool(all(gates.values())),
    }


def _worker(job: tuple[Any, ...]) -> dict[str, Any]:
    index, seed, offset, root, params = job
    return _source(
        source_index=int(index),
        seed=int(seed),
        tick_offset=int(offset),
        runtime_root=Path(root),
        p=Parameters(**params),
    )


def _run_sources(*, runtime_root: Path, p: Parameters, max_workers: int) -> list[dict[str, Any]]:
    if not 1 <= int(max_workers) <= len(SEEDS):
        raise ValueError("CAT-A7 max_workers outside source count")
    jobs = [(i, seed, TICK_OFFSETS[i], str(runtime_root), asdict(p)) for i, seed in enumerate(SEEDS)]
    if max_workers == 1:
        rows = [_worker(job) for job in jobs]
    else:
        with ProcessPoolExecutor(max_workers=max_workers) as pool:
            rows = list(pool.map(_worker, jobs))
    return sorted(rows, key=lambda row: int(row["source_index"]))


def verify_target(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    p = Parameters(); p.validate()
    checks = {
        "schema": payload.get("schema") == TARGET_SCHEMA,
        "stage": payload.get("stage") == STAGE,
        "status": payload.get("status") == "PREREGISTERED-AS-OF-INTERACTION-RECEPTION-BINDING",
        "parent_result": payload.get("parent_a6_result_sha256") == PARENT_A6_RESULT_SHA256,
        "parent_commit": payload.get("parent_a6_commit_sha") == PARENT_A6_COMMIT_SHA,
        "binding_substrate": payload.get("binding_substrate_commit_sha") == BINDING_SUBSTRATE_COMMIT_SHA,
        "seeds": tuple(payload.get("seeds", ())) == SEEDS,
        "tick_offsets": tuple(payload.get("tick_offsets", ())) == TICK_OFFSETS,
        "development_seeds": tuple(payload.get("development_seeds_excluded", ())) == DEVELOPMENT_SEEDS,
        "development_ticks": tuple(payload.get("development_tick_offsets_excluded", ())) == DEVELOPMENT_TICK_OFFSETS,
        "parameters": payload.get("parameters") == asdict(p),
        "arms": tuple(payload.get("arms", ())) == ARMS,
        "action_map": payload.get("ordinary_action_map") == {"REST":"attached-contained","SIGNAL":"release"},
        "carrier_width": payload.get("subject_visible_carrier_width") == 2,
        "relation_hidden": payload.get("relation_id_subject_visible") is False,
        "event_hidden": payload.get("event_id_subject_visible") is False,
        "time_rule": payload.get("binding_time_rule") == "effect_tick < interaction_tick <= superseded_tick_if_any",
        "same_tick_order": payload.get("ordinary_runtime_same_tick_order") == "OI1-settlement-before-OA1-effect",
        "selector_inputs": payload.get("binding_selector_inputs") == [
            "a6-receiver-subject-id-internal-routing",
            "a6-relation-id-internal-routing",
            "a6-interaction-tick-internal-routing",
            "bounded-effect-history-owner",
        ],
        "no_oracle": payload.get("conditioning_event_identity_selector_input") is False,
        "no_damage": payload.get("requester_damage_selector_input") is False,
        "no_failure": payload.get("failure_reason_selector_input") is False,
        "no_reward": payload.get("reward_value_fitness_selector_input") is False,
        "no_graph": payload.get("subject_graph_consumer") is False,
        "no_credit": payload.get("credit_magnitude_or_sign_qualified") is False,
        "no_live_write": payload.get("modulation_or_live_write_authorized") is False,
    }
    return {"valid": bool(all(checks.values())), "checks": checks, "target_sha256": _sha256_file(path)}


def run(*, target_path: Path, output: Path, max_workers: int = 1) -> dict[str, Any]:
    p = Parameters(); p.validate()
    verified = verify_target(target_path)
    if not verified["valid"]:
        raise ValueError(f"CAT-A7 target invalid: {verified}")
    sources = _run_sources(
        runtime_root=output.parent / f"{output.stem}_runtime",
        p=p,
        max_workers=max_workers,
    )
    gate_names = tuple(sources[0]["gates"])
    counts = {gate: sum(bool(source["gates"][gate]) for source in sources) for gate in gate_names}
    qualified_sources = sum(bool(source["source_qualified"]) for source in sources)
    fingerprints_unique = len({source["event_fingerprint"] for source in sources}) == len(sources)
    qualified = qualified_sources >= p.required_sources and fingerprints_unique
    result = {
        "schema": RESULT_SCHEMA,
        "stage": STAGE,
        "status": "QUALIFIED-AS-OF-INTERACTION-RECEPTION-BINDING" if qualified else "NOT-QUALIFIED-AS-OF-INTERACTION-RECEPTION-BINDING",
        "qualified": qualified,
        "qualified_sources": qualified_sources,
        "required_sources": p.required_sources,
        "gate_counts": counts,
        "event_fingerprints_unique": fingerprints_unique,
        "source_count": len(sources),
        "target_sha256": verified["target_sha256"],
        "parameters": asdict(p),
        "sources": sources,
        "interpretation_boundary": (
            "CAT-A7 may qualify non-oracle next-tick reception binding to the historical objective effect candidate that was causally prior at interaction time. "
            "It does not assign credit sign/magnitude, interpret A5 carrier values, feed policy/Subject Graph, authorize modulation/live-write, or establish chronic feedback selection."
        ),
        "next_if_qualified": (
            "Only after CAT-A7 qualification may a separate causal-cut study ask what value-free physical update, if any, can be associated with the bound candidate. "
            "That study must keep event content, attribution binding, credit sign/magnitude, and graph write ownership separate."
        ),
        "execution": {"max_workers": int(max_workers), "scientific_target_identity_input": False},
    }
    _write_json(output, result)
    return result


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="CAT-A7 as-of-interaction reception binding audit")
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
