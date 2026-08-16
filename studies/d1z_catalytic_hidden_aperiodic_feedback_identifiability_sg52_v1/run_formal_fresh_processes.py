from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path
import subprocess
import sys

from se.experiments import catalytic_hidden_aperiodic_feedback_identifiability_sg52 as sg52


def _run_one(project: Path, target: Path, output_root: Path, seed: int) -> None:
    records = output_root / "records"
    logs = output_root / "logs"
    runtime = output_root / "runtime" / str(seed)
    records.mkdir(parents=True, exist_ok=True)
    logs.mkdir(parents=True, exist_ok=True)
    runtime.mkdir(parents=True, exist_ok=True)
    out = records / f"{seed}.json"
    err = logs / f"{seed}.stderr.log"
    cmd = [
        sys.executable,
        "-m",
        "se.experiments.catalytic_hidden_aperiodic_feedback_identifiability_sg52",
        "formal-record",
        "--target",
        str(target),
        "--seed",
        str(seed),
        "--output",
        str(out),
        "--runtime-root",
        str(runtime),
    ]
    env = {**__import__("os").environ, "PYTHONPATH": "src"}
    with err.open("wb") as stderr:
        proc = subprocess.run(cmd, cwd=project, env=env, stdout=subprocess.DEVNULL, stderr=stderr)
    if proc.returncode != 0:
        tail = err.read_text(encoding="utf-8", errors="replace")[-4000:]
        raise RuntimeError(f"SG-52A seed {seed} failed: {tail}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=Path, default=Path("."))
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, required=True)
    parser.add_argument("--max-workers", type=int, default=1)
    args = parser.parse_args()
    project = args.project.resolve()
    target = (project / args.target).resolve() if not args.target.is_absolute() else args.target.resolve()
    output = args.output_root.resolve()
    if output.exists() and any(output.iterdir()):
        raise SystemExit("SG-52A fresh formal output must be empty; partial resume is forbidden")
    output.mkdir(parents=True, exist_ok=True)
    workers = min(max(1, int(args.max_workers)), len(sg52.FORMAL_SEEDS))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(_run_one, project, target, output, int(seed)): int(seed) for seed in sg52.FORMAL_SEEDS}
        for future in as_completed(futures):
            future.result()
    cmd = [
        sys.executable,
        "-m",
        "se.experiments.catalytic_hidden_aperiodic_feedback_identifiability_sg52",
        "assemble-formal",
        "--target",
        str(target),
        "--record-dir",
        str(output / "records"),
        "--output-root",
        str(output),
    ]
    env = {**__import__("os").environ, "PYTHONPATH": "src"}
    subprocess.run(cmd, cwd=project, env=env, check=True)


if __name__ == "__main__":
    main()
