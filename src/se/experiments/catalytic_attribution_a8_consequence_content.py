"""CAT-A8 value-free bound-consequence content causal cut.

CAT-A7 qualified historical binding but deliberately did not interpret the A5
carrier.  A8 first makes the A5 information loss explicit: equal realized
TRANSFER and DEPOSIT can have identical absolute-displacement carriers despite
opposite objective relation-material deltas.  It then qualifies a minimally
richer physical content substrate whose second coordinate is the *signed
settled relation-material delta*.

The sign is direction, not valence.  The study does not read failure reason,
requester damage or evaluator conditioning identity to construct content, and
contained contest/no-source remain intentionally indistinguishable at zero
realized displacement.  A7 binding identity remains internal; no credit
sign/magnitude, policy/graph ingress or live write is authorized.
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
from ..runtime.subject_object_interaction import SubjectObjectInteractionFailure
from ..subject_vm import (
    SubjectVMEffectEligibilityHistoryOwner,
    SubjectVMInteractionAttributionBinder,
    SubjectVMInteractionEventReceptionOwner,
)
from ..subjects.object_interaction_consequence import (
    build_carrier_side_object_interaction_consequence_content,
    interaction_consequence_content_audit_payload,
)
from ..subjects.object_interaction_event import build_carrier_side_object_interaction_events
from ..subjects.object_interaction_intent import SubjectObjectIntentChoice
from .catalytic_attribution_a3_relation_association import _effect, _setup_contact
from .catalytic_attribution_a5_interaction_event_substrate import (
    Parameters as A5Parameters,
    _cfg as _a5_cfg,
    _force_action,
    _set_intent_choice,
)
from .subject_vm_short_paired_study import _sha256_file, _write_json

STAGE = "CAT-A8"
TARGET_SCHEMA = "se-catalytic-attribution-a8-consequence-content-target-v1"
RESULT_SCHEMA = "se-catalytic-attribution-a8-consequence-content-result-v1"
PARENT_A7_RESULT_SHA256 = "a99b65a3d7d1fb4fc52aef8a764afac10ddd08814300244d7513acfcdd82d486"
PARENT_A7_COMMIT_SHA = "67226c77ca14cdc29d7d10e9bc02bef6cce4830f"
CONTENT_SUBSTRATE_COMMIT_SHA = "4e657fc83e9d1aa9b8f2d9e1da5de2d774e06f37"
DEVELOPMENT_SEEDS = (8991, 8992)
DEVELOPMENT_TICK_OFFSETS = (9_908_991, 9_908_992)
SEEDS = tuple(
    int.from_bytes(hashlib.sha256(f"{PARENT_A7_RESULT_SHA256}|{STAGE}|seed|{i}".encode()).digest()[:4], "big")
    & 0x7FFFFFFF
    for i in range(8)
)
TICK_OFFSETS = tuple(
    1_000_000
    + int.from_bytes(hashlib.sha256(f"{PARENT_A7_RESULT_SHA256}|{STAGE}|tick|{i}".encode()).digest()[:4], "big")
    % 8_000_000
    for i in range(8)
)


@dataclass(frozen=True)
class Parameters:
    episodes: int = 12
    required_sources: int = 7
    minimum_supported_events: int = 6
    capacity_per_subject: int = 4
    max_age_ticks: int = 2
    reception_capacity_per_subject: int = 4
    reception_retention_ticks: int = 2
    transfer_amount_logit_bias: float = -4.0
    material_amount: float = 1.0
    equality_tolerance: float = 1.0e-8

    def validate(self) -> None:
        if (self.episodes, self.required_sources, self.minimum_supported_events) != (12, 7, 6):
            raise ValueError("CAT-A8 frozen panel/gate changed")
        if (self.capacity_per_subject, self.max_age_ticks) != (4, 2):
            raise ValueError("CAT-A8 frozen effect-history lifecycle changed")
        if (self.reception_capacity_per_subject, self.reception_retention_ticks) != (4, 2):
            raise ValueError("CAT-A8 frozen reception lifecycle changed")
        if self.transfer_amount_logit_bias != -4.0 or self.material_amount != 1.0:
            raise ValueError("CAT-A8 frozen material/intent setup changed")
        if self.equality_tolerance != 1.0e-8:
            raise ValueError("CAT-A8 frozen equality tolerance changed")


def _history_owner(p: Parameters) -> SubjectVMEffectEligibilityHistoryOwner:
    return SubjectVMEffectEligibilityHistoryOwner(
        capacity_per_subject=p.capacity_per_subject,
        max_age_ticks=p.max_age_ticks,
    )


def _settle(
    *,
    seed: int,
    tick: int,
    runtime_dir: Path,
    choice: SubjectObjectIntentChoice | None,
    contained: bool,
    source_material: bool,
    p: Parameters,
) -> dict[str, Any]:
    sim = Simulation(_a5_cfg(seed=seed, p=A5Parameters()), runtime_dir, backend="cpu")
    requester, responder, _ = map(int, np.flatnonzero(sim.entities.alive)[:3])
    sim.tick = int(tick)
    history = _history_owner(p)
    source_action = int(Action.REST if contained else Action.SIGNAL)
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
        store.material_state[0, :] = np.float32(p.material_amount)
    elif choice == SubjectObjectIntentChoice.DEPOSIT and source_material:
        sim.entities.resource_store[requester, :] = np.float32(p.material_amount)

    for row in range(3):
        _set_intent_choice(
            sim,
            row=row,
            choice=SubjectObjectIntentChoice.NONE,
            amount_bias=p.transfer_amount_logit_bias,
        )
        _force_action(sim, row=row, action=int(Action.MOVE_RESOURCE))
    if choice is not None:
        _set_intent_choice(
            sim,
            row=requester,
            choice=choice,
            amount_bias=p.transfer_amount_logit_bias,
        )
    interaction_tick = int(sim.tick)
    sim.step()
    intents = sim.last_subject_object_interaction_intents
    resolution = sim.last_subject_object_interaction_resolution
    if choice is None:
        if intents is not None and intents.size != 0:
            raise RuntimeError("CAT-A8 no-attempt cut emitted an unexpected OI1 intent")
        return {
            "interaction_tick": interaction_tick,
            "source_event_id": source_event,
            "event_size": 0,
            "signed_event_size": 0,
            "same_tick_reception_size": 0,
            "next_tick_reception_size": 0,
            "selected_candidate_event_id": 0,
            "legacy_carrier": [],
            "signed_carrier": [],
            "failure_reason": -1,
            "settled_amount": 0.0,
            "objective_relation_material_delta": 0.0,
            "evaluator_conditioning_event_id": 0,
            "direct_requester_integrity_damage": 0.0,
        }
    if intents is None or resolution is None or intents.size != 1:
        raise RuntimeError("CAT-A8 expected one ordinary OI1 intent/resolution")

    legacy = build_carrier_side_object_interaction_events(
        intents=intents,
        resolution=resolution,
        entities=sim.entities,
        origin="subject-intent-owner",
    )
    signed = build_carrier_side_object_interaction_consequence_content(
        intents=intents,
        resolution=resolution,
        entities=sim.entities,
        origin="subject-intent-owner",
    )
    staging = build_carrier_side_object_interaction_consequence_content(
        intents=intents,
        resolution=resolution,
        entities=sim.entities,
        origin="explicit-staging",
    )
    reception_owner = SubjectVMInteractionEventReceptionOwner(
        capacity_per_subject=p.reception_capacity_per_subject,
        retention_ticks=p.reception_retention_ticks,
    )
    if signed.size:
        reception_owner.enqueue(signed, settle_tick=interaction_tick)
    same_tick = reception_owner.advance(
        tick=interaction_tick,
        alive=sim.entities.alive,
        entity_ids=sim.entities.entity_id,
        subject_ids=sim.entities.primary_subject_id,
    )
    next_tick = reception_owner.advance(
        tick=interaction_tick + 1,
        alive=sim.entities.alive,
        entity_ids=sim.entities.entity_id,
        subject_ids=sim.entities.primary_subject_id,
    )
    binding = SubjectVMInteractionAttributionBinder().bind(
        reception=next_tick,
        effect_history_owner=history,
    )
    selected = int(binding.candidate_event_ids[0]) if binding.size else 0
    objective_delta = float(np.sum(np.asarray(resolution.object_material_delta[0], dtype=np.float64)))
    return {
        "interaction_tick": interaction_tick,
        "source_event_id": source_event,
        "event_size": int(legacy.size),
        "signed_event_size": int(signed.size),
        "staging_signed_event_size": int(staging.size),
        "same_tick_reception_size": int(same_tick.size),
        "next_tick_reception_size": int(next_tick.size),
        "selected_candidate_event_id": selected,
        "legacy_carrier": legacy.carrier_values.tolist(),
        "signed_carrier": next_tick.carrier_values.tolist(),
        "failure_reason": int(resolution.failure_reason[0]),
        "success": bool(resolution.success[0]),
        "settled_amount": float(resolution.settled_amount[0]),
        "objective_relation_material_delta": objective_delta,
        "evaluator_conditioning_event_id": int(resolution.conditioning_custody_event_id[0]),
        "direct_requester_integrity_damage": float(resolution.requester_integrity_damage[0]),
        "relation_id": int(intents.object_id[0]),
        "receiver_subject_id": 0 if signed.size == 0 else int(signed.receiver_subject_ids[0]),
        "content_audit": interaction_consequence_content_audit_payload(),
    }


def _source(
    *,
    source_index: int,
    seed: int,
    tick_offset: int,
    runtime_root: Path,
    p: Parameters,
) -> dict[str, Any]:
    pairs: list[dict[str, Any]] = []
    contained_rows: list[dict[str, Any]] = []
    no_source_rows: list[dict[str, Any]] = []
    no_attempt_rows: list[dict[str, Any]] = []
    for episode in range(p.episodes):
        pair_seed = int(seed + episode)
        pair_tick = int(tick_offset + episode * 64)
        transfer = _settle(
            seed=pair_seed,
            tick=pair_tick,
            runtime_dir=runtime_root / f"source_{source_index}" / "transfer" / str(episode),
            choice=SubjectObjectIntentChoice.TRANSFER,
            contained=False,
            source_material=True,
            p=p,
        )
        deposit = _settle(
            seed=pair_seed,
            tick=pair_tick,
            runtime_dir=runtime_root / f"source_{source_index}" / "deposit" / str(episode),
            choice=SubjectObjectIntentChoice.DEPOSIT,
            contained=False,
            source_material=True,
            p=p,
        )
        pairs.append({"episode": episode, "transfer": transfer, "deposit": deposit})
        contained_rows.append(
            _settle(
                seed=seed + 100_003 + episode,
                tick=tick_offset + (p.episodes + episode) * 64,
                runtime_dir=runtime_root / f"source_{source_index}" / "contained" / str(episode),
                choice=SubjectObjectIntentChoice.TRANSFER,
                contained=True,
                source_material=True,
                p=p,
            )
        )
        no_source_rows.append(
            _settle(
                seed=seed + 200_003 + episode,
                tick=tick_offset + (2 * p.episodes + episode) * 64,
                runtime_dir=runtime_root / f"source_{source_index}" / "no_source" / str(episode),
                choice=SubjectObjectIntentChoice.TRANSFER,
                contained=False,
                source_material=False,
                p=p,
            )
        )
        no_attempt_rows.append(
            _settle(
                seed=seed + 300_003 + episode,
                tick=tick_offset + (3 * p.episodes + episode) * 64,
                runtime_dir=runtime_root / f"source_{source_index}" / "no_attempt" / str(episode),
                choice=None,
                contained=False,
                source_material=False,
                p=p,
            )
        )

    successful_pairs = [
        pair for pair in pairs
        if pair["transfer"].get("success") and pair["deposit"].get("success")
        and pair["transfer"]["event_size"] == pair["deposit"]["event_size"] == 1
    ]
    contained = [
        row for row in contained_rows
        if row["failure_reason"] == int(SubjectObjectInteractionFailure.CONTESTED_ACCESS_LOST)
    ]
    no_source = [
        row for row in no_source_rows
        if row["failure_reason"] == int(SubjectObjectInteractionFailure.NO_SOURCE_MATERIAL)
    ]
    tol = float(p.equality_tolerance)

    def exactly_bound(row: dict[str, Any]) -> bool:
        return (
            row["next_tick_reception_size"] == 1
            and row["same_tick_reception_size"] == 0
            and row["selected_candidate_event_id"] == row["source_event_id"] != 0
            and row["staging_signed_event_size"] == 0
        )

    audit = interaction_consequence_content_audit_payload()
    gates = {
        "enough_paired_realized_transfer_and_deposit": len(successful_pairs) >= p.minimum_supported_events,
        "legacy_magnitude_carrier_collapses_opposite_physical_directions": (
            len(successful_pairs) >= p.minimum_supported_events
            and all(
                np.allclose(
                    np.asarray(pair["transfer"]["legacy_carrier"], dtype=np.float64),
                    np.asarray(pair["deposit"]["legacy_carrier"], dtype=np.float64),
                    rtol=0.0,
                    atol=tol,
                )
                and pair["transfer"]["objective_relation_material_delta"] < 0.0
                and pair["deposit"]["objective_relation_material_delta"] > 0.0
                for pair in successful_pairs
            )
        ),
        "signed_content_preserves_realized_physical_direction_without_valence": (
            len(successful_pairs) >= p.minimum_supported_events
            and all(
                pair["transfer"]["signed_carrier"][0][1] < 0.0
                and pair["deposit"]["signed_carrier"][0][1] > 0.0
                and abs(pair["transfer"]["signed_carrier"][0][1] - pair["transfer"]["objective_relation_material_delta"]) <= tol
                and abs(pair["deposit"]["signed_carrier"][0][1] - pair["deposit"]["objective_relation_material_delta"]) <= tol
                and abs(abs(pair["transfer"]["signed_carrier"][0][1]) - abs(pair["deposit"]["signed_carrier"][0][1])) <= tol
                for pair in successful_pairs
            )
        ),
        "signed_content_remains_exactly_bound_to_historical_effect": all(
            exactly_bound(row)
            for pair in successful_pairs
            for row in (pair["transfer"], pair["deposit"])
        ),
        "contained_contest_and_no_source_remain_zero_displacement_ambiguous": (
            len(contained) >= p.minimum_supported_events
            and len(no_source) >= p.minimum_supported_events
            and all(exactly_bound(row) and row["signed_carrier"] == [[1.0, 0.0]] for row in contained)
            and all(exactly_bound(row) and row["signed_carrier"] == [[1.0, 0.0]] for row in no_source)
            and all(row["direct_requester_integrity_damage"] > 0.0 for row in contained)
            and all(row["direct_requester_integrity_damage"] == 0.0 for row in no_source)
        ),
        "no_attempt_produces_no_content_event": all(
            row["event_size"] == row["signed_event_size"] == row["next_tick_reception_size"] == 0
            for row in no_attempt_rows
        ),
        "content_schema_excludes_privileged_semantic_credit_fields": (
            audit["signed_direction_is_value_semantics"] is False
            and audit["raw_material_channel_identity_carrier"] is False
            and audit["requester_identity_carrier"] is False
            and audit["requested_amount_carrier"] is False
            and audit["interaction_kind_or_failure_reason_carrier"] is False
            and audit["requester_integrity_damage_carrier"] is False
            and audit["conditioning_custody_event_identity_carrier"] is False
            and audit["canonical_action_identity_carrier"] is False
            and audit["reward_value_fitness_carrier"] is False
            and audit["subject_graph_consumer"] is False
            and audit["credit_magnitude_or_sign"] is False
            and audit["modulation_or_live_write"] is False
        ),
        "content_is_realized_delta_not_requested_kind_or_amount": audit["direction_source"] == "settled-object-material-delta-sum",
    }
    fingerprint = hashlib.sha256(
        json.dumps(
            [
                (
                    pair["episode"],
                    pair["transfer"]["settled_amount"],
                    pair["deposit"]["settled_amount"],
                    pair["transfer"]["failure_reason"],
                    pair["deposit"]["failure_reason"],
                )
                for pair in pairs
            ],
            separators=(",", ":"),
        ).encode()
    ).hexdigest()
    return {
        "source_index": int(source_index),
        "seed": int(seed),
        "tick_offset": int(tick_offset),
        "support": {
            "paired_realized": len(successful_pairs),
            "contained_contested": len(contained),
            "no_source": len(no_source),
        },
        "pairs": pairs,
        "contained_records": contained_rows,
        "no_source_records": no_source_rows,
        "no_attempt_records": no_attempt_rows,
        "event_fingerprint": fingerprint,
        "gates": gates,
        "source_qualified": bool(all(gates.values())),
    }



def audit_formal_result_validity(*, result_path: Path, target_path: Path) -> dict[str, Any]:
    """Audit CAT-A8 source independence without rerunning trajectories.

    The original runner fingerprinted the deliberately paired TRANSFER/DEPOSIT
    amount records. Those records are expected to be largely identical because
    the causal cut freezes equal realized magnitudes.  Independence must instead
    be checked on the already-recorded stochastic contained contested-access
    outcomes.  This function never changes target parameters, gates, or source
    trajectories.
    """
    result = json.loads(result_path.read_text(encoding="utf-8"))
    target = json.loads(target_path.read_text(encoding="utf-8"))
    if result.get("schema") != RESULT_SCHEMA or target.get("schema") != TARGET_SCHEMA:
        raise ValueError("CAT-A8 validity audit received wrong schema")
    if result.get("target_sha256") != _sha256_file(target_path):
        raise ValueError("CAT-A8 raw result does not match target")

    stochastic_fingerprints: list[str] = []
    source_rows: list[dict[str, Any]] = []
    for source in result.get("sources", []):
        trajectory = [
            (
                int(row["failure_reason"]),
                bool(row.get("success", False)),
                round(float(row["settled_amount"]), 15),
                round(float(row["direct_requester_integrity_damage"]), 15),
            )
            for row in source.get("contained_records", [])
        ]
        fingerprint = hashlib.sha256(
            json.dumps(trajectory, separators=(",", ":")).encode()
        ).hexdigest()
        stochastic_fingerprints.append(fingerprint)
        source_rows.append(
            {
                "source_index": int(source["source_index"]),
                "seed": int(source["seed"]),
                "tick_offset": int(source["tick_offset"]),
                "contained_stochastic_outcome_fingerprint": fingerprint,
                "contained_support": int(source["support"]["contained_contested"]),
            }
        )

    gate_counts = {str(k): int(v) for k, v in result.get("gate_counts", {}).items()}
    required = int(result.get("required_sources", 0))
    all_registered_gates_pass = bool(gate_counts) and all(v >= required for v in gate_counts.values())
    seeds = [int(row["seed"]) for row in source_rows]
    tick_offsets = [int(row["tick_offset"]) for row in source_rows]
    corrected_independence = (
        len(source_rows) == len(set(stochastic_fingerprints))
        and len(seeds) == len(set(seeds))
        and len(tick_offsets) == len(set(tick_offsets))
    )
    corrected_qualified = (
        int(result.get("qualified_sources", 0)) >= required
        and all_registered_gates_pass
        and corrected_independence
    )
    return {
        "schema": "se-catalytic-attribution-a8-validity-audit-v1",
        "stage": STAGE,
        "raw_result_sha256": _sha256_file(result_path),
        "target_sha256": _sha256_file(target_path),
        "trajectory_rerun": False,
        "frozen_target_changed": False,
        "raw_runner_status": result.get("status"),
        "raw_runner_qualified": bool(result.get("qualified", False)),
        "raw_pair_fingerprint_unique": bool(result.get("event_fingerprints_unique", False)),
        "bug_class": "source-independence-fingerprint-bound-to-deliberately-deterministic-paired-cut",
        "unregistered_extra_gate_detected": "event_fingerprints_unique" not in target,
        "registered_gate_counts": gate_counts,
        "all_registered_gates_pass": all_registered_gates_pass,
        "stochastic_contained_fingerprints_unique": len(source_rows) == len(set(stochastic_fingerprints)),
        "formal_seeds_unique": len(seeds) == len(set(seeds)),
        "formal_tick_offsets_unique": len(tick_offsets) == len(set(tick_offsets)),
        "corrected_source_independence": corrected_independence,
        "corrected_qualified": corrected_qualified,
        "sources": source_rows,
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
        raise ValueError("CAT-A8 max_workers outside source count")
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
    audit = interaction_consequence_content_audit_payload()
    checks = {
        "schema": payload.get("schema") == TARGET_SCHEMA,
        "stage": payload.get("stage") == STAGE,
        "status": payload.get("status") == "PREREGISTERED-VALUE-FREE-SIGNED-RELATION-CONSEQUENCE-CONTENT",
        "parent_result": payload.get("parent_a7_result_sha256") == PARENT_A7_RESULT_SHA256,
        "parent_commit": payload.get("parent_a7_commit_sha") == PARENT_A7_COMMIT_SHA,
        "substrate_commit": payload.get("content_substrate_commit_sha") == CONTENT_SUBSTRATE_COMMIT_SHA,
        "seeds": tuple(payload.get("seeds", ())) == SEEDS,
        "tick_offsets": tuple(payload.get("tick_offsets", ())) == TICK_OFFSETS,
        "development_seeds": tuple(payload.get("development_seeds_excluded", ())) == DEVELOPMENT_SEEDS,
        "development_ticks": tuple(payload.get("development_tick_offsets_excluded", ())) == DEVELOPMENT_TICK_OFFSETS,
        "parameters": payload.get("parameters") == asdict(p),
        "carrier": payload.get("carrier_coordinates") == audit["carrier_coordinates"],
        "direction_source": payload.get("direction_source") == audit["direction_source"],
        "direction_not_value": payload.get("signed_direction_is_value_semantics") is False,
        "zero_ambiguity": payload.get("contained_and_no_source_zero_displacement_remain_ambiguous") is True,
        "no_kind": payload.get("interaction_kind_or_failure_reason_carrier") is False,
        "no_damage": payload.get("requester_integrity_damage_carrier") is False,
        "no_oracle": payload.get("conditioning_event_identity_carrier") is False,
        "no_action": payload.get("canonical_action_identity_carrier") is False,
        "no_reward": payload.get("reward_value_fitness_carrier") is False,
        "no_graph": payload.get("subject_graph_consumer") is False,
        "no_credit": payload.get("credit_magnitude_or_sign_qualified") is False,
        "no_live_write": payload.get("modulation_or_live_write_authorized") is False,
    }
    return {"valid": bool(all(checks.values())), "checks": checks, "target_sha256": _sha256_file(path)}


def run(*, target_path: Path, output: Path, max_workers: int = 1) -> dict[str, Any]:
    p = Parameters(); p.validate()
    verified = verify_target(target_path)
    if not verified["valid"]:
        raise ValueError(f"CAT-A8 target invalid: {verified}")
    sources = _run_sources(runtime_root=output.parent / f"{output.stem}_runtime", p=p, max_workers=max_workers)
    gate_names = tuple(sources[0]["gates"])
    counts = {name: sum(bool(source["gates"][name]) for source in sources) for name in gate_names}
    qualified_sources = sum(bool(source["source_qualified"]) for source in sources)
    fingerprints_unique = len({source["event_fingerprint"] for source in sources}) == len(sources)
    qualified = qualified_sources >= p.required_sources and fingerprints_unique
    result = {
        "schema": RESULT_SCHEMA,
        "stage": STAGE,
        "status": "QUALIFIED-VALUE-FREE-SIGNED-RELATION-CONSEQUENCE-CONTENT" if qualified else "NOT-QUALIFIED-VALUE-FREE-SIGNED-RELATION-CONSEQUENCE-CONTENT",
        "qualified": qualified,
        "qualified_sources": qualified_sources,
        "required_sources": p.required_sources,
        "gate_counts": counts,
        "event_fingerprints_unique": fingerprints_unique,
        "source_count": len(sources),
        "target_sha256": verified["target_sha256"],
        "parameters": asdict(p),
        "content_audit": interaction_consequence_content_audit_payload(),
        "sources": sources,
        "interpretation_boundary": (
            "CAT-A8 may qualify only a value-free signed realized relation-material displacement content coordinate after already-qualified reception/binding. "
            "The sign is physical direction, not credit valence; zero displacement intentionally does not distinguish contained contest from no-source. "
            "Requester damage/failure/evaluator identity/Action correctness/reward/value/fitness remain absent, and graph ingress or credit sign/magnitude is not authorized."
        ),
        "next_if_qualified": (
            "Only after CAT-A8 qualification may a separate study ask how a bound physical consequence vector can participate in a value-free credit association. "
            "That study must not hard-code that positive or negative material direction is beneficial, and must retain no-source/contained ambiguity unless ordinary additional evidence resolves it."
        ),
        "execution": {"max_workers": int(max_workers), "scientific_target_identity_input": False},
    }
    _write_json(output, result)
    return result


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="CAT-A8 signed relation-local consequence content audit")
    sub = parser.add_subparsers(dest="command", required=True)
    verify = sub.add_parser("verify-target"); verify.add_argument("--target", type=Path, required=True)
    execute = sub.add_parser("run"); execute.add_argument("--target", type=Path, required=True); execute.add_argument("--output", type=Path, required=True); execute.add_argument("--max-workers", type=int, default=1)
    audit = sub.add_parser("audit-validity"); audit.add_argument("--target", type=Path, required=True); audit.add_argument("--result", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.command == "verify-target":
        print(json.dumps(verify_target(args.target), ensure_ascii=False, indent=2))
    elif args.command == "audit-validity":
        print(json.dumps(audit_formal_result_validity(result_path=args.result, target_path=args.target), ensure_ascii=False, indent=2))
    else:
        print(json.dumps(run(target_path=args.target, output=args.output, max_workers=args.max_workers), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
