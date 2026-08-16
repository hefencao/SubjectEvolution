#!/usr/bin/env python3
"""Run/resume the frozen SG-52I 8-source x 2-recoding independent formal panel."""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZIP_DEFLATED, ZipFile

SEEDS = (980968233, 1644652191, 1620372511, 1550105067, 1906691164, 1093318494, 2142225185, 1214636792)
RECODINGS = ("rest-contained", "signal-contained")
MODULE = "se.experiments.catalytic_hidden_aperiodic_graph_owned_value_longrun_formal_sg52"
STUDY = "studies/d1z_catalytic_hidden_aperiodic_graph_owned_value_longrun_formal_sg52_v1"


def _env(project: Path) -> dict[str, str]:
    env = dict(os.environ)
    env["PYTHONPATH"] = str(project / "src")
    env.setdefault("OMP_NUM_THREADS", "1")
    env.setdefault("MKL_NUM_THREADS", "1")
    return env


def _target(project: Path) -> Path:
    return project / STUDY / "target.json"


def _record(root: Path, seed: int, recoding: str) -> Path:
    return root / "records" / f"{seed}__{recoding}.json"


def _progress(root: Path, seed: int, recoding: str) -> Path:
    return root / "progress" / f"{seed}__{recoding}" / "progress.json"


def _record_complete(path: Path, *, target_sha256: str, seed: int, recoding: str) -> bool:
    if not path.is_file():
        return False
    try:
        row = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    return bool(
        row.get("schema") == "se-sg52i-hidden-aperiodic-graph-owned-value-longrun-record-v1"
        and row.get("target_sha256") == target_sha256
        and int(row.get("seed", -1)) == int(seed)
        and row.get("recoding") == recoding
    )


def _verify(project: Path) -> dict:
    target = _target(project)
    result = subprocess.run(
        [sys.executable, "-m", MODULE, "verify-target", "--project", str(project), "--target", str(target)],
        cwd=project,
        env=_env(project),
        check=True,
        text=True,
        stdout=subprocess.PIPE,
    )
    return json.loads(result.stdout)


def _job(project: str, output_root: str, seed: int, recoding: str):
    project_path = Path(project)
    root = Path(output_root)
    records = root / "records"
    logs = root / "logs"
    runtime = root / "runtime" / f"{seed}__{recoding}"
    progress = _progress(root, seed, recoding)
    records.mkdir(parents=True, exist_ok=True)
    logs.mkdir(parents=True, exist_ok=True)
    runtime.mkdir(parents=True, exist_ok=True)
    progress.parent.mkdir(parents=True, exist_ok=True)
    out = _record(root, seed, recoding)
    err = logs / f"{seed}__{recoding}.stderr.log"
    stdout_path = logs / f"{seed}__{recoding}.stdout.log"
    cmd = [
        sys.executable,
        "-m",
        MODULE,
        "record",
        "--project",
        str(project_path),
        "--target",
        str(_target(project_path)),
        "--seed",
        str(seed),
        "--recoding",
        recoding,
        "--output-root",
        str(runtime),
        "--progress",
        str(progress),
        "--output",
        str(out),
    ]
    with err.open("ab") as stderr, stdout_path.open("ab") as stdout:
        result = subprocess.run(
            cmd,
            cwd=project_path,
            env=_env(project_path),
            stdout=stdout,
            stderr=stderr,
            check=False,
        )
    return seed, recoding, int(result.returncode)


def _status(project: Path, root: Path) -> dict:
    verified = _verify(project)
    target_sha = str(verified["target_sha256"])
    rows = []
    for seed in SEEDS:
        for recoding in RECODINGS:
            record = _record(root, seed, recoding)
            progress = _progress(root, seed, recoding)
            completed = _record_complete(
                record, target_sha256=target_sha, seed=seed, recoding=recoding
            )
            completed_cycles = 1024 if completed else 0
            progress_valid = False
            if not completed and progress.is_file():
                try:
                    payload = json.loads(progress.read_text(encoding="utf-8"))
                    identity = payload.get("progress_identity", {})
                    progress_valid = bool(
                        payload.get("schema") == "se-catalytic-feedback-network-incubation-f1-within-world-selection-progress-v1"
                        and identity.get("target_sha256") == target_sha
                        and int(identity.get("seed", -1)) == seed
                        and identity.get("recoding") == recoding
                    )
                    if progress_valid:
                        completed_cycles = int(payload.get("completed_cycles", 0))
                except (OSError, json.JSONDecodeError, TypeError, ValueError):
                    progress_valid = False
            rows.append(
                {
                    "seed": seed,
                    "recoding": recoding,
                    "record_complete": completed,
                    "progress_valid": progress_valid,
                    "completed_cycles": completed_cycles,
                }
            )
    return {
        "schema": "se-sg52i-local-run-status-v1",
        "target_sha256": target_sha,
        "complete_records": sum(bool(row["record_complete"]) for row in rows),
        "expected_records": len(rows),
        "records": rows,
    }


def _assemble(project: Path, root: Path) -> None:
    status = _status(project, root)
    if status["complete_records"] != status["expected_records"]:
        raise SystemExit(
            f"SG-52I assemble requires all {status['expected_records']} records; "
            f"currently complete={status['complete_records']}"
        )
    subprocess.run(
        [
            sys.executable,
            "-m",
            MODULE,
            "assemble-formal",
            "--project",
            str(project),
            "--target",
            str(_target(project)),
            "--record-dir",
            str(root / "records"),
            "--output-root",
            str(root),
        ],
        cwd=project,
        env=_env(project),
        check=True,
    )
    (root / "local_run_status.json").write_text(
        json.dumps(_status(project, root), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def _run(project: Path, root: Path, max_workers: int) -> None:
    if max_workers < 1:
        raise SystemExit("--max-workers must be positive")
    verified = _verify(project)
    target_sha = str(verified["target_sha256"])
    root.mkdir(parents=True, exist_ok=True)
    shutil.copy2(_target(project), root / "target.json")

    jobs = []
    for seed in SEEDS:
        for recoding in RECODINGS:
            if _record_complete(
                _record(root, seed, recoding),
                target_sha256=target_sha,
                seed=seed,
                recoding=recoding,
            ):
                continue
            jobs.append((seed, recoding))

    failures = []
    if jobs:
        workers = min(int(max_workers), len(jobs))
        with ProcessPoolExecutor(max_workers=workers) as pool:
            futures = [
                pool.submit(_job, str(project), str(root), seed, recoding)
                for seed, recoding in jobs
            ]
            for future in as_completed(futures):
                seed, recoding, code = future.result()
                print(json.dumps({"seed": seed, "recoding": recoding, "returncode": code}, sort_keys=True), flush=True)
                if code:
                    failures.append((seed, recoding, code))
    status = _status(project, root)
    (root / "local_run_status.json").write_text(
        json.dumps(status, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    if failures:
        raise SystemExit(f"SG-52I formal record failures/interruption: {failures}; rerun the same command to resume from frozen checkpoints")
    if status["complete_records"] == status["expected_records"]:
        _assemble(project, root)


def _pack_final(project: Path, root: Path, output: Path | None) -> Path:
    _assemble(project, root)
    if output is None:
        output = root.parent / f"{root.name}_final.zip"
    output = output.resolve()
    include = [root / "target.json", root / "formal_report.json", root / "formal_assessment.json", root / "execution.json", root / "local_run_status.json"]
    include += sorted((root / "records").glob("*.json"))
    include += sorted((root / "logs").glob("*.log")) if (root / "logs").is_dir() else []
    with ZipFile(output, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for path in include:
            if path.is_file():
                archive.write(path, arcname=f"{root.name}/{path.relative_to(root).as_posix()}")
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("run", "status", "assemble", "pack-final"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--project", type=Path, default=Path("."))
        cmd.add_argument("--output-root", type=Path, required=True)
        if name == "run":
            cmd.add_argument("--max-workers", type=int, default=2)
        if name == "pack-final":
            cmd.add_argument("--output", type=Path)
    args = parser.parse_args()
    project = args.project.resolve()
    root = args.output_root.resolve()
    if args.command == "run":
        _run(project, root, int(args.max_workers))
    elif args.command == "status":
        print(json.dumps(_status(project, root), ensure_ascii=False, indent=2))
    elif args.command == "assemble":
        _assemble(project, root)
    else:
        print(_pack_final(project, root, args.output if hasattr(args, "output") else None))


if __name__ == "__main__":
    main()
