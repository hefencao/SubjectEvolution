"""Process-isolated single-use runner for the frozen reacquisition diagnostic; no science assessment."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
sys.path.insert(0, str(STUDY))
from contract import RESULT_SUBDIR, RUN_IDS, verify_target


def resolve_max_workers(requested: int, job_count: int | None = None) -> int:
    count = len(RUN_IDS) if job_count is None else int(job_count)
    if requested not in (0, 16):
        raise ValueError("max-workers must be 0 or 16")
    if count <= 0:
        raise ValueError("job count must be positive")
    if requested == 16:
        return min(16, count)
    return max(1, min(16, int(os.cpu_count() or 1), count))


def run_panel(*, target: Path, output_root: Path, log_dir: Path, max_workers: int) -> dict[str, int | str]:
    verify_target(project=PROJECT, target=target)
    if output_root.name != RESULT_SUBDIR:
        raise ValueError(f"output root must end with {RESULT_SUBDIR}")
    if output_root.exists() or log_dir.exists():
        raise FileExistsError("formal output root and runner log-dir must both be absent")
    output_root.mkdir(parents=True)
    log_dir.mkdir(parents=True)
    all_jobs = list(RUN_IDS)
    workers = resolve_max_workers(max_workers, len(all_jobs))
    pending = list(all_jobs)
    active: dict[str, tuple[subprocess.Popen[str], object, object]] = {}
    completed: list[str] = []
    failure: tuple[str, int] | None = None
    try:
        while pending or active:
            while pending and len(active) < workers and failure is None:
                run_id = pending.pop(0)
                out = (log_dir / f"{run_id}.stdout.log").open("w", encoding="utf-8")
                err = (log_dir / f"{run_id}.stderr.log").open("w", encoding="utf-8")
                cmd = [
                    sys.executable,
                    str(STUDY / "run_probe.py"),
                    "--target", str(target),
                    "--output-root", str(output_root),
                    "--run-id", run_id,
                ]
                active[run_id] = (
                    subprocess.Popen(cmd, cwd=PROJECT, stdout=out, stderr=err, text=True), out, err
                )
            finished: list[str] = []
            for run_id, (proc, out, err) in list(active.items()):
                rc = proc.poll()
                if rc is None:
                    continue
                out.close(); err.close(); finished.append(run_id)
                if rc != 0 and failure is None:
                    failure = (run_id, int(rc))
                elif rc == 0:
                    completed.append(run_id)
            for run_id in finished:
                active.pop(run_id, None)
            if failure is not None:
                for proc, _, _ in active.values():
                    if proc.poll() is None:
                        proc.terminate()
                for proc, out, err in active.values():
                    try:
                        proc.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        proc.kill(); proc.wait()
                    if not out.closed: out.close()
                    if not err.closed: err.close()
                active.clear()
                break
            if pending or active:
                time.sleep(0.1)
    finally:
        for proc, out, err in list(active.values()):
            if proc.poll() is None:
                proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill(); proc.wait()
            if not out.closed: out.close()
            if not err.closed: err.close()
    if failure is not None:
        raise RuntimeError(f"run {failure[0]} failed rc={failure[1]}; no resume/rerun")
    finals = [output_root / f"run_{run_id}" for run_id in RUN_IDS]
    partials = list(output_root.glob("_partial_run_*"))
    reports = [p / "observation_report.json" for p in finals]
    manifests = [p / "run_manifest.json" for p in finals]
    if (
        len(completed) != len(all_jobs)
        or not all(p.is_dir() for p in finals)
        or partials
        or not all(p.is_file() for p in reports)
        or not all(p.is_file() for p in manifests)
    ):
        raise RuntimeError("mechanical completeness gate failed; assessment forbidden")
    return {
        "status": "raw_runs_complete_assessment_not_run",
        "requested_max_workers": int(max_workers),
        "resolved_max_workers": int(workers),
        "completed_runs": len(completed),
        "raw_reports": len(reports),
        "run_manifests": len(manifests),
        "partial_runs": 0,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", required=True, type=Path)
    parser.add_argument("--output-root", required=True, type=Path)
    parser.add_argument("--log-dir", required=True, type=Path)
    parser.add_argument("--max-workers", required=True, type=int, choices=(0, 16))
    args = parser.parse_args()
    print(json.dumps(run_panel(
        target=args.target.resolve(),
        output_root=args.output_root.resolve(),
        log_dir=args.log_dir.resolve(),
        max_workers=int(args.max_workers),
    ), ensure_ascii=False))


if __name__ == "__main__":
    main()
