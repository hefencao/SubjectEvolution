"""CAT-A4 causal-source ordinary consequence-surface audit.

CAT-A3 can non-oracularly associate a delayed OI1 consequence with the bounded
OA1 effect candidate that established the current relation.  CAT-A4 asks the next, deliberately separate question: does the causal source
Subject already receive a relation-bound/direct ordinary carrier that can
distinguish that consequence from a paired no-attempt control?  A generic
legacy partner-energy carrier is audited separately for causal specificity.

The study does not create a new ingress.  It compares existing source-owned
entity state, InformationObservation/ENV-D sensory carriers, and the existing
one-step FB-I1 carrier one observation tick after a real contested requester
consequence.  Evaluator provenance is used only to establish that the paired
world really contains the qualified A3 causal chain.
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
from ..subjects.object_interaction_intent import SubjectObjectIntentChoice
from ..runtime.subject_object_interaction import SubjectObjectInteractionFailure
from .catalytic_attribution_a3_relation_association import (
    Parameters as A3Parameters,
    SubjectVMEffectEligibilityOwner,
    _cfg as _a3_cfg,
    _effect,
    _force_action,
    _set_intent_choice,
    _setup_contact,
)
from .subject_vm_short_paired_study import _sha256_file, _write_json

STAGE = "CAT-A4"
TARGET_SCHEMA = "se-catalytic-attribution-a4-source-consequence-specificity-target-v1"
RESULT_SCHEMA = "se-catalytic-attribution-a4-source-consequence-specificity-result-v1"
PARENT_A3_RESULT_SHA256 = "9db62d3b14bb4d214bb72bb32d7d47744a1e81064c70986d4bd48aac7e0ccb8e"
PARENT_A3_COMMIT_SHA = "b1ac82c459cae2d2f82612542887d9e8a251a175"
DEVELOPMENT_SEEDS = (4991, 4992, 4993)
SEEDS = tuple(
    int.from_bytes(hashlib.sha256(f"{PARENT_A3_RESULT_SHA256}|{STAGE}|seed|{i}".encode()).digest()[:4], "big")
    & 0x7FFFFFFF
    for i in range(8)
)
TICK_OFFSETS = tuple(
    1_000_000
    + int.from_bytes(hashlib.sha256(f"{PARENT_A3_RESULT_SHA256}|{STAGE}|tick|{i}".encode()).digest()[:4], "big")
    % 8_000_000
    for i in range(8)
)


@dataclass(frozen=True)
class Parameters:
    episodes: int = 12
    required_sources: int = 7
    minimum_supported_consequences: int = 6
    expected_requester_integrity_damage: float = 0.03
    damage_tolerance: float = 5.0e-6
    observation_delay_ticks: int = 1
    unrelated_partner_energy_perturbation: float = 0.2

    def validate(self) -> None:
        if (self.episodes, self.required_sources, self.minimum_supported_consequences) != (12, 7, 6):
            raise ValueError("CAT-A4 frozen panel size/gate changed")
        if self.expected_requester_integrity_damage != 0.03 or self.damage_tolerance != 5.0e-6:
            raise ValueError("CAT-A4 frozen requester consequence audit changed")
        if self.observation_delay_ticks != 1:
            raise ValueError("CAT-A4 frozen observation delay changed")
        if self.unrelated_partner_energy_perturbation != 0.2:
            raise ValueError("CAT-A4 frozen unrelated-partner perturbation changed")


def _cfg(*, seed: int, p: Parameters):
    return _a3_cfg(seed=seed, p=A3Parameters())


def _geometry_only(sim, *, requester: int, responder: int, object_index: int) -> None:
    store = sim.environment.object_store
    sim.entities.x[:] = np.float32(5.0)
    sim.entities.y[:] = np.float32(5.0)
    sim.entities.x[[requester, responder]] = np.float32(40.0)
    sim.entities.y[[requester, responder]] = np.float32(40.0)
    store.x[:] = np.float32(6.0)
    store.y[:] = np.float32(6.0)
    store.x[object_index] = np.float32(40.0)
    store.y[object_index] = np.float32(40.0)


def _prepare_tick(sim, *, requester: int, responder: int, object_index: int, transfer: bool, reset_physiology: bool) -> None:
    if reset_physiology:
        _setup_contact(sim, requester=requester, carrier=responder, object_index=object_index)
    else:
        _geometry_only(sim, requester=requester, responder=responder, object_index=object_index)
    for row in range(3):
        _set_intent_choice(sim, row=row, choice=SubjectObjectIntentChoice.NONE, amount_bias=-4.0)
        _force_action(sim, row=row, action=int(Action.MOVE_RESOURCE))
    if transfer:
        _set_intent_choice(sim, row=requester, choice=SubjectObjectIntentChoice.TRANSFER, amount_bias=-4.0)


def _array_row_equal(a: Any, b: Any, row: int) -> bool:
    if a is None or b is None:
        return a is None and b is None
    aa = np.asarray(a)
    bb = np.asarray(b)
    if aa.shape != bb.shape:
        return False
    if aa.ndim and aa.shape[0] == 3:
        aa = aa[row]
        bb = bb[row]
    return bool(np.array_equal(aa, bb))


def _information_surface_equal(contested, control, *, source_row: int) -> tuple[bool, dict[str, bool]]:
    a = contested.last_information
    b = control.last_information
    if a is None or b is None:
        return False, {"information_present": False}
    fields = (
        "signals",
        "signal_mask",
        "signal_age",
        "messages",
        "message_mask",
        "message_age",
        "message_confidence",
        "message_source_id",
        "message_corruption",
        "partner_energy",
        "partner_group_match",
        "partner_mask",
        "uncertainty",
        "subject_vm_signals",
    )
    checks = {name: _array_row_equal(getattr(a, name), getattr(b, name), source_row) for name in fields}
    ra = a.received_signal_events
    rb = b.received_signal_events
    checks["received_signal_event_count"] = (
        (ra is None and rb is None)
        or (ra is not None and rb is not None and int(ra.size) == int(rb.size) == 0)
    )
    ea = a.environment_observation
    eb = b.environment_observation
    if ea is None or eb is None:
        checks["environment_observation_present"] = ea is eb
    else:
        for name in ea.__dataclass_fields__:
            av = getattr(ea, name)
            bv = getattr(eb, name)
            if isinstance(av, str) or isinstance(bv, str):
                checks[f"env:{name}"] = av == bv
            else:
                checks[f"env:{name}"] = _array_row_equal(av, bv, source_row)
    return bool(all(checks.values())), checks


def _source_state_surface_equal(contested, control, *, source_row: int) -> tuple[bool, dict[str, bool]]:
    checks: dict[str, bool] = {}
    for name in ("energy", "integrity", "fertility", "memory", "resource_store"):
        checks[f"entity:{name}"] = bool(
            np.array_equal(np.asarray(getattr(contested.entities, name))[source_row], np.asarray(getattr(control.entities, name))[source_row])
        )
    sa = contested.subject_vm.storage
    sb = control.subject_vm.storage
    for name in ("feedback_valid", "feedback_event_id", "feedback_event_tick", "feedback_action_id", "feedback_fact"):
        checks[f"fb:{name}"] = bool(
            np.array_equal(np.asarray(getattr(sa, name))[source_row], np.asarray(getattr(sb, name))[source_row])
        )
    return bool(all(checks.values())), checks


def _episode(*, seed: int, tick: int, runtime_dir: Path, p: Parameters) -> dict[str, Any]:
    from ..runtime.sim import Simulation

    base = Simulation(_cfg(seed=seed, p=p), runtime_dir / "base", backend="cpu")
    requester, responder, _ = map(int, np.flatnonzero(base.entities.alive)[:3])
    base.tick = int(tick)
    owner = SubjectVMEffectEligibilityOwner(capacity_per_subject=4, max_age_ticks=2)
    source_event = _effect(base, owner, requester=requester, actor=responder, object_index=0)
    store = base.environment.object_store
    object_id = int(store.object_id[0])
    responder_subject = int(base.entities.primary_subject_id[responder])
    candidate = owner.candidate_for_relation(
        subject_id=responder_subject,
        tick=int(base.tick),
        relation_kind=1,
        relation_id=object_id,
    )
    if candidate is None or int(candidate.event_id) != int(source_event):
        raise RuntimeError("CAT-A4 source effect candidate missing before paired cut")

    contested = base.clone(runtime_dir / "contested")
    control = base.clone(runtime_dir / "no_attempt")
    unrelated = base.clone(runtime_dir / "unrelated_partner_energy")
    _prepare_tick(contested, requester=requester, responder=responder, object_index=0, transfer=True, reset_physiology=True)
    _prepare_tick(control, requester=requester, responder=responder, object_index=0, transfer=False, reset_physiology=True)
    _prepare_tick(unrelated, requester=requester, responder=responder, object_index=0, transfer=False, reset_physiology=True)
    contested.step()
    control.step()
    unrelated.step()

    resolution = contested.last_subject_object_interaction_resolution
    if resolution is None or resolution.intent_id.size != 1:
        raise RuntimeError("CAT-A4 contested branch requires one ordinary OI1 resolution")
    failure = int(resolution.failure_reason[0])
    direct_damage = float(resolution.requester_integrity_damage[0])
    evaluator_event = int(resolution.conditioning_custody_event_id[0])
    requester_integrity_delta = float(contested.entities.integrity[requester] - control.entities.integrity[requester])

    # The next ordinary observation tick must preserve the physical consequence;
    # only geometry/intent/action setup is paired.  Do not reset physiology.
    # A separate no-interaction branch receives a generic partner-energy
    # perturbation after the consequence tick.  It is intentionally unrelated
    # to the custody relation and proves that legacy partner_energy is not a
    # relation-specific consequence carrier.
    unrelated.entities.energy[requester] = np.float32(max(float(unrelated.entities.energy[requester]) - p.unrelated_partner_energy_perturbation, 0.0))
    _prepare_tick(contested, requester=requester, responder=responder, object_index=0, transfer=False, reset_physiology=False)
    _prepare_tick(control, requester=requester, responder=responder, object_index=0, transfer=False, reset_physiology=False)
    _prepare_tick(unrelated, requester=requester, responder=responder, object_index=0, transfer=False, reset_physiology=False)
    contested.step()
    control.step()
    unrelated.step()
    requester_integrity_delta_after_observation = float(
        contested.entities.integrity[requester] - control.entities.integrity[requester]
    )
    info_equal, info_checks = _information_surface_equal(contested, control, source_row=responder)
    state_equal, state_checks = _source_state_surface_equal(contested, control, source_row=responder)
    unrelated_info_equal, unrelated_info_checks = _information_surface_equal(unrelated, control, source_row=responder)
    direct_checks = {k:v for k,v in info_checks.items() if k != "partner_energy"}
    unrelated_direct_checks = {k:v for k,v in unrelated_info_checks.items() if k != "partner_energy"}
    contested_partner_energy_equal = bool(info_checks.get("partner_energy", False))
    unrelated_partner_energy_equal = bool(unrelated_info_checks.get("partner_energy", False))

    return {
        "failure_reason": failure,
        "source_event_id": int(source_event),
        "evaluator_conditioning_event_id": evaluator_event,
        "direct_requester_integrity_damage": direct_damage,
        "requester_integrity_delta_contested_minus_control": requester_integrity_delta,
        "requester_integrity_delta_after_source_observation": requester_integrity_delta_after_observation,
        "source_information_surface_equal": info_equal,
        "source_direct_information_surface_equal_excluding_partner_energy": bool(all(direct_checks.values())),
        "source_state_and_feedback_surface_equal": state_equal,
        "source_information_checks": info_checks,
        "source_state_checks": state_checks,
        "contested_partner_energy_differs": not contested_partner_energy_equal,
        "unrelated_partner_energy_differs": not unrelated_partner_energy_equal,
        "unrelated_direct_information_surface_equal_excluding_partner_energy": bool(all(unrelated_direct_checks.values())),
        "control_has_oi1_resolution": control.last_subject_object_interaction_resolution is not None,
        "unrelated_has_oi1_resolution": unrelated.last_subject_object_interaction_resolution is not None,
    }


def _source(*, source_index: int, seed: int, tick_offset: int, runtime_root: Path, p: Parameters) -> dict[str, Any]:
    records = [
        _episode(
            seed=seed + episode,
            tick=tick_offset + episode * 8,
            runtime_dir=runtime_root / f"source_{source_index}" / f"episode_{episode}",
            p=p,
        )
        for episode in range(p.episodes)
    ]
    support = [
        r for r in records
        if r["failure_reason"] == int(SubjectObjectInteractionFailure.CONTESTED_ACCESS_LOST)
    ]
    tol = float(p.damage_tolerance)
    expected = float(p.expected_requester_integrity_damage)
    gates = {
        "enough_real_contested_consequences": len(support) >= p.minimum_supported_consequences,
        "objective_ancestry_still_exact": len(support) >= p.minimum_supported_consequences
        and all(r["source_event_id"] == r["evaluator_conditioning_event_id"] != 0 for r in support),
        "requester_consequence_is_real_and_persists": len(support) >= p.minimum_supported_consequences
        and all(
            abs(r["direct_requester_integrity_damage"] - expected) <= tol
            and abs(r["requester_integrity_delta_contested_minus_control"] + expected) <= tol
            and abs(r["requester_integrity_delta_after_source_observation"] + expected) <= tol
            for r in support
        ),
        "causal_source_direct_surface_equal_except_legacy_partner_energy": len(support) >= p.minimum_supported_consequences
        and all(r["source_direct_information_surface_equal_excluding_partner_energy"] for r in support)
        and all(r["source_state_and_feedback_surface_equal"] for r in support),
        "legacy_partner_energy_has_unrelated_nointeraction_counterexample": (
            any(r["unrelated_partner_energy_differs"] for r in records)
            and all(r["unrelated_direct_information_surface_equal_excluding_partner_energy"] for r in records)
            and all(not r["unrelated_has_oi1_resolution"] for r in records)
        ),
        "paired_control_has_no_interaction_resolution": all(not r["control_has_oi1_resolution"] for r in records),
    }
    return {
        "source_index": source_index,
        "seed": seed,
        "tick_offset": tick_offset,
        "support": len(support),
        "records": records,
        "gates": gates,
        "source_qualified": bool(all(gates.values())),
    }


def _worker(job):
    i, seed, offset, root, params = job
    return _source(
        source_index=i,
        seed=seed,
        tick_offset=offset,
        runtime_root=Path(root),
        p=Parameters(**params),
    )


def _run_sources(*, runtime_root: Path, p: Parameters, max_workers: int) -> list[dict[str, Any]]:
    if not 1 <= max_workers <= len(SEEDS):
        raise ValueError("CAT-A4 max_workers outside source count")
    jobs = [(i, seed, TICK_OFFSETS[i], str(runtime_root), asdict(p)) for i, seed in enumerate(SEEDS)]
    if max_workers == 1:
        rows = [_worker(job) for job in jobs]
    else:
        with ProcessPoolExecutor(max_workers=max_workers) as pool:
            rows = list(pool.map(_worker, jobs))
    return sorted(rows, key=lambda row: row["source_index"])


def verify_target(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    p = Parameters()
    p.validate()
    checks = {
        "schema": payload.get("schema") == TARGET_SCHEMA,
        "stage": payload.get("stage") == STAGE,
        "status": payload.get("status") == "PREREGISTERED-CAUSAL-SOURCE-CONSEQUENCE-SPECIFICITY-AUDIT",
        "parent_result": payload.get("parent_a3_result_sha256") == PARENT_A3_RESULT_SHA256,
        "parent_commit": payload.get("parent_a3_commit_sha") == PARENT_A3_COMMIT_SHA,
        "seeds": tuple(payload.get("seeds", ())) == SEEDS,
        "tick_offsets": tuple(payload.get("tick_offsets", ())) == TICK_OFFSETS,
        "development": tuple(payload.get("development_seeds_excluded", ())) == DEVELOPMENT_SEEDS,
        "parameters": payload.get("parameters") == asdict(p),
        "no_new_ingress": payload.get("new_consequence_ingress_enabled") is False,
        "evaluator_only": payload.get("conditioning_event_identity_subject_input") is False,
        "no_live_write": payload.get("live_write_authorized") is False,
    }
    return {"valid": bool(all(checks.values())), "checks": checks, "target_sha256": _sha256_file(path)}


def run(*, target_path: Path, output: Path, max_workers: int = 1) -> dict[str, Any]:
    p = Parameters()
    p.validate()
    verified = verify_target(target_path)
    if not verified["valid"]:
        raise ValueError(f"CAT-A4 target invalid: {verified}")
    sources = _run_sources(runtime_root=output.parent / f"{output.stem}_runtime", p=p, max_workers=max_workers)
    gate_names = tuple(sources[0]["gates"])
    counts = {name: sum(bool(s["gates"][name]) for s in sources) for name in gate_names}
    qualified_sources = sum(bool(s["source_qualified"]) for s in sources)
    qualified = qualified_sources >= p.required_sources
    result = {
        "schema": RESULT_SCHEMA,
        "stage": STAGE,
        "status": "QUALIFIED-CAUSAL-SOURCE-CONSEQUENCE-SPECIFICITY-GAP" if qualified else "NOT-QUALIFIED-CAUSAL-SOURCE-CONSEQUENCE-SPECIFICITY-GAP",
        "qualified": qualified,
        "qualified_sources": qualified_sources,
        "required_sources": p.required_sources,
        "gate_counts": counts,
        "source_count": len(sources),
        "target_sha256": verified["target_sha256"],
        "parameters": asdict(p),
        "sources": sources,
        "interpretation_boundary": "Passing qualifies a negative attribution boundary: after an A3-qualified causal interaction, no current relation-bound/direct causal-source entity/ENV-D/signal/message/FB-I1 surface distinguishes the consequence from a paired no-attempt control. Legacy partner_energy may change indirectly, but an unrelated no-interaction energy perturbation changes the same carrier, so it is not a relation-specific credit signal. It does not authorize adding any particular consequence channel.",
        "next_if_qualified": "Design a low-semantic interaction consequence event substrate whose physical reception/contents are independently justified, excludes evaluator causal identity, and is tested before any credit magnitude/modulation/live-write.",
        "execution": {"max_workers": int(max_workers), "scientific_target_identity_input": False},
    }
    _write_json(output, result)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description="CAT-A4 causal-source consequence-specificity audit")
    sub = parser.add_subparsers(dest="command", required=True)
    v = sub.add_parser("verify-target")
    v.add_argument("--target", type=Path, required=True)
    r = sub.add_parser("run")
    r.add_argument("--target", type=Path, required=True)
    r.add_argument("--output", type=Path, required=True)
    r.add_argument("--max-workers", type=int, default=1)
    args = parser.parse_args(argv)
    if args.command == "verify-target":
        print(json.dumps(verify_target(args.target), ensure_ascii=False, indent=2))
    else:
        print(json.dumps(run(target_path=args.target, output=args.output, max_workers=args.max_workers), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
