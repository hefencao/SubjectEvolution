"""CAT-W0R source-independence correction for the world-only custody panel.

W0R changes no physical scale, policy comparison, episode count, or directional
gate from CAT-W0.  It corrects only the failed source-independence contract:
each source receives a preregistered, disjoint world-tick offset that actually
enters the existing contested-access deterministic draw key.  Source draw
fingerprints are themselves a hard validity gate.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..env.object_custody import ObjectCustodyTransition
from ..runtime.sim import Simulation
from ..runtime.subject_object_interaction import (
    SubjectObjectInteractionFailure,
    SubjectObjectInteractionKind,
    build_subject_object_interaction_intents,
)
from .catalytic_custody_world_only_w0 import (
    BASE_CONFIG,
    BASE_CONFIG_SHA256,
    PARENT_SUBSTRATE_SHA,
    Parameters,
    POLICIES,
    SEEDS,
    _formal_cfg,
    _prepare_episode,
)
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json

STAGE = "CAT-W0R"
TARGET_SCHEMA = "se-catalytic-custody-world-only-w0r-target-v1"
RESULT_SCHEMA = "se-catalytic-custody-world-only-w0r-result-v1"
W0_TARGET_SHA256 = "7c535bd73e34d69ad9de477ccb36fa7842bb906c54af6bdc13e0010fbe60708b"
W0_RESULT_SHA256 = "e4e4f9ffb23e51ca829649ace73c6d362267cb6f07b5bf1c28bc182e3f6e0a5c"
W0_INDEPENDENCE_DECISION_SHA256 = "7d964f183a532885e947e83b8cd5456325aca8ea77870f976e607e9b1e0095a9"
TICK_OFFSETS = (5356281, 8771479, 4088721, 1215041, 9380734, 6119951, 7398052, 2666016)


def _derived_tick_offsets() -> tuple[int, ...]:
    return tuple(
        100000
        + int.from_bytes(
            hashlib.sha256(
                f"{PARENT_SUBSTRATE_SHA}|{STAGE}|contest-tick-offset|{index}".encode("ascii")
            ).digest()[:4],
            "big",
        )
        % 10000000
        for index in range(8)
    )


if TICK_OFFSETS != _derived_tick_offsets():
    raise RuntimeError("CAT-W0R frozen tick offsets do not match derivation")
if len(set(TICK_OFFSETS)) != len(TICK_OFFSETS):
    raise RuntimeError("CAT-W0R tick offsets must be unique")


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
    raise ValueError(f"unknown CAT-W0R policy {policy!r}")


def _draw_fingerprint(*, sim: Simulation, carrier: int, challenger: int, object_id: int, tick_offset: int, p: Parameters) -> str:
    custody = sim.environment.object_custody_system
    actor_id = int(sim.entities.entity_id[challenger])
    carrier_id = int(sim.entities.entity_id[carrier])
    values = [
        custody._stable_draw(
            actor_id=actor_id,
            carrier_id=carrier_id,
            object_id=object_id,
            tick=tick_offset + episode,
        )
        for episode in range(p.episodes_per_orientation)
        if episode % p.contest_period == p.contest_phase
    ]
    raw = np.asarray(values, dtype=np.float64).tobytes()
    return hashlib.sha256(raw).hexdigest()


def _run_policy(*, seed: int, source_index: int, orientation: int, policy: str, output_root: Path, p: Parameters) -> dict[str, Any]:
    cfg = _formal_cfg(seed=seed, p=p)
    sim = Simulation(cfg, output_root / f"seed_{seed}" / f"orientation_{orientation}" / policy, backend="cpu")
    store = sim.environment.object_store
    custody = sim.environment.object_custody_system
    carrier, challenger = ((0, 1) if orientation == 0 else (1, 0))
    object_index = 0
    oid = int(store.object_id[object_index])
    tick_offset = int(TICK_OFFSETS[source_index])
    draw_fingerprint = _draw_fingerprint(
        sim=sim,
        carrier=carrier,
        challenger=challenger,
        object_id=oid,
        tick_offset=tick_offset,
        p=p,
    )

    contained_episodes = 0
    contest_episodes = 0
    contest_transfer_successes = 0
    contest_material_loss_total = 0.0
    carrier_energy_burden_total = 0.0
    challenger_integrity_damage_total = 0.0
    contest_failure_reasons: dict[str, int] = {}

    for episode in range(p.episodes_per_orientation):
        world_tick = tick_offset + episode
        sim.tick = int(world_tick)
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
            tick=int(world_tick),
            contact_radius=cfg.environment.environment_subject_object_contact_radius,
        )
        if not transition.success:
            raise RuntimeError(f"CAT-W0R carrier transition failed unexpectedly: {transition}")
        custody.settle_contained_maintenance(store=store, entities=sim.entities)

        if contest:
            intents = build_subject_object_interaction_intents(
                entity_ids=sim.entities.entity_id,
                subject_indices=np.asarray([challenger], dtype=np.int32),
                object_ids=np.asarray([oid], dtype=np.uint64),
                kinds=np.asarray([int(SubjectObjectInteractionKind.TRANSFER)], dtype=np.int16),
                material_channels=np.asarray([0], dtype=np.int16),
                requested_amounts=np.asarray([p.transfer_request_amount], dtype=np.float32),
                tick=int(world_tick),
            )
            resolution = sim.settle_subject_object_interactions(intents)
            contest_transfer_successes += int(
                bool(resolution.success[0]) and float(resolution.settled_amount[0]) > 0.0
            )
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
        "tick_offset": tick_offset,
        "contest_draw_fingerprint": draw_fingerprint,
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


def _source(*, seed: int, source_index: int, output_root: Path, p: Parameters) -> dict[str, Any]:
    arms: dict[str, dict[str, Any]] = {}
    for policy in POLICIES:
        records = [
            _run_policy(
                seed=seed,
                source_index=source_index,
                orientation=orientation,
                policy=policy,
                output_root=output_root,
                p=p,
            )
            for orientation in (0, 1)
        ]
        arms[policy] = {
            "orientation_records": records,
            "contest_episodes": int(sum(int(x["contest_episodes"]) for x in records)),
            "contained_episodes": int(sum(int(x["contained_episodes"]) for x in records)),
            "contest_transfer_successes": int(sum(int(x["contest_transfer_successes"]) for x in records)),
            "contest_material_loss_total": float(sum(float(x["contest_material_loss_total"]) for x in records)),
            "carrier_energy_burden_total": float(sum(float(x["carrier_energy_burden_total"]) for x in records)),
            "challenger_integrity_damage_total": float(sum(float(x["challenger_integrity_damage_total"]) for x in records)),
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
        "random_exercises_both_modes": bool(0 < random["contained_episodes"] < 2 * p.episodes_per_orientation),
        "both_role_orientations_executed": all(
            len(arms[policy]["orientation_records"]) == 2 for policy in POLICIES
        ),
    }
    draw_fingerprints = tuple(
        record["contest_draw_fingerprint"]
        for record in context["orientation_records"]
    )
    return {
        "seed": int(seed),
        "source_index": int(source_index),
        "tick_offset": int(TICK_OFFSETS[source_index]),
        "contest_draw_fingerprints": list(draw_fingerprints),
        "arms": arms,
        "directional": directional,
    }


def verify_target(path: Path) -> dict[str, Any]:
    p = Parameters()
    p.validate()
    payload = json.loads(path.read_text(encoding="utf-8"))
    ranges = [(offset, offset + p.episodes_per_orientation - 1) for offset in TICK_OFFSETS]
    disjoint = all(
        hi_a < lo_b or hi_b < lo_a
        for i, (lo_a, hi_a) in enumerate(ranges)
        for j, (lo_b, hi_b) in enumerate(ranges)
        if i < j
    )
    checks = {
        "schema": payload.get("schema") == TARGET_SCHEMA,
        "status": payload.get("status") == "PREREGISTERED_SOURCE_INDEPENDENCE_CORRECTION",
        "w0_invalid_parent": payload.get("w0_independence_decision_sha256") == W0_INDEPENDENCE_DECISION_SHA256,
        "base_config_sha256": payload.get("base_config_sha256") == BASE_CONFIG_SHA256,
        "seed_panel_unchanged": tuple(int(x) for x in payload.get("seeds", ())) == SEEDS,
        "parameters_unchanged": payload.get("parameters") == asdict(p),
        "tick_offsets": tuple(int(x) for x in payload.get("tick_offsets", ())) == TICK_OFFSETS,
        "tick_offsets_derived": TICK_OFFSETS == _derived_tick_offsets(),
        "tick_ranges_disjoint": disjoint,
        "no_scalar_reward": payload.get("no_scalar_reward") is True,
        "feedback_boundary": payload.get("feedback_learning_claim_authorized") is False,
    }
    return {"valid": all(checks.values()), "checks": checks, "target_sha256": _sha256_file(path)}


def run(*, output_root: Path, target_path: Path) -> dict[str, Any]:
    p = Parameters()
    p.validate()
    target = json.loads(target_path.read_text(encoding="utf-8"))
    verified = verify_target(target_path)
    if not verified["valid"]:
        raise ValueError(f"CAT-W0R target invalid: {verified}")
    if _sha256_file(Path(BASE_CONFIG)) != BASE_CONFIG_SHA256:
        raise ValueError("CAT-W0R base ENV-E3 config bytes changed")

    output_root.mkdir(parents=True, exist_ok=True)
    sources = [
        _source(seed=seed, source_index=index, output_root=output_root / "runtime", p=p)
        for index, seed in enumerate(SEEDS)
    ]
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
    orientation0 = [source["contest_draw_fingerprints"][0] for source in sources]
    orientation1 = [source["contest_draw_fingerprints"][1] for source in sources]
    independence = {
        "orientation0_unique_draw_fingerprints": len(set(orientation0)) == len(orientation0),
        "orientation1_unique_draw_fingerprints": len(set(orientation1)) == len(orientation1),
        "tick_offsets_unique": len(set(TICK_OFFSETS)) == len(TICK_OFFSETS),
        "source_tick_ranges_disjoint": verify_target(target_path)["checks"]["tick_ranges_disjoint"],
    }
    valid_independent_panel = all(independence.values())
    qualified = bool(
        valid_independent_panel
        and direction_counts["context_uses_less_energy_than_always_contained"] >= p.required_directional_sources
        and direction_counts["context_loses_less_contest_material_than_always_exposed"] >= p.required_directional_sources
        and direction_counts["always_contained_matches_context_contest_protection"] >= p.required_directional_sources
        and direction_counts["always_exposed_uses_less_energy_than_context"] >= p.required_directional_sources
        and direction_counts["random_exercises_both_modes"] == len(SEEDS)
        and direction_counts["both_role_orientations_executed"] == len(SEEDS)
    )
    result = {
        "schema": RESULT_SCHEMA,
        "stage": STAGE,
        "status": "QUALIFIED-INDEPENDENT-WORLD-ONLY-PHYSICAL-LEVERAGE" if qualified else "NOT-QUALIFIED-INDEPENDENT-WORLD-ONLY-PHYSICAL-LEVERAGE",
        "world_only_physical_leverage_qualified": qualified,
        "valid_independent_source_panel": valid_independent_panel,
        "not_a_feedback_learning_claim": True,
        "not_a_chronic_evolution_claim": True,
        "w0_invalid_target_sha256": W0_TARGET_SHA256,
        "w0_invalid_result_sha256": W0_RESULT_SHA256,
        "w0_independence_decision_sha256": W0_INDEPENDENCE_DECISION_SHA256,
        "target_path": target_path.as_posix(),
        "target_sha256": _sha256_file(target_path),
        "base_config": BASE_CONFIG,
        "base_config_sha256": BASE_CONFIG_SHA256,
        "parent_substrate_sha": PARENT_SUBSTRATE_SHA,
        "parameters": asdict(p),
        "tick_offsets": list(TICK_OFFSETS),
        "source_count": len(sources),
        "independence": independence,
        "direction_counts": direction_counts,
        "sources": sources,
        "interpretation_boundary": {
            "authorized": [
                "ordinary ENV-E3A/ENV-E2 physics exhibits an independently sampled context-dependent energy/material tradeoff",
                "neither always-contained nor always-exposed removes both objective costs across the frozen independent draw panel",
                "a separate ecological source-health study may now test random/static turnover without a context-sensitive study helper controlling custody mode",
            ],
            "not_authorized": [
                "feedback-dependent behavior",
                "reinforcement learning",
                "evolutionary fitness advantage",
                "random-policy turnover viability",
                "memory or feedback identifiability",
                "canonical Action-index shortcut exclusion",
            ],
        },
    }
    result["canonical_sha256"] = _canonical_sha256(result)
    _write_json(output_root / "cat_w0r_result.json", result)
    return result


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
        "valid_independent_source_panel": result["valid_independent_source_panel"],
        "direction_counts": result["direction_counts"],
        "independence": result["independence"],
        "canonical_sha256": result["canonical_sha256"],
    }, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
