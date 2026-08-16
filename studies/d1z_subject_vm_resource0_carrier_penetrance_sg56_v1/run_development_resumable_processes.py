"""Run SG-56 resource0 carrier-penetrance mechanistic development.

Completed seed×arm records are SHA-bound to the frozen SG-56 target and are
skipped on rerun.  An interrupted in-progress record is rerun from its start;
partial output is execution state only and is never scientific evidence.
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

MODULE = "se.experiments.subject_vm_resource0_carrier_penetrance_sg56"
STUDY = Path("studies/d1z_subject_vm_resource0_carrier_penetrance_sg56_v1")
SEEDS = (2014963162, 501501621, 740840817, 1914527503)
ARMS = ("intact", "write-cut")
RECORD_SCHEMA = "se-sg56-resource0-carrier-penetrance-record-v1"


def _env(project: Path) -> dict[str, str]:
    env = dict(os.environ)
    env["PYTHONPATH"] = str(project / "src")
    env.setdefault("OMP_NUM_THREADS", "1")
    env.setdefault("MKL_NUM_THREADS", "1")
    return env


def _target(project: Path) -> Path:
    return project / STUDY / "target.json"


def _key(seed: int, arm: str) -> str:
    return f"{seed}__{arm}"


def _record(root: Path, seed: int, arm: str) -> Path:
    return root / "records" / f"{_key(seed, arm)}.json"


def _verify(project: Path) -> dict:
    proc = subprocess.run(
        [sys.executable, "-m", MODULE, "verify-target", "--project", str(project), "--target", str(_target(project))],
        cwd=project, env=_env(project), check=True, text=True, stdout=subprocess.PIPE,
    )
    return json.loads(proc.stdout)


def _complete(path: Path, target_sha: str) -> bool:
    if not path.is_file():
        return False
    try:
        row = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return False
    return row.get("schema") == RECORD_SCHEMA and row.get("target_sha256") == target_sha and row.get("formal_evidence") is False


def _job(project_s: str, root_s: str, seed: int, arm: str):
    project = Path(project_s); root = Path(root_s)
    key = _key(seed, arm)
    out = _record(root, seed, arm); out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".json.partial")
    if tmp.exists():
        tmp.unlink()
    runtime = root / "runtime" / key; runtime.mkdir(parents=True, exist_ok=True)
    logs = root / "logs"; logs.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, "-m", MODULE, "record", "--project", str(project), "--target", str(_target(project)), "--seed", str(seed), "--arm", arm, "--runtime-dir", str(runtime), "--output", str(tmp)]
    with (logs / f"{key}.stdout.log").open("ab") as stdout, (logs / f"{key}.stderr.log").open("ab") as stderr:
        rc = subprocess.run(cmd, cwd=project, env=_env(project), stdout=stdout, stderr=stderr, check=False).returncode
    if rc == 0 and tmp.is_file():
        tmp.replace(out)
    return (key, int(rc))


def _status(project: Path, root: Path) -> dict:
    target_sha = _verify(project)["target_sha256"]
    rows = []
    for seed in SEEDS:
        for arm in ARMS:
            rows.append({"key": _key(seed, arm), "record_complete": _complete(_record(root, seed, arm), target_sha)})
    return {
        "schema": "se-sg56-local-run-status-v1",
        "target_sha256": target_sha,
        "complete_records": sum(int(row["record_complete"]) for row in rows),
        "expected_records": len(rows),
        "records": rows,
    }


def _assemble(project: Path, root: Path) -> None:
    status = _status(project, root)
    if status["complete_records"] != status["expected_records"]:
        raise SystemExit("SG-56 assembly requires complete frozen 8-record panel")
    subprocess.run(
        [sys.executable, "-m", MODULE, "assemble", "--project", str(project), "--target", str(_target(project)), "--record-dir", str(root / "records"), "--output-root", str(root)],
        cwd=project, env=_env(project), check=True,
    )
    (root / "local_run_status.json").write_text(json.dumps(_status(project, root), indent=2) + "\n", encoding="utf-8")


def _run(project: Path, root: Path, max_workers: int) -> None:
    if max_workers < 1:
        raise SystemExit("max-workers must be positive")
    target_sha = _verify(project)["target_sha256"]
    root.mkdir(parents=True, exist_ok=True)
    shutil.copy2(_target(project), root / "target.json")
    jobs = [(seed, arm) for seed in SEEDS for arm in ARMS if not _complete(_record(root, seed, arm), target_sha)]
    failures = []
    if jobs:
        with ProcessPoolExecutor(max_workers=min(max_workers, len(jobs))) as pool:
            futures = [pool.submit(_job, str(project), str(root), seed, arm) for seed, arm in jobs]
            for future in as_completed(futures):
                row = future.result(); print(json.dumps(row), flush=True)
                if row[-1]:
                    failures.append(row)
    (root / "local_run_status.json").write_text(json.dumps(_status(project, root), indent=2) + "\n", encoding="utf-8")
    if failures:
        raise SystemExit(f"SG-56 record failures: {failures}; rerun the same command")
    _assemble(project, root)


def _pack(project: Path, root: Path, output: Path | None) -> Path:
    _assemble(project, root)
    if output is None:
        output = root.parent / f"{root.name}_final.zip"
    include = [root / "target.json", root / "development_report.json", root / "execution.json", root / "local_run_status.json"] + sorted((root / "records").glob("*.json")) + sorted((root / "logs").glob("*.log"))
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
            p.add_argument("--max-workers", type=int, default=4)
        if name == "pack-final":
            p.add_argument("--output", type=Path)
    args = parser.parse_args(); project = args.project.resolve(); root = args.output_root.resolve()
    if args.command == "status":
        print(json.dumps(_status(project, root), indent=2)); return
    if args.command == "assemble":
        _assemble(project, root); return
    if args.command == "pack-final":
        print(_pack(project, root, args.output)); return
    _run(project, root, args.max_workers)


if __name__ == "__main__":
    main()
