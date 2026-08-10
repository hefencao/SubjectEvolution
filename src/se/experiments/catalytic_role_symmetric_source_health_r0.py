"""CAT-R0 staged role-symmetric ordinary-owner source-health panel.

CAT-S1 qualified a controlled fixed-budget catalytic lifecycle gradient and CAT-I0
qualified the ordinary endogenous requester owner.  CAT-R0 removes persistent
focal/pressure identity and asks the next narrow question: with one reproducing
population, fixed population-independent material supply, transient physical
requester/responder geometry, ordinary SUBJ-OI1 interaction initiation, ordinary
SUBJ-OA1 custody actuation, and the ordinary reproduction/death runtime, does the
substrate sustain healthy turnover and repeated role-symmetric interaction
exposure?

The study still stages geometry and resets a fixed object material budget each
phase.  It therefore does not qualify unconstrained spatial ecology, policy
advantage, feedback-dependent behavior, or chronic selection.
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
from ..subjects.object_custody_action import SUBJECT_OBJECT_CUSTODY_ACTION_SCHEMA
from .subject_vm_short_paired_study import _sha256_file, _write_json

STAGE = "CAT-R0"
TARGET_SCHEMA = "se-catalytic-role-symmetric-source-health-r0-target-v1"
RESULT_SCHEMA = "se-catalytic-role-symmetric-source-health-r0-result-v1"
PARENT_MAIN_SHA = "69e15c01fd857a6d5fa64c3f1f2fa6bdfdf91563"
CAT_S1_RESULT_SHA256 = "736a17d4a3731b42d83008987dec4e55493fda46bdd2f899cb346f13c601dc8e"
CAT_I0_RESULT_SHA256 = "783adacce62c29229bd0a3b7688507df433bc59f8ac54556bc3abf352da696a9"
BASE_CONFIG = "configs/mvp_short_object_custody_contested_access_v1.json"
DEVELOPMENT_SEEDS = (4001, 4002, 4003, 4004, 4005, 4101, 4102)
SEEDS = (
    2083394467, 1888375177, 1694788621, 2089012008,
    1679410767, 1336143380, 853309597, 1789437506,
)
TICK_OFFSETS = (
    3874041, 5065080, 5881738, 8600778,
    8646776, 5324648, 2225974, 7442380,
)


def _derived_pair(index: int) -> tuple[int, int]:
    prefix = f"{PARENT_MAIN_SHA[:8]}|{STAGE}|{CAT_I0_RESULT_SHA256[:12]}"
    seed = int.from_bytes(hashlib.sha256(f"{prefix}|seed|{index}".encode()).digest()[:4], "big") & 0x7FFFFFFF
    offset = 1_000_000 + int.from_bytes(hashlib.sha256(f"{prefix}|tick|{index}".encode()).digest()[:4], "big") % 8_000_000
    return seed, offset


if tuple(_derived_pair(i)[0] for i in range(8)) != SEEDS:
    raise RuntimeError("CAT-R0 frozen seeds do not match derivation")
if tuple(_derived_pair(i)[1] for i in range(8)) != TICK_OFFSETS:
    raise RuntimeError("CAT-R0 frozen tick offsets do not match derivation")


@dataclass(frozen=True)
class Parameters:
    founders: int = 64
    max_entities: int = 192
    cycles: int = 64
    objects_per_phase: int = 16
    material_per_channel_per_object: float = 0.025
    initial_energy: float = 2.5
    max_energy: float = 5.0
    base_maintenance_cost: float = 0.012
    exposed_access_base_probability: float = 0.95
    contained_access_base_probability: float = 0.12
    transition_energy_cost: float = 0.005
    contained_maintenance_energy_cost: float = 0.02
    contested_failure_integrity_cost: float = 0.03
    required_sources: int = 7
    minimum_final_alive_fraction: float = 0.5
    minimum_births: int = 1
    minimum_transfer_attempts: int = 128
    minimum_endogenous_custody_attempts: int = 128
    minimum_interaction_contested_losses: int = 1
    minimum_founder_both_role_fraction: float = 1.0
    maximum_peak_capacity_fraction: float = 0.75

    def validate(self) -> None:
        if (self.founders, self.max_entities, self.cycles, self.objects_per_phase) != (64, 192, 64, 16):
            raise ValueError("CAT-R0 frozen population/horizon/opportunity geometry changed")
        if self.material_per_channel_per_object != 0.025:
            raise ValueError("CAT-R0 frozen fixed material budget changed")
        if (self.initial_energy, self.max_energy, self.base_maintenance_cost) != (2.5, 5.0, 0.012):
            raise ValueError("CAT-R0 frozen lifecycle reserve changed")
        if (self.exposed_access_base_probability, self.contained_access_base_probability) != (0.95, 0.12):
            raise ValueError("CAT-R0 frozen access physics changed")
        if (self.transition_energy_cost, self.contained_maintenance_energy_cost, self.contested_failure_integrity_cost) != (0.005, 0.02, 0.03):
            raise ValueError("CAT-R0 frozen interaction consequence changed")
        if self.required_sources != 7 or self.minimum_final_alive_fraction != 0.5 or self.minimum_births != 1:
            raise ValueError("CAT-R0 frozen source-health gate changed")
        if (self.minimum_transfer_attempts, self.minimum_endogenous_custody_attempts, self.minimum_interaction_contested_losses) != (128, 128, 1):
            raise ValueError("CAT-R0 frozen exposure gate changed")
        if self.minimum_founder_both_role_fraction != 1.0 or self.maximum_peak_capacity_fraction != 0.75:
            raise ValueError("CAT-R0 frozen role/capacity gate changed")

    @property
    def material_budget_per_phase(self) -> float:
        return self.objects_per_phase * 4 * self.material_per_channel_per_object

    @property
    def expected_material_reset_events(self) -> int:
        return self.cycles * 2 * self.objects_per_phase


def _action_map() -> tuple[int, ...]:
    values = [int(ObjectCustodyTransition.NONE)] * len(Action)
    values[int(Action.REST)] = int(ObjectCustodyTransition.ATTACHED_CONTAINED)
    values[int(Action.SIGNAL)] = int(ObjectCustodyTransition.ATTACHED_EXPOSED)
    return tuple(values)


def _formal_cfg(*, seed: int, p: Parameters):
    base = load_config(BASE_CONFIG)
    effects = [list(row) for row in base.environment.resource_effect_matrix]
    effects[0][0] = 1.0
    effects[3][4] = 1.0
    proto = base.environment.environment_objects[0]
    objects = tuple(
        replace(
            proto,
            object_id=1001 + index,
            position=(16.0 + 8.0 * (index % 8), 32.0 + 24.0 * (index // 8)),
            material_state=(0.0, 0.0, 0.0, 0.0),
            mass=1.0,
            temperature=0.0,
            integrity=1.0,
            mobility=0.5,
        )
        for index in range(p.objects_per_phase)
    )
    cfg = replace(
        base,
        run=replace(base.run, seed=int(seed), ticks=1),
        world=replace(base.world, initial_entities=p.founders, max_entities=p.max_entities),
        environment=replace(
            base.environment,
            environment_objects=objects,
            environment_object_observation_capacity=1,
            environment_object_exposed_access_base_probability=p.exposed_access_base_probability,
            environment_object_contained_access_base_probability=p.contained_access_base_probability,
            environment_object_custody_transition_energy_cost=p.transition_energy_cost,
            environment_object_contained_maintenance_energy_cost=p.contained_maintenance_energy_cost,
            environment_object_contested_failure_integrity_cost=p.contested_failure_integrity_cost,
            resource_effect_matrix=tuple(tuple(float(v) for v in row) for row in effects),
        ),
        entities=replace(
            base.entities,
            maintenance_cost=p.base_maintenance_cost,
            initial_energy=p.initial_energy,
            max_energy=p.max_energy,
            reproduction_threshold=1.8,
            reproduction_cost=0.1,
            reproduction_schema="fixed-conservative-offspring-investment-v3",
            reproduction_parent_reserve=0.8,
            reproduction_investment_levels=(0.9,),
        ),
        policy=replace(
            base.policy,
            subject_object_custody_action_schema=SUBJECT_OBJECT_CUSTODY_ACTION_SCHEMA,
            subject_object_custody_action_map=_action_map(),
            mutation_probability=0.0,
            mutation_std=0.0,
        ),
    )
    validate_config(cfg)
    return cfg


def _h64(*parts: Any) -> int:
    return int.from_bytes(hashlib.blake2b("|".join(map(str, parts)).encode(), digest_size=8).digest(), "big")


def _row_for_id(sim: Simulation, entity_id: int) -> int | None:
    match = np.flatnonzero(sim.entities.alive & (sim.entities.entity_id == np.uint64(entity_id)))
    return int(match[0]) if match.size else None


def _role_ids(sim: Simulation, *, seed: int, cycle: int, count: int) -> tuple[list[int], list[int]]:
    ids = [int(sim.entities.entity_id[row]) for row in np.flatnonzero(sim.entities.alive)]
    take = min(count, len(ids) // 2)
    responder = [eid for _word, eid in sorted((_h64("responder", seed, cycle, eid), eid) for eid in ids)[:take]]
    available = [eid for eid in ids if eid not in responder]
    requester = [eid for _word, eid in sorted((_h64("requester", seed, cycle, eid), eid) for eid in available)[:take]]
    return responder, requester


def _stage_far(sim: Simulation) -> None:
    rows = np.flatnonzero(sim.entities.alive)
    sim.entities.x[rows] = np.float32(4.0)
    sim.entities.y[rows] = np.float32(4.0)


def _refill_fixed_budget(sim: Simulation, *, p: Parameters) -> int:
    store = sim.environment.object_store
    store.material_state[:, :] = np.float32(p.material_per_channel_per_object)
    return int(store.count)


def _object_position(index: int) -> tuple[float, float]:
    return 16.0 + 8.0 * (index % 8), 32.0 + 24.0 * (index // 8)


def _run_source(*, source_index: int, seed: int, tick_offset: int, runtime_root: Path, p: Parameters) -> dict[str, Any]:
    cfg = _formal_cfg(seed=seed, p=p)
    sim = Simulation(cfg, runtime_root / f"source_{source_index}_{seed}", backend="cpu")
    sim.tick = int(tick_offset)
    initial_rows = np.flatnonzero(sim.entities.alive)
    founder_ids = tuple(int(x) for x in sim.entities.entity_id[initial_rows].tolist())
    # Equal source-health detection support; no per-tick rescue/reset follows.
    sim.entities.genotype[initial_rows, 0] = np.float32(1.0)
    sim.entities.information_store[initial_rows] = np.float32(1.0)
    role_counts = {eid: [0, 0] for eid in founder_ids}
    role_words: list[str] = []
    peak_alive = int(initial_rows.size)
    material_reset_events = 0
    scheduled_responder_slots = 0
    scheduled_requester_slots = 0
    filled_responder_slots = 0
    filled_requester_slots = 0
    store = sim.environment.object_store
    custody = sim.environment.object_custody_system

    for cycle in range(p.cycles):
        responders, requesters = _role_ids(sim, seed=seed, cycle=cycle, count=p.objects_per_phase)
        scheduled_responder_slots += len(responders)
        scheduled_requester_slots += len(requesters)
        for eid in responders:
            if eid in role_counts:
                role_counts[eid][0] += 1
        for eid in requesters:
            if eid in role_counts:
                role_counts[eid][1] += 1
        role_words.append(f"{cycle}:R={','.join(map(str, responders))}:Q={','.join(map(str, requesters))}")

        # Response phase: fixed objects become free physical opportunities;
        # selected living responders are placed in contact, but any custody
        # transition is emitted only by ordinary canonical Action -> SUBJ-OA1.
        _stage_far(sim)
        material_reset_events += _refill_fixed_budget(sim, p=p)
        for index, eid in enumerate(responders):
            oid = int(store.object_id[index])
            if int(store.carrier_entity_id[index]) != 0:
                custody.stage_release(store, object_id=oid)
            row = _row_for_id(sim, eid)
            x, y = _object_position(index)
            store.x[index] = np.float32(x)
            store.y[index] = np.float32(y)
            if row is not None:
                filled_responder_slots += 1
                sim.entities.x[row] = np.float32(x)
                sim.entities.y[row] = np.float32(y)
        sim.step()
        peak_alive = max(peak_alive, int(np.count_nonzero(sim.entities.alive)))

        # Request phase: fixed supply is reset again (1.6 material/world-tick,
        # matching CAT-S1's total budget scale).  Geometry only brings the
        # transient requester to the current object/carrier relation.  Whether
        # any interaction is initiated remains ordinary SUBJ-OI1 behavior.
        _stage_far(sim)
        material_reset_events += _refill_fixed_budget(sim, p=p)
        for index, eid in enumerate(requesters):
            row = _row_for_id(sim, eid)
            x = float(store.x[index])
            y = float(store.y[index])
            if row is not None:
                filled_requester_slots += 1
                sim.entities.x[row] = np.float32(x)
                sim.entities.y[row] = np.float32(y)
            carrier_id = int(store.carrier_entity_id[index])
            carrier_row = _row_for_id(sim, carrier_id) if carrier_id else None
            if carrier_row is not None:
                sim.entities.x[carrier_row] = np.float32(x)
                sim.entities.y[carrier_row] = np.float32(y)
        sim.environment.sync_object_custody(sim.entities)
        sim.step()
        peak_alive = max(peak_alive, int(np.count_nonzero(sim.entities.alive)))

    final_alive = int(np.count_nonzero(sim.entities.alive))
    both_role = sum(counts[0] > 0 and counts[1] > 0 for counts in role_counts.values())
    interaction = sim.subject_object_interaction_system.audit_payload()
    intent = sim.subject_object_intent_system.audit_payload()
    custody_audit = custody.audit_payload()
    role_fingerprint = hashlib.sha256("\n".join(role_words).encode()).hexdigest()
    ticks = int(p.cycles * 2)
    expected_material_budget = ticks * p.material_budget_per_phase
    observed_reset_budget = material_reset_events * 4 * p.material_per_channel_per_object
    gates = {
        "population_retains_half_founder_scale": final_alive >= int(np.ceil(p.founders * p.minimum_final_alive_fraction)),
        "ordinary_runtime_produces_births": int(sim.total_births) >= p.minimum_births,
        "founders_experience_both_transient_roles": both_role >= int(np.ceil(p.founders * p.minimum_founder_both_role_fraction)),
        "ordinary_intent_transfer_exposure_is_nontrivial": int(interaction["transfer_attempts"]) >= p.minimum_transfer_attempts,
        "ordinary_custody_actuation_exposure_is_nontrivial": int(custody_audit["endogenous_transition_attempts"]) >= p.minimum_endogenous_custody_attempts,
        "ordinary_interaction_contest_consequence_occurs": int(interaction["rejected_by_reason"]["contested_access_lost"]) >= p.minimum_interaction_contested_losses,
        "interaction_submission_has_no_explicit_staging_provenance": int(interaction["explicit_staging_settlements"]) == 0,
        "fixed_material_budget_is_population_independent": (
            material_reset_events == p.expected_material_reset_events
            and abs(observed_reset_budget - expected_material_budget) <= 1e-9
        ),
        "population_does_not_hit_capacity": peak_alive < int(np.floor(p.max_entities * p.maximum_peak_capacity_fraction)),
        "fixed_role_slot_schedule_not_population_scaled": (
            scheduled_responder_slots == p.cycles * p.objects_per_phase
            and scheduled_requester_slots == p.cycles * p.objects_per_phase
        ),
    }
    return {
        "source_index": int(source_index),
        "seed": int(seed),
        "tick_offset": int(tick_offset),
        "world_ticks": ticks,
        "final_alive": final_alive,
        "births": int(sim.total_births),
        "peak_alive": peak_alive,
        "founder_both_role_count": int(both_role),
        "founder_count": int(len(founder_ids)),
        "role_schedule_fingerprint": role_fingerprint,
        "material_reset_events": int(material_reset_events),
        "observed_reset_material_budget": float(observed_reset_budget),
        "expected_reset_material_budget": float(expected_material_budget),
        "scheduled_responder_slots": int(scheduled_responder_slots),
        "scheduled_requester_slots": int(scheduled_requester_slots),
        "filled_responder_slots": int(filled_responder_slots),
        "filled_requester_slots": int(filled_requester_slots),
        "interaction_audit": interaction,
        "intent_audit": intent,
        "custody_audit": custody_audit,
        "gates": gates,
        "source_qualified": bool(all(gates.values())),
        "study_helper": {
            "persistent_focal_pressure_identity": False,
            "role_scheduler_reads_lineage_or_fitness": False,
            "role_scheduler_uses_living_entity_ids_only_to_fill_fixed_physical_slots": True,
            "fixed_role_slots_per_phase": int(p.objects_per_phase),
            "fixed_material_budget_per_world_tick": float(p.material_budget_per_phase),
            "material_budget_reads_population_size": False,
            "interaction_submission_helper": False,
            "custody_action_submission_helper": False,
            "geometry_staged": True,
            "free_object_reset_staged": True,
        },
    }


def _source_worker(job: tuple[int, int, int, str, dict[str, Any]]) -> dict[str, Any]:
    index, seed, offset, runtime_root, params = job
    return _run_source(
        source_index=index,
        seed=seed,
        tick_offset=offset,
        runtime_root=Path(runtime_root),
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
    payload = json.loads(path.read_text())
    p = Parameters()
    p.validate()
    checks = {
        "schema": payload.get("schema") == TARGET_SCHEMA,
        "stage": payload.get("stage") == STAGE,
        "status": payload.get("status") == "PREREGISTERED-ROLE-SYMMETRIC-SOURCE-HEALTH",
        "parent_main": payload.get("parent_main_sha") == PARENT_MAIN_SHA,
        "s1_result": payload.get("cat_s1_result_sha256") == CAT_S1_RESULT_SHA256,
        "i0_result": payload.get("cat_i0_result_sha256") == CAT_I0_RESULT_SHA256,
        "development_excluded": not bool(set(payload.get("development_seeds", ())) & set(payload.get("seeds", ()))),
        "seeds": tuple(payload.get("seeds", ())) == SEEDS,
        "tick_offsets": tuple(payload.get("tick_offsets", ())) == TICK_OFFSETS,
        "parameters": payload.get("parameters") == asdict(p),
        "ordinary_requester_owner": payload.get("requester_owner") == "inherited-linear-local-object-intent-v1",
        "ordinary_responder_owner": payload.get("responder_owner") == SUBJECT_OBJECT_CUSTODY_ACTION_SCHEMA,
        "no_scalar_reward": payload.get("no_scalar_reward") is True,
        "claim_boundary": payload.get("feedback_selection_claim_authorized") is False,
    }
    return {"valid": bool(all(checks.values())), "checks": checks, "target_sha256": _sha256_file(path)}


def run(*, target_path: Path, output: Path, max_workers: int = 1) -> dict[str, Any]:
    p = Parameters()
    p.validate()
    verified = verify_target(target_path)
    if not verified["valid"]:
        raise ValueError(f"CAT-R0 target invalid: {verified}")
    runtime_root = output.parent / f"{output.stem}_runtime"
    sources = _run_sources(runtime_root=runtime_root, p=p, max_workers=max_workers)
    qualified_sources = int(sum(bool(source["source_qualified"]) for source in sources))
    gate_names = tuple(sources[0]["gates"].keys())
    gate_counts = {gate: int(sum(bool(source["gates"][gate]) for source in sources)) for gate in gate_names}
    role_fingerprints_unique = len({source["role_schedule_fingerprint"] for source in sources}) == len(sources)
    qualified = bool(qualified_sources >= p.required_sources and role_fingerprints_unique)
    result = {
        "schema": RESULT_SCHEMA,
        "stage": STAGE,
        "status": "QUALIFIED-ROLE-SYMMETRIC-SOURCE-HEALTH" if qualified else "NOT-QUALIFIED-ROLE-SYMMETRIC-SOURCE-HEALTH",
        "qualified": qualified,
        "qualified_sources": qualified_sources,
        "required_sources": p.required_sources,
        "gate_counts": gate_counts,
        "role_schedule_fingerprints_unique": role_fingerprints_unique,
        "source_count": len(sources),
        "target_sha256": verified["target_sha256"],
        "parameters": asdict(p),
        "sources": sources,
        "interpretation_boundary": (
            "CAT-R0 can qualify only staged-geometry source health with one reproducing population, fixed global material supply, "
            "transient role assignment, ordinary SUBJ-OI1 initiation, ordinary SUBJ-OA1 actuation, and ordinary runtime births/deaths. "
            "It does not establish unconstrained spatial ecology, policy advantage, feedback dependence, or chronic selection."
        ),
        "claims_not_authorized": [
            "unconstrained ordinary spatial ecology is qualified",
            "context-effective policy has a causal fitness advantage in the role-symmetric population",
            "feedback-dependent behavior is qualified",
            "chronic feedback selection is authorized",
        ],
        "execution": {"max_workers": int(max_workers), "scientific_target_identity_input": False},
    }
    _write_json(output, result)
    return result


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="CAT-R0 role-symmetric ordinary-owner source health")
    sub = parser.add_subparsers(dest="command", required=True)
    verify = sub.add_parser("verify-target")
    verify.add_argument("--target", type=Path, required=True)
    execute = sub.add_parser("run")
    execute.add_argument("--target", type=Path, required=True)
    execute.add_argument("--output", type=Path, required=True)
    execute.add_argument("--max-workers", type=int, default=1, help="parallel independent formal sources only; execution-only setting")
    args = parser.parse_args(argv)
    if args.command == "verify-target":
        print(json.dumps(verify_target(args.target), ensure_ascii=False, indent=2))
    else:
        print(json.dumps(run(target_path=args.target, output=args.output, max_workers=args.max_workers), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
