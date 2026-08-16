from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

TASKS = [
    (source, evaluation, variant)
    for source, evaluation in ((52201, 52301), (52202, 52302))
    for variant in range(8)
]


def main() -> None:
    parser = argparse.ArgumentParser(description="SG-52D fresh-process retained-plasticity candidate-space development operator")
    parser.add_argument("--project", type=Path, default=Path("."))
    parser.add_argument("--output-root", type=Path, required=True)
    parser.add_argument("--max-workers", type=int, required=True)
    args = parser.parse_args()

    project = args.project.resolve()
    output = args.output_root.resolve()
    if args.max_workers <= 0:
        raise ValueError("--max-workers must be positive")
    if output.exists() and any(output.iterdir()):
        raise RuntimeError("SG-52D output-root must be empty; remove it and run the full frozen 16-record panel fresh")
    records = output / "records"
    logs = output / "logs"
    records.mkdir(parents=True, exist_ok=True)
    logs.mkdir(parents=True, exist_ok=True)

    env = dict(os.environ)
    env["PYTHONPATH"] = str(project / "src") + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    active: list[tuple[str, subprocess.Popen, object, Path]] = []
    cursor = 0

    while cursor < len(TASKS) or active:
        while cursor < len(TASKS) and len(active) < args.max_workers:
            source, evaluation, variant = TASKS[cursor]
            cursor += 1
            key = f"{source}__v{variant}"
            scratch = Path(tempfile.mkdtemp(prefix=f"sg52d_{source}_v{variant}_"))
            log = (logs / f"{key}.stderr.log").open("w", encoding="utf-8")
            cmd = [
                sys.executable,
                "-m",
                "se.experiments.catalytic_hidden_aperiodic_plasticity_candidate_space_sg52",
                "run-record",
                "--source-seed",
                str(source),
                "--evaluation-seed",
                str(evaluation),
                "--variant",
                str(variant),
                "--output",
                str(records / f"{key}.json"),
                "--runtime-root",
                str(scratch),
            ]
            proc = subprocess.Popen(
                cmd,
                cwd=project,
                env=env,
                stdout=subprocess.DEVNULL,
                stderr=log,
                text=True,
            )
            active.append((key, proc, log, scratch))

        pending: list[tuple[str, subprocess.Popen, object, Path]] = []
        for key, proc, log, scratch in active:
            rc = proc.poll()
            if rc is None:
                pending.append((key, proc, log, scratch))
                continue
            log.close()
            shutil.rmtree(scratch, ignore_errors=True)
            if rc != 0:
                error_path = logs / f"{key}.stderr.log"
                tail = error_path.read_text(encoding="utf-8", errors="replace")[-4000:]
                raise RuntimeError(f"SG-52D worker failed {key}: {tail}")
        active = pending
        if active:
            time.sleep(0.05)

    completed = list(records.glob("*.json"))
    if len(completed) != 16:
        raise RuntimeError(f"SG-52D expected 16 completed records, found {len(completed)}")
    subprocess.run(
        [
            sys.executable,
            "-m",
            "se.experiments.catalytic_hidden_aperiodic_plasticity_candidate_space_sg52",
            "assemble-development",
            "--record-dir",
            str(records),
            "--output",
            str(output / "development_report.json"),
        ],
        cwd=project,
        env=env,
        check=True,
    )


if __name__ == "__main__":
    main()
