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

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
sys.path[:0] = [str(PROJECT), str(PROJECT / "src"), str(STUDY)]

from contract import (
    EXECUTION_SCHEMA,
    LOG_ROOT,
    MAXIMUM_TOTAL_WORLD_STEPS,
    PHASE_STEPS_PER_SOURCE,
    RAW_SCHEMA,
    RESULT_ROOT,
    SEED_RESULT_SCHEMA,
    SEEDS,
    SOURCE_COUNT,
    canonical_sha256,
    verify_target,
)
from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from studies.knowledge_natural_horizontal_exposure_pipeline_preflight_v1.preflight import (
    ExactKnowledgeOnHarness,
    LayeredObserver,
)


def _source_flags(summary: dict[str, int]) -> dict[str, bool]:
    return {
        "L0_ACTIVE": summary["L0_active_entity_ticks"] > 0,
        "L1_PENDING_TOKEN": summary["L1_pending_token_rows"] > 0,
        "L2_SIGNAL_TARGET": summary["L2_valid_signal_target_events"] > 0,
        "L3_PACKET_FROZEN": summary["L3_packet_frozen"] > 0,
        "L4_PHYSICAL_DELIVERY": summary["L4_delivered_packet_events"] > 0,
        "L5_RECEIVER_COMMIT": summary["L5_receiver_commits"] > 0,
        "L6_ADDRESS_SUPPLY": summary["L6_addressed_entity_ticks"] > 0,
        "L7_RECEIVER_COEXPOSURE": summary["L7_coexposed_entity_ticks"] > 0,
    }


def run_seed(*, target: Path, result_root: Path, seed: int) -> dict[str, Any]:
    verified = verify_target(target)
    if result_root.resolve() != RESULT_ROOT.resolve():
        raise ValueError("run-seed requires frozen result root")
    if seed not in SEEDS:
        raise ValueError("seed outside frozen natural horizontal panel")
    final = result_root / f"seed_{seed}"
    partial = result_root / f"_partial_seed_{seed}"
    if final.exists() or partial.exists():
        raise FileExistsError("seed output exists; no rerun/resume")
    partial.mkdir(parents=True)
    with tempfile.TemporaryDirectory(prefix=f"se-v0760-{seed}-") as tmp:
        with ExactKnowledgeOnHarness() as harness:
            with LayeredObserver() as observer:
                f1_record = f1._run_arm(
                    seed=int(seed),
                    arm=f1.ARMS[0],
                    output_root=Path(tmp),
                    p=f1.Parameters(),
                )
            harness_summary = harness.summary()
    if int(f1_record["world_ticks"]) != PHASE_STEPS_PER_SOURCE:
        raise RuntimeError("seed exact192 horizon drift")
    summary = observer.layered_summary()
    if summary["graph_call_count"] != PHASE_STEPS_PER_SOURCE:
        raise RuntimeError("seed graph observer phase count drift")
    if summary["delivery_call_count"] != PHASE_STEPS_PER_SOURCE:
        raise RuntimeError("seed delivery observer phase count drift")
    if summary["receive_call_count"] != PHASE_STEPS_PER_SOURCE:
        raise RuntimeError("seed receiver observer phase count drift")
    if summary["signal_commit_call_count"] != summary["freeze_call_count"]:
        raise RuntimeError("seed signal/freeze call identity drift")
    if summary["L5_receiver_commits"] != summary["L5_ingress_rows"]:
        raise RuntimeError("seed receiver commit/ingress identity drift")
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
        raise RuntimeError("seed Knowledge-ON exact harness profile drift")
    observer_detail = {
        "signal_detail": observer.signal_detail,
        "pending_detail": observer.pending_detail,
        "freeze_detail": observer.freeze_detail,
        "delivery_detail": observer.delivery_detail,
        "receive_detail": observer.receive_detail,
        "graph_detail": observer.graph_detail,
    }
    observer_sha = canonical_sha256(observer_detail)
    f1_sha = canonical_sha256(f1_record)
    record: dict[str, Any] = {
        "schema": SEED_RESULT_SCHEMA,
        "target_sha256": verified["target_sha256"],
        "seed": int(seed),
        "world_steps": PHASE_STEPS_PER_SOURCE,
        "fixed_window_complete": True,
        "source_flags": _source_flags(summary),
        "layer_counts": summary,
        "harness": harness_summary,
        "f1_record_sha256": f1_sha,
        "observer_detail_sha256": observer_sha,
        "seed_replacement_used": False,
        "window_extension_used": False,
        "mutation_rate_rescue_used": False,
        "forced_signal_or_target_used": False,
        "later_readback_enabled": False,
        "scientific_assessment_performed": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    record["record_sha256"] = canonical_sha256(record)
    (partial / "seed_result.json").write_text(
        json.dumps(record, ensure_ascii=False, indent=2) + "\n"
    )
    (partial / "observer_detail.json").write_text(
        json.dumps(observer_detail, ensure_ascii=False, separators=(",", ":")) + "\n"
    )
    (partial / "f1_record.json").write_text(
        json.dumps(f1_record, ensure_ascii=False, indent=2) + "\n"
    )
    partial.rename(final)
    return record


def resolve_max_workers(requested: int) -> int:
    if requested not in (0, 16):
        raise ValueError("max-workers must be exactly 0 or 16")
    if requested == 16:
        return min(16, SOURCE_COUNT)
    return max(1, min(16, int(os.cpu_count() or 1), SOURCE_COUNT))


def launch_panel(*, target: Path, result_root: Path, log_dir: Path, max_workers: int) -> dict[str, Any]:
    verified = verify_target(target)
    if result_root.resolve() != RESULT_ROOT.resolve():
        raise ValueError("run-panel requires frozen result root")
    if log_dir.resolve() != LOG_ROOT.resolve():
        raise ValueError("run-panel requires frozen log root")
    if result_root.exists() or log_dir.exists():
        raise FileExistsError("formal result/log root exists; single-use panel cannot resume/rerun")
    result_root.mkdir(parents=True)
    log_dir.mkdir(parents=True)
    workers = resolve_max_workers(max_workers)
    pending = list(SEEDS)
    active: dict[int, tuple[subprocess.Popen[Any], Any, Any]] = {}
    completed: list[int] = []
    failure: tuple[int, int] | None = None
    script = Path(__file__).resolve()
    while pending or active:
        while pending and len(active) < workers and failure is None:
            seed = pending.pop(0)
            stdout = (log_dir / f"seed_{seed}.stdout.log").open("w")
            stderr = (log_dir / f"seed_{seed}.stderr.log").open("w")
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
            stdout.close()
            stderr.close()
            active.pop(seed)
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
                if not stdout.closed:
                    stdout.close()
                if not stderr.closed:
                    stderr.close()
            raise RuntimeError(
                f"seed {failure[0]} failed rc={failure[1]}; panel halted; no automatic rerun"
            )
        if pending or active:
            time.sleep(0.2)
    partials = sorted(result_root.glob("_partial_seed_*"))
    finals = [result_root / f"seed_{seed}" / "seed_result.json" for seed in SEEDS]
    if len(completed) != SOURCE_COUNT or partials or not all(path.is_file() for path in finals):
        raise RuntimeError("natural horizontal panel completeness failed")
    sources = [json.loads(path.read_text()) for path in finals]
    steps = sum(int(source["world_steps"]) for source in sources)
    if steps != MAXIMUM_TOTAL_WORLD_STEPS:
        raise RuntimeError("natural horizontal exact world-step budget drift")
    raw: dict[str, Any] = {
        "schema": RAW_SCHEMA,
        "target_sha256": verified["target_sha256"],
        "source_count": SOURCE_COUNT,
        "world_steps": steps,
        "sources": sources,
        "requested_max_workers": int(max_workers),
        "resolved_max_workers": int(workers),
        "scientific_assessment_performed": False,
        "breadth_classification_performed": False,
        "bottleneck_classification_performed": False,
        "automatic_resume_rerun_overwrite": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    raw["canonical_sha256"] = canonical_sha256(raw)
    (result_root / "raw.json").write_text(json.dumps(raw, ensure_ascii=False, indent=2) + "\n")
    execution = {
        "schema": EXECUTION_SCHEMA,
        "target_sha256": verified["target_sha256"],
        "requested_max_workers": int(max_workers),
        "resolved_max_workers": int(workers),
        "completed_source_count": SOURCE_COUNT,
        "expected_source_count": SOURCE_COUNT,
        "partial_source_count": 0,
        "world_steps_observed": steps,
        "world_step_budget": MAXIMUM_TOTAL_WORLD_STEPS,
        "scientific_assessment_performed": False,
        "automatic_resume_rerun_overwrite": False,
    }
    (result_root / "execution.json").write_text(
        json.dumps(execution, ensure_ascii=False, indent=2) + "\n"
    )
    return execution


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    one = sub.add_parser("run-seed")
    one.add_argument("--target", type=Path, required=True)
    one.add_argument("--result-root", type=Path, required=True)
    one.add_argument("--seed", type=int, required=True)
    panel = sub.add_parser("run-panel")
    panel.add_argument("--target", type=Path, required=True)
    panel.add_argument("--result-root", type=Path, default=RESULT_ROOT)
    panel.add_argument("--log-dir", type=Path, default=LOG_ROOT)
    panel.add_argument("--max-workers", type=int, required=True, choices=(0, 16))
    args = parser.parse_args()
    if args.cmd == "run-seed":
        result = run_seed(
            target=args.target.resolve(),
            result_root=args.result_root.resolve(),
            seed=int(args.seed),
        )
        print(json.dumps({"seed": args.seed, "record_sha256": result["record_sha256"]}))
    else:
        print(
            json.dumps(
                launch_panel(
                    target=args.target.resolve(),
                    result_root=args.result_root.resolve(),
                    log_dir=args.log_dir.resolve(),
                    max_workers=int(args.max_workers),
                )
            )
        )


if __name__ == "__main__":
    main()
