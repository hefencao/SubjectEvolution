"""CAT-A2 effect-conditioned eligibility candidate qualification.

CAT-A1 showed that plain temporal eligibility marks a noncausal no-op Action.
CAT-A2 therefore tests a narrower candidate owner: an Action is eligible only
when its *own ordinary endogenous settlement* actually changes the relevant
objective relation.  The owner never consumes a later consequence or the
observer-side conditioning provenance used by CAT-A0/A1 evaluators.

This stage still does not assign credit or write the Subject Graph.  It tests
candidate establishment, no-op/staging rejection, bounded expiry, same-relation
supersession, and action recoding before any modulation is considered.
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
from ..env.object_custody import ObjectCustodyTransition
from ..policy import Action, ParametricPolicy
from ..subject_vm import OBJECT_CUSTODY_RELATION_KIND, SubjectVMEffectEligibilityOwner
from ..subjects.object_interaction_intent import SubjectObjectIntentChoice
from .catalytic_attribution_a0 import (
    Parameters as A0Parameters,
    _formal_cfg as _a0_formal_cfg,
    _reset_observable_setup,
    _set_intent_choice,
)
from .subject_vm_short_paired_study import _sha256_file, _write_json

STAGE = "CAT-A2"
TARGET_SCHEMA = "se-catalytic-attribution-a2-effect-eligibility-target-v1"
RESULT_SCHEMA = "se-catalytic-attribution-a2-effect-eligibility-result-v1"
PARENT_A1_RESULT_SHA256 = "4aa9e5cf34a05196d8e64051a810c5f1f97392aac87936bb0341f67cd83ddacd"
PARENT_A1_COMMIT_SHA = "9a0223e504ba6d55f76242545549f76ffe79b927"
SUBSTRATE_COMMIT_SHA = "f3b0c6601167095f03ac68ffba30f5f2267d6674"
DEVELOPMENT_SEEDS = (2991, 2992)
SEEDS = tuple(
    int.from_bytes(hashlib.sha256(f"{PARENT_A1_RESULT_SHA256}|{STAGE}|seed|{i}".encode()).digest()[:4], "big")
    & 0x7FFFFFFF
    for i in range(8)
)
TICK_OFFSETS = tuple(
    1_000_000 + int.from_bytes(
        hashlib.sha256(f"{PARENT_A1_RESULT_SHA256}|{STAGE}|tick|{i}".encode()).digest()[:4], "big"
    ) % 8_000_000
    for i in range(8)
)
RECODINGS = {
    "rest-contained": (int(Action.REST), int(Action.SIGNAL)),
    "signal-contained": (int(Action.SIGNAL), int(Action.REST)),
}


@dataclass(frozen=True)
class Parameters:
    episodes: int = 16
    required_sources: int = 7
    capacity_per_subject: int = 4
    max_age_ticks: int = 2

    def validate(self) -> None:
        if (self.episodes, self.required_sources) != (16, 7):
            raise ValueError("CAT-A2 frozen source/episode gate changed")
        if (self.capacity_per_subject, self.max_age_ticks) != (4, 2):
            raise ValueError("CAT-A2 frozen effect eligibility lifecycle changed")


def _cfg(*, seed: int, contained_action: int, exposed_action: int):
    base = _a0_formal_cfg(seed=seed, p=A0Parameters())
    amap = [0] * len(Action)
    amap[int(contained_action)] = int(ObjectCustodyTransition.ATTACHED_CONTAINED)
    amap[int(exposed_action)] = int(ObjectCustodyTransition.ATTACHED_EXPOSED)
    cfg = replace(base, policy=replace(base.policy, subject_object_custody_action_map=tuple(amap)))
    validate_config(cfg)
    return cfg


def _force_action(sim, *, row: int, action: int) -> None:
    strategy = sim.entities.genotype[:, sim.policy.STRATEGY_START : sim.policy.STRATEGY_STOP].reshape(
        sim.entities.genotype.shape[0], len(Action), sim.policy.STRATEGY_FEATURES
    )
    strategy[row, :, :] = np.float32(0.0)
    strategy[row, :, 0] = np.float32(-40.0)
    strategy[row, int(action), 0] = np.float32(40.0)


def _observe(owner: SubjectVMEffectEligibilityOwner, *, sim, result, action: int) -> None:
    subject_id = int(sim.entities.primary_subject_id[np.searchsorted(sim.entities.entity_id, result.actor_entity_id)])
    owner.observe_action_effect(
        event_id=int(result.source_action_event_id),
        tick=int(result.source_action_event_tick),
        entity_id=int(result.actor_entity_id),
        subject_id=subject_id,
        action_id=int(action),
        relation_kind=OBJECT_CUSTODY_RELATION_KIND,
        relation_id=int(result.object_id),
        endogenous=int(result.source_action_event_id) > 0,
        success=bool(result.success),
        previous_state=(int(result.previous_carrier_entity_id), int(result.previous_mode)),
        resulting_state=(int(result.resulting_carrier_entity_id), int(result.resulting_mode)),
    )


def _ordinary_transition(sim, *, requester: int, responder: int, object_index: int, action: int):
    _reset_observable_setup(sim, requester=requester, responder=responder, object_index=object_index)
    _set_intent_choice(sim, row=requester, choice=SubjectObjectIntentChoice.NONE, amount_bias=-4.0)
    _set_intent_choice(sim, row=responder, choice=SubjectObjectIntentChoice.NONE, amount_bias=-4.0)
    _force_action(sim, row=requester, action=int(Action.MOVE_RESOURCE))
    _force_action(sim, row=responder, action=int(action))
    sim.step()
    results = sim.last_subject_object_custody_action_results
    if results is None or len(results) != 1:
        raise RuntimeError(f"CAT-A2 expected exactly one OA1 settlement, got {results!r}")
    return results[0]


def _episode(*, seed: int, tick: int, recoding: str, runtime_dir: Path, p: Parameters) -> dict[str, Any]:
    contained_action, exposed_action = RECODINGS[recoding]
    sim = __import__("se.runtime.sim", fromlist=["Simulation"]).Simulation(
        _cfg(seed=seed, contained_action=contained_action, exposed_action=exposed_action), runtime_dir, backend="cpu"
    )
    requester, responder = map(int, np.flatnonzero(sim.entities.alive)[:2])
    store = sim.environment.object_store
    object_index = 0
    oid = int(store.object_id[object_index])
    responder_subject = int(sim.entities.primary_subject_id[responder])
    sim.tick = int(tick)

    # 1. Real endogenous state change establishes one candidate.
    owner = SubjectVMEffectEligibilityOwner(capacity_per_subject=p.capacity_per_subject, max_age_ticks=p.max_age_ticks)
    if int(store.carrier_entity_id[object_index]) != 0:
        sim.environment.object_custody_system.stage_release(store, object_id=oid)
    effect = _ordinary_transition(sim, requester=requester, responder=responder, object_index=object_index, action=contained_action)
    _observe(owner, sim=sim, result=effect, action=contained_action)
    established = owner.candidate_for_relation(
        subject_id=responder_subject, tick=int(effect.source_action_event_tick),
        relation_kind=OBJECT_CUSTODY_RELATION_KIND, relation_id=oid,
    )

    # 2. Same Action against already-contained state is a real OA1 no-op; it must not establish.
    noop_owner = SubjectVMEffectEligibilityOwner(capacity_per_subject=p.capacity_per_subject, max_age_ticks=p.max_age_ticks)
    noop = _ordinary_transition(sim, requester=requester, responder=responder, object_index=object_index, action=contained_action)
    _observe(noop_owner, sim=sim, result=noop, action=contained_action)
    noop_candidate = noop_owner.candidate_for_relation(
        subject_id=responder_subject, tick=int(noop.source_action_event_tick),
        relation_kind=OBJECT_CUSTODY_RELATION_KIND, relation_id=oid,
    )

    # 3. Explicit staging can alter world setup but cannot establish an endogenous candidate.
    staging_owner = SubjectVMEffectEligibilityOwner(capacity_per_subject=p.capacity_per_subject, max_age_ticks=p.max_age_ticks)
    sim.environment.object_custody_system.stage_release(store, object_id=oid)
    sim.environment.object_custody_system.stage_attach(
        store, object_id=oid, carrier_entity_id=int(sim.entities.entity_id[responder]), contained=True
    )
    staging_candidate = staging_owner.candidate_for_relation(
        subject_id=responder_subject, tick=int(sim.tick),
        relation_kind=OBJECT_CUSTODY_RELATION_KIND, relation_id=oid,
    )
    staged_provenance = int(store.custody_source_event_id[object_index])

    # 4. Bounded expiry removes the established candidate without a later outcome.
    expiry_tick = int(effect.source_action_event_tick) + p.max_age_ticks + 1
    expired_candidate = owner.candidate_for_relation(
        subject_id=responder_subject, tick=expiry_tick,
        relation_kind=OBJECT_CUSTODY_RELATION_KIND, relation_id=oid,
    )

    # 5. A later endogenous effect on the same relation supersedes the current-state candidate.
    sim.environment.object_custody_system.stage_release(store, object_id=oid)
    competing_owner = SubjectVMEffectEligibilityOwner(capacity_per_subject=p.capacity_per_subject, max_age_ticks=p.max_age_ticks)
    first = _ordinary_transition(sim, requester=requester, responder=responder, object_index=object_index, action=contained_action)
    _observe(competing_owner, sim=sim, result=first, action=contained_action)
    second = _ordinary_transition(sim, requester=requester, responder=responder, object_index=object_index, action=exposed_action)
    _observe(competing_owner, sim=sim, result=second, action=exposed_action)
    current = competing_owner.candidate_for_relation(
        subject_id=responder_subject, tick=int(second.source_action_event_tick),
        relation_kind=OBJECT_CUSTODY_RELATION_KIND, relation_id=oid,
    )

    return {
        "recoding": recoding,
        "contained_action": int(contained_action),
        "exposed_action": int(exposed_action),
        "effect_event_id": int(effect.source_action_event_id),
        "effect_success": bool(effect.success),
        "effect_changed": (int(effect.previous_carrier_entity_id), int(effect.previous_mode)) != (int(effect.resulting_carrier_entity_id), int(effect.resulting_mode)),
        "established_event_id": 0 if established is None else int(established.event_id),
        "noop_event_id": int(noop.source_action_event_id),
        "noop_success": bool(noop.success),
        "noop_changed": (int(noop.previous_carrier_entity_id), int(noop.previous_mode)) != (int(noop.resulting_carrier_entity_id), int(noop.resulting_mode)),
        "noop_candidate_event_id": 0 if noop_candidate is None else int(noop_candidate.event_id),
        "staging_candidate_event_id": 0 if staging_candidate is None else int(staging_candidate.event_id),
        "staged_world_provenance_event_id": staged_provenance,
        "expired_candidate_event_id": 0 if expired_candidate is None else int(expired_candidate.event_id),
        "competing_first_event_id": int(first.source_action_event_id),
        "competing_second_event_id": int(second.source_action_event_id),
        "competing_current_event_id": 0 if current is None else int(current.event_id),
        "competing_superseded_count": int(competing_owner.accounting.superseded_candidates),
        "owner_audit": competing_owner.audit_payload(),
    }


def _source(*, source_index: int, seed: int, tick_offset: int, runtime_root: Path, p: Parameters) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    for rindex, recoding in enumerate(RECODINGS):
        for episode in range(p.episodes):
            rows.append(_episode(
                seed=int(seed) + rindex * 100_003 + episode,
                tick=int(tick_offset) + (rindex * p.episodes + episode) * 8,
                recoding=recoding,
                runtime_dir=runtime_root / f"source_{source_index}" / recoding / f"episode_{episode}",
                p=p,
            ))
    expected = p.episodes * len(RECODINGS)
    gates = {
        "endogenous_state_change_establishes_exact_candidate": sum(r["effect_success"] and r["effect_changed"] and r["established_event_id"] == r["effect_event_id"] for r in rows) == expected,
        "ordinary_noop_establishes_no_candidate": sum((not r["noop_changed"]) and r["noop_candidate_event_id"] == 0 for r in rows) == expected,
        "staging_establishes_no_candidate": sum(r["staging_candidate_event_id"] == 0 and r["staged_world_provenance_event_id"] == 0 for r in rows) == expected,
        "effect_candidate_expires_at_frozen_horizon": sum(r["expired_candidate_event_id"] == 0 for r in rows) == expected,
        "same_relation_competing_effect_supersedes_old_candidate": sum(r["competing_current_event_id"] == r["competing_second_event_id"] and r["competing_second_event_id"] != r["competing_first_event_id"] and r["competing_superseded_count"] == 1 for r in rows) == expected,
        "candidate_owner_does_not_consume_delayed_consequence_or_provenance": sum((not r["owner_audit"]["delayed_consequence_consumer"]) and (not r["owner_audit"]["objective_provenance_consumer"]) and (not r["owner_audit"]["subject_graph_input"]) and (not r["owner_audit"]["policy_input"]) for r in rows) == expected,
        "action_recoding_both_orientations_exercised": set(r["recoding"] for r in rows) == set(RECODINGS),
    }
    return {"source_index":source_index,"seed":seed,"tick_offset":tick_offset,"records":rows,"gates":gates,"source_qualified":bool(all(gates.values()))}


def _worker(job):
    i, seed, offset, root, params = job
    return _source(source_index=i, seed=seed, tick_offset=offset, runtime_root=Path(root), p=Parameters(**params))


def _run_sources(*, runtime_root: Path, p: Parameters, max_workers: int):
    if not 1 <= max_workers <= len(SEEDS): raise ValueError("CAT-A2 max_workers outside source count")
    jobs=[(i,seed,TICK_OFFSETS[i],str(runtime_root),asdict(p)) for i,seed in enumerate(SEEDS)]
    if max_workers == 1: rows=[_worker(j) for j in jobs]
    else:
        with ProcessPoolExecutor(max_workers=max_workers) as pool: rows=list(pool.map(_worker,jobs))
    return sorted(rows,key=lambda r:r["source_index"])


def verify_target(path: Path) -> dict[str, Any]:
    payload=json.loads(path.read_text(encoding="utf-8")); p=Parameters(); p.validate()
    checks={
        "schema":payload.get("schema")==TARGET_SCHEMA,
        "stage":payload.get("stage")==STAGE,
        "status":payload.get("status")=="PREREGISTERED-EFFECT-CONDITIONED-ELIGIBILITY-CANDIDATE-AUDIT",
        "parent_result":payload.get("parent_a1_result_sha256")==PARENT_A1_RESULT_SHA256,
        "parent_commit":payload.get("parent_a1_commit_sha")==PARENT_A1_COMMIT_SHA,
        "substrate_commit":payload.get("effect_eligibility_substrate_commit_sha")==SUBSTRATE_COMMIT_SHA,
        "seeds":tuple(payload.get("seeds",()))==SEEDS,
        "tick_offsets":tuple(payload.get("tick_offsets",()))==TICK_OFFSETS,
        "development":tuple(payload.get("development_seeds_excluded",()))==DEVELOPMENT_SEEDS,
        "parameters":payload.get("parameters")==asdict(p),
        "recodings":payload.get("action_recodings")=={k:list(v) for k,v in RECODINGS.items()},
        "no_future_oracle":payload.get("delayed_consequence_or_objective_provenance_owner_input") is False,
        "no_live_write":payload.get("live_write_authorized") is False,
    }
    return {"valid":bool(all(checks.values())),"checks":checks,"target_sha256":_sha256_file(path)}


def run(*, target_path: Path, output: Path, max_workers: int=1) -> dict[str, Any]:
    p=Parameters(); p.validate(); verified=verify_target(target_path)
    if not verified["valid"]: raise ValueError(f"CAT-A2 target invalid: {verified}")
    sources=_run_sources(runtime_root=output.parent/f"{output.stem}_runtime",p=p,max_workers=max_workers)
    gates=tuple(sources[0]["gates"])
    counts={g:sum(bool(s["gates"][g]) for s in sources) for g in gates}
    qs=sum(bool(s["source_qualified"]) for s in sources); qualified=qs>=p.required_sources
    result={
        "schema":RESULT_SCHEMA,"stage":STAGE,
        "status":"QUALIFIED-EFFECT-CONDITIONED-ELIGIBILITY-CANDIDATE" if qualified else "NOT-QUALIFIED-EFFECT-CONDITIONED-ELIGIBILITY-CANDIDATE",
        "qualified":qualified,"qualified_sources":qs,"required_sources":p.required_sources,"gate_counts":counts,"source_count":len(sources),
        "target_sha256":verified["target_sha256"],"parameters":asdict(p),"action_recodings":{k:list(v) for k,v in RECODINGS.items()},"sources":sources,
        "interpretation_boundary":"CAT-A2 qualifies only a bounded candidate-establishment owner: a subject's own endogenous state-changing action may establish a relation-scoped candidate, while no-op/staging do not, candidates expire, and a later state-changing action on the same relation supersedes current-state candidacy. It does not consume a delayed consequence or evaluator provenance and therefore does not itself assign credit.",
        "next_if_qualified":"Test whether delayed ordinary consequence can be associated to effect-conditioned candidates without evaluator event-ID routing, using mismatched-relation, stale/expired, competing-live-effect and staging causal cuts before any modulation/live-write.",
        "execution":{"max_workers":int(max_workers),"scientific_target_identity_input":False},
    }
    _write_json(output,result); return result


def main(argv=None):
    ap=argparse.ArgumentParser(description="CAT-A2 effect-conditioned eligibility candidate audit"); sub=ap.add_subparsers(dest="command",required=True)
    v=sub.add_parser("verify-target"); v.add_argument("--target",type=Path,required=True)
    r=sub.add_parser("run"); r.add_argument("--target",type=Path,required=True); r.add_argument("--output",type=Path,required=True); r.add_argument("--max-workers",type=int,default=1)
    args=ap.parse_args(argv)
    if args.command=="verify-target": print(json.dumps(verify_target(args.target),ensure_ascii=False,indent=2))
    else: print(json.dumps(run(target_path=args.target,output=args.output,max_workers=args.max_workers),ensure_ascii=False,indent=2))


if __name__ == "__main__": main()
