"""CAT-W0 independent world-only catalytic custody feasibility panel.

CAT-W0 is deliberately below the feedback-learning claim.  It asks only whether
ordinary ENV-E3A custody physics plus ENV-E2 material access contain a real,
context-dependent objective tradeoff that a later endogenous policy could in
principle exploit.  The study helper supplies the context and resets each
microepisode; no Subject Graph, reward/value signal, lineage, population state,
or evolutionary outcome is read by the policy helper.

A development smoke used the legacy ENV-E3 config seed 54002.  The formal panel
below excludes that seed and freezes eight independently derived sources before
running them.  Results therefore cannot retroactively preregister the smoke.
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
from ..runtime.sim import Simulation
from ..runtime.subject_object_interaction import (
    SubjectObjectInteractionFailure,
    SubjectObjectInteractionKind,
    build_subject_object_interaction_intents,
)
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json

STAGE = "CAT-W0"
TARGET_SCHEMA = "se-catalytic-custody-world-only-w0-target-v1"
RESULT_SCHEMA = "se-catalytic-custody-world-only-w0-result-v1"
PARENT_SUBSTRATE_SHA = "a6fc9fa482fc749e5782e1831350af8f3b9814c0"
BASE_CONFIG = "configs/mvp_short_object_custody_contested_access_v1.json"
BASE_CONFIG_SHA256 = "6d962047daa3df3a19c6c47ce3149627f804db8bc9cf0fa116e2563f98e559e1"
DEVELOPMENT_SMOKE_SEED = 54002
SEEDS = (
    1555194658,
    1405200525,
    153976664,
    352872624,
    383931964,
    1808548134,
    1059205313,
    896363427,
)
POLICIES = ("context-sensitive", "always-contained", "always-exposed", "frozen-random")


def _derived_seeds() -> tuple[int, ...]:
    return tuple(
        int.from_bytes(
            hashlib.sha256(
                f"{PARENT_SUBSTRATE_SHA[:8]}|{STAGE}|independent-source|{index}".encode("ascii")
            ).digest()[:4],
            "big",
        )
        & 0x7FFFFFFF
        for index in range(8)
    )


if SEEDS != _derived_seeds():
    raise RuntimeError("CAT-W0 frozen independent source panel does not match derivation")
if DEVELOPMENT_SMOKE_SEED in SEEDS:
    raise RuntimeError("CAT-W0 formal source panel must exclude the development smoke seed")


@dataclass(frozen=True)
class Parameters:
    episodes_per_orientation: int = 64
    contest_period: int = 2
    contest_phase: int = 0
    transition_energy_cost: float = 0.005
    contained_maintenance_energy_cost: float = 0.01
    contested_failure_integrity_cost: float = 0.03
    episode_material: float = 0.05
    transfer_request_amount: float = 0.05
    required_directional_sources: int = 7

    def validate(self) -> None:
        if self.episodes_per_orientation != 64:
            raise ValueError("CAT-W0 frozen microepisode count changed")
        if (self.contest_period, self.contest_phase) != (2, 0):
            raise ValueError("CAT-W0 frozen balanced context schedule changed")
        if (self.transition_energy_cost, self.contained_maintenance_energy_cost) != (0.005, 0.01):
            raise ValueError("CAT-W0 frozen custody energy scales changed")
        if self.contested_failure_integrity_cost != 0.03:
            raise ValueError("CAT-W0 frozen requester consequence changed")
        if (self.episode_material, self.transfer_request_amount) != (0.05, 0.05):
            raise ValueError("CAT-W0 frozen material contract changed")
        if self.required_directional_sources != 7:
            raise ValueError("CAT-W0 frozen cross-source gate changed")


def _formal_cfg(*, seed: int, p: Parameters):
    base = load_config(BASE_CONFIG)
    cfg = replace(
        base,
        run=replace(base.run, seed=int(seed), ticks=1),
        world=replace(base.world, initial_entities=8, max_entities=8),
        environment=replace(
            base.environment,
            environment_object_custody_transition_energy_cost=p.transition_energy_cost,
            environment_object_contained_maintenance_energy_cost=p.contained_maintenance_energy_cost,
            environment_object_contested_failure_integrity_cost=p.contested_failure_integrity_cost,
        ),
    )
    validate_config(cfg)
    return cfg


def _random_contained(*, seed: int, orientation: int, episode: int) -> bool:
    digest = hashlib.sha256(
        f"{PARENT_SUBSTRATE_SHA}|{STAGE}|frozen-random|{seed}|{orientation}|{episode}".encode("ascii")
    ).digest()
    return bool(digest[0] & 1)


def _policy_contained(policy: str, *, contest: bool, seed: int, orientation: int, episode: int) -> bool:
    if policy == "context-sensitive":
        return bool(contest)
    if policy == "always-contained":
        return True
    if policy == "always-exposed":
        return False
    if policy == "frozen-random":
        return _random_contained(seed=seed, orientation=orientation, episode=episode)
    raise ValueError(f"unknown CAT-W0 policy {policy!r}")


def _prepare_episode(sim: Simulation, *, carrier: int, challenger: int, object_index: int, p: Parameters) -> None:
    entities = sim.entities
    store = sim.environment.object_store
    custody = sim.environment.object_custody_system
    oid = int(store.object_id[object_index])
    if int(store.carrier_entity_id[object_index]) != 0:
        custody.stage_release(store, object_id=oid)

    entities.alive[[carrier, challenger]] = True
    entities.energy[[carrier, challenger]] = np.float32(sim.cfg.entities.max_energy)
    entities.integrity[[carrier, challenger]] = np.float32(1.0)
    entities.resource_store[[carrier, challenger], :] = np.float32(0.0)
    # Equal physical contest state; high enough transduction support that
    # containment changes access probability rather than hiding the object.
    entities.genotype[[carrier, challenger], 0] = np.float32(1.0)
    entities.genotype[[carrier, challenger], 5] = np.float32(0.0)
    entities.information_store[[carrier, challenger]] = np.float32(1.0)
    if hasattr(entities, "oxygenation"):
        entities.oxygenation[[carrier, challenger]] = np.float32(1.0)
    if hasattr(entities, "tissue_condition"):
        entities.tissue_condition[[carrier, challenger]] = np.float32(1.0)
    if hasattr(entities, "structure_condition"):
        entities.structure_condition[[carrier, challenger]] = np.float32(1.0)

    entities.x[[carrier, challenger]] = np.float32(40.0)
    entities.y[[carrier, challenger]] = np.float32(40.0)
    store.x[object_index] = np.float32(40.0)
    store.y[object_index] = np.float32(40.0)
    store.material_state[object_index, :] = np.float32(0.0)
    store.material_state[object_index, 0] = np.float32(p.episode_material)


def _run_policy(*, seed: int, orientation: int, policy: str, output_root: Path, p: Parameters) -> dict[str, Any]:
    cfg = _formal_cfg(seed=seed, p=p)
    sim = Simulation(cfg, output_root / f"seed_{seed}" / f"orientation_{orientation}" / policy, backend="cpu")
    store = sim.environment.object_store
    custody = sim.environment.object_custody_system
    carrier, challenger = ((0, 1) if orientation == 0 else (1, 0))
    object_index = 0
    oid = int(store.object_id[object_index])

    contained_episodes = 0
    contest_episodes = 0
    contest_transfer_successes = 0
    contest_material_loss_total = 0.0
    carrier_energy_burden_total = 0.0
    challenger_integrity_damage_total = 0.0
    contest_failure_reasons: dict[str, int] = {}

    for episode in range(p.episodes_per_orientation):
        sim.tick = int(episode)
        contest = episode % p.contest_period == p.contest_phase
        contained = _policy_contained(
            policy, contest=contest, seed=seed, orientation=orientation, episode=episode
        )
        contained_episodes += int(contained)
        contest_episodes += int(contest)
        _prepare_episode(sim, carrier=carrier, challenger=challenger, object_index=object_index, p=p)

        energy_before = float(sim.entities.energy[carrier])
        transition = custody.settle_transition(
            cfg=cfg,
            store=store,
            entities=sim.entities,
            actor_row=carrier,
            object_id=oid,
            transition=int(
                ObjectCustodyTransition.ATTACHED_CONTAINED
                if contained
                else ObjectCustodyTransition.ATTACHED_EXPOSED
            ),
            tick=int(episode),
            contact_radius=cfg.environment.environment_subject_object_contact_radius,
        )
        if not transition.success:
            raise RuntimeError(f"CAT-W0 carrier transition failed unexpectedly: {transition}")
        custody.settle_contained_maintenance(store=store, entities=sim.entities)

        if contest:
            intents = build_subject_object_interaction_intents(
                entity_ids=sim.entities.entity_id,
                subject_indices=np.asarray([challenger], dtype=np.int32),
                object_ids=np.asarray([oid], dtype=np.uint64),
                kinds=np.asarray([int(SubjectObjectInteractionKind.TRANSFER)], dtype=np.int16),
                material_channels=np.asarray([0], dtype=np.int16),
                requested_amounts=np.asarray([p.transfer_request_amount], dtype=np.float32),
                tick=int(episode),
            )
            resolution = sim.settle_subject_object_interactions(intents)
            contest_transfer_successes += int(bool(resolution.success[0]) and float(resolution.settled_amount[0]) > 0.0)
            reason = SubjectObjectInteractionFailure(int(resolution.failure_reason[0])).name
            contest_failure_reasons[reason] = contest_failure_reasons.get(reason, 0) + 1
            contest_material_loss_total += max(
                0.0, p.episode_material - float(store.material_state[object_index, 0])
            )

        carrier_energy_burden_total += energy_before - float(sim.entities.energy[carrier])
        challenger_integrity_damage_total += 1.0 - float(sim.entities.integrity[challenger])

    return {
        "policy": policy,
        "orientation": int(orientation),
        "carrier_entity_id": int(sim.entities.entity_id[carrier]),
        "challenger_entity_id": int(sim.entities.entity_id[challenger]),
        "episodes": p.episodes_per_orientation,
        "contest_episodes": contest_episodes,
        "contained_episodes": contained_episodes,
        "contest_transfer_successes": contest_transfer_successes,
        "contest_material_loss_total": contest_material_loss_total,
        "carrier_energy_burden_total": carrier_energy_burden_total,
        "challenger_integrity_damage_total": challenger_integrity_damage_total,
        "contest_failure_reasons": contest_failure_reasons,
        "world_audit": custody.audit_payload(),
    }


def _sum_metric(records: list[dict[str, Any]], key: str) -> float:
    return float(sum(float(record[key]) for record in records))


def _source(*, seed: int, output_root: Path, p: Parameters) -> dict[str, Any]:
    arms: dict[str, dict[str, Any]] = {}
    for policy in POLICIES:
        records = [
            _run_policy(seed=seed, orientation=orientation, policy=policy, output_root=output_root, p=p)
            for orientation in (0, 1)
        ]
        arms[policy] = {
            "orientation_records": records,
            "contest_episodes": int(sum(int(x["contest_episodes"]) for x in records)),
            "contained_episodes": int(sum(int(x["contained_episodes"]) for x in records)),
            "contest_transfer_successes": int(sum(int(x["contest_transfer_successes"]) for x in records)),
            "contest_material_loss_total": _sum_metric(records, "contest_material_loss_total"),
            "carrier_energy_burden_total": _sum_metric(records, "carrier_energy_burden_total"),
            "challenger_integrity_damage_total": _sum_metric(records, "challenger_integrity_damage_total"),
        }

    context = arms["context-sensitive"]
    contained = arms["always-contained"]
    exposed = arms["always-exposed"]
    random = arms["frozen-random"]
    directional = {
        "context_uses_less_energy_than_always_contained": bool(
            context["carrier_energy_burden_total"] < contained["carrier_energy_burden_total"] - 1.0e-9
        ),
        "context_loses_less_contest_material_than_always_exposed": bool(
            context["contest_material_loss_total"] < exposed["contest_material_loss_total"] - 1.0e-9
        ),
        "always_contained_matches_context_contest_protection": bool(
            abs(contained["contest_material_loss_total"] - context["contest_material_loss_total"]) <= 1.0e-9
        ),
        "always_exposed_uses_less_energy_than_context": bool(
            exposed["carrier_energy_burden_total"] < context["carrier_energy_burden_total"] - 1.0e-9
        ),
        "random_exercises_both_modes": bool(
            0 < random["contained_episodes"] < 2 * p.episodes_per_orientation
        ),
        "both_role_orientations_executed": all(
            len(arms[policy]["orientation_records"]) == 2 for policy in POLICIES
        ),
    }
    return {"seed": int(seed), "arms": arms, "directional": directional}


def run(*, output_root: Path, target_path: Path) -> dict[str, Any]:
    p = Parameters()
    p.validate()
    target = json.loads(target_path.read_text(encoding="utf-8"))
    if target.get("schema") != TARGET_SCHEMA:
        raise ValueError("CAT-W0 target schema mismatch")
    if tuple(int(x) for x in target.get("seeds", ())) != SEEDS:
        raise ValueError("CAT-W0 target seed panel mismatch")
    if target.get("parameters") != asdict(p):
        raise ValueError("CAT-W0 target parameters mismatch")
    if _sha256_file(Path(BASE_CONFIG)) != BASE_CONFIG_SHA256:
        raise ValueError("CAT-W0 base ENV-E3 config bytes changed")

    output_root.mkdir(parents=True, exist_ok=True)
    sources = [_source(seed=seed, output_root=output_root / "runtime", p=p) for seed in SEEDS]
    gate_keys = (
        "context_uses_less_energy_than_always_contained",
        "context_loses_less_contest_material_than_always_exposed",
        "always_contained_matches_context_contest_protection",
        "always_exposed_uses_less_energy_than_context",
        "random_exercises_both_modes",
        "both_role_orientations_executed",
    )
    direction_counts = {
        key: int(sum(bool(source["directional"][key]) for source in sources)) for key in gate_keys
    }
    formal_world_only_qualified = bool(
        direction_counts["context_uses_less_energy_than_always_contained"] >= p.required_directional_sources
        and direction_counts["context_loses_less_contest_material_than_always_exposed"] >= p.required_directional_sources
        and direction_counts["always_contained_matches_context_contest_protection"] >= p.required_directional_sources
        and direction_counts["always_exposed_uses_less_energy_than_context"] >= p.required_directional_sources
        and direction_counts["random_exercises_both_modes"] == len(SEEDS)
        and direction_counts["both_role_orientations_executed"] == len(SEEDS)
    )
    result = {
        "schema": RESULT_SCHEMA,
        "stage": STAGE,
        "status": "QUALIFIED_WORLD_ONLY_PHYSICAL_LEVERAGE" if formal_world_only_qualified else "NOT_QUALIFIED_WORLD_ONLY_PHYSICAL_LEVERAGE",
        "world_only_physical_leverage_qualified": formal_world_only_qualified,
        "not_a_feedback_learning_claim": True,
        "not_a_chronic_evolution_claim": True,
        "development_smoke_seed_excluded": DEVELOPMENT_SMOKE_SEED,
        "target_path": target_path.as_posix(),
        "target_sha256": _sha256_file(target_path),
        "base_config": BASE_CONFIG,
        "base_config_sha256": BASE_CONFIG_SHA256,
        "parent_substrate_sha": PARENT_SUBSTRATE_SHA,
        "parameters": asdict(p),
        "source_count": len(sources),
        "direction_counts": direction_counts,
        "sources": sources,
        "interpretation_boundary": {
            "authorized": [
                "ENV-E3A/ENV-E2 ordinary physics contains a context-dependent energy/material tradeoff",
                "neither always-contained nor always-exposed removes both objective costs",
                "a later independent study may test whether endogenous observable context and feedback can exploit this tradeoff",
            ],
            "not_authorized": [
                "feedback-dependent behavior",
                "reinforcement learning",
                "evolutionary fitness advantage",
                "random-policy turnover viability",
                "memory or feedback identifiability",
                "static Action-index shortcut exclusion in the canonical Subject owner",
            ],
        },
    }
    result["canonical_sha256"] = _canonical_sha256(result)
    _write_json(output_root / "cat_w0_result.json", result)
    return result


def verify_target(path: Path) -> dict[str, Any]:
    p = Parameters()
    p.validate()
    payload = json.loads(path.read_text(encoding="utf-8"))
    checks = {
        "schema": payload.get("schema") == TARGET_SCHEMA,
        "status": payload.get("status") == "PREREGISTERED_INDEPENDENT_WORLD_ONLY_PANEL",
        "parent_substrate_sha": payload.get("parent_substrate_sha") == PARENT_SUBSTRATE_SHA,
        "base_config_sha256": payload.get("base_config_sha256") == BASE_CONFIG_SHA256,
        "development_smoke_disclosed_and_excluded": payload.get("development_smoke_seed") == DEVELOPMENT_SMOKE_SEED and DEVELOPMENT_SMOKE_SEED not in tuple(payload.get("seeds", ())),
        "seed_panel": tuple(int(x) for x in payload.get("seeds", ())) == SEEDS,
        "parameters": payload.get("parameters") == asdict(p),
        "no_scalar_reward": payload.get("no_scalar_reward") is True,
        "world_only_boundary": payload.get("feedback_learning_claim_authorized") is False,
    }
    return {"valid": all(checks.values()), "checks": checks, "target_sha256": _sha256_file(path)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    verify = sub.add_parser("verify-target")
    verify.add_argument("--target", type=Path, required=True)
    runner = sub.add_parser("run")
    runner.add_argument("--target", type=Path, required=True)
    runner.add_argument("--output-root", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "verify-target":
        payload = verify_target(args.target)
        print(json.dumps(payload, sort_keys=True, indent=2))
        if not payload["valid"]:
            raise SystemExit(2)
        return
    result = run(output_root=args.output_root, target_path=args.target)
    print(json.dumps({
        "status": result["status"],
        "world_only_physical_leverage_qualified": result["world_only_physical_leverage_qualified"],
        "direction_counts": result["direction_counts"],
        "canonical_sha256": result["canonical_sha256"],
    }, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
