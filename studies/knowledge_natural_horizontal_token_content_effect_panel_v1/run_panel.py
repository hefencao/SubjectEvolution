from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
sys.path[:0] = [str(PROJECT), str(PROJECT / "src"), str(STUDY)]

from contract import (  # noqa: E402
    EXECUTION_SCHEMA,
    LOG_ROOT,
    MAXIMUM_TOTAL_WORLD_STEPS,
    MAX_WORKERS_ALLOWED,
    PHASE_STEPS_PER_SOURCE,
    RAW_SCHEMA,
    RESULT_ROOT,
    SEED_RESULT_SCHEMA,
    SEEDS,
    SOURCE_COUNT,
    TARGET_PATH,
    canonical_sha256,
    file_sha256,
    verify_target,
)
from effect import evaluate_observer_source  # noqa: E402
from se.experiments import catalytic_feedback_network_incubation_f1 as f1  # noqa: E402
from studies.knowledge_natural_horizontal_effect_trace_replay_preflight_v1.preflight import (  # noqa: E402
    EffectCaptureObserver,
    ExactKnowledgeOnHarness,
)
from studies.knowledge_natural_horizontal_token_content_effect_panel_pipeline_preflight_v1.contract import (  # noqa: E402
    EVENT_SCHEMA,
    NATURAL_FIXTURE_KIND,
    aggregate_seed,
    canonical_sha256 as seed_canon,
)


def _event_from_effect(effect: dict[str, Any]) -> dict[str, Any]:
    available = bool(effect["followup_available"])
    event: dict[str, Any] = {
        "schema": EVENT_SCHEMA,
        "fixture_kind": NATURAL_FIXTURE_KIND,
        "source_id": int(effect["source_id"]),
        "source_tick": int(effect["source_tick"]),
        "entity_id": int(effect["entity_id"]),
        "subject_id": int(effect["subject_id"]),
        "token_address": True,
        "content_active": bool(effect["content_active"]),
        "followup_status": "AVAILABLE" if available else "RIGHT_CENSORED",
        "followup_tick": effect["followup_tick"] if available else None,
        "primary_effect_positive": effect["primary_effect_positive"] if available else None,
        "primary_non_direct_max_delta": effect["followup_non_direct_max_delta"] if available else None,
        "source_same_world_non_direct_max_delta": effect["source_same_world_non_direct_max_delta"],
        "source_action_potential_max_delta": effect["source_action_potential_max_delta"],
        "followup_action_potential_max_delta": effect["followup_action_potential_max_delta"],
        "source_all_ingress_non_direct_max_delta": effect["source_all_ingress_non_direct_max_delta"],
        "followup_all_ingress_non_direct_max_delta": effect["followup_all_ingress_non_direct_max_delta"],
        "direct_token_node_count": effect["direct_token_node_count"],
        "direct_nonzero_input_contribution_count": effect[
            "direct_nonzero_input_contribution_count"
        ],
        "internal_microstep_capture_count": effect["internal_microstep_capture_count"],
        "boundary_state_chain_exact": effect["boundary_state_chain_exact"],
        "live_replay_exact": effect["live_replay_exact"],
        "actual_sequence_exact": effect["actual_sequence_exact"],
    }
    event["event_sha256"] = seed_canon(event)
    return event


def run_seed(*, target: Path, result_root: Path, seed: int) -> dict[str, Any]:
    verified = verify_target(target, require_result_roots_absent=False)
    if result_root.resolve() != RESULT_ROOT.resolve():
        raise ValueError("run-seed requires frozen result root")
    if int(seed) not in SEEDS:
        raise ValueError("seed outside frozen fresh76900 token-content panel")
    final = result_root / f"seed_{seed}"
    partial = result_root / f"_partial_seed_{seed}"
    if final.exists() or partial.exists():
        raise FileExistsError("seed output exists; no resume/rerun")
    partial.mkdir(parents=True)

    with tempfile.TemporaryDirectory(prefix=f"se-v0769-{seed}-") as tmp:
        with ExactKnowledgeOnHarness() as harness:
            with EffectCaptureObserver() as observer:
                f1_record = f1._run_arm(
                    seed=int(seed),
                    arm=f1.ARMS[0],
                    output_root=Path(tmp),
                    p=f1.Parameters(),
                )
            harness_summary = harness.summary()
    if int(f1_record["world_ticks"]) != PHASE_STEPS_PER_SOURCE:
        raise RuntimeError("fresh token-content seed exact192 horizon drift")
    if not (
        harness_summary["all_width111"]
        and harness_summary["all_operations"]
        and harness_summary["all_presence065"]
        and harness_summary["all_readback_disabled"]
        and harness_summary["standing_call_count"] == 1
        and harness_summary["ecological_call_count"] == 1
        and harness_summary["standing_owner_values"] == [0.75]
        and harness_summary["ecological_owner_values"] == [0.01]
    ):
        raise RuntimeError("fresh token-content Knowledge-ON F1 profile drift")

    token_source_ids = [
        int(source_id)
        for source_id, source in sorted(observer.sources.items())
        if bool(source["token_address"])
    ]
    effects = [evaluate_observer_source(observer, source_id) for source_id in token_source_ids]
    events = [_event_from_effect(effect) for effect in effects]
    seed_record = aggregate_seed(
        seed=int(seed), events=events, fixture_kind=NATURAL_FIXTURE_KIND
    )
    f1_sha = canonical_sha256(f1_record)
    record: dict[str, Any] = {
        "schema": SEED_RESULT_SCHEMA,
        "target_sha256": verified["target_sha256"],
        "fixture_kind": NATURAL_FIXTURE_KIND,
        "seed": int(seed),
        "world_steps": PHASE_STEPS_PER_SOURCE,
        "fixed_window_complete": True,
        "f1_record_sha256": f1_sha,
        "union_l7_source_count": len(observer.sources),
        "token_source_count": len(token_source_ids),
        "seed_record": seed_record,
        "harness": harness_summary,
        "scientific_assessment_performed": False,
        "effect_breadth_classification_performed": False,
        "seed_replacement_used": False,
        "window_extension_used": False,
        "rate_rescue_used": False,
        "consumed_760_rerun": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    record["record_sha256"] = canonical_sha256(record)
    (partial / "seed_result.json").write_text(
        json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    (partial / "f1_record.json").write_text(
        json.dumps(f1_record, ensure_ascii=False, separators=(",", ":")) + "\n"
    )
    partial.rename(final)
    return record


def resolve_max_workers(requested: int) -> int:
    if requested not in MAX_WORKERS_ALLOWED:
        raise ValueError("max-workers must be exactly 0 or 16")
    if requested == 16:
        return min(16, SOURCE_COUNT)
    return max(1, min(16, int(os.cpu_count() or 1), SOURCE_COUNT))


def _load_seed_result(root: Path, seed: int) -> dict[str, Any]:
    path = root / f"seed_{seed}" / "seed_result.json"
    if not path.exists():
        raise RuntimeError(f"missing final seed result: {seed}")
    return json.loads(path.read_text())


def assemble_raw(*, target: Path, result_root: Path) -> dict[str, Any]:
    verified = verify_target(target, require_result_roots_absent=False)
    rows = [_load_seed_result(result_root, seed) for seed in SEEDS]
    if any(row["target_sha256"] != verified["target_sha256"] for row in rows):
        raise RuntimeError("raw seed target identity mismatch")
    if any(not row["fixed_window_complete"] for row in rows):
        raise RuntimeError("raw seed fixed window incomplete")
    seed_records = [row["seed_record"] for row in rows]
    raw: dict[str, Any] = {
        "schema": RAW_SCHEMA,
        "target_sha256": verified["target_sha256"],
        "source_count": SOURCE_COUNT,
        "world_steps_per_source": PHASE_STEPS_PER_SOURCE,
        "total_world_steps": sum(int(row["world_steps"]) for row in rows),
        "independent_unit_count": sum(
            int(row["seed_record"]["independent_unit_count"]) for row in rows
        ),
        "seed_source_support_count": sum(bool(row["seed_source_support"]) for row in seed_records),
        "seed_evaluable_support_count": sum(
            bool(row["seed_evaluable_support"]) for row in seed_records
        ),
        "seed_effect_support_count": sum(bool(row["seed_effect_support"]) for row in seed_records),
        "token_source_event_count": sum(int(row["source_event_count"]) for row in seed_records),
        "evaluable_event_count": sum(int(row["evaluable_event_count"]) for row in seed_records),
        "right_censored_event_count": sum(
            int(row["right_censored_event_count"]) for row in seed_records
        ),
        "positive_event_count": sum(int(row["positive_event_count"]) for row in seed_records),
        "seed_status_counts": {
            status: sum(row["seed_status"] == status for row in seed_records)
            for status in (
                "SOURCE_ABSENT",
                "SOURCE_PRESENT_RIGHT_CENSORED_ONLY",
                "EVALUABLE_NO_EFFECT",
                "EVALUABLE_EFFECT_PRESENT",
            )
        },
        "seed_records": seed_records,
        "scientific_assessment_performed": False,
        "zero_sparse_broad_classification_performed": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    if raw["total_world_steps"] != MAXIMUM_TOTAL_WORLD_STEPS:
        raise RuntimeError("raw total world-step budget drift")
    if raw["independent_unit_count"] != SOURCE_COUNT:
        raise RuntimeError("raw independent-unit count drift")
    raw["canonical_sha256"] = canonical_sha256(raw)
    return raw


def launch_panel(
    *, target: Path, result_root: Path, log_root: Path, max_workers: int
) -> dict[str, Any]:
    verified = verify_target(target, require_result_roots_absent=True)
    if result_root.resolve() != RESULT_ROOT.resolve() or log_root.resolve() != LOG_ROOT.resolve():
        raise ValueError("run-panel requires frozen result/log roots")
    result_root.mkdir(parents=True)
    log_root.mkdir(parents=True)
    workers = resolve_max_workers(max_workers)
    pending = list(SEEDS)
    active: dict[int, tuple[subprocess.Popen[Any], Any, Any]] = {}
    completed: list[int] = []
    failure: tuple[int, int] | None = None
    script = Path(__file__).resolve()
    started = time.time()
    while pending or active:
        while pending and len(active) < workers and failure is None:
            seed = pending.pop(0)
            stdout = (log_root / f"seed_{seed}.stdout.log").open("w")
            stderr = (log_root / f"seed_{seed}.stderr.log").open("w")
            proc = subprocess.Popen(
                [
                    sys.executable,
                    str(script),
                    "run-seed",
                    "--target",
                    str(target),
                    "--result-root",
                    str(result_root),
                    "--seed",
                    str(seed),
                ],
                cwd=PROJECT,
                stdout=stdout,
                stderr=stderr,
                start_new_session=True,
            )
            active[seed] = (proc, stdout, stderr)
        for seed, (proc, stdout, stderr) in list(active.items()):
            rc = proc.poll()
            if rc is None:
                continue
            stdout.close(); stderr.close(); active.pop(seed)
            if rc != 0 and failure is None:
                failure = (seed, int(rc))
            elif rc == 0:
                completed.append(seed)
        if failure is not None:
            for proc, stdout, stderr in active.values():
                if proc.poll() is None:
                    try:
                        os.killpg(proc.pid, 15)
                    except ProcessLookupError:
                        pass
            for proc, stdout, stderr in active.values():
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    if proc.poll() is None:
                        try:
                            os.killpg(proc.pid, 9)
                        except ProcessLookupError:
                            pass
                    proc.wait()
                if not stdout.closed: stdout.close()
                if not stderr.closed: stderr.close()
            raise RuntimeError(
                f"seed {failure[0]} failed rc={failure[1]}; fresh panel halted; no automatic rerun"
            )
        if active:
            time.sleep(0.05)

    raw = assemble_raw(target=target, result_root=result_root)
    raw_tmp = result_root / "_raw.json"
    raw_path = result_root / "raw.json"
    raw_tmp.write_text(json.dumps(raw, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    raw_tmp.rename(raw_path)
    execution: dict[str, Any] = {
        "schema": EXECUTION_SCHEMA,
        "target_sha256": verified["target_sha256"],
        "source_count": SOURCE_COUNT,
        "completed_seeds": sorted(completed),
        "max_workers_requested": int(max_workers),
        "max_workers_resolved": workers,
        "elapsed_seconds": float(time.time() - started),
        "top_level_raw_invocation_count": 1,
        "raw_file_sha256": file_sha256(raw_path),
        "raw_canonical_sha256": raw["canonical_sha256"],
        "assessment_performed": False,
        "automatic_rerun_or_resume": False,
    }
    execution["canonical_sha256"] = canonical_sha256(execution)
    (result_root / "execution.json").write_text(
        json.dumps(execution, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    return execution


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    seed_parser = sub.add_parser("run-seed")
    seed_parser.add_argument("--target", type=Path, required=True)
    seed_parser.add_argument("--result-root", type=Path, required=True)
    seed_parser.add_argument("--seed", type=int, required=True)
    panel_parser = sub.add_parser("run-panel")
    panel_parser.add_argument("--target", type=Path, default=TARGET_PATH)
    panel_parser.add_argument("--result-root", type=Path, default=RESULT_ROOT)
    panel_parser.add_argument("--log-root", type=Path, default=LOG_ROOT)
    panel_parser.add_argument("--max-workers", type=int, choices=MAX_WORKERS_ALLOWED, default=16)
    args = parser.parse_args()
    if args.command == "run-seed":
        value = run_seed(target=args.target, result_root=args.result_root, seed=args.seed)
        print(json.dumps({"seed": value["seed"], "status": value["seed_record"]["seed_status"]}))
        return
    value = launch_panel(
        target=args.target,
        result_root=args.result_root,
        log_root=args.log_root,
        max_workers=args.max_workers,
    )
    print(json.dumps(value, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
