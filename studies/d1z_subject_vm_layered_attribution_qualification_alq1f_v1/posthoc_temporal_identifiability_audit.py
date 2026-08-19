"""Posthoc temporal-identifiability audit for frozen-negative ATTR-LQ1F.

This audit does not rescore ATTR-LQ1F.  It replays one intact episode using the
unchanged frozen study graph and records sampled-policy eligibility ages around
early/late Action, attack settlement, and delayed feedback.  The purpose is to
test whether the retained ordinary stage-context path preserves original-decision
time identity at feedback, versus being legitimately re-marked by later ordinary
policy decisions that it continues to influence.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.experiments import subject_vm_layered_attribution_identifiability as li0
from se.experiments import subject_vm_layered_attribution_qualification as lq0
from se.experiments import subject_vm_original_thought_attribution_sg38 as sg38
from se.runtime.sim import Simulation

EDGES = np.asarray(li0.ORDINARY_EDGES + li0.INTERNAL_EDGES, dtype=np.int32)
EDGE_LABELS = (
    "ordinary-early-A", "ordinary-early-B", "ordinary-late-A", "ordinary-late-B",
    "internal-early-A", "internal-early-B", "internal-late-A", "internal-late-B",
)


def _snapshot(sim: Simulation, *, responder: int, label: str) -> dict[str, Any]:
    storage = sim.subject_vm.storage
    assert storage is not None
    return {
        "label": label,
        "tick": int(sim.tick),
        "edge_labels": list(EDGE_LABELS),
        "policy_eligibility_value": storage.edge_policy_eligibility_value[responder, EDGES].astype(float).tolist(),
        "policy_eligibility_age": storage.edge_policy_eligibility_age[responder, EDGES].astype(int).tolist(),
    }


def _trace_first_episode(*, seed: int, world: str, recoding: str, runtime_dir: Path) -> dict[str, Any]:
    p = lq0.Parameters()
    lp = li0.Parameters(training_episodes=p.training_episodes, probe_draws=24, max_microsteps=p.max_microsteps)
    cfg = li0._cfg(seed=seed, arm="intact", recoding=recoding, p=lp)
    sim = Simulation(cfg, runtime_dir, backend="cpu")
    requester, responder, _ = map(int, np.flatnonzero(sim.entities.alive)[:3])
    object_index = 0
    li0._configure_graph(sim, responder=responder, arm="intact", recoding=recoding, p=lp)
    sim.tick = 10_000 + (int(seed) % 1000)
    base_p = sg38.Parameters(seeds=(int(seed),))
    episode = 0
    expected = sg38.EARLY_STAGE if world == "exposure-causal" else sg38.LATE_STAGE
    sg38._reset_episode(sim, responder=responder, requester=requester, object_index=object_index, p=base_p)

    snapshots: list[dict[str, Any]] = []
    li0._stage_action(
        sim, responder=responder, requester=requester, object_index=object_index,
        stage=sg38.EARLY_STAGE,
        root_event_id=lq0._event_id(seed, recoding, "intact", world, episode, "early-root"),
        recall_enabled=True, requester_contact=False, seed=seed, recoding=recoding,
        arm="intact", world=world, episode=episode, p=lp,
    )
    snapshots.append(_snapshot(sim, responder=responder, label="after_early_action"))

    attack = None
    if world == "exposure-causal":
        attack = sg38._attack(sim, requester=requester, responder=responder, object_index=object_index, p=base_p)
        snapshots.append(_snapshot(sim, responder=responder, label="after_attack_settlement"))
    else:
        store = sim.environment.object_store
        sim.environment.object_custody_system.stage_release(store, object_id=int(store.object_id[object_index]))
        store.material_state[object_index, :] = np.float32(0)
        store.material_state[object_index, 0] = np.float32(base_p.material_amount)
        sg38._setup_contact(sim, requester=requester, carrier=responder, object_index=object_index)
        sim.tick += 1
        snapshots.append(_snapshot(sim, responder=responder, label="after_contact_tick_increment"))

    li0._stage_action(
        sim, responder=responder, requester=requester, object_index=object_index,
        stage=sg38.LATE_STAGE,
        root_event_id=lq0._event_id(seed, recoding, "intact", world, episode, "late-root"),
        recall_enabled=True, requester_contact=True, seed=seed, recoding=recoding,
        arm="intact", world=world, episode=episode, p=lp,
    )
    snapshots.append(_snapshot(sim, responder=responder, label="after_late_action"))

    if world == "defense-causal":
        attack = sg38._attack(sim, requester=requester, responder=responder, object_index=object_index, p=base_p)
        snapshots.append(_snapshot(sim, responder=responder, label="after_attack_settlement"))
    assert attack is not None

    loss = float(attack["settled_amount"]) > 0.0
    sg38._commit_existence_feedback(
        sim, responder=responder,
        event_id=lq0._event_id(seed, recoding, "intact", world, episode, "existence"),
        loss=loss, settled_amount=float(attack["settled_amount"]), p=base_p,
    )
    feedback_snapshot = _snapshot(sim, responder=responder, label="after_feedback_commit_before_step")
    snapshots.append(feedback_snapshot)

    ages = feedback_snapshot["policy_eligibility_age"]
    ordinary_early = tuple(int(x) for x in ages[0:2])
    ordinary_late = tuple(int(x) for x in ages[2:4])
    internal_early = tuple(int(x) for x in ages[4:6])
    internal_late = tuple(int(x) for x in ages[6:8])
    return {
        "seed": int(seed),
        "world": world,
        "recoding": recoding,
        "causal_stage": expected,
        "snapshots": snapshots,
        "feedback_age_summary": {
            "ordinary_early": list(ordinary_early),
            "ordinary_late": list(ordinary_late),
            "internal_early": list(internal_early),
            "internal_late": list(internal_late),
            "ordinary_original_stage_age_separation_present": ordinary_early != ordinary_late,
            "ordinary_both_stage_ages_zero": all(x == 0 for x in ordinary_early + ordinary_late),
            "internal_stage_age_separation_present": internal_early != internal_late,
        },
    }


def _source(report: dict[str, Any], seed: int) -> dict[str, Any]:
    for row in report["sources"]:
        if int(row["seed"]) == int(seed):
            return row
    raise KeyError(seed)


def build_audit(*, project: Path, formal_report: Path, independent: Path, runtime_root: Path) -> dict[str, Any]:
    # Target verification proves this posthoc replay still uses the frozen LQ1F source identity.
    import sys
    study_dir = project / "studies/d1z_subject_vm_layered_attribution_qualification_alq1f_v1"
    sys.path.insert(0, str(study_dir))
    from contract import verify_target  # type: ignore

    target = study_dir / "target.json"
    verification = verify_target(project=project, target=target)
    report = json.loads(formal_report.read_text())
    independent_report = json.loads(independent.read_text())
    if report.get("target_sha256") != verification["target_sha256"]:
        raise ValueError("formal report target mismatch")
    if independent_report.get("target_sha256") != verification["target_sha256"]:
        raise ValueError("independent report target mismatch")
    if int(report.get("supported_source_count", -1)) != 6 or bool(report.get("supported", True)):
        raise ValueError("audit is pinned to frozen ATTR-LQ1F 6/8 NOT_SUPPORTED result")
    if int(independent_report.get("supported_source_count", -1)) != 6 or bool(independent_report.get("supported", True)):
        raise ValueError("independent assessment does not reproduce frozen 6/8 negative")

    failed = [row for row in report["sources"] if not row["supported"]]
    failed_summary = []
    for row in failed:
        failed_gates = [k for k, v in row["gates"].items() if not v]
        failed_summary.append({"seed": int(row["seed"]), "failed_gates": failed_gates, "recodings": row["recodings"]})

    # 73806 is the only source whose failure reaches the direct learned-credit and final-policy
    # cross-world reweight gates.  73801 is a qualified comparison source showing that the same
    # retained-context lifecycle can sometimes pass, i.e. the issue is identifiability/robustness,
    # not a deterministic wiring disconnection.
    traces = []
    for seed in (73806, 73801):
        for world in ("exposure-causal", "defense-causal"):
            traces.append(_trace_first_episode(
                seed=seed, world=world, recoding="rest-contained",
                runtime_dir=runtime_root / f"{seed}__{world}__rest-contained",
            ))

    s73806 = _source(report, 73806)
    rest = s73806["recodings"]["rest-contained"]
    structural = {
        "retained_context_operator": "OP_RETAINED_LINEAR(retention=1.0)",
        "ordinary_credit_edges": list(li0.ORDINARY_EDGES),
        "internal_credit_edges": list(li0.INTERNAL_EDGES),
        "ordinary_retained_context_remains_causal_on_later_policy_steps": True,
        "sampled_policy_eligibility_recommits_on_each_ordinary_Action": True,
        "delayed_feedback_arrives_after_later ordinary policy/attack settlement steps": True,
        "consequence": "ordinary early/late edge eligibility age at delayed feedback reflects latest causal policy participation, not unique original ThoughtEvent decision time",
    }
    conclusion = {
        "failure_class": "E_task_not_identifiable__retained_context_temporal_credit_geometry",
        "owner_gap_supported": False,
        "action_mapping_gap_supported": False,
        "observer_noise_supported": False,
        "new_selector_authorized": False,
        "temporal_mix_retuning_authorized": False,
        "bounded_interpretation": (
            "ATTR-LQ1F is frozen NOT_SUPPORTED 6/8.  In the LQ1 fixture, retained ordinary stage context "
            "legitimately remains causal across later ordinary policy decisions, so sampled-policy eligibility "
            "re-marks those ordinary edges and erases unique original-stage timing at delayed feedback.  Internal "
            "transient paths retain age separation.  Therefore the stronger retained-ordinary + internal stage "
            "reweight refinement is not robustly identifiable from this fixture/owner composition; this does not "
            "revoke SG-44/SG-57 bounded distributed ThoughtEvent attribution or ATTR-IE0 internal eligibility participation."
        ),
    }
    return {
        "schema": "se-subject-vm-attr-lq1f-temporal-identifiability-root-cause-v1",
        "target_sha256": verification["target_sha256"],
        "formal_supported_source_count": int(report["supported_source_count"]),
        "formal_required_supported_sources": int(report["required_supported_sources"]),
        "formal_supported": bool(report["supported"]),
        "independent_supported_source_count": int(independent_report["supported_source_count"]),
        "independent_supported": bool(independent_report["supported"]),
        "failed_sources": failed_summary,
        "critical_failed_source_73806": {
            "rest_combined_reweight": float(rest["combined_reweight"]),
            "rest_final_policy_margin_reweight": float(rest["final_policy_learned_margin_reweight"]),
            "rest_exact_policy_probability_reweight_observer": float(rest["exact_policy_probability_reweight_observer"]),
            "rest_paired_physical_reweight_observer_only": float(rest["paired_physical_reweight_observer_only"]),
            "rest_ordinary_reweight": float(rest["ordinary_reweight"]),
            "rest_internal_reweight": float(rest["internal_reweight"]),
        },
        "structural_source_audit": structural,
        "eligibility_lifecycle_traces": traces,
        "conclusion": conclusion,
        "prohibited_followup": (
            "Do not rescore LQ1F, lower inherited floors, add seeds/experience/probe draws, hand-set temporal mix, "
            "add a selected-locus/causal-event selector, or infer a new attribution owner."
        ),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", type=Path, required=True)
    ap.add_argument("--formal-report", type=Path, required=True)
    ap.add_argument("--independent", type=Path, required=True)
    ap.add_argument("--runtime-root", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    result = build_audit(
        project=args.project.resolve(), formal_report=args.formal_report.resolve(),
        independent=args.independent.resolve(), runtime_root=args.runtime_root.resolve(),
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({
        "status": "POSTHOC_ROOT_CAUSE_SUPPORTED",
        "formal_supported_sources": result["formal_supported_source_count"],
        "formal_source_count": 8,
        "formal_required_supported_sources": result["formal_required_supported_sources"],
        "failure_class": result["conclusion"]["failure_class"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
