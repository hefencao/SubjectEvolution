"""CAT-I0 endogenous requester owner qualification.

CAT-S1 qualified a controlled responder-side catalytic lifecycle gradient, but
its requester pressure was study-scheduled.  CAT-I0 asks the narrower owner
question required before role-symmetric ecology: can the already-existing
ordinary SUBJ-OI1 inherited intent owner autonomously submit a material request
against an ENV-E3 carried object, gain material when access is exposed, incur
the uniform requester consequence when a detectable contained response blocks
access, and avoid that consequence when the inherited intent chooses NONE?

The custody relation is staged only as a controlled physical setup.  ENV-E2
interaction submission itself must have ordinary ``subject-intent-owner``
provenance.  This stage does not qualify ecology, selection, feedback learning,
or adaptive contest initiation.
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
from ..env.object_custody import ObjectCustodyMode
from ..policy import Action, ParametricPolicy
from ..runtime.sim import Simulation
from ..runtime.subject_object_interaction import SubjectObjectInteractionFailure
from ..subjects.object_interaction_intent import SubjectObjectIntentChoice
from .subject_vm_short_paired_study import _sha256_file, _write_json

STAGE = "CAT-I0"
TARGET_SCHEMA = "se-catalytic-endogenous-initiator-i0-target-v1"
RESULT_SCHEMA = "se-catalytic-endogenous-initiator-i0-result-v1"
PARENT_MAIN_SHA = "69e15c01fd857a6d5fa64c3f1f2fa6bdfdf91563"
CAT_S1_TARGET_SHA256 = "2a8b53c800d8183f2ec68e586bde3e75d0a6e121e076a578e081d9bee1edde3c"
CAT_S1_RESULT_SHA256 = "736a17d4a3731b42d83008987dec4e55493fda46bdd2f899cb346f13c601dc8e"
BASE_CONFIG = "configs/mvp_short_object_custody_contested_access_v1.json"
SEEDS = (
    1823102249, 322816785, 1155489481, 1875223602,
    61559210, 847579456, 145346435, 673824117,
)
TICK_OFFSETS = (
    6671904, 4415639, 5069413, 2628490,
    3190706, 1328851, 8537249, 4925191,
)
ARMS = ("transfer-exposed", "transfer-contained", "none-contained")


def _derived_pair(index: int) -> tuple[int, int]:
    prefix = f"{PARENT_MAIN_SHA[:8]}|{STAGE}|{CAT_S1_RESULT_SHA256[:12]}"
    seed = int.from_bytes(hashlib.sha256(f"{prefix}|seed|{index}".encode()).digest()[:4], "big") & 0x7FFFFFFF
    offset = 1_000_000 + int.from_bytes(hashlib.sha256(f"{prefix}|tick|{index}".encode()).digest()[:4], "big") % 8_000_000
    return seed, offset


if tuple(_derived_pair(i)[0] for i in range(8)) != SEEDS:
    raise RuntimeError("CAT-I0 frozen seeds do not match derivation")
if tuple(_derived_pair(i)[1] for i in range(8)) != TICK_OFFSETS:
    raise RuntimeError("CAT-I0 frozen tick offsets do not match derivation")


@dataclass(frozen=True)
class Parameters:
    episodes: int = 24
    initial_entities: int = 2
    required_sources: int = 7
    exposed_access_base_probability: float = 0.95
    contained_access_base_probability: float = 0.12
    contested_failure_integrity_cost: float = 0.03
    contained_maintenance_energy_cost: float = 0.02
    transfer_amount_logit_bias: float = -4.0
    minimum_contained_lost_attempts: int = 8
    minimum_exposed_material_gain: float = 0.03

    def validate(self) -> None:
        if (self.episodes, self.initial_entities, self.required_sources) != (24, 2, 7):
            raise ValueError("CAT-I0 frozen panel size/gate changed")
        if (self.exposed_access_base_probability, self.contained_access_base_probability) != (0.95, 0.12):
            raise ValueError("CAT-I0 frozen access physics changed")
        if (self.contested_failure_integrity_cost, self.contained_maintenance_energy_cost) != (0.03, 0.02):
            raise ValueError("CAT-I0 frozen requester/containment consequence changed")
        if self.transfer_amount_logit_bias != -4.0:
            raise ValueError("CAT-I0 frozen transfer amount intervention changed")
        if self.minimum_contained_lost_attempts != 8 or self.minimum_exposed_material_gain != 0.03:
            raise ValueError("CAT-I0 frozen owner qualification gate changed")


def _formal_cfg(*, seed: int, p: Parameters):
    base = load_config(BASE_CONFIG)
    cfg = replace(
        base,
        run=replace(base.run, seed=int(seed), ticks=1),
        world=replace(base.world, initial_entities=p.initial_entities, max_entities=p.initial_entities),
        environment=replace(
            base.environment,
            environment_object_exposed_access_base_probability=p.exposed_access_base_probability,
            environment_object_contained_access_base_probability=p.contained_access_base_probability,
            environment_object_contested_failure_integrity_cost=p.contested_failure_integrity_cost,
            environment_object_contained_maintenance_energy_cost=p.contained_maintenance_energy_cost,
        ),
        policy=replace(base.policy, mutation_probability=0.0, mutation_std=0.0),
    )
    validate_config(cfg)
    return cfg


def _force_rest_strategy(sim: Simulation) -> None:
    strategy = sim.entities.genotype[:, sim.policy.STRATEGY_START:sim.policy.STRATEGY_STOP].reshape(
        sim.entities.genotype.shape[0], len(Action), sim.policy.STRATEGY_FEATURES
    )
    strategy[:] = np.float32(0.0)
    strategy[:, :, 0] = np.float32(-40.0)
    strategy[:, int(Action.REST), 0] = np.float32(40.0)


def _force_intent(sim: Simulation, *, actor: int, choice: SubjectObjectIntentChoice, amount_bias: float) -> None:
    cfg = sim.cfg
    start = ParametricPolicy.subject_object_intent_gene_start(cfg)
    width = ParametricPolicy.SUBJECT_OBJECT_INTENT_GENES
    block = sim.entities.genotype[:, start:start + width]
    block[:] = np.float32(0.0)
    # Default every row to NONE so only the designated requester can initiate.
    for kind in range(4):
        block[:, kind * 5] = np.float32(-30.0)
    block[:, int(SubjectObjectIntentChoice.NONE) * 5] = np.float32(30.0)
    actor_block = block[actor]
    for kind in range(4):
        actor_block[kind * 5] = np.float32(-30.0)
    actor_block[int(choice) * 5] = np.float32(30.0)
    cursor = 4 * 5 + 8
    for channel in range(4):
        actor_block[cursor + channel * 6] = np.float32(-30.0)
    actor_block[cursor] = np.float32(30.0)
    cursor += 4 * 6
    actor_block[cursor:cursor + 3] = np.float32(0.0)
    actor_block[cursor] = np.float32(amount_bias)


def _stage_episode(sim: Simulation, *, actor: int, carrier: int, object_index: int, contained: bool) -> None:
    entities = sim.entities
    store = sim.environment.object_store
    custody = sim.environment.object_custody_system
    oid = int(store.object_id[object_index])
    if int(store.carrier_entity_id[object_index]) != 0:
        custody.stage_release(store, object_id=oid)
    x = np.float32(40.0)
    y = np.float32(40.0)
    entities.x[[actor, carrier]] = x
    entities.y[[actor, carrier]] = y
    # High but ordinary body/state inputs make contained ENV-D detection possible;
    # custody mode itself remains invisible to the subject.
    entities.genotype[[actor, carrier], 0] = np.float32(1.0)
    entities.information_store[[actor, carrier]] = np.float32(1.0)
    entities.genotype[actor, 5] = np.float32(-1.0)
    entities.genotype[carrier, 5] = np.float32(1.0)
    entities.energy[[actor, carrier]] = np.float32(sim.cfg.entities.max_energy)
    entities.integrity[[actor, carrier]] = np.float32(1.0)
    # CAT-I0 is an episode-level owner qualification, not a physiology-persistence
    # assay.  Reset the observable body support so every episode begins from the
    # same high-quality detection state; objective requester damage is still
    # accumulated by the ordinary custody audit.
    entities.oxygenation[[actor, carrier]] = np.float32(1.0)
    entities.tissue_condition[[actor, carrier]] = np.float32(1.0)
    entities.structure_condition[[actor, carrier]] = np.float32(1.0)
    entities.physiology_sensor_multiplier[[actor, carrier]] = np.float32(1.0)
    entities.fertility[[actor, carrier]] = np.float32(0.0)
    store.x[object_index] = x
    store.y[object_index] = y
    store.material_state[object_index, 0] = np.float32(1.0)
    for other in range(store.count):
        if other != object_index:
            store.x[other] = np.float32(5.0 + other)
            store.y[other] = np.float32(5.0 + other)
    custody.stage_attach(
        store,
        object_id=oid,
        carrier_entity_id=int(entities.entity_id[carrier]),
        contained=bool(contained),
    )
    sim.environment.sync_object_custody(entities)


def _draw_fingerprint(*, sim: Simulation, actor: int, carrier: int, object_index: int, ticks: list[int]) -> str:
    store = sim.environment.object_store
    actor_id = int(sim.entities.entity_id[actor])
    carrier_id = int(sim.entities.entity_id[carrier])
    object_id = int(store.object_id[object_index])
    values = [
        sim.environment.object_custody_system._stable_draw(
            actor_id=actor_id, carrier_id=carrier_id, object_id=object_id, tick=tick
        )
        for tick in ticks
    ]
    return hashlib.sha256(json.dumps(values, separators=(",", ":")).encode()).hexdigest()


def _arm(*, seed: int, tick_offset: int, arm: str, runtime_dir: Path, p: Parameters) -> dict[str, Any]:
    cfg = _formal_cfg(seed=seed, p=p)
    sim = Simulation(cfg, runtime_dir, backend="cpu")
    alive = np.flatnonzero(sim.entities.alive)
    if alive.size != 2:
        raise RuntimeError("CAT-I0 requires exactly two living setup entities")
    actor, carrier = int(alive[0]), int(alive[1])
    _force_rest_strategy(sim)
    choice = SubjectObjectIntentChoice.NONE if arm == "none-contained" else SubjectObjectIntentChoice.TRANSFER
    _force_intent(sim, actor=actor, choice=choice, amount_bias=p.transfer_amount_logit_bias)
    contained = arm != "transfer-exposed"
    object_index = 0
    ticks: list[int] = []
    actor_intents = 0
    actor_successes = 0
    actor_contested_losses = 0
    actor_not_detected = 0
    actor_transfer_choices = 0
    actor_none_choices = 0
    for episode in range(p.episodes):
        _stage_episode(sim, actor=actor, carrier=carrier, object_index=object_index, contained=contained)
        sim.tick = int(tick_offset + episode)
        ticks.append(int(sim.tick))
        sim.step()
        active_ids = np.asarray(sim.entities.entity_id[np.flatnonzero(sim.entities.alive)], dtype=np.uint64)
        decision = sim.last_subject_object_intent_decision
        intents = sim.last_subject_object_interaction_intents
        resolution = sim.last_subject_object_interaction_resolution
        if decision is not None:
            # actor/carrier are kept alive by the bounded 24-tick qualification.
            current_active = np.flatnonzero(sim.entities.alive)
            actor_pos = np.flatnonzero(current_active == actor)
            if actor_pos.size:
                selected = int(decision.choice[int(actor_pos[0])])
                actor_transfer_choices += int(selected == int(SubjectObjectIntentChoice.TRANSFER))
                actor_none_choices += int(selected == int(SubjectObjectIntentChoice.NONE))
        if intents is not None and intents.size:
            match = np.flatnonzero(intents.subject_id == np.uint64(sim.entities.entity_id[actor]))
            actor_intents += int(match.size)
            if resolution is not None:
                for idx in match.tolist():
                    actor_successes += int(bool(resolution.success[idx]))
                    reason = int(resolution.failure_reason[idx])
                    actor_contested_losses += int(reason == int(SubjectObjectInteractionFailure.CONTESTED_ACCESS_LOST))
                    actor_not_detected += int(reason == int(SubjectObjectInteractionFailure.OBJECT_NOT_DETECTED))
        if not bool(sim.entities.alive[actor]) or not bool(sim.entities.alive[carrier]):
            raise RuntimeError("CAT-I0 setup entity died during bounded owner qualification")
    interaction = sim.subject_object_interaction_system.audit_payload()
    custody = sim.environment.object_custody_system.audit_payload()
    gain = float(interaction["material_object_to_subject"][0])
    return {
        "arm": arm,
        "episodes": p.episodes,
        "actor_intents": actor_intents,
        "actor_successes": actor_successes,
        "actor_contested_losses": actor_contested_losses,
        "actor_not_detected": actor_not_detected,
        "actor_transfer_choices": actor_transfer_choices,
        "actor_none_choices": actor_none_choices,
        "material_gain_channel0": gain,
        "requester_integrity_damage_total": float(custody["endogenous_contested_integrity_damage_total"]),
        "endogenous_subject_settlements": int(interaction["endogenous_subject_settlements"]),
        "explicit_staging_settlements": int(interaction["explicit_staging_settlements"]),
        "explicit_custody_setup_transitions": int(custody["explicit_staging_transitions"]),
        "contest_draw_fingerprint": _draw_fingerprint(
            sim=sim, actor=actor, carrier=carrier, object_index=object_index, ticks=ticks
        ),
        "subject_object_intent_audit": sim.subject_object_intent_system.audit_payload(),
        "world_audit": custody,
    }


def _source(*, source_index: int, seed: int, tick_offset: int, runtime_root: Path, p: Parameters) -> dict[str, Any]:
    arms = {
        arm: _arm(
            seed=seed,
            tick_offset=tick_offset,
            arm=arm,
            runtime_dir=runtime_root / f"source_{source_index}" / arm,
            p=p,
        )
        for arm in ARMS
    }
    exposed = arms["transfer-exposed"]
    contained = arms["transfer-contained"]
    none = arms["none-contained"]
    gates = {
        "ordinary_transfer_owner_emits_every_episode": (
            exposed["actor_transfer_choices"] == p.episodes
            and contained["actor_transfer_choices"] == p.episodes
            and exposed["actor_intents"] == p.episodes
            and contained["actor_intents"] == p.episodes
        ),
        "contained_object_is_observable_to_requester": contained["actor_not_detected"] == 0,
        "contained_transfer_loses_and_pays_requester_consequence": (
            contained["actor_contested_losses"] >= p.minimum_contained_lost_attempts
            and contained["requester_integrity_damage_total"] > exposed["requester_integrity_damage_total"]
        ),
        "exposed_transfer_yields_objective_material_gain": exposed["material_gain_channel0"] >= p.minimum_exposed_material_gain,
        "contained_transfer_yields_less_material_than_exposed": contained["material_gain_channel0"] < exposed["material_gain_channel0"],
        "none_owner_avoids_interaction_and_requester_consequence": (
            none["actor_none_choices"] == p.episodes
            and none["actor_intents"] == 0
            and none["requester_integrity_damage_total"] == 0.0
        ),
        "interaction_submission_has_no_explicit_staging_provenance": all(
            arms[name]["explicit_staging_settlements"] == 0 for name in ARMS
        ),
    }
    return {
        "source_index": int(source_index),
        "seed": int(seed),
        "tick_offset": int(tick_offset),
        "arms": arms,
        "gates": gates,
        "source_qualified": bool(all(gates.values())),
    }


def _source_worker(job: tuple[int, int, int, str, dict[str, Any]]) -> dict[str, Any]:
    index, seed, offset, runtime_root, params = job
    return _source(
        source_index=index,
        seed=seed,
        tick_offset=offset,
        runtime_root=Path(runtime_root),
        p=Parameters(**params),
    )


def _run_sources(*, runtime_root: Path, p: Parameters, max_workers: int) -> list[dict[str, Any]]:
    if max_workers < 1 or max_workers > len(SEEDS):
        raise ValueError(f"max_workers must be between 1 and {len(SEEDS)}")
    jobs = [
        (index, seed, TICK_OFFSETS[index], str(runtime_root), asdict(p))
        for index, seed in enumerate(SEEDS)
    ]
    if max_workers == 1:
        rows = [_source_worker(job) for job in jobs]
    else:
        with ProcessPoolExecutor(max_workers=min(max_workers, len(jobs))) as pool:
            rows = list(pool.map(_source_worker, jobs))
    return sorted(rows, key=lambda row: int(row["source_index"]))


def verify_target(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text())
    p = Parameters()
    p.validate()
    checks = {
        "schema": payload.get("schema") == TARGET_SCHEMA,
        "stage": payload.get("stage") == STAGE,
        "status": payload.get("status") == "PREREGISTERED-ENDOGENOUS-REQUESTER-OWNER-QUALIFICATION",
        "parent_main": payload.get("parent_main_sha") == PARENT_MAIN_SHA,
        "s1_target": payload.get("cat_s1_target_sha256") == CAT_S1_TARGET_SHA256,
        "s1_result": payload.get("cat_s1_result_sha256") == CAT_S1_RESULT_SHA256,
        "seeds": tuple(payload.get("seeds", ())) == SEEDS,
        "tick_offsets": tuple(payload.get("tick_offsets", ())) == TICK_OFFSETS,
        "parameters": payload.get("parameters") == asdict(p),
        "arms": tuple(payload.get("arms", ())) == ARMS,
        "ordinary_owner": payload.get("requester_owner") == "inherited-linear-local-object-intent-v1",
        "no_scalar_reward": payload.get("no_scalar_reward") is True,
        "claim_boundary": payload.get("role_symmetric_ecology_claim_authorized") is False,
    }
    return {"valid": bool(all(checks.values())), "checks": checks, "target_sha256": _sha256_file(path)}


def run(*, target_path: Path, output: Path, max_workers: int = 1) -> dict[str, Any]:
    p = Parameters()
    p.validate()
    verified = verify_target(target_path)
    if not verified["valid"]:
        raise ValueError(f"CAT-I0 target invalid: {verified}")
    runtime_root = output.parent / f"{output.stem}_runtime"
    sources = _run_sources(runtime_root=runtime_root, p=p, max_workers=max_workers)
    qualified_sources = int(sum(bool(source["source_qualified"]) for source in sources))
    fingerprints_unique = {
        arm: len({source["arms"][arm]["contest_draw_fingerprint"] for source in sources}) == len(sources)
        for arm in ("transfer-exposed", "transfer-contained")
    }
    gate_names = tuple(sources[0]["gates"].keys())
    gate_counts = {
        gate: int(sum(bool(source["gates"][gate]) for source in sources))
        for gate in gate_names
    }
    qualified = bool(
        qualified_sources >= p.required_sources
        and all(fingerprints_unique.values())
    )
    result = {
        "schema": RESULT_SCHEMA,
        "stage": STAGE,
        "status": "QUALIFIED-ENDOGENOUS-REQUESTER-OWNER" if qualified else "NOT-QUALIFIED-ENDOGENOUS-REQUESTER-OWNER",
        "qualified": qualified,
        "qualified_sources": qualified_sources,
        "required_sources": p.required_sources,
        "gate_counts": gate_counts,
        "contest_draw_fingerprints_unique_by_transfer_arm": fingerprints_unique,
        "source_count": len(sources),
        "target_sha256": verified["target_sha256"],
        "parameters": asdict(p),
        "sources": sources,
        "interpretation_boundary": (
            "CAT-I0 can qualify only the ordinary inherited requester owner path: endogenous transfer can gain material "
            "under exposed access, can lose and pay the uniform requester consequence under detectable contained access, "
            "and inherited NONE avoids initiating that interaction. It does not qualify role-symmetric ecology, adaptive "
            "contest initiation, feedback-dependent behavior, or chronic selection."
        ),
        "claims_not_authorized": [
            "ordinary role-symmetric ecology is healthy",
            "contest initiation has evolved",
            "feedback-dependent behavior is qualified",
            "chronic feedback selection is authorized",
        ],
        "execution": {"max_workers": int(max_workers), "scientific_target_identity_input": False},
    }
    _write_json(output, result)
    return result


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="CAT-I0 endogenous requester owner qualification")
    sub = parser.add_subparsers(dest="command", required=True)
    verify = sub.add_parser("verify-target")
    verify.add_argument("--target", type=Path, required=True)
    execute = sub.add_parser("run")
    execute.add_argument("--target", type=Path, required=True)
    execute.add_argument("--output", type=Path, required=True)
    execute.add_argument(
        "--max-workers", type=int, default=1,
        help="parallel independent formal sources only; execution setting, not scientific target identity",
    )
    args = parser.parse_args(argv)
    if args.command == "verify-target":
        print(json.dumps(verify_target(args.target), ensure_ascii=False, indent=2))
    else:
        print(json.dumps(run(target_path=args.target, output=args.output, max_workers=args.max_workers), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
