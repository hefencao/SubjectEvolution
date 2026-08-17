"""TA-01 observer-only ThoughtEvent attribution trace audit.

Reruns the frozen SG-44 controlled-value physical fixture without changing the
SubjectVM/runtime or the SG-38 learning path.  Observer wrappers record the
actual early/late Action-ThoughtEvent ticks, parent/root ticks, delayed feedback
tick, edge eligibility state and the per-feedback learned-edge alignment delta.

The audit is descriptive.  It does not claim arbitrary-history addressing and
it does not authorize a selector or new credit mechanism.
"""
from __future__ import annotations

from dataclasses import dataclass
import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from . import subject_vm_original_thought_attribution_sg38 as sg38
from .subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..subject_vm import resolve_causal_action_thought_ancestry

STAGE = "ATTR-TRACE-01"
TARGET_SCHEMA = "se-subject-vm-thought-attribution-trace-audit-target-v1"
RECORD_SCHEMA = "se-subject-vm-thought-attribution-trace-audit-record-v1"
REPORT_SCHEMA = "se-subject-vm-thought-attribution-trace-audit-report-v1"
SG44_TARGET = Path("protocols/targets/subject_vm_original_attribution_distributed_boundary_sg44_v1.json")
WORLDS = sg38.WORLDS
RECODINGS = sg38.RECODINGS
ARM = "intact"


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _event_tick(arena: Any, row: int, event_id: int) -> int:
    matches = np.argwhere(
        np.asarray(arena.event_valid[row], dtype=bool)
        & (np.asarray(arena.event_id[row], dtype=np.uint64) == np.uint64(int(event_id)))
    )
    if matches.size != 1:
        raise RuntimeError(f"TA-01 expected one retained ThoughtEvent for {event_id}")
    return int(arena.event_tick[row, int(matches[0, 0])])


def _source_paths() -> tuple[str, ...]:
    return (
        "src/se/experiments/subject_vm_thought_attribution_trace_audit_ta01.py",
        "src/se/experiments/subject_vm_original_thought_attribution_sg38.py",
        "src/se/experiments/subject_vm_original_attribution_distributed_boundary_sg44.py",
        "src/se/subject_vm/thought_event_causal_ancestry.py",
        "protocols/targets/subject_vm_original_attribution_distributed_boundary_sg44_v1.json",
        "docs/迭代/v0.193_思维链分层归因主实验链路.md",
        "studies/d1z_subject_vm_thought_attribution_trace_audit_ta01_v1/run_audit_processes.py",
        "docs/迭代/v0.193_SG57_关闭前最小归因审计与物理种子复现.md",
    )


def target_payload() -> dict[str, Any]:
    sg44 = json.loads(SG44_TARGET.read_text(encoding="utf-8"))
    seeds = [int(v) for v in sg44["formal_seeds"]]
    if len(seeds) != 8 or len(set(seeds)) != 8:
        raise ValueError("TA-01 requires the eight frozen SG-44 formal seeds")
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "source_capability": "SG-44 bounded controlled-value distributed early/late ThoughtEvent attribution",
        "seeds": seeds,
        "worlds": list(WORLDS),
        "recodings": list(RECODINGS),
        "arm": ARM,
        "training_episodes": 48,
        "trace_contract": {
            "subject_path_changed": False,
            "selector_added": False,
            "records_action_thought_tick": True,
            "records_parent_root_tick": True,
            "records_feedback_event_tick": True,
            "records_edge_eligibility_before_feedback": True,
            "records_per_feedback_stage_alignment_delta": True,
            "arbitrary_history_claim": False,
        },
        "evidence_class": "POST_FORMAL_OBSERVER_AUDIT",
    }


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    old = Path.cwd()
    import os
    try:
        os.chdir(project)
        core = target_payload()
    finally:
        os.chdir(old)
    identity = []
    for rel in _source_paths():
        path = project / rel
        if not path.is_file():
            raise FileNotFoundError(path)
        identity.append({"path": rel, "sha256": _sha256_file(path)})
    payload = {**core, "source_identity": identity}
    payload["canonical_sha256"] = _canonical_sha256(payload)
    _write_json(output, payload)
    return payload


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    payload = json.loads(target.read_text(encoding="utf-8"))
    canon = str(payload.get("canonical_sha256", ""))
    if _canonical_sha256({k: v for k, v in payload.items() if k != "canonical_sha256"}) != canon:
        raise ValueError("TA-01 target canonical SHA mismatch")
    old = Path.cwd()
    import os
    try:
        os.chdir(project)
        core = target_payload()
    finally:
        os.chdir(old)
    if {k: v for k, v in payload.items() if k not in {"canonical_sha256", "source_identity"}} != core:
        raise ValueError("TA-01 scientific target payload drift")
    for row in payload["source_identity"]:
        if _sha256_file(project / row["path"]) != row["sha256"]:
            raise ValueError(f"TA-01 frozen source changed: {row['path']}")
    return {"status": "VERIFIED", "target_sha256": canon, "source_count": len(payload["source_identity"])}


def _stage_alignment_delta(edges_before: np.ndarray, edges_after: np.ndarray, *, stage: str, recoding: str) -> float:
    contained_action = int(sg38._contained_action(recoding))
    contained_node = sg38.ACTION_NODE_A if contained_action == int(sg38.Action.REST) else sg38.ACTION_NODE_B
    exposed_node = sg38.ACTION_NODE_B if contained_node == sg38.ACTION_NODE_A else sg38.ACTION_NODE_A
    edge_by = {
        (sg38.EARLY_STAGE, sg38.ACTION_NODE_A): sg38.EDGE_A_TO_ACTION_A,
        (sg38.EARLY_STAGE, sg38.ACTION_NODE_B): sg38.EDGE_A_TO_ACTION_B,
        (sg38.LATE_STAGE, sg38.ACTION_NODE_A): sg38.EDGE_B_TO_ACTION_A,
        (sg38.LATE_STAGE, sg38.ACTION_NODE_B): sg38.EDGE_B_TO_ACTION_B,
    }
    b = float(edges_before[edge_by[(stage, contained_node)]]) - float(edges_before[edge_by[(stage, exposed_node)]])
    a = float(edges_after[edge_by[(stage, contained_node)]]) - float(edges_after[edge_by[(stage, exposed_node)]])
    return a - b


def run_trace_record(*, seed: int, world: str, recoding: str, runtime_dir: Path, target: dict[str, Any]) -> dict[str, Any]:
    if int(seed) not in [int(v) for v in target["seeds"]] or world not in WORLDS or recoding not in RECODINGS:
        raise ValueError("TA-01 record outside frozen panel")
    original_stage = sg38._stage_action
    original_commit = sg38._commit_existence_feedback
    original_feedback = sg38._feedback_step
    stage_calls: dict[int, list[dict[str, Any]]] = {}
    pending: dict[int, dict[str, Any]] = {}
    traces: list[dict[str, Any]] = []

    def stage_wrapper(sim: Any, **kwargs: Any):
        action, action_event_id, thought_event_id = original_stage(sim, **kwargs)
        responder = int(kwargs["responder"])
        arena = sim.subject_vm.thought_event_arena
        if arena is None:
            raise RuntimeError("TA-01 requires ThoughtEvent arena")
        thought_tick = _event_tick(arena, responder, int(thought_event_id))
        root_tick = _event_tick(arena, responder, int(kwargs["root_event_id"]))
        subject_id = int(sim.entities.primary_subject_id[responder])
        ancestry = resolve_causal_action_thought_ancestry(
            arena,
            subject_id=subject_id,
            source_action_event_id=int(action_event_id),
            max_depth=8,
        )
        stage_calls.setdefault(id(sim), []).append({
            "stage": str(kwargs["stage"]),
            "action": int(action),
            "action_event_id": int(action_event_id),
            "thought_event_id": int(thought_event_id),
            "action_event_matches_latest_thought": int(action_event_id) == int(thought_event_id),
            "thought_tick": int(thought_tick),
            "root_event_id": int(kwargs["root_event_id"]),
            "root_tick": int(root_tick),
            "recall_enabled": bool(kwargs["recall_enabled"]),
            "ancestry": [
                {
                    "event_id": int(node.event_id),
                    "tick": int(node.tick),
                    "depth": int(node.depth),
                    "parent_event_ids": [int(v) for v in node.parent_event_ids],
                }
                for node in ancestry.nodes
            ],
        })
        return action, action_event_id, thought_event_id

    def commit_wrapper(sim: Any, **kwargs: Any):
        result = original_commit(sim, **kwargs)
        responder = int(kwargs["responder"])
        storage = sim.subject_vm.storage
        assert storage is not None
        pending[id(sim)] = {
            "feedback_event_id": int(storage.feedback_event_id[responder]),
            "feedback_event_tick": int(storage.feedback_event_tick[responder]),
            "sim_tick_after_feedback_commit": int(sim.tick),
        }
        return result

    def feedback_wrapper(sim: Any, **kwargs: Any):
        responder = int(kwargs["responder"])
        storage = sim.subject_vm.storage
        assert storage is not None
        key = id(sim)
        calls = stage_calls.get(key, [])[-2:]
        if len(calls) != 2 or [row["stage"] for row in calls] != [sg38.EARLY_STAGE, sg38.LATE_STAGE]:
            raise RuntimeError("TA-01 expected exactly the current early/late stage calls before feedback")
        before = storage.edge_learned_forward_gate_delta[responder, :4].astype(np.float64).copy()
        elig_value = storage.eligibility_value[responder, :4].astype(np.float64).copy()
        elig_age = storage.eligibility_age[responder, :4].astype(np.int64).copy()
        meta = pending.get(key)
        if meta is None:
            raise RuntimeError("TA-01 missing delayed feedback metadata")
        result = original_feedback(sim, **kwargs)
        after = storage.edge_learned_forward_gate_delta[responder, :4].astype(np.float64).copy()
        by_stage = {row["stage"]: row for row in calls}
        causal_stage = sg38.EARLY_STAGE if world == "exposure-causal" else sg38.LATE_STAGE
        other_stage = sg38.LATE_STAGE if causal_stage == sg38.EARLY_STAGE else sg38.EARLY_STAGE
        stage_trace: dict[str, Any] = {}
        for stage in (sg38.EARLY_STAGE, sg38.LATE_STAGE):
            row = by_stage[stage]
            edge_indices = (
                (sg38.EDGE_A_TO_ACTION_A, sg38.EDGE_A_TO_ACTION_B)
                if stage == sg38.EARLY_STAGE
                else (sg38.EDGE_B_TO_ACTION_A, sg38.EDGE_B_TO_ACTION_B)
            )
            stage_trace[stage] = {
                **row,
                "thought_lag_to_feedback": int(meta["feedback_event_tick"] - row["thought_tick"]),
                "root_lag_to_feedback": int(meta["feedback_event_tick"] - row["root_tick"]),
                "eligibility_values_before_feedback": [float(elig_value[i]) for i in edge_indices],
                "eligibility_ages_before_feedback": [int(elig_age[i]) for i in edge_indices],
                "alignment_delta_from_feedback": float(_stage_alignment_delta(before, after, stage=stage, recoding=recoding)),
            }
        traces.append({
            **meta,
            "sim_tick_after_feedback_step": int(sim.tick),
            "causal_stage": causal_stage,
            "noncausal_stage": other_stage,
            "edges_before": [float(v) for v in before.tolist()],
            "edges_after": [float(v) for v in after.tolist()],
            "edge_l1_delta": float(np.sum(np.abs(after - before), dtype=np.float64)),
            "feedback_result": dict(result),
            "stages": stage_trace,
        })
        return result

    sg38._stage_action = stage_wrapper
    sg38._commit_existence_feedback = commit_wrapper
    sg38._feedback_step = feedback_wrapper
    try:
        raw = sg38._run_record(
            seed=int(seed),
            world=world,
            recoding=recoding,
            arm=ARM,
            runtime_dir=runtime_dir,
            p=sg38.Parameters(seeds=(int(seed),)),
        )
    finally:
        sg38._stage_action = original_stage
        sg38._commit_existence_feedback = original_commit
        sg38._feedback_step = original_feedback

    if len(traces) != len(raw["episodes"]) or len(raw["episodes"]) != 48:
        raise RuntimeError("TA-01 trace/episode count mismatch")
    episodes = []
    for episode, trace in zip(raw["episodes"], traces):
        causal_stage = str(episode["expected_causal_stage"])
        stage = trace["stages"][causal_stage]
        if int(stage["action_event_id"]) != int(episode["expected_causal_action_event_id"]):
            raise RuntimeError("TA-01 causal Action-ThoughtEvent identity drift")
        episodes.append({
            "episode": int(episode["episode"]),
            "loss": bool(episode["loss"]),
            "settled_amount": float(episode["settled_amount"]),
            "causal_ground_truth_exact": bool(episode["causal_ground_truth_exact"]),
            "causal_thought_found": bool(episode["causal_thought_found"]),
            **trace,
        })
    return {
        "schema": RECORD_SCHEMA,
        "stage": STAGE,
        "status": "TRACE-AUDIT-RECORD-COMPLETE",
        "target_sha256": str(target["canonical_sha256"]),
        "seed": int(seed),
        "world": world,
        "recoding": recoding,
        "arm": ARM,
        "observer_only": True,
        "subject_path_changed": False,
        "raw_sg38_record": raw,
        "episodes": episodes,
    }


def _hist(values: list[int]) -> dict[str, int]:
    out: dict[str, int] = {}
    for value in values:
        out[str(int(value))] = out.get(str(int(value)), 0) + 1
    return dict(sorted(out.items(), key=lambda kv: int(kv[0])))


def assemble_audit(*, record_dir: Path, output: Path, target: dict[str, Any]) -> dict[str, Any]:
    records = []
    for seed in target["seeds"]:
        for world in target["worlds"]:
            for recoding in target["recodings"]:
                path = record_dir / f"{seed}__{world}__{recoding}.json"
                row = json.loads(path.read_text(encoding="utf-8"))
                if row.get("schema") != RECORD_SCHEMA or row.get("target_sha256") != target["canonical_sha256"]:
                    raise ValueError(f"TA-01 record identity mismatch: {path.name}")
                records.append(row)
    causal_lags: list[int] = []
    noncausal_lags: list[int] = []
    causal_root_lags: list[int] = []
    noncausal_root_lags: list[int] = []
    causal_credit = 0.0
    noncausal_credit = 0.0
    causal_abs = 0.0
    noncausal_abs = 0.0
    routed = 0
    causal_higher = 0
    nonzero_credit_episodes = 0
    per_record = []
    for record in records:
        rc = rn = 0.0
        record_routed = 0
        for episode in record["episodes"]:
            c = episode["causal_stage"]
            n = episode["noncausal_stage"]
            cs = episode["stages"][c]
            ns = episode["stages"][n]
            causal_lags.append(int(cs["thought_lag_to_feedback"]))
            noncausal_lags.append(int(ns["thought_lag_to_feedback"]))
            causal_root_lags.append(int(cs["root_lag_to_feedback"]))
            noncausal_root_lags.append(int(ns["root_lag_to_feedback"]))
            cd = float(cs["alignment_delta_from_feedback"])
            nd = float(ns["alignment_delta_from_feedback"])
            if bool(episode["feedback_result"]["feedback_routed"]):
                routed += 1
                record_routed += 1
                causal_credit += cd
                noncausal_credit += nd
                causal_abs += abs(cd)
                noncausal_abs += abs(nd)
                rc += cd
                rn += nd
                if abs(cd) + abs(nd) > 1e-12:
                    nonzero_credit_episodes += 1
                    causal_higher += int(cd > nd)
        raw = record["raw_sg38_record"]
        per_record.append({
            "seed": int(record["seed"]),
            "world": record["world"],
            "recoding": record["recoding"],
            "feedback_routed_episodes": record_routed,
            "incremental_causal_alignment_sum": float(rc),
            "incremental_noncausal_alignment_sum": float(rn),
            "final_causal_edge_alignment": float(raw["causal_edge_alignment"]),
            "final_noncausal_edge_alignment": float(raw["noncausal_edge_alignment"]),
            "causal_physical_gain": float(raw["causal_contained_gain"]),
            "noncausal_physical_gain": float(raw["noncausal_contained_gain"]),
        })
    total_abs = causal_abs + noncausal_abs
    report = {
        "schema": REPORT_SCHEMA,
        "stage": STAGE,
        "status": "COMPLETE-DESCRIPTIVE-OBSERVER-AUDIT",
        "target_sha256": str(target["canonical_sha256"]),
        "record_count": len(records),
        "episode_count": sum(len(r["episodes"]) for r in records),
        "feedback_routed_episode_count": routed,
        "causal_action_thought_lag_histogram": _hist(causal_lags),
        "noncausal_action_thought_lag_histogram": _hist(noncausal_lags),
        "causal_root_thought_lag_histogram": _hist(causal_root_lags),
        "noncausal_root_thought_lag_histogram": _hist(noncausal_root_lags),
        "incremental_alignment_credit": {
            "causal_signed_sum": float(causal_credit),
            "noncausal_signed_sum": float(noncausal_credit),
            "causal_abs_sum": float(causal_abs),
            "noncausal_abs_sum": float(noncausal_abs),
            "causal_abs_share": float(causal_abs / total_abs) if total_abs > 0 else None,
            "causal_higher_fraction_among_nonzero_credit_episodes": float(causal_higher / nonzero_credit_episodes) if nonzero_credit_episodes else None,
            "nonzero_credit_episode_count": nonzero_credit_episodes,
        },
        "records": per_record,
        "claim_boundary": {
            "observer_only": True,
            "subject_path_changed": False,
            "two_locus_early_late_only": True,
            "arbitrary_history_or_topk_attribution_qualified": False,
            "knowledge_vs_feedback_decomposition_measured": False,
        },
    }
    _write_json(output, report)
    return report


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("write-target"); p.add_argument("--project", type=Path, default=Path(".")); p.add_argument("--output", type=Path, required=True)
    p = sub.add_parser("verify-target"); p.add_argument("--project", type=Path, default=Path(".")); p.add_argument("--target", type=Path, required=True)
    p = sub.add_parser("record"); p.add_argument("--project", type=Path, default=Path(".")); p.add_argument("--target", type=Path, required=True); p.add_argument("--seed", type=int, required=True); p.add_argument("--world", choices=WORLDS, required=True); p.add_argument("--recoding", choices=RECODINGS, required=True); p.add_argument("--runtime-dir", type=Path, required=True); p.add_argument("--output", type=Path, required=True)
    p = sub.add_parser("assemble"); p.add_argument("--project", type=Path, default=Path(".")); p.add_argument("--target", type=Path, required=True); p.add_argument("--record-dir", type=Path, required=True); p.add_argument("--output", type=Path, required=True)
    a = ap.parse_args(); project = a.project.resolve()
    if a.command == "write-target":
        print(json.dumps({"target_sha256": write_target(project=project, output=a.output)["canonical_sha256"]})); return
    target = json.loads(a.target.read_text(encoding="utf-8")); verify_target(project=project, target=a.target)
    if a.command == "verify-target": print(json.dumps(verify_target(project=project, target=a.target), indent=2)); return
    if a.command == "record": _write_json(a.output, run_trace_record(seed=a.seed, world=a.world, recoding=a.recoding, runtime_dir=a.runtime_dir, target=target)); return
    report = assemble_audit(record_dir=a.record_dir, output=a.output, target=target); print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
