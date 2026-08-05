#!/usr/bin/env python3
"""Package a branch-local exploration snapshot without declaring a release.

Unlike ``package_project_archive.py``, this command does not require a version
bump, a release iteration note, patch replay or a tag.  It embeds a handoff
manifest carrying the exact branch and commit identities so later promotion can
cherry-pick or reimplement selected work from main.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile
import tomllib
import zipfile

try:
    from scripts.package_project_archive import _copy_project
except ModuleNotFoundError:  # direct execution from scripts/
    from package_project_archive import _copy_project


def _git(project: Path, *args: str) -> str:
    completed = subprocess.run(
        ("git", *args), cwd=project, text=True, capture_output=True, check=False
    )
    if completed.returncode != 0:
        raise RuntimeError(completed.stderr.strip() or "git command failed")
    return completed.stdout.strip()


def build_snapshot(
    project: Path,
    output: Path,
    *,
    baseline_ref: str,
    record: Path | None = None,
) -> dict[str, object]:
    project = project.resolve()
    output = output.resolve()
    metadata = tomllib.loads((project / "pyproject.toml").read_text(encoding="utf-8"))
    version = str(metadata["project"]["version"])
    branch = _git(project, "branch", "--show-current")
    head = _git(project, "rev-parse", "HEAD")
    baseline = _git(project, "rev-parse", baseline_ref)
    manifest: dict[str, object] = {
        "schema": "se-exploration-snapshot-v1",
        "project_version": version,
        "branch": branch,
        "head_commit": head,
        "baseline_ref": baseline_ref,
        "baseline_commit": baseline,
        "integration_disposition": "hold",
        "mainline_release": False,
        "version_bump_required": False,
        "promotion_instruction": "create a promotion branch from main and cherry-pick or reimplement only selected commits",
    }
    if record is not None:
        manifest["exploration_record"] = record.name

    with tempfile.TemporaryDirectory(prefix="se-exploration-snapshot-") as temp_name:
        temp = Path(temp_name)
        safe_branch = branch.replace("/", "-") or "detached"
        root = temp / f"se_v{version.replace('.', '')}_{safe_branch}_{head[:12]}"
        _copy_project(project, root)
        (root / "EXPLORATION_HANDOFF.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        if record is not None:
            shutil.copy2(record.resolve(), root / record.name)
        files = sorted(path for path in root.rglob("*") if path.is_file())
        output.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            for path in files:
                relative = Path(root.name) / path.relative_to(root)
                info = zipfile.ZipInfo(relative.as_posix(), date_time=(1980, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = (stat.S_IFREG | 0o644) << 16
                archive.writestr(info, path.read_bytes())
    manifest["output"] = str(output)
    manifest["file_count"] = len(files)
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", default=".")
    parser.add_argument("--output", required=True)
    parser.add_argument("--baseline-ref", default="main")
    parser.add_argument("--record")
    args = parser.parse_args()
    result = build_snapshot(
        Path(args.project),
        Path(args.output),
        baseline_ref=args.baseline_ref,
        record=Path(args.record) if args.record else None,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
