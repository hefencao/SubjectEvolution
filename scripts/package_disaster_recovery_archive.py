#!/usr/bin/env python3
"""Package a clean SubjectEvolution checkout as a full Git disaster-recovery ZIP.

Unlike ``package_project_archive.py`` (portable source snapshot), this artifact
contains the tracked worktree *and the repository's real .git directory* so a
fresh extraction can recover exact refs, reflogs, commit identities, and branch
continuation state.  It is intended for disaster recovery, not routine updates;
routine updates continue to use Exact Patch Replay.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tempfile
import tomllib
import zipfile

SCHEMA = "se-full-git-disaster-recovery-v1"
_FIXED_ZIP_TIME = (2020, 1, 1, 0, 0, 0)


def _version_archive_slug(version: str) -> str:
    """Map semantic project version to the canonical delivery-version slug.

    SubjectEvolution delivery names historically use the major+minor release
    identity (0.193 -> v0193).  The durable project version is now semantic
    (0.197.0), so a zero patch component must not accidentally become an extra
    digit (v01970).  Non-zero patch releases remain collision-free via ``pN``.
    """
    match = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)(?:[-+]([A-Za-z0-9.-]+))?", version)
    if match is None:
        raise ValueError(f"unsupported semantic project version for archive naming: {version!r}")
    major, minor, patch, suffix = match.groups()
    slug = f"{int(major)}{int(minor)}"
    if int(patch):
        slug += f"p{int(patch)}"
    if suffix:
        safe = re.sub(r"[^A-Za-z0-9]+", "-", suffix).strip("-")
        if safe:
            slug += f"-{safe}"
    return slug


def _run(cwd: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(args, cwd=cwd, text=True, capture_output=True, check=False)
    if check and result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip() or "command failed: " + " ".join(args))
    return result


def _git(project: Path, *args: str) -> str:
    return _run(project, "git", *args).stdout.strip()


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _assert_repository(project: Path) -> Path:
    project = project.resolve()
    top = Path(_git(project, "rev-parse", "--show-toplevel")).resolve()
    if top != project:
        raise ValueError(f"--project must be repository root: {project} != {top}")
    git_dir = project / ".git"
    if not git_dir.is_dir():
        raise ValueError("full Git disaster recovery currently requires a normal checkout with a .git directory")
    if _git(project, "rev-parse", "--is-bare-repository") == "true":
        raise ValueError("bare repositories are unsupported")
    dirty = [
        line for line in _git(project, "status", "--porcelain", "--untracked-files=all").splitlines()
        if not line.endswith(" .se-workspace.toml") and not line.endswith("/.se-workspace.toml")
    ]
    if dirty:
        raise RuntimeError("full Git disaster recovery packaging requires a clean worktree: " + json.dumps(dirty))
    return project


def _copy_tracked_worktree(project: Path, destination: Path) -> list[str]:
    names = [name for name in _run(project, "git", "ls-files", "-z").stdout.split("\0") if name]
    for name in names:
        source = project / name
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if source.is_symlink():
            target.symlink_to(os.readlink(source))
        elif source.is_file():
            shutil.copy2(source, target)
        else:
            raise RuntimeError(f"tracked path is neither file nor symlink: {name}")
    return names


def _copy_git_directory(project: Path, destination: Path) -> None:
    shutil.copytree(project / ".git", destination / ".git", symlinks=True)


def _validate_recovery_checkout(project: Path, *, expected_head: str, expected_branch: str) -> dict[str, object]:
    head = _git(project, "rev-parse", "HEAD")
    branch = _git(project, "branch", "--show-current")
    if head != expected_head:
        raise RuntimeError(f"recovery HEAD mismatch: {head} != {expected_head}")
    if branch != expected_branch:
        raise RuntimeError(f"recovery branch mismatch: {branch!r} != {expected_branch!r}")
    status = _git(project, "status", "--porcelain", "--untracked-files=all")
    if status:
        raise RuntimeError("recovery checkout is dirty: " + status)
    _run(project, "git", "fsck", "--full", "--no-dangling")
    return {
        "head": head,
        "branch": branch,
        "status_clean": True,
        "fsck_full_no_dangling": True,
    }


def _zip_member_info(path: Path, arcname: str) -> zipfile.ZipInfo:
    mode = path.lstat().st_mode
    info = zipfile.ZipInfo(arcname, date_time=_FIXED_ZIP_TIME)
    info.create_system = 3
    info.compress_type = zipfile.ZIP_DEFLATED
    if stat.S_ISLNK(mode):
        info.external_attr = (stat.S_IFLNK | 0o777) << 16
    else:
        info.external_attr = (stat.S_IFREG | stat.S_IMODE(mode)) << 16
    return info


def _write_tree(archive: zipfile.ZipFile, root: Path) -> int:
    count = 0
    for path in sorted(root.rglob("*")):
        if not (path.is_file() or path.is_symlink()):
            continue
        relative = path.relative_to(root.parent).as_posix()
        info = _zip_member_info(path, relative)
        data = os.readlink(path).encode("utf-8") if path.is_symlink() else path.read_bytes()
        archive.writestr(info, data)
        count += 1
    return count


def build_archive(project: Path, output: Path) -> dict[str, object]:
    project = _assert_repository(project)
    output = output.resolve()
    if output.exists():
        output.unlink()

    metadata = tomllib.loads((project / "pyproject.toml").read_text(encoding="utf-8"))
    version = str(metadata["project"]["version"])
    head = _git(project, "rev-parse", "HEAD")
    tree = _git(project, "rev-parse", "HEAD^{tree}")
    branch = _git(project, "branch", "--show-current")
    if not branch:
        raise ValueError("full Git disaster recovery requires an attached branch")

    refs = _git(project, "for-each-ref", "--format=%(refname) %(objectname)").splitlines()
    reflog_refs = _git(project, "reflog", "list").splitlines()

    with tempfile.TemporaryDirectory(prefix="se-full-git-recovery-") as temp_name:
        temp = Path(temp_name)
        root = temp / f"SubjectEvolution_v{_version_archive_slug(version)}_full_git"
        root.mkdir()
        tracked = _copy_tracked_worktree(project, root)
        _copy_git_directory(project, root)

        validation = _validate_recovery_checkout(root, expected_head=head, expected_branch=branch)
        handoff = {
            "schema": SCHEMA,
            "project_version": version,
            "artifact_role": "full-git-disaster-recovery",
            "contains_git_directory": True,
            "git_history_included": True,
            "restores_original_commit_hashes": True,
            "supports_branch_continuation": True,
            "routine_update_mechanism": "se-workspace patch replay",
            "head": head,
            "tree": tree,
            "branch": branch,
            "tracked_worktree_file_count": len(tracked),
            "ref_count": len(refs),
            "reflog_ref_count": len(reflog_refs),
            "validation": validation,
        }
        (root / "DISASTER_RECOVERY_HANDOFF.json").write_text(
            json.dumps(handoff, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        # The handoff is intentionally outside Git tracking in the archive root.  To keep
        # the recovered repository clean, remove it from the repository root before zipping
        # and place it beside the repository directory in the ZIP.
        handoff_bytes = (root / "DISASTER_RECOVERY_HANDOFF.json").read_bytes()
        (root / "DISASTER_RECOVERY_HANDOFF.json").unlink()

        output.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            file_count = _write_tree(archive, root)
            handoff_name = f"{root.name}__DISASTER_RECOVERY_HANDOFF.json"
            info = zipfile.ZipInfo(handoff_name, date_time=_FIXED_ZIP_TIME)
            info.create_system = 3
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (stat.S_IFREG | 0o644) << 16
            archive.writestr(info, handoff_bytes)

    return {
        "schema": SCHEMA,
        "version": version,
        "output": str(output),
        "sha256": _sha256(output),
        "archive_root": f"SubjectEvolution_v{_version_archive_slug(version)}_full_git",
        "head": head,
        "tree": tree,
        "branch": branch,
        "tracked_worktree_file_count": len(tracked),
        "ref_count": len(refs),
        "reflog_ref_count": len(reflog_refs),
        "archive_file_count": file_count,
        "validation": validation,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a full Git SubjectEvolution disaster-recovery ZIP")
    parser.add_argument("--project", default=".")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    print(json.dumps(build_archive(Path(args.project), Path(args.output)), ensure_ascii=False))


if __name__ == "__main__":
    main()
