"""Historical provenance checks for frozen experiment targets.

A completed frozen target has two distinct integrity questions:

1. Does the target still bind to the exact source blobs that were frozen when
   the target was preregistered?
2. Does the *current* live checkout still equal those blobs and therefore
   remain eligible to rerun that target without a new preregistration?

Experiment ``verify_target`` functions intentionally answer (2) and must fail
when shared production source later evolves.  This module answers (1) without
weakening that live-source guard: it locates a byte-exact copy of the target in
reachable Git history and verifies every recorded ``source_identity`` hash
against blobs from the same historical commit.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
from typing import Any


def _git(project: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[bytes]:
    proc = subprocess.run(
        ["git", "-C", str(project), *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if check and proc.returncode != 0:
        raise RuntimeError(
            f"git {' '.join(args)} failed ({proc.returncode}): "
            f"{proc.stderr.decode('utf-8', errors='replace').strip()}"
        )
    return proc


def _blob(project: Path, commit: str, relative_path: str) -> bytes | None:
    proc = _git(project, "show", f"{commit}:{relative_path}", check=False)
    return proc.stdout if proc.returncode == 0 else None


def verify_historical_target_source_identity(
    *,
    project: Path,
    target: Path,
    ref: str = "HEAD",
) -> dict[str, Any]:
    """Verify one frozen target against its source blobs in reachable history.

    The current worktree is deliberately *not* compared with ``source_identity``.
    A live-source rerun must continue to use the experiment's strict
    ``verify_target`` routine.  This function proves only that the unchanged
    target and the exact source set it records coexist in one commit reachable
    from ``ref``.
    """

    project = project.resolve()
    target = target.resolve()
    try:
        relative_target = target.relative_to(project).as_posix()
    except ValueError as exc:
        raise ValueError("historical target must live under project root") from exc

    target_bytes = target.read_bytes()
    try:
        payload = json.loads(target_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("historical target must be UTF-8 JSON") from exc

    identity = payload.get("source_identity")
    if not isinstance(identity, list) or not identity:
        raise ValueError("historical target lacks non-empty source_identity")

    rows: list[tuple[str, str]] = []
    seen: set[str] = set()
    for raw in identity:
        if not isinstance(raw, dict):
            raise ValueError("historical target source_identity row must be an object")
        path = str(raw.get("path", ""))
        digest = str(raw.get("sha256", ""))
        if not path or len(digest) != 64:
            raise ValueError("historical target source_identity row is malformed")
        if path in seen:
            raise ValueError(f"historical target source_identity duplicates path: {path}")
        seen.add(path)
        rows.append((path, digest))

    log = _git(
        project,
        "log",
        "--format=%H",
        "--follow",
        ref,
        "--",
        relative_target,
    ).stdout.decode("ascii", errors="strict")
    commits = [line.strip() for line in log.splitlines() if line.strip()]
    if not commits:
        raise ValueError(f"historical target has no reachable Git history: {relative_target}")

    target_sha256 = hashlib.sha256(target_bytes).hexdigest()
    candidates_with_exact_target = 0
    mismatch_examples: list[str] = []
    for commit in commits:
        historical_target = _blob(project, commit, relative_target)
        if historical_target != target_bytes:
            continue
        candidates_with_exact_target += 1
        mismatches: list[str] = []
        for path, expected in rows:
            data = _blob(project, commit, path)
            got = hashlib.sha256(data).hexdigest() if data is not None else None
            if got != expected:
                mismatches.append(path)
        if not mismatches:
            return {
                "status": "VERIFIED_HISTORICAL",
                "target_path": relative_target,
                "target_file_sha256": target_sha256,
                "target_canonical_sha256": payload.get("canonical_sha256"),
                "source_identity_commit": commit,
                "source_count": len(rows),
                "ref": ref,
                "live_source_identity_required_for_rerun": True,
            }
        if len(mismatch_examples) < 8:
            mismatch_examples.extend(mismatches[: 8 - len(mismatch_examples)])

    if candidates_with_exact_target:
        details = ", ".join(mismatch_examples) or "unknown source mismatch"
        raise ValueError(
            "historical target exists in reachable history but no byte-exact target commit "
            f"matches its source_identity: {details}"
        )
    raise ValueError(
        "current historical target bytes are not present in reachable Git history: "
        f"{relative_target}"
    )


__all__ = ["verify_historical_target_source_identity"]
