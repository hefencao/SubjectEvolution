#!/usr/bin/env python3
"""Build a clean deterministic project source snapshot from a disposable tree.

The archive excludes runtime/build/cache state, but preserves Git-tracked
machine governance state and all active iteration/alignment documents.  Frozen
targets may bind old iteration paths by SHA, so release packaging must never
prune them merely because they share or differ from the current project version.
"""
from __future__ import annotations

import argparse
import fnmatch
import json
from pathlib import Path
import re
import shutil
import stat
import tempfile
import tomllib
import zipfile



def _prune_legacy_version_docs(project: Path) -> list[str]:
    root = project / "docs"
    if not root.exists():
        return []
    removed: list[str] = []
    for path in sorted(root.iterdir()):
        if not re.match(r"^v\d+\.", path.name):
            continue
        removed.append(path.relative_to(project).as_posix())
        if path.is_dir() and not path.is_symlink():
            shutil.rmtree(path)
        else:
            path.unlink()
    return removed


EXCLUDED_DIR_NAMES = {
    ".git", ".hg", ".svn", ".validation", "__pycache__", ".pytest_cache",
    "build", "dist", ".release-env",
}
EXCLUDED_FILE_PATTERNS = ("*.pyc", "*.pyo", "*.egg-info", "*.zip", "*.patch")


def _copy_project(source: Path, destination: Path) -> None:
    def ignore(directory: str, names: list[str]) -> set[str]:
        base = Path(directory)
        excluded: set[str] = set()
        for name in names:
            path = base / name
            if name == ".se-workspace.toml":
                excluded.add(name)
            elif name in EXCLUDED_DIR_NAMES or name.endswith(".egg-info"):
                excluded.add(name)
            elif any(fnmatch.fnmatch(name, pattern) for pattern in EXCLUDED_FILE_PATTERNS):
                excluded.add(name)
            elif path.is_dir() and base == source and name in {"runs", "analyses"}:
                # Keep the directory role README only; runtime results belong in result bundles.
                pass
        return excluded
    shutil.copytree(source, destination, ignore=ignore)
    for role in ("runs", "analyses"):
        root = destination / role
        if root.exists():
            for path in sorted(root.iterdir()):
                if path.name != "README.md":
                    if path.is_dir():
                        shutil.rmtree(path)
                    else:
                        path.unlink()


def build_archive(project: Path, output: Path) -> dict[str, object]:
    project = project.resolve()
    metadata = tomllib.loads((project / "pyproject.toml").read_text(encoding="utf-8"))
    version = str(metadata["project"]["version"])
    major, minor, *_ = version.split(".")
    output = output.resolve()
    with tempfile.TemporaryDirectory(prefix="se-project-archive-") as temp_name:
        temp = Path(temp_name)
        archive_root = temp / f"se_v{major}{minor.replace('.', '')}_project"
        # Preserve the established user-facing root naming with zero-padded minor.
        archive_root = temp / f"se_v{int(major):01d}{int(minor):02d}_project"
        _copy_project(project, archive_root)
        removed_legacy = _prune_legacy_version_docs(archive_root)
        iteration_docs = sorted(
            path.relative_to(archive_root).as_posix()
            for path in (archive_root / "docs" / "迭代").glob("*")
            if path.is_file()
        ) if (archive_root / "docs" / "迭代").exists() else []
        state_files = sorted(
            path.relative_to(archive_root).as_posix()
            for path in (archive_root / "state").glob("*.json")
            if path.is_file()
        ) if (archive_root / "state").exists() else []
        handoff = {
            "schema": "se-project-archive-handoff-v1",
            "project_version": version,
            "artifact_role": "mainline-source-snapshot",
            "contains_git_directory": False,
            "git_history_included": False,
            "restores_original_commit_hashes": False,
            "supports_build_test_and_patch_application": True,
            "supports_branch_continuation": False,
            "synthetic_git_init_allowed": True,
            "synthetic_commit_ids_are_authoritative": False,
            "branch_history_transport": "use an exploration snapshot containing EXPLORATION_HISTORY/history.bundle",
            "machine_state_included": bool(state_files),
            "iteration_docs_pruned_by_version": False,
        }
        (archive_root / "PROJECT_ARCHIVE_HANDOFF.json").write_text(
            json.dumps(handoff, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        files = sorted(path for path in archive_root.rglob("*") if path.is_file())
        output.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            for path in files:
                relative = Path(archive_root.name) / path.relative_to(archive_root)
                info = zipfile.ZipInfo(relative.as_posix(), date_time=(1980, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = (stat.S_IFREG | 0o644) << 16
                archive.writestr(info, path.read_bytes())
    return {
        "schema": "se-project-archive-v1",
        "version": version,
        "output": str(output),
        "retained_iteration_docs": iteration_docs,
        "retained_machine_state_files": state_files,
        "pruned_iteration_docs": [],
        "pruned_legacy_version_docs": removed_legacy,
        "file_count": len(files),
        "artifact_role": "mainline-source-snapshot",
        "git_history_included": False,
        "supports_branch_continuation": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", default=".")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    print(json.dumps(build_archive(Path(args.project), Path(args.output)), ensure_ascii=False))

if __name__ == "__main__":
    main()
