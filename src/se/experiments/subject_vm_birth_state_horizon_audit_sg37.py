"""SG-37: observer-only horizon sufficiency audit for frozen SG-36.

Replays the exact SG-36 matched-newborn worlds, requires the 300-tick
checkpoint payload to match the frozen SG-36 arm JSON exactly, then continues
without intervention to 450 and 600 ticks.  The frozen SG-36 assessment gate is
reapplied at each checkpoint only as a stability lens; SG-37 does not qualify a
new subject capability or alter lifecycle/value mechanics.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict
import hashlib
import json
import os
from pathlib import Path
from typing import Any

import numpy as np

from ..policy import Action
from .subject_vm_birth_state_value_bridge_sg36 import (
    ARMS,
    BIRTH_PLACEMENTS,
    EPS,
    REP_READOUT_NODE,
    VALUE_CONTEXT_EDGE,
    VALUE_FACT_EDGE,
    _advance_to_birth,
    _apply_opportunities,
    _arm_contract,
    _bundle_from_arms,
    _candidate_contract,
    _inject_newborn_value,
    _safe_log_ratio,
    _source_summary,
    _state_projection_sha256,
    assess_formal_report,
    verify_target as verify_sg36_target,
)
from .subject_vm_de_novo_static_value_selection_g3 import _alive_rows, _row_by_entity_id

STUDY_SCHEMA = "se-subject-vm-birth-state-horizon-audit-sg37-v1"
ARM_SCHEMA = "se-subject-vm-birth-state-horizon-audit-sg37-arm-v1"
REPORT_SCHEMA = "se-subject-vm-birth-state-horizon-audit-sg37-report-v1"
TARGET_SCHEMA = "se-subject-vm-birth-state-horizon-audit-sg37-target-v1"
CHECKPOINTS = (300, 450, 600)
MAX_FOLLOWUP_TICKS = 600


def _payload_snapshot(*, sim, p, injection: dict[str, Any], arm: str, focal_ids: set[int], focal_births: int,
                      focal_feedback: int, focal_modulation: int, focal_updates: int,
                      focal_rep_eligible: int, focal_rep_attempts: int, focal_rep_successes: int,
                      value_inheritance_mismatch: int, acquisition_gate_mismatch: int,
                      schedule_exact: bool, pre_clone_sha: str, before_body: tuple[float, float, float],
                      after_body: tuple[float, float, float], contract: dict[str, float]) -> dict[str, Any]:
    alive = _alive_rows(sim)
    final_focal = sum(int(sim.entities.entity_id[r]) in focal_ids for r in alive.tolist())
    final_resident = int(alive.size) - int(final_focal)
    resident_at_injection = int(injection["alive_at_injection"]) - 1
    candidate, modulation_cut = _arm_contract(arm)
    return {
        "arm": arm,
        "candidate": "neutral" if modulation_cut else candidate,
        "scaffold_candidate": candidate,
        "modulation_cut": bool(modulation_cut),
        "pre_injection_projection_sha256": pre_clone_sha,
        "newborn_body_state_unchanged": before_body == after_body,
        "candidate_contract": contract,
        "schedule_exact_followup": bool(schedule_exact),
        "focal_births": int(focal_births),
        "focal_unique_lineage_entities": int(len(focal_ids)),
        "focal_reproduction_eligible_decisions": int(focal_rep_eligible),
        "focal_reproduction_attempts": int(focal_rep_attempts),
        "focal_reproduction_successes": int(focal_rep_successes),
        "focal_feedback_routed_events": int(focal_feedback),
        "focal_nonzero_modulation_events": int(focal_modulation),
        "focal_plasticity_update_events": int(focal_updates),
        "value_inheritance_mismatch": int(value_inheritance_mismatch),
        "acquisition_gate_mismatch": int(acquisition_gate_mismatch),
        "final_alive": {"focal": int(final_focal), "resident": int(final_resident)},
        "final_log_focal_resident_ratio": _safe_log_ratio(final_focal, final_resident),
        "initial_log_focal_resident_ratio": _safe_log_ratio(1, resident_at_injection),
        "final_log_expansion_from_injection": float(_safe_log_ratio(final_focal, final_resident) - _safe_log_ratio(1, resident_at_injection)),
        "correct_sign_used": False,
        "correct_action_used": False,
        "observer_output_enters_subject_path": False,
        "fitness_selector_used": False,
        "shared_runtime_changed": False,
    }


def _canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _sha256_file(path: str | Path) -> str:
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_target(target_path: str | Path) -> dict[str, Any]:
    target=json.loads(Path(target_path).read_text(encoding="utf-8"))
    if target.get("schema") != TARGET_SCHEMA:
        raise ValueError("SG-37 target schema mismatch")
    expected=target.get("target_sha256")
    unsigned=dict(target); unsigned.pop("target_sha256",None)
    if expected != _canonical_sha256(unsigned):
        raise ValueError("SG-37 target self-hash mismatch")
    if _sha256_file(target["experiment_source_path"]) != target["experiment_source_sha256"]:
        raise ValueError("SG-37 experiment source SHA mismatch")
    if _sha256_file(target["sg36_formal_report_path"]) != target["sg36_formal_report_sha256"]:
        raise ValueError("SG-37 SG-36 report SHA mismatch")
    if _sha256_file(target["sg36_formal_assessment_path"]) != target["sg36_formal_assessment_sha256"]:
        raise ValueError("SG-37 SG-36 assessment SHA mismatch")
    if _sha256_file(target["sg36_target_path"]) != target["sg36_target_sha256"]:
        raise ValueError("SG-37 SG-36 target SHA mismatch")
    sg36_target=verify_sg36_target(target["sg36_target_path"])
    if sg36_target["target_sha256"] != target["sg36_target_identity"]:
        raise ValueError("SG-37 SG-36 target identity mismatch")
    if _sha256_file(target["development_report_path"]) != target["development_report_sha256"]:
        raise ValueError("SG-37 development report SHA mismatch")
    if tuple(int(v) for v in target["formal_seeds"]) != tuple(int(v) for v in json.loads(Path(target["sg36_formal_report_path"]).read_text(encoding="utf-8"))["formal_seeds"]):
        raise ValueError("SG-37 seed identity changed")
    if tuple(int(v) for v in target["placements"]) != BIRTH_PLACEMENTS or tuple(target["arms"]) != ARMS:
        raise ValueError("SG-37 panel identity changed")
    if tuple(int(v) for v in target["checkpoints"]) != CHECKPOINTS:
        raise ValueError("SG-37 checkpoints changed")
    hashes=target["checkpoint_300_payload_sha256"]
    expected_keys={f"{seed}:{placement}:{arm}" for seed in target["formal_seeds"] for placement in BIRTH_PLACEMENTS for arm in ARMS}
    if set(hashes) != expected_keys:
        raise ValueError("SG-37 frozen checkpoint hash manifest incomplete")
    return target


def run_extended_arm(*, seed: int, placement_index: int, arm: str, expected_checkpoint_300_payload_sha256: str, output_dir: str | Path) -> dict[str, Any]:
    base, p, injection = _advance_to_birth(seed=int(seed), placement_index=int(placement_index))
    sim = base.clone(Path(output_dir))
    pre_clone_sha = _state_projection_sha256(sim)
    if pre_clone_sha != injection["pre_injection_projection_sha256"]:
        raise AssertionError("SG-37 clone changed pre-injection state")
    child_id = int(injection["child_entity_id"])
    row = _row_by_entity_id(sim).get(child_id)
    if row is None:
        raise RuntimeError("SG-37 focal newborn missing before intervention")
    before_body = (float(sim.entities.energy[row]), float(sim.entities.integrity[row]), float(sim.entities.fertility[row]))
    contract = _inject_newborn_value(sim, child_entity_id=child_id, p=p, arm=arm)
    row = _row_by_entity_id(sim).get(child_id)
    assert row is not None
    after_body = (float(sim.entities.energy[row]), float(sim.entities.integrity[row]), float(sim.entities.fertility[row]))
    if before_body != after_body:
        raise AssertionError("SG-37 value injection changed newborn body state")

    focal_ids = {child_id}
    focal_births = 0
    focal_feedback = focal_modulation = focal_updates = 0
    focal_rep_eligible = focal_rep_attempts = focal_rep_successes = 0
    value_inheritance_mismatch = acquisition_gate_mismatch = 0
    schedule_exact = True
    storage = sim.subject_vm.storage
    assert storage is not None
    candidate, modulation_cut = _arm_contract(arm)
    context_gate, fact_gate, modulation_gate = _candidate_contract(candidate, p)
    expected_mod = 0.0 if modulation_cut else modulation_gate
    checkpoints: dict[str, Any] = {}
    start_tick = int(injection["birth_tick"]) + 1

    for offset in range(MAX_FOLLOWUP_TICKS):
        tick = start_tick + offset
        sim.tick = int(tick)
        _, _, exact = _apply_opportunities(sim, p, tick)
        schedule_exact &= bool(exact)
        pre_rows = _alive_rows(sim)
        pre_entity_by_row = {int(r): int(sim.entities.entity_id[r]) for r in pre_rows.tolist()}
        sim.step()

        decision = sim.last_policy_decision
        if decision is not None and decision.action_mask is not None:
            rows = np.asarray(sim.last_active, dtype=np.int32)
            mask = np.asarray(decision.action_mask, dtype=bool)
            for i, r in enumerate(rows.tolist()):
                if pre_entity_by_row.get(int(r)) in focal_ids and bool(mask[i, int(Action.REPRODUCE)]):
                    focal_rep_eligible += 1

        intents, resolutions = sim.last_intents, sim.last_resolutions
        if intents is not None and resolutions is not None:
            actor_ids = np.asarray(intents.carrier_id, dtype=np.uint64)
            actions = np.asarray(intents.action, dtype=np.int16)
            success = np.asarray(resolutions.success, dtype=bool)
            for eid, action, ok in zip(actor_ids.tolist(), actions.tolist(), success.tolist(), strict=True):
                if int(eid) not in focal_ids or int(action) != int(Action.REPRODUCE):
                    continue
                focal_rep_attempts += 1
                focal_rep_successes += int(bool(ok))

        batch = sim.subject_vm.last_feedback_plasticity_batch
        if batch is not None:
            rows = np.asarray(batch.rows, dtype=np.int32)
            for i, r in enumerate(rows.tolist()):
                if pre_entity_by_row.get(int(r)) not in focal_ids:
                    continue
                focal_feedback += int(bool(batch.feedback_routed[i]))
                focal_modulation += int(abs(float(batch.modulation[i])) > EPS)
                focal_updates += int(int(batch.updated_nodes[i]) + int(batch.updated_edges[i]) > 0 or float(batch.applied_l1_delta[i]) > EPS)

        after = _row_by_entity_id(sim)
        plan = sim.last_birth_allocation
        for parent_id, descendant_id in zip(
            np.asarray(plan.requests.parent_entity_ids, dtype=np.uint64).tolist(),
            np.asarray(plan.offspring_entity_ids, dtype=np.uint64).tolist(),
            strict=True,
        ):
            if int(parent_id) not in focal_ids:
                continue
            focal_ids.add(int(descendant_id))
            focal_births += 1
            drow = after.get(int(descendant_id))
            if drow is None:
                continue
            if not np.isclose(float(storage.node_modulation_gate[drow, REP_READOUT_NODE]), expected_mod, atol=EPS):
                value_inheritance_mismatch += 1
            if not np.isclose(float(storage.edge_forward_gate[drow, VALUE_CONTEXT_EDGE]), context_gate, atol=EPS):
                value_inheritance_mismatch += 1
            if not np.isclose(float(storage.edge_forward_gate[drow, VALUE_FACT_EDGE]), fact_gate, atol=EPS):
                value_inheritance_mismatch += 1
            from .subject_vm_context_conditioned_joint_opportunity_sg18 import ACQ_READOUT_NODE
            if not np.isclose(float(storage.node_modulation_gate[drow, ACQ_READOUT_NODE]), p.controlled_readout_gate, atol=EPS):
                acquisition_gate_mismatch += 1

        elapsed = offset + 1
        if elapsed in CHECKPOINTS:
            checkpoints[str(elapsed)] = _payload_snapshot(
                sim=sim, p=p, injection=injection, arm=arm, focal_ids=focal_ids,
                focal_births=focal_births, focal_feedback=focal_feedback,
                focal_modulation=focal_modulation, focal_updates=focal_updates,
                focal_rep_eligible=focal_rep_eligible, focal_rep_attempts=focal_rep_attempts,
                focal_rep_successes=focal_rep_successes, value_inheritance_mismatch=value_inheritance_mismatch,
                acquisition_gate_mismatch=acquisition_gate_mismatch, schedule_exact=schedule_exact,
                pre_clone_sha=pre_clone_sha, before_body=before_body, after_body=after_body, contract=contract,
            )

    checkpoint_300_sha256 = _canonical_sha256(checkpoints["300"])
    checkpoint_300_exact = checkpoint_300_sha256 == expected_checkpoint_300_payload_sha256
    if not checkpoint_300_exact:
        raise AssertionError("SG-37 300-tick checkpoint diverged from frozen SG-36 arm")
    return {
        "schema": ARM_SCHEMA,
        "study_schema": STUDY_SCHEMA,
        "seed": int(seed),
        "placement_index": int(placement_index),
        "arm": arm,
        "parameters": asdict(p),
        "checkpoints": list(CHECKPOINTS),
        "injection": injection,
        "checkpoint_payloads": checkpoints,
        "checkpoint_300_exact_frozen_sg36": True,
        "checkpoint_300_payload_sha256": checkpoint_300_sha256,
        "observer_only": True,
        "shared_runtime_changed": False,
    }


def _checkpoint_report(*, checkpoint: int, arm_records: dict[tuple[int, int, str], dict[str, Any]], seeds: list[int]) -> dict[str, Any]:
    sources = []
    for seed in seeds:
        bundles = []
        for placement in BIRTH_PLACEMENTS:
            synthetic = {}
            for arm in ARMS:
                record = arm_records[(seed, placement, arm)]
                synthetic[arm] = {
                    "injection": record["injection"],
                    "payload": record["checkpoint_payloads"][str(checkpoint)],
                    "parameters": record["parameters"],
                }
            bundles.append(_bundle_from_arms(seed=seed, placement_index=placement, arms=synthetic))
        sources.append(_source_summary(seed=seed, bundles=bundles))
    report = {"sources": sources}
    assessment = assess_formal_report(report)
    return {"checkpoint": int(checkpoint), "sources": sources, "sg36_gate_status": assessment["status"], "sg36_gate_assessment": assessment}


def assemble_audit(*, target_path: str | Path, arm_dir: str | Path, output: str | Path) -> dict[str, Any]:
    target=verify_target(target_path)
    frozen_report = json.loads(Path(target["sg36_formal_report_path"]).read_text(encoding="utf-8"))
    seeds = [int(v) for v in target["formal_seeds"]]
    root = Path(arm_dir)
    records: dict[tuple[int, int, str], dict[str, Any]] = {}
    for seed in seeds:
        for placement in BIRTH_PLACEMENTS:
            for arm in ARMS:
                path = root / f"seed_{seed}__placement_{placement}__{arm}.json"
                d = json.loads(path.read_text(encoding="utf-8"))
                if d.get("schema") != ARM_SCHEMA or int(d["seed"]) != seed or int(d["placement_index"]) != placement or d["arm"] != arm:
                    raise ValueError("SG-37 arm identity mismatch")
                if not d.get("checkpoint_300_exact_frozen_sg36"):
                    raise AssertionError("SG-37 arm lacks exact frozen 300 checkpoint")
                records[(seed, placement, arm)] = d
    checkpoints = [_checkpoint_report(checkpoint=cp, arm_records=records, seeds=seeds) for cp in CHECKPOINTS]
    frozen_300 = checkpoints[0]
    if frozen_300["sources"] != frozen_report["sources"]:
        raise AssertionError("SG-37 assembled 300 source report diverged from frozen SG-36 report")
    statuses = [c["sg36_gate_status"] for c in checkpoints]
    status = "OBSERVER-HORIZON-STABLE-SG36-BOUNDARY" if len(set(statuses)) == 1 else "OBSERVER-HORIZON-SENSITIVE-SG36-BOUNDARY"
    result = {
        "schema": REPORT_SCHEMA,
        "status": status,
        "observer_only": True,
        "source_count": len(seeds),
        "placements_per_source": len(BIRTH_PLACEMENTS),
        "arms_per_placement": len(ARMS),
        "checkpoints": checkpoints,
        "checkpoint_300_exact_arm_count": len(records),
        "checkpoint_300_source_report_exact": True,
        "target_sha256": target["target_sha256"],
        "claim_boundary": "horizon sufficiency of the frozen SG-36 controlled newborn bridge only; no new capability qualification and no lifecycle/value change",
    }
    out = Path(output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


def _cli() -> None:
    parser = argparse.ArgumentParser(description="SG-37 SG-36 horizon sufficiency observer")
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run-arm")
    run.add_argument("--seed", type=int, required=True)
    run.add_argument("--placement", type=int, required=True)
    run.add_argument("--arm", choices=ARMS, required=True)
    run.add_argument("--target", required=True)
    run.add_argument("--output", required=True)
    verify = sub.add_parser("verify-target")
    verify.add_argument("--target", required=True)
    assemble = sub.add_parser("assemble")
    assemble.add_argument("--target", required=True)
    assemble.add_argument("--arm-dir", required=True)
    assemble.add_argument("--output", required=True)
    args = parser.parse_args()
    if args.command == "run-arm":
        out = Path(args.output)
        runtime_dir = out.parent / f".runtime_{args.seed}_{args.placement}_{args.arm}"
        if runtime_dir.exists():
            import shutil
            shutil.rmtree(runtime_dir)
        target=verify_target(args.target)
        key=f"{args.seed}:{args.placement}:{args.arm}"
        payload = run_extended_arm(seed=args.seed, placement_index=args.placement, arm=args.arm, expected_checkpoint_300_payload_sha256=target["checkpoint_300_payload_sha256"][key], output_dir=runtime_dir)
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_suffix(out.suffix + ".tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(out)
        print(json.dumps({"seed": args.seed, "placement": args.placement, "arm": args.arm, "output": str(out)}, ensure_ascii=False), flush=True)
        os._exit(0)
    if args.command == "verify-target":
        target=verify_target(args.target)
        print(json.dumps({"passed":True,"target_sha256":target["target_sha256"]},ensure_ascii=False))
        return
    result = assemble_audit(target_path=args.target, arm_dir=args.arm_dir, output=args.output)
    print(json.dumps({"status": result["status"], "sources": result["source_count"]}, ensure_ascii=False))


if __name__ == "__main__":
    _cli()
