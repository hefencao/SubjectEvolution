"""ATTR-BM0/LQ1 action-mapping diagnostics for layered ThoughtEvent attribution.

This module is study-only.  It does not alter ATTR-LQ0, SubjectVM runtime, or
policy semantics.  It reads the final policy decision reached by the existing
LI0/LQ0 fixture and decomposes the learned-path contribution by paired
same-trained-state ablations of ordinary and internal learned edges.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any
import copy
import json
import math

import numpy as np

from ..policy import Action
from ..runtime.sim import Simulation
from . import subject_vm_layered_attribution_identifiability as li0
from . import subject_vm_layered_attribution_qualification as lq0
from . import subject_vm_original_thought_attribution_sg38 as sg38
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "ATTR-BM0"
AUDIT_SCHEMA = "se-subject-vm-attr-bm0-action-mapping-audit-v1"
RECORD_SCHEMA = "se-subject-vm-attr-bm0-action-mapping-record-v1"


def _policy_row(sim: Simulation, responder: int) -> int:
    rows = np.flatnonzero(np.asarray(sim.last_active, dtype=np.int32) == int(responder))
    if rows.size != 1:
        raise RuntimeError("ATTR-BM0 responder missing or duplicated in final policy batch")
    return int(rows[0])


def _masked_action_probability(logits: np.ndarray, mask: np.ndarray, action: int, temperature: float) -> float:
    z = np.asarray(logits, dtype=np.float64).copy()
    m = np.asarray(mask, dtype=bool)
    if not bool(m[int(action)]):
        return 0.0
    z[~m] = -np.inf
    z = z / float(temperature)
    finite = np.isfinite(z)
    hi = float(np.max(z[finite]))
    weights = np.zeros_like(z, dtype=np.float64)
    weights[finite] = np.exp(z[finite] - hi)
    return float(weights[int(action)] / np.sum(weights))


def _conditional_pair_probability(logits: np.ndarray, contained: int, exposed: int, temperature: float) -> float:
    margin = (float(logits[int(contained)]) - float(logits[int(exposed)])) / float(temperature)
    if margin >= 0:
        return float(1.0 / (1.0 + math.exp(-margin)))
    e = math.exp(margin)
    return float(e / (1.0 + e))


def _decision_snapshot(sim: Simulation, *, responder: int, recoding: str) -> dict[str, Any]:
    decision = sim.last_policy_decision
    if decision is None or decision.subject_vm_logits is None or decision.genetic_logits is None or decision.action_mask is None:
        raise RuntimeError("ATTR-BM0 final policy diagnostics unavailable")
    i = _policy_row(sim, responder)
    contained = int(sg38._contained_action(recoding))
    exposed = int(Action.SIGNAL if contained == int(Action.REST) else Action.REST)
    final = np.asarray(decision.logits[i], dtype=np.float64)
    genetic = np.asarray(decision.genetic_logits[i], dtype=np.float64)
    knowledge = np.asarray(decision.knowledge_logits[i], dtype=np.float64)
    svm = np.asarray(decision.subject_vm_logits[i], dtype=np.float64)
    mask = np.asarray(decision.action_mask[i], dtype=bool)
    temp = float(sim.cfg.policy.temperature)

    def margin(x: np.ndarray) -> float:
        return float(x[contained] - x[exposed])

    return {
        "contained_action": contained,
        "exposed_action": exposed,
        "sampled_action": int(decision.action[i]),
        "sampled_probability": float(decision.probability[i]),
        "genetic_pair_margin": margin(genetic),
        "knowledge_pair_margin": margin(knowledge),
        "subject_vm_pair_margin": margin(svm),
        "final_pair_margin": margin(final),
        "full_policy_contained_probability": _masked_action_probability(final, mask, contained, temp),
        "conditional_pair_contained_probability": _conditional_pair_probability(final, contained, exposed, temp),
        "subject_vm_pair_logits": [float(svm[contained]), float(svm[exposed])],
        "final_pair_logits": [float(final[contained]), float(final[exposed])],
        "temperature": temp,
        "pair_masked_in": bool(mask[contained] and mask[exposed]),
        "policy_sum_identity_error": float(np.max(np.abs(final - (genetic + knowledge + svm)))),
    }


def _variant_probe(
    sim: Simulation,
    *,
    responder: int,
    requester: int,
    object_index: int,
    stage: str,
    recoding: str,
    tick: int,
    runtime_dir: Path,
    seed: int,
    p: lq0.Parameters,
    variant: str,
) -> dict[str, Any]:
    probe = sim.clone(runtime_dir / variant)
    storage = probe.subject_vm.storage
    assert storage is not None
    if variant in {"ordinary-cut", "both-cut"}:
        storage.edge_learned_forward_gate_delta[
            responder, np.asarray(li0.ORDINARY_EDGES, dtype=np.int32)
        ] = np.float32(0.0)
    if variant in {"internal-cut", "both-cut"}:
        storage.edge_learned_forward_gate_delta[
            responder, np.asarray(li0.INTERNAL_EDGES, dtype=np.int32)
        ] = np.float32(0.0)
    lp = li0.Parameters(training_episodes=p.training_episodes, probe_draws=24, max_microsteps=p.max_microsteps)
    physical = li0._probe_on_sim(
        probe,
        responder=responder,
        requester=requester,
        object_index=object_index,
        stage=stage,
        recoding=recoding,
        tick=tick,
        p=lp,
        seed=seed,
    )
    return {"physical": physical, "policy": _decision_snapshot(probe, responder=responder, recoding=recoding)}


def decompose_stage_mapping(
    sim: Simulation,
    *,
    responder: int,
    requester: int,
    object_index: int,
    stage: str,
    recoding: str,
    namespace: str,
    runtime_dir: Path,
    seed: int,
    p: lq0.Parameters,
) -> dict[str, Any]:
    tick = li0._safe_probe_base(seed, namespace, stage)
    variants = {
        name: _variant_probe(
            sim,
            responder=responder,
            requester=requester,
            object_index=object_index,
            stage=stage,
            recoding=recoding,
            tick=tick,
            runtime_dir=runtime_dir,
            seed=seed,
            p=p,
            variant=name,
        )
        for name in ("intact", "ordinary-cut", "internal-cut", "both-cut")
    }
    m = {name: float(row["policy"]["final_pair_margin"]) for name, row in variants.items()}
    q = {name: float(row["policy"]["full_policy_contained_probability"]) for name, row in variants.items()}
    svm = {name: float(row["policy"]["subject_vm_pair_margin"]) for name, row in variants.items()}
    ordinary = m["intact"] - m["ordinary-cut"]
    internal = m["intact"] - m["internal-cut"]
    total = m["intact"] - m["both-cut"]
    return {
        "tick": int(tick),
        "variants": variants,
        "ordinary_learned_final_margin_delta": float(ordinary),
        "internal_learned_final_margin_delta": float(internal),
        "total_learned_final_margin_delta": float(total),
        "learned_additivity_residual": float(total - ordinary - internal),
        "both_cut_subject_vm_pair_margin": float(svm["both-cut"]),
        "intact_minus_both_cut_full_probability": float(q["intact"] - q["both-cut"]),
        "same_tick_all_variants": True,
    }


def run_mapping_record(
    *,
    seed: int,
    world: str,
    recoding: str,
    runtime_dir: Path,
    p: lq0.Parameters = lq0.Parameters(),
) -> dict[str, Any]:
    """Retrain only the intact LQ0 arm and inspect its final Action mapping."""
    p.validate()
    sim, responder, requester, object_index, training = lq0._train(
        seed=seed,
        world=world,
        recoding=recoding,
        arm="intact",
        runtime_dir=runtime_dir,
        p=p,
    )
    storage = sim.subject_vm.storage
    assert storage is not None
    learned = storage.edge_learned_forward_gate_delta[responder, :14].astype(np.float64)
    ordinary = {s: li0._alignment(learned, stage=s, recoding=recoding, group="ordinary") for s in li0.WORLDS_TO_STAGES}
    internal = {s: li0._alignment(learned, stage=s, recoding=recoding, group="internal") for s in li0.WORLDS_TO_STAGES}
    combined = {s: ordinary[s] + internal[s] for s in li0.WORLDS_TO_STAGES}
    mapping = {
        stage: decompose_stage_mapping(
            sim,
            responder=responder,
            requester=requester,
            object_index=object_index,
            stage=stage,
            recoding=recoding,
            namespace=f"ATTR-BM0|{world}|{recoding}",
            runtime_dir=runtime_dir / "mapping" / stage,
            seed=seed,
            p=p,
        )
        for stage in li0.WORLDS_TO_STAGES
    }
    record = {
        "schema": RECORD_SCHEMA,
        "stage": STAGE,
        "seed": int(seed),
        "world": world,
        "recoding": recoding,
        "ordinary_alignment": ordinary,
        "internal_alignment": internal,
        "combined_alignment": combined,
        "mapping": mapping,
        "training": training,
        "audit": {
            "study_only": True,
            "shared_runtime_modified": False,
            "frozen_lq0_result_modified": False,
            "observer": "same-trained-state same-tick final-policy mapping decomposition",
        },
    }
    record["record_sha256"] = _canonical_sha256(record)
    return record


def summarize_failed_recoding(
    *,
    seed: int,
    recoding: str,
    exposure: dict[str, Any],
    defense: dict[str, Any],
    frozen_paired_reweight: float,
) -> dict[str, Any]:
    a = sg38.EARLY_STAGE
    b = sg38.LATE_STAGE
    combined_reweight = float(
        exposure["combined_alignment"][a] - defense["combined_alignment"][a]
        + defense["combined_alignment"][b] - exposure["combined_alignment"][b]
    )
    def margin(row: dict[str, Any], stage: str) -> float:
        return float(row["mapping"][stage]["total_learned_final_margin_delta"])
    margin_reweight = float(margin(exposure, a) - margin(defense, a) + margin(defense, b) - margin(exposure, b))
    def prob_delta(row: dict[str, Any], stage: str) -> float:
        return float(row["mapping"][stage]["intact_minus_both_cut_full_probability"])
    probability_reweight = float(prob_delta(exposure, a) - prob_delta(defense, a) + prob_delta(defense, b) - prob_delta(exposure, b))
    all_maps = [exposure["mapping"][a], exposure["mapping"][b], defense["mapping"][a], defense["mapping"][b]]
    gates = {
        "frozen_paired_reweight_nonpositive": float(frozen_paired_reweight) <= 0.0,
        "combined_reweight_positive": combined_reweight > 0.0,
        "final_policy_learned_margin_reweight_positive": margin_reweight > 0.0,
        "exact_policy_probability_reweight_positive": probability_reweight > 0.0,
        "learned_mapping_additive": max(abs(float(x["learned_additivity_residual"])) for x in all_maps) <= 1e-5,
        "both_cut_pair_margin_exact_zero": max(abs(float(x["both_cut_subject_vm_pair_margin"])) for x in all_maps) <= 1e-6,
        "policy_sum_identity_exact": max(
            float(v["policy"]["policy_sum_identity_error"])
            for x in all_maps for v in x["variants"].values()
        ) <= 1e-6,
    }
    return {
        "seed": int(seed),
        "recoding": recoding,
        "frozen_paired_physical_reweight": float(frozen_paired_reweight),
        "combined_reweight": combined_reweight,
        "final_policy_learned_margin_reweight": margin_reweight,
        "exact_policy_probability_reweight": probability_reweight,
        "gates": gates,
        "root_cause_supported": bool(all(gates.values())),
        "worlds": {"exposure-causal": exposure, "defense-causal": defense},
    }


def write_audit(output: Path, payload: dict[str, Any]) -> None:
    payload = copy.deepcopy(payload)
    payload["audit_sha256"] = _canonical_sha256(payload)
    _write_json(output, payload)
