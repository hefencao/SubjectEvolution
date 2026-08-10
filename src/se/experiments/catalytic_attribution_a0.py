"""CAT-A0 objective event-provenance and FB-I1 coverage audit.

CAT-S1/CAT-R0 established ecological leverage and role-symmetric source health,
but they do not establish that the current Subject-VM feedback carrier can
attribute that leverage.  CAT-A0 isolates one ordinary cross-tick chain:

  canonical Action(t) -> SUBJ-OA1 contained custody state ->
  ordinary SUBJ-OI1 requester consequence(t+1).

The world exposes only observer-side causal provenance.  The experiment checks
that the later OI1 resolution points exactly to the endogenous canonical Action
that established the custody state, while separately diagnosing the current
FB-I1 one-step coverage boundary: OI1 settles before the canonical-Action
Objective-Fact snapshot, and the responder's prior one-step event is overwritten
by the next canonical event.  This stage does not assign credit, update graph
parameters, or qualify learning/fitness/chronic selection.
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
from ..policy import Action, ParametricPolicy
from ..runtime.sim import Simulation
from ..runtime.subject_object_interaction import SubjectObjectInteractionFailure
from ..subjects.object_interaction_intent import SubjectObjectIntentChoice
from .subject_vm_feedback_ingress_fbi3_ecological_turnover import (
    Parameters as FeedbackParameters,
    _subject_vm_config as _feedback_subject_vm_config,
)
from .subject_vm_short_paired_study import _sha256_file, _write_json

STAGE = "CAT-A0"
TARGET_SCHEMA = "se-catalytic-attribution-a0-target-v1"
RESULT_SCHEMA = "se-catalytic-attribution-a0-result-v1"
PARENT_MAIN_SHA = "41842802655c27dc38c575b3c3f2c4b90486e155"
ATTRIBUTION_SUBSTRATE_SHA = "6354e75b133170851dd1c4d8daed4c775e5b79d6"
BASE_CONFIG = "configs/mvp_short_object_custody_contested_access_v1.json"
DEVELOPMENT_SEEDS = (991, 992)
SEEDS = tuple(
    int.from_bytes(
        hashlib.sha256(f"{ATTRIBUTION_SUBSTRATE_SHA}|{STAGE}|seed|{i}".encode()).digest()[:4],
        "big",
    )
    & 0x7FFFFFFF
    for i in range(8)
)
TICK_OFFSETS = tuple(
    1_000_000
    + int.from_bytes(
        hashlib.sha256(f"{ATTRIBUTION_SUBSTRATE_SHA}|{STAGE}|tick|{i}".encode()).digest()[:4],
        "big",
    )
    % 8_000_000
    for i in range(8)
)


@dataclass(frozen=True)
class Parameters:
    episodes: int = 16
    initial_entities: int = 2
    required_sources: int = 7
    contained_access_base_probability: float = 0.12
    exposed_access_base_probability: float = 0.95
    contested_failure_integrity_cost: float = 0.03
    contained_maintenance_energy_cost: float = 0.0
    transfer_amount_logit_bias: float = -4.0
    minimum_contested_losses: int = 8
    feedback_integrity_fact_index: int = 1
    coverage_tolerance: float = 5.0e-6

    def validate(self) -> None:
        if (self.episodes, self.initial_entities, self.required_sources) != (16, 2, 7):
            raise ValueError("CAT-A0 frozen panel size/gate changed")
        if (self.contained_access_base_probability, self.exposed_access_base_probability) != (0.12, 0.95):
            raise ValueError("CAT-A0 frozen access physics changed")
        if self.contested_failure_integrity_cost != 0.03 or self.contained_maintenance_energy_cost != 0.0:
            raise ValueError("CAT-A0 frozen requester/maintenance physics changed")
        if self.transfer_amount_logit_bias != -4.0:
            raise ValueError("CAT-A0 frozen transfer intervention changed")
        if self.minimum_contested_losses != 8:
            raise ValueError("CAT-A0 frozen provenance support gate changed")
        if self.feedback_integrity_fact_index != 1 or self.coverage_tolerance != 5.0e-6:
            raise ValueError("CAT-A0 frozen feedback coverage audit changed")


def _action_map() -> tuple[int, ...]:
    values = [int(ObjectCustodyTransition.NONE)] * len(Action)
    values[int(Action.REST)] = int(ObjectCustodyTransition.ATTACHED_CONTAINED)
    return tuple(values)


def _formal_cfg(*, seed: int, p: Parameters):
    base = load_config(BASE_CONFIG)
    feedback = _feedback_subject_vm_config(FeedbackParameters(), evolution=False, physical=False)
    knowledge = replace(
        base.knowledge,
        policy_influence_enabled=False,
        latent_policy_enabled=False,
        routing_cost_enabled=False,
        working_memory_enabled=False,
        sparse_selection_enabled=False,
        sparse_selection_capacity_schema="fixed-config-topk-v1",
    )
    cfg = replace(
        base,
        run=replace(base.run, seed=int(seed), ticks=2 * p.episodes + 2),
        world=replace(base.world, initial_entities=p.initial_entities, max_entities=p.initial_entities),
        environment=replace(
            base.environment,
            environment_object_contained_access_base_probability=p.contained_access_base_probability,
            environment_object_exposed_access_base_probability=p.exposed_access_base_probability,
            environment_object_contested_failure_integrity_cost=p.contested_failure_integrity_cost,
            environment_object_contained_maintenance_energy_cost=p.contained_maintenance_energy_cost,
        ),
        policy=replace(
            base.policy,
            schema="inherited-linear-policy-v1",
            subject_object_custody_action_schema="canonical-action-local-custody-transition-v1",
            subject_object_custody_action_map=_action_map(),
            mutation_probability=0.0,
            mutation_std=0.0,
        ),
        knowledge=knowledge,
        differentiation=replace(base.differentiation, enabled=False, schema="disabled"),
        subject_vm=feedback,
    )
    validate_config(cfg)
    return cfg


def _force_actions(sim: Simulation, *, requester: int, responder: int) -> None:
    strategy = sim.entities.genotype[:, sim.policy.STRATEGY_START : sim.policy.STRATEGY_STOP].reshape(
        sim.entities.genotype.shape[0], len(Action), sim.policy.STRATEGY_FEATURES
    )
    strategy[:] = np.float32(0.0)
    strategy[:, :, 0] = np.float32(-40.0)
    strategy[requester, int(Action.MOVE_RESOURCE), 0] = np.float32(40.0)
    strategy[responder, int(Action.REST), 0] = np.float32(40.0)


def _set_intent_choice(
    sim: Simulation, *, row: int, choice: SubjectObjectIntentChoice, amount_bias: float
) -> None:
    start = ParametricPolicy.subject_object_intent_gene_start(sim.cfg)
    block = sim.entities.genotype[row, start : start + ParametricPolicy.SUBJECT_OBJECT_INTENT_GENES]
    block[:] = np.float32(0.0)
    for kind in range(4):
        block[kind * 5] = np.float32(-30.0)
    block[int(choice) * 5] = np.float32(30.0)
    cursor = 4 * 5 + 8
    for channel in range(4):
        block[cursor + channel * 6] = np.float32(-30.0)
    block[cursor] = np.float32(30.0)
    cursor += 4 * 6
    block[cursor : cursor + 3] = np.float32(0.0)
    block[cursor] = np.float32(amount_bias)


def _reset_observable_setup(sim: Simulation, *, requester: int, responder: int, object_index: int) -> None:
    store = sim.environment.object_store
    x = np.float32(40.0)
    y = np.float32(40.0)
    sim.entities.x[[requester, responder]] = x
    sim.entities.y[[requester, responder]] = y
    sim.entities.genotype[[requester, responder], 0] = np.float32(1.0)
    sim.entities.information_store[[requester, responder]] = np.float32(1.0)
    sim.entities.genotype[requester, 5] = np.float32(-1.0)
    sim.entities.genotype[responder, 5] = np.float32(1.0)
    sim.entities.energy[[requester, responder]] = np.float32(sim.cfg.entities.max_energy)
    sim.entities.integrity[[requester, responder]] = np.float32(1.0)
    sim.entities.fertility[[requester, responder]] = np.float32(0.0)
    sim.entities.oxygenation[[requester, responder]] = np.float32(1.0)
    sim.entities.tissue_condition[[requester, responder]] = np.float32(1.0)
    sim.entities.structure_condition[[requester, responder]] = np.float32(1.0)
    sim.entities.physiology_sensor_multiplier[[requester, responder]] = np.float32(1.0)
    store.x[object_index] = x
    store.y[object_index] = y
    store.material_state[object_index, 0] = np.float32(1.0)
    for other in range(store.count):
        if other != object_index:
            store.x[other] = np.float32(5.0 + other)
            store.y[other] = np.float32(5.0 + other)


def _stable_draw_fingerprint(sim: Simulation, *, requester: int, responder: int, object_index: int, ticks: list[int]) -> str:
    store = sim.environment.object_store
    values = [
        sim.environment.object_custody_system._stable_draw(
            actor_id=int(sim.entities.entity_id[requester]),
            carrier_id=int(sim.entities.entity_id[responder]),
            object_id=int(store.object_id[object_index]),
            tick=int(tick),
        )
        for tick in ticks
    ]
    return hashlib.sha256(json.dumps(values, separators=(",", ":")).encode()).hexdigest()


def _source(*, source_index: int, seed: int, tick_offset: int, runtime_dir: Path, p: Parameters) -> dict[str, Any]:
    cfg = _formal_cfg(seed=seed, p=p)
    sim = Simulation(cfg, runtime_dir, backend="cpu")
    alive = np.flatnonzero(sim.entities.alive)
    if alive.size != 2:
        raise RuntimeError("CAT-A0 requires exactly two setup entities")
    requester, responder = int(alive[0]), int(alive[1])
    _force_actions(sim, requester=requester, responder=responder)
    object_index = 0
    store = sim.environment.object_store
    oid = int(store.object_id[object_index])
    sim.tick = int(tick_offset)
    records: list[dict[str, Any]] = []
    consequence_ticks: list[int] = []

    for episode in range(p.episodes):
        if int(store.carrier_entity_id[object_index]) != 0:
            sim.environment.object_custody_system.stage_release(store, object_id=oid)
        _reset_observable_setup(sim, requester=requester, responder=responder, object_index=object_index)
        _set_intent_choice(sim, row=requester, choice=SubjectObjectIntentChoice.NONE, amount_bias=p.transfer_amount_logit_bias)
        _set_intent_choice(sim, row=responder, choice=SubjectObjectIntentChoice.NONE, amount_bias=p.transfer_amount_logit_bias)
        response_tick = int(sim.tick)
        sim.step()
        source_event_id = int(store.custody_source_event_id[object_index])
        source_event_tick = int(store.custody_source_event_tick[object_index])
        if source_event_id <= 0:
            raise RuntimeError("CAT-A0 endogenous response did not establish custody provenance")

        # Keep the cross-tick causal edge, while resetting only body support so
        # the micro-assay does not confound attribution with physiology decay.
        _reset_observable_setup(sim, requester=requester, responder=responder, object_index=object_index)
        # _reset_observable_setup does not change custody/provenance.
        _set_intent_choice(sim, row=requester, choice=SubjectObjectIntentChoice.TRANSFER, amount_bias=p.transfer_amount_logit_bias)
        _set_intent_choice(sim, row=responder, choice=SubjectObjectIntentChoice.NONE, amount_bias=p.transfer_amount_logit_bias)
        pre_integrity = float(sim.entities.integrity[requester])
        consequence_tick = int(sim.tick)
        consequence_ticks.append(consequence_tick)
        sim.step()
        post_integrity = float(sim.entities.integrity[requester])
        actual_integrity_delta = post_integrity - pre_integrity
        intents = sim.last_subject_object_interaction_intents
        resolution = sim.last_subject_object_interaction_resolution
        if intents is None or resolution is None or intents.size != 1:
            raise RuntimeError("CAT-A0 ordinary requester did not materialize exactly one OI1 intent")
        storage = sim.subject_vm.storage
        if storage is None:
            raise RuntimeError("CAT-A0 requires Subject VM feedback storage")
        direct_damage = float(resolution.requester_integrity_damage[0])
        feedback_integrity = float(storage.feedback_fact[requester, p.feedback_integrity_fact_index])
        records.append(
            {
                "episode": episode,
                "response_tick": response_tick,
                "consequence_tick": consequence_tick,
                "source_event_id": source_event_id,
                "source_event_tick": source_event_tick,
                "oi1_intent_id": int(intents.intent_id[0]),
                "oi1_failure_reason": int(resolution.failure_reason[0]),
                "oi1_direct_requester_integrity_damage": direct_damage,
                "conditioning_event_id": int(resolution.conditioning_custody_event_id[0]),
                "conditioning_event_tick": int(resolution.conditioning_custody_event_tick[0]),
                "conditioning_actor_entity_id": int(resolution.conditioning_actor_entity_id[0]),
                "conditioning_actor_subject_id": int(resolution.conditioning_actor_subject_id[0]),
                "actual_requester_integrity_delta_whole_tick": actual_integrity_delta,
                "fb_i1_requester_integrity_fact": feedback_integrity,
                "fb_i1_missing_pre_snapshot_integrity_delta": feedback_integrity - actual_integrity_delta,
                "requester_feedback_event_id_after_consequence": int(storage.feedback_event_id[requester]),
                "requester_feedback_event_tick_after_consequence": int(storage.feedback_event_tick[requester]),
                "requester_feedback_action_id_after_consequence": int(storage.feedback_action_id[requester]),
                "responder_feedback_event_id_after_consequence": int(storage.feedback_event_id[responder]),
                "responder_feedback_event_tick_after_consequence": int(storage.feedback_event_tick[responder]),
            }
        )

    # Staging control: a staged custody state must not fabricate endogenous
    # causal ancestry in the later ordinary OI1 resolution.
    sim.environment.object_custody_system.stage_release(store, object_id=oid)
    _reset_observable_setup(sim, requester=requester, responder=responder, object_index=object_index)
    sim.environment.object_custody_system.stage_attach(
        store,
        object_id=oid,
        carrier_entity_id=int(sim.entities.entity_id[responder]),
        contained=True,
    )
    _set_intent_choice(sim, row=requester, choice=SubjectObjectIntentChoice.TRANSFER, amount_bias=p.transfer_amount_logit_bias)
    _set_intent_choice(sim, row=responder, choice=SubjectObjectIntentChoice.NONE, amount_bias=p.transfer_amount_logit_bias)
    sim.step()
    staged_resolution = sim.last_subject_object_interaction_resolution
    if staged_resolution is None:
        raise RuntimeError("CAT-A0 staged control did not materialize OI1 resolution")

    contested = [r for r in records if r["oi1_failure_reason"] == int(SubjectObjectInteractionFailure.CONTESTED_ACCESS_LOST)]
    exact_edges = [
        r for r in contested
        if r["conditioning_event_id"] == r["source_event_id"]
        and r["conditioning_event_tick"] == r["source_event_tick"]
        and r["source_event_tick"] == r["response_tick"]
        and r["conditioning_actor_entity_id"] == int(sim.entities.entity_id[responder])
        and r["conditioning_actor_subject_id"] == int(sim.entities.primary_subject_id[responder])
    ]
    coverage_exact = [
        r for r in contested
        if abs(
            r["fb_i1_missing_pre_snapshot_integrity_delta"]
            - r["oi1_direct_requester_integrity_damage"]
        ) <= p.coverage_tolerance
    ]
    overwritten = [
        r for r in contested
        if r["responder_feedback_event_id_after_consequence"] != r["source_event_id"]
        and r["responder_feedback_event_tick_after_consequence"] == r["consequence_tick"]
    ]
    requester_identity_separate = [
        r for r in contested
        if r["requester_feedback_event_id_after_consequence"] != r["oi1_intent_id"]
        and r["requester_feedback_action_id_after_consequence"] == int(Action.MOVE_RESOURCE)
    ]
    custody_audit = sim.environment.object_custody_system.audit_payload()
    gates = {
        "enough_real_contested_consequence_support": len(contested) >= p.minimum_contested_losses,
        "conditioning_event_identity_is_exact": len(exact_edges) == len(contested),
        "requester_direct_consequence_is_objective_and_positive": all(
            abs(r["oi1_direct_requester_integrity_damage"] - p.contested_failure_integrity_cost) <= p.coverage_tolerance
            for r in contested
        ),
        "fb_i1_requester_fact_excludes_pre_snapshot_oi1_damage_exactly": len(coverage_exact) == len(contested),
        "responder_one_step_event_is_overwritten_before_delayed_consequence_credit": len(overwritten) == len(contested),
        "oi1_intent_identity_is_not_canonical_feedback_action_identity": len(requester_identity_separate) == len(contested),
        "staged_custody_does_not_fabricate_endogenous_conditioning_event": int(staged_resolution.conditioning_custody_event_id[0]) == 0,
        "provenance_is_observer_only": (
            custody_audit.get("custody_transition_provenance_subject_visible") is False
            and custody_audit.get("custody_transition_provenance_policy_consumer") is False
            and custody_audit.get("custody_transition_provenance_random_stream_consumer") is False
            and custody_audit.get("custody_transition_provenance_semantic_world_identity_input") is False
        ),
    }
    return {
        "source_index": int(source_index),
        "seed": int(seed),
        "tick_offset": int(tick_offset),
        "contested_consequence_count": len(contested),
        "exact_conditioning_edge_count": len(exact_edges),
        "coverage_blind_spot_exact_count": len(coverage_exact),
        "responder_overwrite_count": len(overwritten),
        "requester_identity_separate_count": len(requester_identity_separate),
        "staged_control_conditioning_event_id": int(staged_resolution.conditioning_custody_event_id[0]),
        "contest_draw_fingerprint": _stable_draw_fingerprint(
            sim, requester=requester, responder=responder, object_index=object_index, ticks=consequence_ticks
        ),
        "records": records,
        "gates": gates,
        "source_qualified": bool(all(gates.values())),
    }


def _source_worker(job: tuple[int, int, int, str, dict[str, Any]]) -> dict[str, Any]:
    index, seed, offset, root, params = job
    return _source(
        source_index=index,
        seed=seed,
        tick_offset=offset,
        runtime_dir=Path(root) / f"source_{index}",
        p=Parameters(**params),
    )


def _run_sources(*, runtime_root: Path, p: Parameters, max_workers: int) -> list[dict[str, Any]]:
    if max_workers < 1 or max_workers > len(SEEDS):
        raise ValueError(f"max_workers must be between 1 and {len(SEEDS)}")
    jobs = [(i, seed, TICK_OFFSETS[i], str(runtime_root), asdict(p)) for i, seed in enumerate(SEEDS)]
    if max_workers == 1:
        rows = [_source_worker(job) for job in jobs]
    else:
        with ProcessPoolExecutor(max_workers=min(max_workers, len(jobs))) as pool:
            rows = list(pool.map(_source_worker, jobs))
    return sorted(rows, key=lambda row: int(row["source_index"]))


def verify_target(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    p = Parameters(); p.validate()
    checks = {
        "schema": payload.get("schema") == TARGET_SCHEMA,
        "stage": payload.get("stage") == STAGE,
        "status": payload.get("status") == "PREREGISTERED-OBJECTIVE-CAUSAL-PROVENANCE-AND-FB-COVERAGE-AUDIT",
        "parent_main": payload.get("parent_main_sha") == PARENT_MAIN_SHA,
        "substrate": payload.get("attribution_substrate_sha") == ATTRIBUTION_SUBSTRATE_SHA,
        "seeds": tuple(payload.get("seeds", ())) == SEEDS,
        "tick_offsets": tuple(payload.get("tick_offsets", ())) == TICK_OFFSETS,
        "parameters": payload.get("parameters") == asdict(p),
        "development_seeds_excluded": tuple(payload.get("development_seeds_excluded", ())) == DEVELOPMENT_SEEDS,
        "no_credit_owner": payload.get("credit_assignment_owner_claim_authorized") is False,
        "no_learning_claim": payload.get("feedback_learning_claim_authorized") is False,
        "no_scalar_reward": payload.get("no_scalar_reward") is True,
    }
    return {"valid": bool(all(checks.values())), "checks": checks, "target_sha256": _sha256_file(path)}


def run(*, target_path: Path, output: Path, max_workers: int = 1) -> dict[str, Any]:
    p = Parameters(); p.validate()
    verified = verify_target(target_path)
    if not verified["valid"]:
        raise ValueError(f"CAT-A0 target invalid: {verified}")
    sources = _run_sources(runtime_root=output.parent / f"{output.stem}_runtime", p=p, max_workers=max_workers)
    gate_names = tuple(sources[0]["gates"].keys())
    gate_counts = {gate: sum(bool(src["gates"][gate]) for src in sources) for gate in gate_names}
    qualified_sources = sum(bool(src["source_qualified"]) for src in sources)
    fingerprints_unique = len({src["contest_draw_fingerprint"] for src in sources}) == len(sources)
    qualified = bool(qualified_sources >= p.required_sources and fingerprints_unique)
    result = {
        "schema": RESULT_SCHEMA,
        "stage": STAGE,
        "status": "QUALIFIED-OBJECTIVE-PROVENANCE-FB-COVERAGE-GAP" if qualified else "NOT-QUALIFIED-OBJECTIVE-PROVENANCE-FB-COVERAGE-GAP",
        "qualified": qualified,
        "qualified_sources": int(qualified_sources),
        "required_sources": p.required_sources,
        "gate_counts": gate_counts,
        "contest_draw_fingerprints_unique": fingerprints_unique,
        "source_count": len(sources),
        "target_sha256": verified["target_sha256"],
        "parameters": asdict(p),
        "sources": sources,
        "interpretation_boundary": (
            "CAT-A0 can qualify only exact observer-side causal provenance for an endogenous OA1 custody state that "
            "conditions a later ordinary OI1 consequence, and can diagnose the current FB-I1 coverage/overwrite gap. "
            "It does not assign credit, select an eligibility carrier, write graph parameters, qualify feedback-dependent "
            "behavior, or authorize chronic selection."
        ),
        "claims_not_authorized": [
            "delayed causal credit owner is qualified",
            "SG-11 live-write is reopened",
            "feedback-dependent behavior is qualified",
            "role-symmetric chronic feedback selection is authorized",
        ],
        "execution": {"max_workers": int(max_workers), "scientific_target_identity_input": False},
    }
    _write_json(output, result)
    return result


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="CAT-A0 causal provenance / FB-I1 coverage audit")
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
