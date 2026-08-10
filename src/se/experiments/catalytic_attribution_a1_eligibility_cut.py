"""CAT-A1 temporal-eligibility overlap and causal-cut audit.

CAT-A0 established exact observer-side OA1->OI1 causal provenance and showed
that the current FB-I1 fact window omits the later requester consequence.  A
natural next hypothesis is that the source feedback can still activate local
eligibility at the start of the consequence tick, providing a temporal bridge.

CAT-A1 tests that hypothesis without writing any graph parameter.  It compares
an endogenous arm where the prior canonical Action really establishes the
contained custody state with a pre-contained/no-op causal-cut arm where the
same prior Action/FB event occurs but does not establish the state.  Objective
provenance is evaluator ground truth only and is never a Subject/graph input.
If temporal eligibility lights up in both arms, it is a viable carrier but is
not a causal attribution owner.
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

from ..subject_vm import (
    LOCAL_ELIGIBILITY_FLAG,
    OP_LINEAR,
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_STAGE3B_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMEligibilityConfig,
    SubjectVMTraceConfig,
    validate_subject_vm_config,
)
from ..subjects.object_interaction_intent import SubjectObjectIntentChoice
from ..runtime.subject_object_interaction import SubjectObjectInteractionFailure
from .catalytic_attribution_a0 import (
    Parameters as A0Parameters,
    _force_actions,
    _formal_cfg as _a0_formal_cfg,
    _reset_observable_setup,
    _set_intent_choice,
)
from .subject_vm_short_paired_study import _sha256_file, _write_json

STAGE = "CAT-A1"
TARGET_SCHEMA = "se-catalytic-attribution-a1-eligibility-cut-target-v1"
RESULT_SCHEMA = "se-catalytic-attribution-a1-eligibility-cut-result-v1"
PARENT_A0_RESULT_SHA256 = "41d119625b7a9c3a8abe337a28155e8032b56c666a1b4394e14609a005eb5577"
PARENT_A0_COMMIT_SHA = "794e22d41ba7be8d2781703cc9679d859d84d8d3"
DEVELOPMENT_SEEDS = (1991, 1992)
SEEDS = tuple(
    int.from_bytes(hashlib.sha256(f"{PARENT_A0_RESULT_SHA256}|{STAGE}|seed|{i}".encode()).digest()[:4], "big")
    & 0x7FFFFFFF
    for i in range(8)
)
TICK_OFFSETS = tuple(
    1_000_000 + int.from_bytes(
        hashlib.sha256(f"{PARENT_A0_RESULT_SHA256}|{STAGE}|tick|{i}".encode()).digest()[:4], "big"
    ) % 8_000_000
    for i in range(8)
)
ARMS = ("endogenous-established", "precontained-noop-cut")


@dataclass(frozen=True)
class Parameters:
    episodes: int = 16
    required_sources: int = 7
    minimum_supported_consequences: int = 8
    eligibility_decay: float = 0.5
    eligibility_clip: float = 2.0
    eligibility_max_age_ticks: int = 2
    feedback_action_coordinate: int = 0
    eligibility_gate: float = 1.0
    eligibility_floor: float = 0.5

    def validate(self) -> None:
        if (self.episodes, self.required_sources, self.minimum_supported_consequences) != (16, 7, 8):
            raise ValueError("CAT-A1 frozen support/gate changed")
        if (self.eligibility_decay, self.eligibility_clip, self.eligibility_max_age_ticks) != (0.5, 2.0, 2):
            raise ValueError("CAT-A1 frozen eligibility lifecycle changed")
        if (self.feedback_action_coordinate, self.eligibility_gate, self.eligibility_floor) != (0, 1.0, 0.5):
            raise ValueError("CAT-A1 frozen feedback/eligibility readout changed")


def _formal_cfg(*, seed: int, p: Parameters):
    base = _a0_formal_cfg(seed=seed, p=A0Parameters())
    subject_vm = replace(
        base.subject_vm,
        schema=SUBJECT_VM_STAGE3B_SCHEMA,
        trace=SubjectVMTraceConfig(
            schema=SUBJECT_VM_TRACE_SCHEMA,
            event_schema=SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
            token_width=4,
            token_clip=8.0,
            capacity_per_subject=4,
            retention_ticks=8,
        ),
        eligibility=SubjectVMEligibilityConfig(
            schema=SUBJECT_VM_ELIGIBILITY_SCHEMA,
            decay=p.eligibility_decay,
            clip=p.eligibility_clip,
            max_age_ticks=p.eligibility_max_age_ticks,
        ),
    )
    validate_subject_vm_config(subject_vm)
    return replace(base, subject_vm=subject_vm)


def _prime_feedback_eligibility(sim, *, responder: int, p: Parameters) -> None:
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("CAT-A1 requires Subject VM storage")
    storage.node_expressed[responder, 0] = True
    storage.node_operator_id[responder, 0] = OP_LINEAR
    storage.node_activation_phase[responder, 0] = 0
    storage.node_feedback_port[responder, 0] = np.int16(p.feedback_action_coordinate)
    storage.node_feedback_gate[responder, 0] = np.float32(1.0)
    storage.node_output_port[responder, 0] = np.int16(-1)
    storage.node_output_gate[responder, 0] = np.float32(0.0)
    storage.node_plasticity_flags[responder, 0] = np.uint16(LOCAL_ELIGIBILITY_FLAG)
    storage.node_eligibility_gate[responder, 0] = np.float32(p.eligibility_gate)
    storage.validate_internal()


def _arm(*, seed: int, tick_offset: int, arm: str, runtime_dir: Path, p: Parameters) -> dict[str, Any]:
    sim = __import__("se.runtime.sim", fromlist=["Simulation"]).Simulation(
        _formal_cfg(seed=seed, p=p), runtime_dir, backend="cpu"
    )
    requester, responder = map(int, np.flatnonzero(sim.entities.alive)[:2])
    _force_actions(sim, requester=requester, responder=responder)
    _prime_feedback_eligibility(sim, responder=responder, p=p)
    store = sim.environment.object_store
    oid = int(store.object_id[0])
    sim.tick = int(tick_offset)
    records: list[dict[str, Any]] = []

    for episode in range(p.episodes):
        if int(store.carrier_entity_id[0]) != 0:
            sim.environment.object_custody_system.stage_release(store, object_id=oid)
        _reset_observable_setup(sim, requester=requester, responder=responder, object_index=0)
        storage = sim.subject_vm.storage
        assert storage is not None
        storage.node_eligibility_value[responder, 0] = np.float32(0.0)
        storage.node_eligibility_age[responder, 0] = np.uint16(0)
        if arm == "precontained-noop-cut":
            sim.environment.object_custody_system.stage_attach(
                store,
                object_id=oid,
                carrier_entity_id=int(sim.entities.entity_id[responder]),
                contained=True,
            )
        _set_intent_choice(sim, row=requester, choice=SubjectObjectIntentChoice.NONE, amount_bias=-4.0)
        _set_intent_choice(sim, row=responder, choice=SubjectObjectIntentChoice.NONE, amount_bias=-4.0)
        response_tick = int(sim.tick)
        sim.step()
        source_feedback_event = int(storage.feedback_event_id[responder])
        source_feedback_tick = int(storage.feedback_event_tick[responder])
        source_provenance_event = int(store.custody_source_event_id[0])
        eligibility_after_source = float(storage.node_eligibility_value[responder, 0])

        _reset_observable_setup(sim, requester=requester, responder=responder, object_index=0)
        _set_intent_choice(sim, row=requester, choice=SubjectObjectIntentChoice.TRANSFER, amount_bias=-4.0)
        _set_intent_choice(sim, row=responder, choice=SubjectObjectIntentChoice.NONE, amount_bias=-4.0)
        feedback_event_before_consequence = int(storage.feedback_event_id[responder])
        consequence_tick = int(sim.tick)
        sim.step()
        resolution = sim.last_subject_object_interaction_resolution
        if resolution is None:
            raise RuntimeError("CAT-A1 requires ordinary OI1 resolution")
        reason = int(resolution.failure_reason[0])
        conditioning = int(resolution.conditioning_custody_event_id[0])
        records.append({
            "episode": episode,
            "response_tick": response_tick,
            "consequence_tick": consequence_tick,
            "source_feedback_event_id": source_feedback_event,
            "source_feedback_event_tick": source_feedback_tick,
            "source_custody_provenance_event_id": source_provenance_event,
            "feedback_event_before_consequence": feedback_event_before_consequence,
            "oi1_failure_reason": reason,
            "conditioning_event_id": conditioning,
            "direct_requester_integrity_damage": float(resolution.requester_integrity_damage[0]),
            "eligibility_after_source_tick": eligibility_after_source,
            "eligibility_after_consequence_tick": float(storage.node_eligibility_value[responder, 0]),
            "eligibility_age_after_consequence_tick": int(storage.node_eligibility_age[responder, 0]),
        })

    contested = [r for r in records if r["oi1_failure_reason"] == int(SubjectObjectInteractionFailure.CONTESTED_ACCESS_LOST)]
    overlap = [r for r in contested if r["feedback_event_before_consequence"] == r["source_feedback_event_id"] and r["eligibility_after_consequence_tick"] >= p.eligibility_floor]
    causal = [r for r in contested if r["conditioning_event_id"] == r["source_feedback_event_id"] and r["source_custody_provenance_event_id"] == r["source_feedback_event_id"]]
    false_positive = [r for r in contested if r["conditioning_event_id"] == 0 and r["source_custody_provenance_event_id"] == 0 and r["eligibility_after_consequence_tick"] >= p.eligibility_floor]
    return {
        "arm": arm,
        "records": records,
        "contested_count": len(contested),
        "temporal_overlap_count": len(overlap),
        "objective_causal_count": len(causal),
        "temporal_false_positive_count": len(false_positive),
    }


def _source(*, source_index: int, seed: int, tick_offset: int, runtime_root: Path, p: Parameters) -> dict[str, Any]:
    arms = {
        arm: _arm(seed=seed, tick_offset=tick_offset, arm=arm, runtime_dir=runtime_root / f"source_{source_index}" / arm, p=p)
        for arm in ARMS
    }
    endogenous = arms["endogenous-established"]
    cut = arms["precontained-noop-cut"]
    gates = {
        "endogenous_chain_has_enough_real_consequences": endogenous["contested_count"] >= p.minimum_supported_consequences,
        "source_feedback_temporally_overlaps_endogenous_consequence": endogenous["temporal_overlap_count"] == endogenous["contested_count"],
        "endogenous_ground_truth_matches_source_feedback_event": endogenous["objective_causal_count"] == endogenous["contested_count"],
        "causal_cut_has_enough_real_consequences": cut["contested_count"] >= p.minimum_supported_consequences,
        "temporal_eligibility_also_lights_on_noncausal_noop_cut": cut["temporal_false_positive_count"] == cut["contested_count"],
        "causal_cut_has_zero_objective_conditioning_ancestry": cut["objective_causal_count"] == 0,
    }
    return {
        "source_index": int(source_index),
        "seed": int(seed),
        "tick_offset": int(tick_offset),
        "arms": arms,
        "gates": gates,
        "source_qualified": bool(all(gates.values())),
    }


def _worker(job: tuple[int, int, int, str, dict[str, Any]]) -> dict[str, Any]:
    i, seed, offset, root, params = job
    return _source(source_index=i, seed=seed, tick_offset=offset, runtime_root=Path(root), p=Parameters(**params))


def _run_sources(*, runtime_root: Path, p: Parameters, max_workers: int) -> list[dict[str, Any]]:
    if not 1 <= max_workers <= len(SEEDS):
        raise ValueError("CAT-A1 max_workers outside source count")
    jobs = [(i, seed, TICK_OFFSETS[i], str(runtime_root), asdict(p)) for i, seed in enumerate(SEEDS)]
    if max_workers == 1:
        rows = [_worker(job) for job in jobs]
    else:
        with ProcessPoolExecutor(max_workers=max_workers) as pool:
            rows = list(pool.map(_worker, jobs))
    return sorted(rows, key=lambda row: row["source_index"])


def verify_target(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    p = Parameters(); p.validate()
    checks = {
        "schema": payload.get("schema") == TARGET_SCHEMA,
        "stage": payload.get("stage") == STAGE,
        "status": payload.get("status") == "PREREGISTERED-TEMPORAL-ELIGIBILITY-CAUSAL-CUT-AUDIT",
        "parent_result": payload.get("parent_a0_result_sha256") == PARENT_A0_RESULT_SHA256,
        "parent_commit": payload.get("parent_a0_commit_sha") == PARENT_A0_COMMIT_SHA,
        "seeds": tuple(payload.get("seeds", ())) == SEEDS,
        "tick_offsets": tuple(payload.get("tick_offsets", ())) == TICK_OFFSETS,
        "development": tuple(payload.get("development_seeds_excluded", ())) == DEVELOPMENT_SEEDS,
        "parameters": payload.get("parameters") == asdict(p),
        "ground_truth_not_input": payload.get("objective_provenance_subject_or_graph_input") is False,
        "no_live_write": payload.get("live_write_authorized") is False,
    }
    return {"valid": bool(all(checks.values())), "checks": checks, "target_sha256": _sha256_file(path)}


def run(*, target_path: Path, output: Path, max_workers: int = 1) -> dict[str, Any]:
    p = Parameters(); p.validate()
    verified = verify_target(target_path)
    if not verified["valid"]:
        raise ValueError(f"CAT-A1 target invalid: {verified}")
    sources = _run_sources(runtime_root=output.parent / f"{output.stem}_runtime", p=p, max_workers=max_workers)
    gate_names = tuple(sources[0]["gates"].keys())
    gate_counts = {gate: sum(bool(s["gates"][gate]) for s in sources) for gate in gate_names}
    qualified_sources = sum(bool(s["source_qualified"]) for s in sources)
    qualified = qualified_sources >= p.required_sources
    result = {
        "schema": RESULT_SCHEMA,
        "stage": STAGE,
        "status": "QUALIFIED-TEMPORAL-ELIGIBILITY-OVERLAP-BUT-CAUSAL-OWNER-REJECTED" if qualified else "NOT-QUALIFIED-TEMPORAL-ELIGIBILITY-CAUSAL-CUT-AUDIT",
        "qualified": bool(qualified),
        "qualified_sources": int(qualified_sources),
        "required_sources": p.required_sources,
        "gate_counts": gate_counts,
        "source_count": len(sources),
        "target_sha256": verified["target_sha256"],
        "parameters": asdict(p),
        "sources": sources,
        "interpretation_boundary": (
            "CAT-A1 can show that source FB-I1 can create live local eligibility on the consequence tick, but the "
            "pre-contained/no-op cut determines whether temporal overlap alone falsely marks a noncausal action. "
            "Objective provenance is evaluator ground truth only. Passing therefore rejects temporal eligibility as "
            "a sufficient causal owner; it does not authorize modulation or live-write."
        ),
        "next_if_qualified": (
            "Design effect-conditioned eligibility that is created only by an endogenous action that actually changes "
            "the relevant objective world state; then repeat no-op/staging, expiry, competing-effect and causal-cut audits "
            "before any consequence-driven modulation."
        ),
        "execution": {"max_workers": int(max_workers), "scientific_target_identity_input": False},
    }
    _write_json(output, result)
    return result


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="CAT-A1 temporal eligibility causal-cut audit")
    sub = parser.add_subparsers(dest="command", required=True)
    v = sub.add_parser("verify-target"); v.add_argument("--target", type=Path, required=True)
    r = sub.add_parser("run"); r.add_argument("--target", type=Path, required=True); r.add_argument("--output", type=Path, required=True); r.add_argument("--max-workers", type=int, default=1)
    args = parser.parse_args(argv)
    if args.command == "verify-target":
        print(json.dumps(verify_target(args.target), ensure_ascii=False, indent=2))
    else:
        print(json.dumps(run(target_path=args.target, output=args.output, max_workers=args.max_workers), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
