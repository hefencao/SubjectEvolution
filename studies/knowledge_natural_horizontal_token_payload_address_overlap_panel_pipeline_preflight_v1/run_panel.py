from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
from typing import Any

PROJECT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(PROJECT), str(PROJECT / "src")]

from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from studies.knowledge_natural_horizontal_exposure_pipeline_preflight_v1.preflight import (
    ExactKnowledgeOnHarness,
)
from studies.knowledge_natural_horizontal_token_payload_address_overlap_observer_preflight_v1.preflight import (
    PayloadAddressOverlapObserver,
    _join_summary,
)
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import (
    EXECUTION_SCHEMA,
    EXPECTED_DEVELOPMENT_F1_SHA256,
    HISTORICAL_IDENTITY_KIND,
    MAX_WORKERS_ALLOWED,
    NATURAL_FIXTURE_KIND,
    PHASE_STEPS_PER_SOURCE,
    aggregate_raw,
    aggregate_seed,
    build_event,
    canonical_sha256,
    file_sha256,
    verify_target,
)



def _harness_exact(summary: dict[str, Any]) -> bool:
    return bool(
        summary["all_width111"]
        and summary["all_operations"]
        and summary["all_presence065"]
        and summary["all_readback_disabled"]
        and summary["standing_call_count"] == 1
        and summary["ecological_call_count"] == 1
        and summary["standing_owner_values"] == [0.75]
        and summary["ecological_owner_values"] == [0.01]
    )


def _events_from_observer(*, seed: int, observer: dict[str, Any]) -> list[dict[str, Any]]:
    freeze = observer["freeze_records"]
    graph = observer["graph_records"]
    freeze_by_action = {int(row["source_action_event_id"]): row for row in freeze}
    if len(freeze_by_action) != len(freeze):
        raise RuntimeError("overlap worker freeze source-Action identities are not unique")
    events: list[dict[str, Any]] = []
    physical_ids: set[int] = set()
    for row in graph:
        physical_id = int(row["physical_signal_event_id"])
        if physical_id in physical_ids:
            raise RuntimeError("overlap worker graph physical event identity duplicated")
        physical_ids.add(physical_id)
        source_action = int(row["source_action_event_id"])
        frozen = freeze_by_action.get(source_action)
        if frozen is None:
            raise RuntimeError("overlap worker graph ingress cannot join sender freeze")
        if row["ingress_payload_nonzero_mask"] != frozen["frozen_payload_nonzero_mask"]:
            raise RuntimeError("overlap worker graph payload support differs from frozen packet")
        events.append(
            build_event(
                seed=int(seed),
                fixture_kind=NATURAL_FIXTURE_KIND,
                physical_signal_event_id=physical_id,
                source_action_event_id=source_action,
                tick=int(row["tick"]),
                receiver_entity_id=int(row["receiver_entity_id"]),
                receiver_subject_id=int(row["receiver_subject_id"]),
                source_subject_id=int(row["source_subject_id"]),
                sender_float_nonzero_mask=frozen["sender_float_nonzero_mask"],
                quantized_payload_nonzero_mask=frozen["frozen_payload_nonzero_mask"],
                receiver_token_address_mask=row["receiver_token_address_mask"],
            )
        )
    return events


def run_seed(*, target_path: Path, seed: int) -> dict[str, Any]:
    target = verify_target(target_path, require_output_absent=False)
    seeds = [int(value) for value in target["seeds"]]
    if int(seed) not in seeds:
        raise ValueError("overlap worker seed is outside frozen target")
    if target["fixture_kind"] != NATURAL_FIXTURE_KIND:
        raise ValueError("overlap Simulation worker only accepts NATURAL_F1 targets")
    result_root = Path(target["result_root"]).resolve()
    final = result_root / f"seed_{seed}"
    partial = result_root / f"_partial_seed_{seed}"
    if final.exists() or partial.exists():
        raise FileExistsError("overlap worker output exists; resume/rerun is forbidden")
    partial.mkdir(parents=True)

    with tempfile.TemporaryDirectory(prefix=f"se-overlap-{seed}-") as tmp:
        with ExactKnowledgeOnHarness() as harness:
            with PayloadAddressOverlapObserver() as observer:
                f1_record = f1._run_arm(
                    seed=int(seed),
                    arm=f1.ARMS[0],
                    output_root=Path(tmp),
                    p=f1.Parameters(),
                )
            harness_summary = harness.summary()
    if int(f1_record["world_ticks"]) != PHASE_STEPS_PER_SOURCE:
        raise RuntimeError("overlap worker exact192 horizon drift")
    if not _harness_exact(harness_summary):
        raise RuntimeError("overlap worker Knowledge-ON F1 harness drift")

    observer_payload = observer.payload()
    stage_summary = _join_summary(observer_payload)
    if not (
        stage_summary["delivered_payload_matches_frozen_by_source_action_count"]
        == stage_summary["delivered_packet_count"]
        and stage_summary["ingress_payload_matches_delivery_by_physical_event_count"]
        == stage_summary["ingress_packet_count"]
        and stage_summary["graph_payload_matches_ingress_by_physical_event_count"]
        == stage_summary["graph_ingress_record_count"]
        == stage_summary["ingress_packet_count"]
    ):
        raise RuntimeError("overlap worker post-quantization identity join drift")
    events = _events_from_observer(seed=int(seed), observer=observer_payload)
    seed_record = aggregate_seed(
        seed=int(seed),
        fixture_kind=NATURAL_FIXTURE_KIND,
        events=events,
        stage_summary=stage_summary,
    )
    f1_sha = canonical_sha256(f1_record)
    if (
        target["identity_kind"] == HISTORICAL_IDENTITY_KIND
        and f1_sha != EXPECTED_DEVELOPMENT_F1_SHA256
    ):
        raise RuntimeError("historical overlap worker F1 record drift")

    record: dict[str, Any] = {
        "schema": "se-knowledge-natural-horizontal-token-payload-address-overlap-worker-result-v1",
        "target_sha256": str(target["canonical_sha256"]),
        "identity_kind": str(target["identity_kind"]),
        "fixture_kind": NATURAL_FIXTURE_KIND,
        "seed": int(seed),
        "world_steps": PHASE_STEPS_PER_SOURCE,
        "fixed_window_complete": True,
        "worker_pid": int(os.getpid()),
        "f1_record_sha256": f1_sha,
        "harness": harness_summary,
        "observer_call_counts": dict(observer_payload["call_counts"]),
        "seed_record": seed_record,
        "scientific_assessment_performed": False,
        "zero_sparse_broad_classification_performed": False,
        "seed_replacement_used": False,
        "window_extension_used": False,
        "forced_token_or_address_used": False,
        "fresh_identity": bool(target["fresh_identity_selected"]),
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


def resolve_max_workers(requested: int, source_count: int) -> int:
    if int(requested) not in MAX_WORKERS_ALLOWED:
        raise ValueError("max-workers must be exactly0 or16")
    if int(requested) == 16:
        return max(1, min(16, int(source_count)))
    return max(1, min(16, int(os.cpu_count() or 1), int(source_count)))


def _load_seed_result(result_root: Path, seed: int) -> dict[str, Any]:
    path = result_root / f"seed_{seed}" / "seed_result.json"
    if not path.is_file():
        raise RuntimeError(f"overlap final seed result missing: {seed}")
    record = json.loads(path.read_text())
    frozen = str(record.get("record_sha256", ""))
    unsigned = dict(record)
    unsigned.pop("record_sha256", None)
    if canonical_sha256(unsigned) != frozen:
        raise RuntimeError(f"overlap worker result canonical drift: {seed}")
    return record


def assemble_raw(*, target_path: Path) -> dict[str, Any]:
    target = verify_target(target_path, require_output_absent=False)
    result_root = Path(target["result_root"]).resolve()
    records = [_load_seed_result(result_root, int(seed)) for seed in target["seeds"]]
    if any(record["target_sha256"] != target["canonical_sha256"] for record in records):
        raise RuntimeError("overlap worker target identity drift during raw assembly")
    if any(not bool(record["fixed_window_complete"]) for record in records):
        raise RuntimeError("overlap raw assembly found incomplete fixed window")
    return aggregate_raw(target, [record["seed_record"] for record in records])


def _terminate_active(active: dict[int, tuple[subprocess.Popen[Any], Any, Any]]) -> None:
    for proc, _stdout, _stderr in active.values():
        if proc.poll() is None:
            try:
                os.killpg(proc.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
    for proc, stdout, stderr in active.values():
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            if proc.poll() is None:
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            proc.wait()
        if not stdout.closed:
            stdout.close()
        if not stderr.closed:
            stderr.close()


def launch_panel(*, target_path: Path, max_workers: int) -> dict[str, Any]:
    target_path = Path(target_path).resolve()
    target = verify_target(target_path, require_output_absent=True)
    result_root = Path(target["result_root"]).resolve()
    log_root = Path(target["log_root"]).resolve()
    result_root.mkdir(parents=True)
    log_root.mkdir(parents=True)
    seeds = [int(value) for value in target["seeds"]]
    workers = resolve_max_workers(int(max_workers), len(seeds))
    pending = list(seeds)
    active: dict[int, tuple[subprocess.Popen[Any], Any, Any]] = {}
    completed: list[int] = []
    started = time.time()
    script = Path(__file__).resolve()

    while pending or active:
        while pending and len(active) < workers:
            seed = pending.pop(0)
            stdout = (log_root / f"seed_{seed}.stdout.log").open("w")
            stderr = (log_root / f"seed_{seed}.stderr.log").open("w")
            proc = subprocess.Popen(
                [
                    sys.executable,
                    str(script),
                    "run-seed",
                    "--target",
                    str(target_path),
                    "--seed",
                    str(seed),
                ],
                cwd=PROJECT,
                stdout=stdout,
                stderr=stderr,
                start_new_session=True,
            )
            active[seed] = (proc, stdout, stderr)
        failure: tuple[int, int] | None = None
        for seed, (proc, stdout, stderr) in list(active.items()):
            rc = proc.poll()
            if rc is None:
                continue
            stdout.close()
            stderr.close()
            active.pop(seed)
            if rc != 0:
                failure = (seed, int(rc))
                break
            completed.append(seed)
        if failure is not None:
            _terminate_active(active)
            raise RuntimeError(
                f"overlap seed {failure[0]} failed rc={failure[1]}; panel halted without rerun"
            )
        if active:
            time.sleep(0.05)

    raw = assemble_raw(target_path=target_path)
    raw_tmp = result_root / "_raw.json"
    raw_path = result_root / "raw.json"
    raw_tmp.write_text(json.dumps(raw, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    raw_tmp.rename(raw_path)
    worker_pids = [
        int(_load_seed_result(result_root, seed)["worker_pid"]) for seed in seeds
    ]
    execution: dict[str, Any] = {
        "schema": EXECUTION_SCHEMA,
        "target_sha256": str(target["canonical_sha256"]),
        "identity_kind": str(target["identity_kind"]),
        "source_count": len(seeds),
        "completed_seeds": sorted(completed),
        "worker_pids": worker_pids,
        "max_workers_requested": int(max_workers),
        "max_workers_resolved": workers,
        "elapsed_seconds": float(time.time() - started),
        "top_level_raw_invocation_count": 1,
        "raw_file_sha256": file_sha256(raw_path),
        "raw_canonical_sha256": str(raw["canonical_sha256"]),
        "scientific_assessment_performed": False,
        "zero_sparse_broad_classification_performed": False,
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
    seed_parser.add_argument("--seed", type=int, required=True)
    panel_parser = sub.add_parser("run-panel")
    panel_parser.add_argument("--target", type=Path, required=True)
    panel_parser.add_argument(
        "--max-workers", type=int, choices=MAX_WORKERS_ALLOWED, default=16
    )
    args = parser.parse_args()
    if args.command == "run-seed":
        value = run_seed(target_path=args.target, seed=args.seed)
        print(
            json.dumps(
                {
                    "seed": value["seed"],
                    "worker_pid": value["worker_pid"],
                    "token_address_ingress_any": value["seed_record"][
                        "token_address_ingress_any"
                    ],
                }
            )
        )
        return
    value = launch_panel(target_path=args.target, max_workers=args.max_workers)
    print(json.dumps(value, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
