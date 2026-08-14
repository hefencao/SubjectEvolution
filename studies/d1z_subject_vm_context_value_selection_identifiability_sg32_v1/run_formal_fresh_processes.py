#!/usr/bin/env python3
"""Resume SG-32 formal worlds in fresh Python processes.

This operator intentionally does not import SubjectEvolution runtime in the
parent process.  Each arm gets a fresh interpreter, runs the frozen SG-32
``_run_arm`` function, atomically writes one JSON artifact, then exits via
``os._exit(0)`` after flushing.  ``--max-workers`` is execution-only and does
not enter the scientific target identity.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
from pathlib import Path
import subprocess
import sys
from typing import Any

ARM_SCHEMA = "se-subject-vm-context-value-selection-identifiability-sg32-arm-v1"
MODULE = "se.experiments.subject_vm_context_value_selection_identifiability_sg32"


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _valid_arm(path: Path, seed: int, arm: str) -> bool:
    if not path.is_file():
        return False
    try:
        payload = _read_json(path)
    except Exception:
        return False
    return bool(
        payload.get("schema") == ARM_SCHEMA
        and int(payload.get("seed", -1)) == int(seed)
        and payload.get("arm") == arm
    )


def _python_env(project: Path) -> dict[str, str]:
    env = os.environ.copy()
    src = str(project / "src")
    prior = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = src if not prior else f"{src}{os.pathsep}{prior}"
    return env


def _validate_target(project: Path, target: Path, env: dict[str, str]) -> None:
    code = (
        "import os,sys; "
        f"from {MODULE} import _load_formal_target; "
        "_load_formal_target(sys.argv[1]); "
        "sys.stdout.flush(); sys.stderr.flush(); os._exit(0)"
    )
    subprocess.run(
        [sys.executable, "-c", code, str(target)],
        cwd=project,
        env=env,
        check=True,
    )


def _run_one(project: Path, env: dict[str, str], seed: int, arm: str, output: Path) -> tuple[int, str, bool]:
    if _valid_arm(output, seed, arm):
        return seed, arm, True
    code = (
        "import json,os,sys; from pathlib import Path; "
        f"from {MODULE} import _run_arm; "
        "seed=int(sys.argv[1]); arm=sys.argv[2]; out=Path(sys.argv[3]); "
        "payload=_run_arm(seed=seed,arm=arm); "
        "tmp=out.with_suffix(out.suffix+'.tmp'); "
        "tmp.write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8'); "
        "tmp.replace(out); sys.stdout.flush(); sys.stderr.flush(); os._exit(0)"
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [sys.executable, "-c", code, str(seed), arm, str(output)],
        cwd=project,
        env=env,
        check=True,
    )
    return seed, arm, _valid_arm(output, seed, arm)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=".")
    ap.add_argument("--target", required=True)
    ap.add_argument("--output-root", required=True)
    ap.add_argument("--max-workers", type=int, required=True)
    args = ap.parse_args()

    project = Path(args.project).resolve()
    target = Path(args.target)
    if not target.is_absolute():
        target = (project / target).resolve()
    root = Path(args.output_root).resolve()
    arms_dir = root / "arms"
    arms_dir.mkdir(parents=True, exist_ok=True)
    env = _python_env(project)
    _validate_target(project, target, env)
    payload = _read_json(target)
    seeds = tuple(int(v) for v in payload["formal_seeds"])
    arms = tuple(str(v) for v in payload["formal_arms"])
    jobs: list[tuple[int, str, Path]] = []
    completed: list[str] = []
    for seed in seeds:
        for arm in arms:
            out = arms_dir / f"seed_{seed}__{arm}.json"
            if _valid_arm(out, seed, arm):
                completed.append(out.name)
            else:
                jobs.append((seed, arm, out))

    workers = min(max(1, int(args.max_workers)), max(1, len(jobs)))
    if jobs:
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            futures = {
                pool.submit(_run_one, project, env, seed, arm, out): (seed, arm, out)
                for seed, arm, out in jobs
            }
            for future in concurrent.futures.as_completed(futures):
                seed, arm, out = futures[future]
                _, _, ok = future.result()
                if not ok:
                    raise RuntimeError(f"SG-32 arm failed artifact validation: {seed}/{arm}")
                completed.append(out.name)
                print(json.dumps({"seed": seed, "arm": arm, "completed": len(completed), "total": len(seeds) * len(arms)}, ensure_ascii=False), flush=True)

    execution = {
        "schema": "se-subject-vm-context-value-selection-identifiability-sg32-fresh-process-execution-v1",
        "target": str(target),
        "completed": sorted(completed),
        "pending": [],
        "max_workers": int(args.max_workers),
        "scientific_target_identity_input": False,
    }
    (root / "execution.json").write_text(json.dumps(execution, ensure_ascii=False, indent=2), encoding="utf-8")

    report = root / "sg32_formal_report.json"
    assessment = root / "sg32_formal_assessment.json"
    code = (
        "import os,sys; "
        f"from {MODULE} import assemble_formal; "
        "assemble_formal(target_path=sys.argv[1],arm_dir=sys.argv[2],report_output=sys.argv[3],assessment_output=sys.argv[4]); "
        "sys.stdout.flush(); sys.stderr.flush(); os._exit(0)"
    )
    subprocess.run(
        [sys.executable, "-c", code, str(target), str(arms_dir), str(report), str(assessment)],
        cwd=project,
        env=env,
        check=True,
    )
    print(json.dumps(_read_json(assessment), ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
