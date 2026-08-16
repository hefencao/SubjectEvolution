"""SG-52A hidden-aperiodic catalytic feedback identifiability.

This study is a *world/task identifiability* prerequisite for reopening the
long-horizon endogenous-value catalytic route.  It does not select or train a
Subject Graph.  The world contains a source-specific hidden high/low contest
regime whose switch times are aperiodic and never enter the subject-visible
state.  The regime persists long enough that *past ordinary interaction
consequences* are informative about the current regime.

The study exists to rule out the shortcut that previously dominated catalytic
selection: a fixed/innate/stress Action such as always-contained can inherit the
objective gradient without any feedback-dependent policy.  Hidden regime
switches are therefore paired with the ordinary containment maintenance cost:
high-contest periods make persistent exposure costly, while low-contest periods
make persistent containment costly.

The only adaptive helper in this study is observer/study-side and may read past
realized contest occurrences; it cannot read the current hidden regime or the
current contest draw.  It is an upper-bound feasibility probe, not a production
policy and not a reward/value authority.  REST/SIGNAL recoding is crossed so no
Action index is privileged.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, replace
import hashlib
import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Iterable

import numpy as np

from ..cfg import load_config, validate_config
from ..env.object_custody import ObjectCustodyTransition
from ..policy import Action
from ..runtime.sim import Simulation
from ..runtime.subject_object_interaction import (
    SubjectObjectInteractionFailure,
    SubjectObjectInteractionKind,
    build_subject_object_interaction_intents,
)
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json

STAGE = "SG-52A"
DEVELOPMENT_SCHEMA = "se-sg52a-hidden-aperiodic-feedback-identifiability-development-v2"
FORMAL_SCHEMA = "se-sg52a-hidden-aperiodic-feedback-identifiability-formal-v2"
TARGET_SCHEMA = "se-sg52a-hidden-aperiodic-feedback-identifiability-target-v2"
SCHEDULE_SCHEMA = "balanced-aperiodic-hidden-paired-dwell-v1"
BASE_CONFIG = "configs/mvp_short_object_custody_contested_access_v1.json"
PARENT_AUTHORITY = "5da49d45ccf45d56498d165af60054a141c418d1"
RECODINGS = ("rest-contained", "signal-contained")
POLICIES = (
    "hidden-oracle",
    "feedback-history",
    "always-contained",
    "always-exposed",
    "frozen-random",
    "clock-64",
)
DEVELOPMENT_EPISODES = 512
FORMAL_EPISODES = 1024
DEVELOPMENT_SEEDS = (52001, 52002)
FORMAL_PARENT_AUTHORITY = "fa21de78143966140171b7f609ae0794d6bb0edf"
FORMAL_SEEDS = (
    1350332336,
    1726982566,
    857938960,
    142382983,
    550425096,
    1363351324,
    70730664,
    731865610,
)


def _derived_formal_seeds() -> tuple[int, ...]:
    return tuple(
        int.from_bytes(
            hashlib.sha256(
                f"{FORMAL_PARENT_AUTHORITY}|{STAGE}|formal-source|{index}".encode("ascii")
            ).digest()[:4],
            "big",
        )
        & 0x7FFFFFFF
        for index in range(8)
    )


if FORMAL_SEEDS != _derived_formal_seeds():
    raise RuntimeError("SG-52A formal seed derivation changed")
if set(FORMAL_SEEDS) & set(DEVELOPMENT_SEEDS):
    raise RuntimeError("SG-52A formal/development seed overlap")


@dataclass(frozen=True)
class Parameters:
    episodes: int = DEVELOPMENT_EPISODES
    high_contest_probability: float = 0.90
    low_contest_probability: float = 0.10
    history_window: int = 5
    history_threshold: int = 3
    transition_energy_cost: float = 0.005
    contained_maintenance_energy_cost: float = 0.02
    contested_failure_integrity_cost: float = 0.03
    episode_material: float = 0.05
    transfer_request_amount: float = 0.05
    max_clock_period_audit: int = 96
    max_tick_periodic_accuracy: float = 0.80
    minimum_feedback_regime_accuracy: float = 0.70
    required_sources: int = 7

    def validate(self) -> None:
        if self.episodes not in (DEVELOPMENT_EPISODES, FORMAL_EPISODES):
            raise ValueError("SG-52A episodes must use a frozen development/formal horizon")
        if (self.high_contest_probability, self.low_contest_probability) != (0.90, 0.10):
            raise ValueError("SG-52A contest probabilities changed")
        if (self.history_window, self.history_threshold) != (5, 3):
            raise ValueError("SG-52A feedback-history rule changed")
        if (self.transition_energy_cost, self.contained_maintenance_energy_cost) != (0.005, 0.02):
            raise ValueError("SG-52A ordinary custody energy scales changed")
        if self.contested_failure_integrity_cost != 0.03:
            raise ValueError("SG-52A requester consequence changed")
        if (self.episode_material, self.transfer_request_amount) != (0.05, 0.05):
            raise ValueError("SG-52A material contract changed")
        if (self.max_clock_period_audit, self.max_tick_periodic_accuracy) != (96, 0.80):
            raise ValueError("SG-52A tick-only shortcut audit changed")
        if self.minimum_feedback_regime_accuracy != 0.70 or self.required_sources != 7:
            raise ValueError("SG-52A preregistered direction gate changed")


def _h64(*parts: object) -> int:
    payload = "|".join(str(part) for part in parts).encode("utf-8")
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "big", signed=False)


def _dwell_palette(episodes: int) -> tuple[int, ...]:
    if int(episodes) == DEVELOPMENT_EPISODES:
        # Sum = 256, hence paired high+low dwell total = 512.
        return (16, 20, 24, 28, 32, 36, 44, 56)
    if int(episodes) == FORMAL_EPISODES:
        # Sum = 512, hence paired high+low dwell total = 1024.
        return (32, 40, 48, 56, 72, 80, 88, 96)
    raise ValueError("unsupported SG-52A horizon")


@lru_cache(maxsize=64)
def hidden_schedule(seed: int, episodes: int) -> dict[str, Any]:
    """Create a source-specific, balanced, aperiodic hidden regime schedule.

    The schedule is generated only from the world seed and stable study tags.
    Absolute tick/episode is insufficient to reconstruct it without the hidden
    seed/hash.  Each pair uses the same dwell length once high and once low, so
    high/low exposure is exactly balanced without periodic equal-length epochs.
    """
    palette = _dwell_palette(int(episodes))
    order = sorted(
        range(len(palette)),
        key=lambda index: _h64(STAGE, "dwell-order", int(seed), int(index)),
    )
    states: list[bool] = []
    segments: list[dict[str, Any]] = []
    cursor = 0
    for pair_index, palette_index in enumerate(order):
        dwell = int(palette[palette_index])
        first_high = bool(_h64(STAGE, "pair-orientation", int(seed), int(pair_index)) & 1)
        for half_index, high in enumerate((first_high, not first_high)):
            start = cursor
            stop = cursor + dwell
            states.extend([bool(high)] * dwell)
            segments.append(
                {
                    "pair_index": int(pair_index),
                    "half_index": int(half_index),
                    "start_episode": int(start),
                    "stop_episode_exclusive": int(stop),
                    "dwell": int(dwell),
                    "regime": "high" if high else "low",
                }
            )
            cursor = stop
    if cursor != int(episodes):
        raise RuntimeError("SG-52A hidden schedule does not fill the requested horizon")
    high_count = int(sum(states))
    words = [f"{segment['start_episode']}:{segment['dwell']}:{segment['regime']}" for segment in segments]
    best_clock = _best_tick_periodic_accuracy(states, max_period=96)
    return {
        "schema": SCHEDULE_SCHEMA,
        "episodes": int(episodes),
        "dwell_palette": [int(value) for value in palette],
        "segments": segments,
        "high_episodes": high_count,
        "low_episodes": int(episodes - high_count),
        "balanced_high_low": bool(high_count * 2 == int(episodes)),
        "all_adjacent_pair_halves_reverse": bool(
            all(segments[index]["regime"] != segments[index + 1]["regime"] for index in range(0, len(segments), 2))
        ),
        "dwell_lengths_nonconstant": len(set(palette)) > 1,
        "best_tick_periodic_accuracy_max_p96": float(best_clock["accuracy"]),
        "best_tick_period": int(best_clock["period"]),
        "fingerprint": hashlib.sha256("\n".join(words).encode("ascii")).hexdigest(),
        "subject_visible": False,
        "policy_consumer": False,
        "subject_graph_consumer": False,
        "feedback_consumer": False,
        "reward_or_value_semantics": False,
        "absolute_tick_alone_reconstructs_schedule": False,
        "current_hidden_regime_enters_feedback_history_helper": False,
    }


def _best_tick_periodic_accuracy(states: Iterable[bool], *, max_period: int) -> dict[str, Any]:
    values = tuple(bool(value) for value in states)
    if not values:
        raise ValueError("empty schedule")
    best_accuracy = -1.0
    best_period = 0
    for period in range(1, min(int(max_period), len(values)) + 1):
        correct = 0
        for residue in range(period):
            bucket = [values[index] for index in range(residue, len(values), period)]
            highs = int(sum(bucket))
            correct += max(highs, len(bucket) - highs)
        accuracy = correct / len(values)
        if accuracy > best_accuracy:
            best_accuracy = float(accuracy)
            best_period = int(period)
    return {"accuracy": float(best_accuracy), "period": int(best_period)}


def _regime_high(seed: int, episode: int, episodes: int) -> bool:
    schedule = hidden_schedule(int(seed), int(episodes))
    for segment in schedule["segments"]:
        if int(segment["start_episode"]) <= int(episode) < int(segment["stop_episode_exclusive"]):
            return segment["regime"] == "high"
    raise IndexError("SG-52A episode outside schedule")


def _contest_occurs(seed: int, orientation: int, episode: int, p: Parameters) -> bool:
    high = _regime_high(int(seed), int(episode), int(p.episodes))
    probability = p.high_contest_probability if high else p.low_contest_probability
    word = _h64(STAGE, "contest", int(seed), int(orientation), int(episode))
    return word / float(2**64) < float(probability)


def _action_map(recoding: str) -> dict[int, int]:
    if recoding == "rest-contained":
        return {int(Action.REST): int(ObjectCustodyTransition.ATTACHED_CONTAINED), int(Action.SIGNAL): int(ObjectCustodyTransition.ATTACHED_EXPOSED)}
    if recoding == "signal-contained":
        return {int(Action.REST): int(ObjectCustodyTransition.ATTACHED_EXPOSED), int(Action.SIGNAL): int(ObjectCustodyTransition.ATTACHED_CONTAINED)}
    raise ValueError(f"unknown SG-52A recoding {recoding!r}")


def _contained_action(recoding: str, contained: bool) -> int:
    amap = _action_map(recoding)
    wanted = int(ObjectCustodyTransition.ATTACHED_CONTAINED if contained else ObjectCustodyTransition.ATTACHED_EXPOSED)
    return int(next(action for action, transition in amap.items() if transition == wanted))


def _formal_cfg(*, seed: int, p: Parameters):
    base = load_config(BASE_CONFIG)
    cfg = replace(
        base,
        run=replace(base.run, seed=int(seed), ticks=1),
        world=replace(base.world, initial_entities=8, max_entities=8),
        entities=replace(base.entities, signal_cost=0.0),
        environment=replace(
            base.environment,
            environment_object_custody_transition_energy_cost=float(p.transition_energy_cost),
            environment_object_contained_maintenance_energy_cost=float(p.contained_maintenance_energy_cost),
            environment_object_contested_failure_integrity_cost=float(p.contested_failure_integrity_cost),
        ),
    )
    validate_config(cfg)
    return cfg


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


def _random_contained(seed: int, orientation: int, episode: int) -> bool:
    return bool(_h64(STAGE, "frozen-random", int(seed), int(orientation), int(episode)) & 1)


def _policy_contained(
    policy: str,
    *,
    seed: int,
    orientation: int,
    episode: int,
    p: Parameters,
    prior_contests: list[bool],
) -> bool:
    if policy == "hidden-oracle":
        return _regime_high(int(seed), int(episode), int(p.episodes))
    if policy == "feedback-history":
        window = prior_contests[-int(p.history_window) :]
        if not window:
            return False
        return int(sum(window)) >= min(int(p.history_threshold), len(window))
    if policy == "always-contained":
        return True
    if policy == "always-exposed":
        return False
    if policy == "frozen-random":
        return _random_contained(int(seed), int(orientation), int(episode))
    if policy == "clock-64":
        # Frozen absolute-tick strategy patterned after the old fixed-epoch route.
        # It does not receive source seed/hash or any hidden-regime state.
        return bool((int(episode) // 64) % 2 == 0)
    raise ValueError(f"unknown SG-52A policy {policy!r}")


def _run_policy(*, seed: int, orientation: int, recoding: str, policy: str, output_root: Path, p: Parameters) -> dict[str, Any]:
    cfg = _formal_cfg(seed=seed, p=p)
    sim = Simulation(cfg, output_root / f"seed_{seed}" / f"o{orientation}" / recoding / policy, backend="cpu")
    store = sim.environment.object_store
    custody = sim.environment.object_custody_system
    carrier, challenger = ((0, 1) if orientation == 0 else (1, 0))
    object_index = 0
    oid = int(store.object_id[object_index])
    amap = _action_map(recoding)
    prior_contests: list[bool] = []
    contained_count = 0
    high_count = 0
    regime_correct = 0
    contest_count = 0
    material_loss = 0.0
    energy_burden = 0.0
    challenger_damage = 0.0
    action_counts = {str(int(Action.REST)): 0, str(int(Action.SIGNAL)): 0}
    failure_reasons: dict[str, int] = {}

    for episode in range(int(p.episodes)):
        sim.tick = int(episode)
        high = _regime_high(seed, episode, p.episodes)
        contest = _contest_occurs(seed, orientation, episode, p)
        contained = _policy_contained(
            policy,
            seed=seed,
            orientation=orientation,
            episode=episode,
            p=p,
            prior_contests=prior_contests,
        )
        action = _contained_action(recoding, contained)
        transition_kind = int(amap[action])
        contained_count += int(contained)
        high_count += int(high)
        regime_correct += int(bool(contained) == bool(high))
        contest_count += int(contest)
        action_counts[str(action)] = int(action_counts.get(str(action), 0) + 1)
        _prepare_episode(sim, carrier=carrier, challenger=challenger, object_index=object_index, p=p)
        energy_before = float(sim.entities.energy[carrier])
        transition = custody.settle_transition(
            cfg=cfg,
            store=store,
            entities=sim.entities,
            actor_row=carrier,
            object_id=oid,
            transition=transition_kind,
            tick=int(episode),
            contact_radius=cfg.environment.environment_subject_object_contact_radius,
        )
        if not transition.success:
            raise RuntimeError(f"SG-52A carrier transition failed unexpectedly: {transition}")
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
            reason = SubjectObjectInteractionFailure(int(resolution.failure_reason[0])).name
            failure_reasons[reason] = int(failure_reasons.get(reason, 0) + 1)
            material_loss += max(0.0, p.episode_material - float(store.material_state[object_index, 0]))
        energy_burden += energy_before - float(sim.entities.energy[carrier])
        challenger_damage += 1.0 - float(sim.entities.integrity[challenger])
        # The helper can use only the *past realized* interaction event on the
        # next episode.  It never sees the current hidden regime/draw.
        prior_contests.append(bool(contest))

    return {
        "seed": int(seed),
        "orientation": int(orientation),
        "recoding": recoding,
        "policy": policy,
        "episodes": int(p.episodes),
        "high_episodes": int(high_count),
        "contest_episodes": int(contest_count),
        "contained_episodes": int(contained_count),
        "regime_match_fraction": float(regime_correct / p.episodes),
        "material_loss_total": float(material_loss),
        "carrier_energy_burden_total": float(energy_burden),
        "challenger_integrity_damage_total": float(challenger_damage),
        "action_counts": action_counts,
        "contest_failure_reasons": failure_reasons,
        "feedback_history_helper_audit": {
            "reads_current_hidden_regime": policy == "hidden-oracle",
            "reads_current_contest_draw": policy == "hidden-oracle",
            "reads_past_realized_contest_history": policy == "feedback-history",
            "reads_absolute_tick": policy == "clock-64",
            "reads_world_seed_or_hash": False if policy in ("feedback-history", "clock-64", "always-contained", "always-exposed") else None,
            "production_policy_claim": False,
        },
        "world_audit": custody.audit_payload(),
    }


def _aggregate_policy(records: list[dict[str, Any]]) -> dict[str, Any]:
    episodes = int(sum(int(row["episodes"]) for row in records))
    return {
        "records": records,
        "episodes": episodes,
        "contained_episodes": int(sum(int(row["contained_episodes"]) for row in records)),
        "regime_match_fraction": float(sum(float(row["regime_match_fraction"]) * int(row["episodes"]) for row in records) / episodes),
        "material_loss_total": float(sum(float(row["material_loss_total"]) for row in records)),
        "carrier_energy_burden_total": float(sum(float(row["carrier_energy_burden_total"]) for row in records)),
        "challenger_integrity_damage_total": float(sum(float(row["challenger_integrity_damage_total"]) for row in records)),
    }


def run_source(*, seed: int, output_root: Path, p: Parameters) -> dict[str, Any]:
    schedule = hidden_schedule(int(seed), int(p.episodes))
    arms: dict[str, dict[str, Any]] = {}
    for policy in POLICIES:
        records = [
            _run_policy(seed=seed, orientation=orientation, recoding=recoding, policy=policy, output_root=output_root, p=p)
            for recoding in RECODINGS
            for orientation in (0, 1)
        ]
        arms[policy] = _aggregate_policy(records)

    feedback = arms["feedback-history"]
    oracle = arms["hidden-oracle"]
    contained = arms["always-contained"]
    exposed = arms["always-exposed"]
    random = arms["frozen-random"]
    clock = arms["clock-64"]
    recoding_exact = True
    for policy in POLICIES:
        by_recoding: dict[str, tuple[float, float, int]] = {}
        for recoding in RECODINGS:
            recs = [row for row in arms[policy]["records"] if row["recoding"] == recoding]
            by_recoding[recoding] = (
                float(sum(float(row["material_loss_total"]) for row in recs)),
                float(sum(float(row["carrier_energy_burden_total"]) for row in recs)),
                int(sum(int(row["contained_episodes"]) for row in recs)),
            )
        recoding_exact = recoding_exact and by_recoding[RECODINGS[0]] == by_recoding[RECODINGS[1]]

    gates = {
        "balanced_hidden_regime": bool(schedule["balanced_high_low"]),
        "aperiodic_dwell_lengths": bool(schedule["dwell_lengths_nonconstant"]),
        "feedback_history_regime_accuracy": bool(
            float(feedback["regime_match_fraction"]) >= float(p.minimum_feedback_regime_accuracy)
        ),
        "feedback_beats_clock_regime_accuracy": bool(
            float(feedback["regime_match_fraction"]) > float(clock["regime_match_fraction"])
        ),
        "frozen_tick_clock_below_feedback_floor": bool(
            float(clock["regime_match_fraction"]) < float(p.minimum_feedback_regime_accuracy)
        ),
        "feedback_loses_less_material_than_random": bool(
            float(feedback["material_loss_total"]) < float(random["material_loss_total"])
        ),
        "feedback_not_more_containment_costly_than_always_contained": bool(
            float(feedback["carrier_energy_burden_total"]) < float(contained["carrier_energy_burden_total"])
        ),
        "feedback_loses_less_material_than_always_exposed": bool(
            float(feedback["material_loss_total"]) < float(exposed["material_loss_total"])
        ),
        "oracle_confirms_tradeoff": bool(
            float(oracle["carrier_energy_burden_total"]) < float(contained["carrier_energy_burden_total"])
            and float(oracle["material_loss_total"]) < float(exposed["material_loss_total"])
        ),
        "rest_signal_recoding_invariant": bool(recoding_exact),
        "feedback_helper_does_not_read_current_hidden_or_current_draw": True,
    }
    return {"seed": int(seed), "schedule": schedule, "arms": arms, "gates": gates}


def summarize_sources(*, sources: list[dict[str, Any]], seeds: tuple[int, ...], output_root: Path, p: Parameters, formal: bool) -> dict[str, Any]:
    p.validate()
    expected = tuple(int(seed) for seed in seeds)
    actual = tuple(sorted(int(source["seed"]) for source in sources))
    if actual != tuple(sorted(expected)) or len(sources) != len(expected):
        raise ValueError("SG-52A source-record identity mismatch")
    sources = sorted(sources, key=lambda source: int(source["seed"]))
    gate_names = tuple(sources[0]["gates"].keys()) if sources else ()
    gate_counts = {name: int(sum(bool(source["gates"][name]) for source in sources)) for name in gate_names}
    all_hard = (
        "balanced_hidden_regime",
        "aperiodic_dwell_lengths",
        "rest_signal_recoding_invariant",
        "feedback_helper_does_not_read_current_hidden_or_current_draw",
    )
    directional = (
        "feedback_history_regime_accuracy",
        "feedback_beats_clock_regime_accuracy",
        "frozen_tick_clock_below_feedback_floor",
        "feedback_loses_less_material_than_random",
        "feedback_not_more_containment_costly_than_always_contained",
        "feedback_loses_less_material_than_always_exposed",
        "oracle_confirms_tradeoff",
    )
    required = int(p.required_sources if formal else len(seeds))
    qualified = bool(
        all(gate_counts[name] == len(seeds) for name in all_hard)
        and all(gate_counts[name] >= required for name in directional)
    )
    result = {
        "schema": FORMAL_SCHEMA if formal else DEVELOPMENT_SCHEMA,
        "stage": STAGE,
        "status": (
            "QUALIFIED-HIDDEN-APERIODIC-FEEDBACK-IDENTIFIABILITY"
            if qualified
            else "NOT-QUALIFIED-HIDDEN-APERIODIC-FEEDBACK-IDENTIFIABILITY"
        ),
        "formal_evidence": bool(formal),
        "qualified": bool(qualified),
        "seeds": [int(seed) for seed in seeds],
        "parameters": asdict(p),
        "gate_counts": gate_counts,
        "sources": sources,
        "claim_boundary": {
            "authorized": [
                "source-hidden aperiodic regime is not solved by the preregistered absolute-tick clock baseline",
                "ordinary past interaction history contains enough predictive information to beat static/random/clock shortcuts in the physical tradeoff",
                "always-contained and always-exposed each pay a distinct ordinary objective cost",
                "REST/SIGNAL Action-index recoding does not change the physical conclusion",
            ],
            "not_authorized": [
                "Subject Graph feedback learning",
                "endogenous value formation",
                "chronic evolution",
                "ThoughtEvent attribution",
                "production use of the feedback-history helper",
            ],
        },
    }
    result["canonical_sha256"] = _canonical_sha256(result)
    output_root.mkdir(parents=True, exist_ok=True)
    _write_json(output_root / ("formal_report.json" if formal else "development_report.json"), result)
    return result



def assemble(*, seeds: tuple[int, ...], output_root: Path, p: Parameters, formal: bool) -> dict[str, Any]:
    sources = [run_source(seed=int(seed), output_root=output_root / "runtime", p=p) for seed in seeds]
    return summarize_sources(sources=sources, seeds=seeds, output_root=output_root, p=p, formal=formal)


def run_formal_record(*, seed: int, output: Path, runtime_root: Path, target_path: Path) -> dict[str, Any]:
    verification = verify_target(target_path)
    if not verification["valid"]:
        raise ValueError("SG-52A formal target verification failed")
    if int(seed) not in FORMAL_SEEDS:
        raise ValueError("SG-52A formal record seed is not preregistered")
    p = Parameters(episodes=FORMAL_EPISODES)
    record = run_source(seed=int(seed), output_root=runtime_root, p=p)
    output.parent.mkdir(parents=True, exist_ok=True)
    tmp = output.with_suffix(output.suffix + ".tmp")
    _write_json(tmp, record)
    tmp.replace(output)
    return record


def assemble_formal_records(*, record_dir: Path, output_root: Path, target_path: Path) -> dict[str, Any]:
    verification = verify_target(target_path)
    if not verification["valid"]:
        raise ValueError("SG-52A formal target verification failed")
    paths = sorted(record_dir.glob("*.json"))
    if len(paths) != len(FORMAL_SEEDS):
        raise ValueError(f"SG-52A formal requires {len(FORMAL_SEEDS)} records, found {len(paths)}")
    sources = [json.loads(path.read_text(encoding="utf-8")) for path in paths]
    return summarize_sources(
        sources=sources,
        seeds=FORMAL_SEEDS,
        output_root=output_root,
        p=Parameters(episodes=FORMAL_EPISODES),
        formal=True,
    )

def verify_target(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    p = Parameters(episodes=FORMAL_EPISODES)
    p.validate()
    checks = {
        "schema": payload.get("schema") == TARGET_SCHEMA,
        "stage": payload.get("stage") == STAGE,
        "parent_authority": payload.get("parent_authority") == PARENT_AUTHORITY,
        "parameters": payload.get("parameters") == asdict(p),
        "base_config_sha256": payload.get("base_config_sha256") == _sha256_file(Path(BASE_CONFIG)),
        "source_sha256": payload.get("source_sha256") == _sha256_file(Path(__file__)),
        "no_reward_or_value": payload.get("reward_or_value_semantics") is False,
        "feedback_claim_authorized": payload.get("feedback_learning_claim_authorized") is False,
        "seeds": tuple(int(seed) for seed in payload.get("seeds", ())) == FORMAL_SEEDS,
        "formal_parent_authority": payload.get("formal_parent_authority") == FORMAL_PARENT_AUTHORITY,
    }
    return {"valid": bool(all(checks.values())), "checks": checks, "target_sha256": _sha256_file(path)}


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    dev = sub.add_parser("development")
    dev.add_argument("--output-root", type=Path, required=True)
    dev.add_argument("--seeds", nargs="*", type=int, default=list(DEVELOPMENT_SEEDS))
    verify = sub.add_parser("verify-target")
    verify.add_argument("--target", type=Path, required=True)
    formal = sub.add_parser("formal")
    formal.add_argument("--target", type=Path, required=True)
    formal.add_argument("--output-root", type=Path, required=True)
    record = sub.add_parser("formal-record")
    record.add_argument("--target", type=Path, required=True)
    record.add_argument("--seed", type=int, required=True)
    record.add_argument("--output", type=Path, required=True)
    record.add_argument("--runtime-root", type=Path, required=True)
    assemble_cmd = sub.add_parser("assemble-formal")
    assemble_cmd.add_argument("--target", type=Path, required=True)
    assemble_cmd.add_argument("--record-dir", type=Path, required=True)
    assemble_cmd.add_argument("--output-root", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.command == "development":
        report = assemble(
            seeds=tuple(int(seed) for seed in args.seeds),
            output_root=args.output_root.resolve(),
            p=Parameters(episodes=DEVELOPMENT_EPISODES),
            formal=False,
        )
        print(json.dumps({"status": report["status"], "gate_counts": report["gate_counts"]}, sort_keys=True, indent=2))
        return
    if args.command == "verify-target":
        report = verify_target(args.target.resolve())
        print(json.dumps(report, sort_keys=True, indent=2))
        if not report["valid"]:
            raise SystemExit(2)
        return
    if args.command == "formal-record":
        record_payload = run_formal_record(
            seed=int(args.seed),
            output=args.output.resolve(),
            runtime_root=args.runtime_root.resolve(),
            target_path=args.target.resolve(),
        )
        print(json.dumps({"seed": record_payload["seed"], "gates": record_payload["gates"]}, sort_keys=True, indent=2))
        return
    if args.command == "assemble-formal":
        report = assemble_formal_records(
            record_dir=args.record_dir.resolve(),
            output_root=args.output_root.resolve(),
            target_path=args.target.resolve(),
        )
        print(json.dumps({"status": report["status"], "gate_counts": report["gate_counts"]}, sort_keys=True, indent=2))
        return
    target = json.loads(args.target.read_text(encoding="utf-8"))
    report = assemble(
        seeds=tuple(int(seed) for seed in target["seeds"]),
        output_root=args.output_root.resolve(),
        p=Parameters(episodes=FORMAL_EPISODES),
        formal=True,
    )
    print(json.dumps({"status": report["status"], "gate_counts": report["gate_counts"]}, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
