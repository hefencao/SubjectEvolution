"""Run SG-55 source-level formal replication.

Each fresh SG-14 selection source is one formal replication unit. Completed
records are bound to the frozen target SHA and skipped on rerun. Partial output
is execution state only and must never be interpreted as formal evidence.
"""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor, as_completed
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZIP_DEFLATED, ZipFile

MODULE = "se.experiments.subject_vm_sg14_evolved_value_physical_integration_formal_sg55"
STUDY = Path("studies/d1z_sg14_evolved_value_physical_attribution_integration_formal_sg55_v1")
SEEDS = (2145268118, 2105488623, 1180448631, 1435578092, 1172167352, 1471551968, 1884132892, 182351660)
PANEL = 8
WORLDS = ("exposure-causal", "defense-causal")
RECODINGS = ("rest-contained", "signal-contained")
EVOLVED = ("evolved-intact", "evolved-causal-recall-cut", "evolved-noncausal-recall-cut", "evolved-plasticity-write-cut")
CONTROLS = ("zero-value", "controlled-intact")
SELECTION_SCHEMA = "se-sg55-source-level-resource0-selection-record-v1"
PHYSICAL_SCHEMA = "se-sg55-source-level-resource0-physical-record-v1"


def _env(project: Path) -> dict[str, str]:
    env = dict(os.environ)
    env["PYTHONPATH"] = str(project / "src")
    env.setdefault("OMP_NUM_THREADS", "1")
    env.setdefault("MKL_NUM_THREADS", "1")
    return env


def _target(project: Path) -> Path:
    return project / STUDY / "target.json"


def _selection(root: Path, seed: int) -> Path:
    return root / "selection_records" / f"{seed}.json"


def _donor_key(seed: int, rank: int, world: str, recoding: str, arm: str) -> str:
    return f"{seed}__d{rank:02d}__{world}__{recoding}__{arm}"


def _control_key(seed: int, world: str, recoding: str, arm: str) -> str:
    return f"{seed}__control__{world}__{recoding}__{arm}"


def _physical(root: Path, key: str) -> Path:
    return root / "physical_records" / f"{key}.json"


def _verify(project: Path) -> dict:
    proc = subprocess.run(
        [sys.executable, "-m", MODULE, "verify-target", "--project", str(project), "--target", str(_target(project))],
        cwd=project, env=_env(project), check=True, text=True, stdout=subprocess.PIPE,
    )
    return json.loads(proc.stdout)


def _complete(path: Path, schema: str, target_sha: str) -> bool:
    if not path.is_file():
        return False
    try:
        row = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return False
    return row.get("schema") == schema and row.get("target_sha256") == target_sha


def _selection_job(project_s: str, root_s: str, seed: int):
    project = Path(project_s); root = Path(root_s)
    out = _selection(root, seed); out.parent.mkdir(parents=True, exist_ok=True)
    runtime = root / "runtime" / "selection" / str(seed); runtime.mkdir(parents=True, exist_ok=True)
    logs = root / "logs"; logs.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, "-m", MODULE, "selection-record", "--project", str(project), "--target", str(_target(project)), "--seed", str(seed), "--runtime-dir", str(runtime), "--output", str(out)]
    with (logs / f"selection__{seed}.stdout.log").open("ab") as stdout, (logs / f"selection__{seed}.stderr.log").open("ab") as stderr:
        rc = subprocess.run(cmd, cwd=project, env=_env(project), stdout=stdout, stderr=stderr, check=False).returncode
    return ("selection", seed, int(rc))


def _donor_job(project_s: str, root_s: str, seed: int, rank: int, world: str, recoding: str, arm: str):
    project = Path(project_s); root = Path(root_s)
    key = _donor_key(seed, rank, world, recoding, arm)
    out = _physical(root, key); out.parent.mkdir(parents=True, exist_ok=True)
    runtime = root / "runtime" / "physical" / key; runtime.mkdir(parents=True, exist_ok=True)
    logs = root / "logs"; logs.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, "-m", MODULE, "donor-physical-record", "--project", str(project), "--target", str(_target(project)), "--selection-record", str(_selection(root, seed)), "--donor-rank", str(rank), "--world", world, "--recoding", recoding, "--arm", arm, "--runtime-dir", str(runtime), "--output", str(out)]
    with (logs / f"physical__{key}.stdout.log").open("ab") as stdout, (logs / f"physical__{key}.stderr.log").open("ab") as stderr:
        rc = subprocess.run(cmd, cwd=project, env=_env(project), stdout=stdout, stderr=stderr, check=False).returncode
    return ("donor", key, int(rc))


def _control_job(project_s: str, root_s: str, seed: int, world: str, recoding: str, arm: str):
    project = Path(project_s); root = Path(root_s)
    key = _control_key(seed, world, recoding, arm)
    out = _physical(root, key); out.parent.mkdir(parents=True, exist_ok=True)
    runtime = root / "runtime" / "physical" / key; runtime.mkdir(parents=True, exist_ok=True)
    logs = root / "logs"; logs.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, "-m", MODULE, "control-physical-record", "--project", str(project), "--target", str(_target(project)), "--selection-seed", str(seed), "--world", world, "--recoding", recoding, "--arm", arm, "--runtime-dir", str(runtime), "--output", str(out)]
    with (logs / f"physical__{key}.stdout.log").open("ab") as stdout, (logs / f"physical__{key}.stderr.log").open("ab") as stderr:
        rc = subprocess.run(cmd, cwd=project, env=_env(project), stdout=stdout, stderr=stderr, check=False).returncode
    return ("control", key, int(rc))


def _status(project: Path, root: Path) -> dict:
    target_sha = _verify(project)["target_sha256"]
    selection = [{"seed": seed, "record_complete": _complete(_selection(root, seed), SELECTION_SCHEMA, target_sha)} for seed in SEEDS]
    physical = []
    for seed in SEEDS:
        for rank in range(PANEL):
            for world in WORLDS:
                for recoding in RECODINGS:
                    for arm in EVOLVED:
                        key = _donor_key(seed, rank, world, recoding, arm)
                        physical.append({"key": key, "record_complete": _complete(_physical(root, key), PHYSICAL_SCHEMA, target_sha)})
        for world in WORLDS:
            for recoding in RECODINGS:
                for arm in CONTROLS:
                    key = _control_key(seed, world, recoding, arm)
                    physical.append({"key": key, "record_complete": _complete(_physical(root, key), PHYSICAL_SCHEMA, target_sha)})
    return {
        "schema": "se-sg55-formal-local-run-status-v1",
        "target_sha256": target_sha,
        "complete_selection_records": sum(int(row["record_complete"]) for row in selection),
        "expected_selection_records": len(selection),
        "complete_physical_records": sum(int(row["record_complete"]) for row in physical),
        "expected_physical_records": len(physical),
        "selection_records": selection,
        "physical_records": physical,
    }


def _assemble(project: Path, root: Path) -> None:
    status = _status(project, root)
    if status["complete_selection_records"] != status["expected_selection_records"] or status["complete_physical_records"] != status["expected_physical_records"]:
        raise SystemExit("SG-55 formal assembly requires the complete frozen panel")
    subprocess.run(
        [sys.executable, "-m", MODULE, "assemble-formal", "--project", str(project), "--target", str(_target(project)), "--selection-dir", str(root / "selection_records"), "--physical-dir", str(root / "physical_records"), "--output-root", str(root)],
        cwd=project, env=_env(project), check=True,
    )
    (root / "local_run_status.json").write_text(json.dumps(_status(project, root), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _run(project: Path, root: Path, selection_workers: int, physical_workers: int) -> None:
    if selection_workers < 1 or physical_workers < 1:
        raise SystemExit("worker counts must be positive")
    target_sha = _verify(project)["target_sha256"]
    root.mkdir(parents=True, exist_ok=True)
    shutil.copy2(_target(project), root / "target.json")

    selection_jobs = [seed for seed in SEEDS if not _complete(_selection(root, seed), SELECTION_SCHEMA, target_sha)]
    failures = []
    if selection_jobs:
        with ProcessPoolExecutor(max_workers=min(selection_workers, len(selection_jobs))) as pool:
            futures = [pool.submit(_selection_job, str(project), str(root), seed) for seed in selection_jobs]
            for future in as_completed(futures):
                row = future.result(); print(json.dumps(row), flush=True)
                if row[-1]: failures.append(row)
    if failures:
        raise SystemExit(f"SG-55 selection failures: {failures}; rerun the same command")
    if _status(project, root)["complete_selection_records"] != len(SEEDS):
        raise SystemExit("SG-55 selection panel incomplete")

    donor_jobs = []; control_jobs = []
    for seed in SEEDS:
        for rank in range(PANEL):
            for world in WORLDS:
                for recoding in RECODINGS:
                    for arm in EVOLVED:
                        key = _donor_key(seed, rank, world, recoding, arm)
                        if not _complete(_physical(root, key), PHYSICAL_SCHEMA, target_sha):
                            donor_jobs.append((seed, rank, world, recoding, arm))
        for world in WORLDS:
            for recoding in RECODINGS:
                for arm in CONTROLS:
                    key = _control_key(seed, world, recoding, arm)
                    if not _complete(_physical(root, key), PHYSICAL_SCHEMA, target_sha):
                        control_jobs.append((seed, world, recoding, arm))

    jobspec = [("donor", job) for job in donor_jobs] + [("control", job) for job in control_jobs]
    failures = []
    if jobspec:
        with ProcessPoolExecutor(max_workers=min(physical_workers, len(jobspec))) as pool:
            futures = []
            for kind, job in jobspec:
                futures.append(pool.submit(_donor_job if kind == "donor" else _control_job, str(project), str(root), *job))
            for future in as_completed(futures):
                row = future.result(); print(json.dumps(row), flush=True)
                if row[-1]: failures.append(row)
    (root / "local_run_status.json").write_text(json.dumps(_status(project, root), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if failures:
        raise SystemExit(f"SG-55 physical failures: {failures}; completed records retained")
    _assemble(project, root)


def _pack(project: Path, root: Path, output: Path | None) -> Path:
    _assemble(project, root)
    if output is None:
        output = root.parent / f"{root.name}_final.zip"
    include = [
        root / "target.json", root / "formal_report.json", root / "formal_assessment.json",
        root / "execution.json", root / "local_run_status.json",
    ] + sorted((root / "selection_records").glob("*.json")) + sorted((root / "physical_records").glob("*.json")) + sorted((root / "logs").glob("*.log"))
    with ZipFile(output, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for path in include:
            if path.is_file():
                archive.write(path, arcname=f"{root.name}/{path.relative_to(root).as_posix()}")
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("run", "status", "assemble", "pack-final"):
        p = sub.add_parser(name)
        p.add_argument("--project", type=Path, default=Path("."))
        p.add_argument("--output-root", type=Path, required=True)
        if name == "run":
            p.add_argument("--selection-max-workers", type=int, default=4)
            p.add_argument("--physical-max-workers", type=int, default=24)
        if name == "pack-final":
            p.add_argument("--output", type=Path)
    args = parser.parse_args(); project = args.project.resolve(); root = args.output_root.resolve()
    if args.command == "status":
        print(json.dumps(_status(project, root), ensure_ascii=False, indent=2)); return
    if args.command == "assemble":
        _assemble(project, root); return
    if args.command == "pack-final":
        print(_pack(project, root, args.output)); return
    _run(project, root, args.selection_max_workers, args.physical_max_workers)


if __name__ == "__main__":
    main()
