#!/usr/bin/env python3
"""Restore the original Git branch from a portable exploration snapshot."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile


def _load(snapshot: Path) -> tuple[str, dict[str, object]]:
    with zipfile.ZipFile(snapshot) as archive:
        names = archive.namelist()
        handoff_names = [name for name in names if name.endswith("/EXPLORATION_HANDOFF.json")]
        if len(handoff_names) != 1:
            raise ValueError("snapshot must contain exactly one EXPLORATION_HANDOFF.json")
        handoff_name = handoff_names[0]
        root = handoff_name.rsplit("/", 1)[0]
        manifest = json.loads(archive.read(handoff_name))
    if not manifest.get("git_history_restorable"):
        raise ValueError("snapshot does not contain restorable Git history")
    return root, manifest


def restore(snapshot: Path, destination: Path) -> dict[str, object]:
    snapshot = snapshot.expanduser().resolve()
    destination = destination.expanduser().resolve()
    if destination.exists() and any(destination.iterdir()):
        raise ValueError(f"destination is not empty: {destination}")
    root, manifest = _load(snapshot)
    bundle_relative = manifest["history_transport"]["git_bundle"]["path"]
    bundle_member = f"{root}/{bundle_relative}"
    with tempfile.TemporaryDirectory(prefix="se-exploration-restore-") as temp_name:
        temp = Path(temp_name)
        bundle = temp / "history.bundle"
        with zipfile.ZipFile(snapshot) as archive:
            bundle.write_bytes(archive.read(bundle_member))
        destination.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            ("git", "clone", "--no-checkout", str(bundle), str(destination)),
            check=True,
            capture_output=True,
        )
        branch = str(manifest["branch"])
        head = str(manifest["head_commit"])
        subprocess.run(
            ("git", "switch", "-c", branch, head),
            cwd=destination,
            check=True,
            capture_output=True,
        )
        baseline_ref = str(manifest["baseline_ref"])
        baseline_commit = str(manifest["baseline_commit"])
        if baseline_ref != branch:
            existing = subprocess.run(
                ("git", "show-ref", "--verify", "--quiet", f"refs/heads/{baseline_ref}"),
                cwd=destination,
                check=False,
            )
            if existing.returncode != 0:
                subprocess.run(
                    ("git", "branch", baseline_ref, baseline_commit),
                    cwd=destination,
                    check=True,
                    capture_output=True,
                )
        subprocess.run(
            ("git", "remote", "remove", "origin"),
            cwd=destination,
            check=True,
            capture_output=True,
        )
    restored_head = subprocess.check_output(
        ("git", "rev-parse", "HEAD"), cwd=destination, text=True
    ).strip()
    restored_tree = subprocess.check_output(
        ("git", "rev-parse", "HEAD^{tree}"), cwd=destination, text=True
    ).strip()
    if restored_head != manifest["head_commit"] or restored_tree != manifest["head_tree"]:
        raise RuntimeError("restored branch identity does not match snapshot manifest")
    return {
        "schema": "se-exploration-restore-report-v1",
        "snapshot": str(snapshot),
        "destination": str(destination),
        "branch": manifest["branch"],
        "head_commit": restored_head,
        "head_tree": restored_tree,
        "history_shape": manifest["history_shape"],
        "passed": True,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--snapshot", required=True)
    parser.add_argument("--clone-to", required=True)
    args = parser.parse_args()
    print(
        json.dumps(
            restore(Path(args.snapshot), Path(args.clone_to)),
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
