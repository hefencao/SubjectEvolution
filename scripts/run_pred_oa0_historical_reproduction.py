#!/usr/bin/env python3
"""Run PRED-OA0 only from its frozen historical source snapshot.

This is an explicit historical-reproduction path.  It never relaxes the live
study ``verify_target`` guard and never labels the output as evidence from the
current checkout.  A disposable source tree is materialized from the named
commit, and both the development runner and raw-only assessor execute in fresh
subprocesses with that tree first on ``PYTHONPATH``.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from se.historical_target_provenance import (  # noqa: E402
    materialize_git_source_snapshot,
    verify_historical_target_source_identity_at_commit,
)


STUDY_RELATIVE = Path("studies/d1z_subject_vm_objective_process_assessor_poa0_v1")
TARGET_RELATIVE = STUDY_RELATIVE / "target.json"
DEVELOPMENT_RUNNER = STUDY_RELATIVE / "run_development.py"
INDEPENDENT_ASSESSOR = STUDY_RELATIVE / "independent_assessment.py"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _run(command: list[str], *, env: dict[str, str], cwd: Path) -> str:
    completed = subprocess.run(
        command,
        cwd=cwd,
        env=env,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    if completed.returncode != 0:
        raise RuntimeError(
            f"historical PRED-OA0 command failed ({completed.returncode}):\n{completed.stdout}"
        )
    return completed.stdout


def _snapshot_identity(
    snapshot: Path,
    target_payload: dict[str, object],
    expected_target_bytes_sha256: str,
) -> dict[str, object]:
    target = snapshot / TARGET_RELATIVE
    if not target.is_file():
        raise ValueError("historical source snapshot does not contain PRED-OA0 target.json")
    target_bytes_sha256 = _sha256(target)
    if target_bytes_sha256 != expected_target_bytes_sha256:
        raise ValueError("historical source snapshot target bytes differ from current frozen target")
    rows = target_payload.get("source_identity")
    if not isinstance(rows, list) or not rows:
        raise ValueError("PRED-OA0 target source_identity is missing")
    checked = 0
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("path"), str):
            raise ValueError("PRED-OA0 target source_identity row is malformed")
        source = snapshot / str(row["path"])
        if not source.is_file() or _sha256(source) != row.get("sha256"):
            raise ValueError(f"historical source snapshot source mismatch: {row.get('path')}")
        checked += 1
    return {
        "target_file_sha256": target_bytes_sha256,
        "target_canonical_sha256": target_payload.get("canonical_sha256"),
        "source_count": checked,
    }


def reproduce(
    *,
    project: Path,
    target: Path,
    source_commit: str,
    output_root: Path,
    max_workers: int,
) -> dict[str, object]:
    project = project.resolve()
    target = target.resolve()
    if max_workers < 1:
        raise ValueError("max_workers must be positive")
    try:
        target.relative_to(project)
    except ValueError as exc:
        raise ValueError("PRED-OA0 target must live under project root") from exc
    output_root = output_root.expanduser().resolve()
    if project == output_root or project in output_root.parents:
        raise ValueError(
            "historical PRED-OA0 output must be outside the project tree; "
            "generated evidence must not become repository state"
        )
    if output_root.exists():
        raise FileExistsError(f"PRED-OA0 historical output root must be fresh: {output_root}")

    target_payload = json.loads(target.read_text(encoding="utf-8"))
    provenance = verify_historical_target_source_identity_at_commit(
        project=project,
        target=target,
        commit=source_commit,
    )
    resolved_commit = str(provenance["source_identity_commit"])
    with tempfile.TemporaryDirectory(prefix="se-pred-oa0-source-") as temp_name:
        snapshot = Path(temp_name) / "source"
        materialize_git_source_snapshot(
            project=project,
            commit=resolved_commit,
            destination=snapshot,
        )
        snapshot_identity = _snapshot_identity(
            snapshot,
            target_payload,
            expected_target_bytes_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
        )
        env = os.environ.copy()
        snapshot_src = str(snapshot / "src")
        existing_pythonpath = env.get("PYTHONPATH", "")
        env["PYTHONPATH"] = os.pathsep.join(
            item for item in (snapshot_src, existing_pythonpath) if item
        )
        snapshot_target = snapshot / TARGET_RELATIVE
        development_output = _run(
            [
                sys.executable,
                str(snapshot / DEVELOPMENT_RUNNER),
                "--project",
                str(snapshot),
                "--target",
                str(snapshot_target),
                "--output-root",
                str(output_root),
                "--max-workers",
                str(max_workers),
            ],
            env=env,
            cwd=snapshot,
        )
        assessor_output = _run(
            [
                sys.executable,
                str(snapshot / INDEPENDENT_ASSESSOR),
                "--project",
                str(snapshot),
                "--target",
                str(snapshot_target),
                "--raw-root",
                str(output_root / "raw"),
                "--output",
                str(output_root / "independent_assessment.json"),
            ],
            env=env,
            cwd=snapshot,
        )

    metadata = {
        "schema": "se-pred-oa0-historical-reproduction-v1",
        "stage": "PRED-OA0",
        "mode": "historical_reproduction",
        "current_live_rerun_eligible": False,
        "live_verify_target_guard_preserved": True,
        "source_identity_commit": resolved_commit,
        "target_path": TARGET_RELATIVE.as_posix(),
        "target_canonical_sha256": target_payload.get("canonical_sha256"),
        "target_file_sha256": snapshot_identity["target_file_sha256"],
        "source_count": snapshot_identity["source_count"],
        "max_workers": int(max_workers),
        "development_runner_stdout": development_output,
        "independent_assessor_stdout": assessor_output,
    }
    if not output_root.is_dir():
        raise RuntimeError("historical PRED-OA0 development runner did not create output root")
    (output_root / "historical_reproduction.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", default=".")
    parser.add_argument("--target", default=str(TARGET_RELATIVE))
    parser.add_argument("--source-commit", required=True)
    parser.add_argument("--output-root", required=True)
    parser.add_argument("--max-workers", type=int, required=True)
    args = parser.parse_args()
    project = Path(args.project).expanduser().resolve()
    target = Path(args.target).expanduser()
    target = target if target.is_absolute() else project / target
    output_root = Path(args.output_root).expanduser()
    if not output_root.is_absolute():
        output_root = Path.cwd() / output_root
    result = reproduce(
        project=project,
        target=target,
        source_commit=args.source_commit,
        output_root=output_root,
        max_workers=args.max_workers,
    )
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
