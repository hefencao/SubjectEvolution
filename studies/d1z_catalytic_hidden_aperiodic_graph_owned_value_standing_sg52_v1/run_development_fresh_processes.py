#!/usr/bin/env python3
"""Run the frozen SG-52G 7-candidate x 2-schedule x 2-recoding panel."""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import os
from pathlib import Path
import subprocess
import sys

ACTIVE = (3, 4, 7, 8, 9, 21, 31)
SEEDS = (52501, 52502)
RECODINGS = ("rest-contained", "signal-contained")


def _env(project: Path) -> dict[str, str]:
    env = dict(os.environ)
    env["PYTHONPATH"] = str(project / "src")
    env.setdefault("OMP_NUM_THREADS", "1")
    env.setdefault("MKL_NUM_THREADS", "1")
    return env


def _job(project: str, output_root: str, candidate_index: int, seed: int, recoding: str):
    project_path = Path(project)
    root = Path(output_root)
    records = root / "records"
    logs = root / "logs"
    runtime = root / "runtime" / f"candidate_{candidate_index:02d}__{seed}__{recoding}"
    records.mkdir(parents=True, exist_ok=True)
    logs.mkdir(parents=True, exist_ok=True)
    runtime.mkdir(parents=True, exist_ok=True)
    out = records / f"candidate_{candidate_index:02d}__{seed}__{recoding}.json"
    err = logs / f"candidate_{candidate_index:02d}__{seed}__{recoding}.stderr.log"
    cmd = [
        sys.executable,
        "-m",
        "se.experiments.catalytic_hidden_aperiodic_graph_owned_value_standing_sg52",
        "record",
        "--candidate-index",
        str(candidate_index),
        "--evaluation-seed",
        str(seed),
        "--recoding",
        recoding,
        "--output-root",
        str(runtime),
        "--output",
        str(out),
    ]
    with err.open("wb") as fh:
        result = subprocess.run(
            cmd,
            cwd=project_path,
            env=_env(project_path),
            stdout=subprocess.PIPE,
            stderr=fh,
            check=False,
        )
    return candidate_index, seed, recoding, result.returncode, result.stdout.decode("utf-8", "replace")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", type=Path, default=Path("."))
    ap.add_argument("--output-root", type=Path, required=True)
    ap.add_argument("--max-workers", type=int, default=24)
    args = ap.parse_args()
    project = args.project.resolve()
    root = args.output_root.resolve()
    if root.exists() and any(root.iterdir()):
        raise SystemExit("SG-52G requires an empty output root; partial resume is forbidden")
    root.mkdir(parents=True, exist_ok=True)

    # Freeze/audit the result-blind proposal panel before any record starts.
    subprocess.run(
        [
            sys.executable,
            "-m",
            "se.experiments.catalytic_hidden_aperiodic_graph_owned_value_standing_sg52",
            "panel-audit",
            "--output-root",
            str(root / "candidate_panel_runtime"),
            "--output",
            str(root / "candidate_panel_audit.json"),
        ],
        cwd=project,
        env=_env(project),
        check=True,
    )

    jobs = [
        (candidate_index, seed, recoding)
        for candidate_index in ACTIVE
        for seed in SEEDS
        for recoding in RECODINGS
    ]
    failures = []
    workers = min(max(1, int(args.max_workers)), len(jobs))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures = [
            pool.submit(_job, str(project), str(root), candidate_index, seed, recoding)
            for candidate_index, seed, recoding in jobs
        ]
        for future in as_completed(futures):
            candidate_index, seed, recoding, code, stdout = future.result()
            print(stdout, end="")
            if code:
                failures.append((candidate_index, seed, recoding, code))
    if failures:
        raise SystemExit(f"SG-52G record failures: {failures}")

    subprocess.run(
        [
            sys.executable,
            "-m",
            "se.experiments.catalytic_hidden_aperiodic_graph_owned_value_standing_sg52",
            "assemble-development",
            "--record-dir",
            str(root / "records"),
            "--output",
            str(root / "development_report.json"),
        ],
        cwd=project,
        env=_env(project),
        check=True,
    )


if __name__ == "__main__":
    main()
