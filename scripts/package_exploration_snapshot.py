#!/usr/bin/env python3
"""Package a portable exploration snapshot without declaring a release.

A source-tree copy alone cannot transport Git commits.  This snapshot therefore
contains three distinct history transports:

* a self-contained Git bundle for exact branch restoration with original hashes;
* a cumulative binary patch for final-tree reconstruction only;
* a per-commit format-patch series for linear histories.

The project copy intentionally excludes ``.git``.  ``EXPLORATION_HANDOFF.json``
and ``EXPLORATION_HISTORY/`` make that distinction machine-readable.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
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

SNAPSHOT_SCHEMA = "se-exploration-snapshot-v2"


def _git(project: Path, *args: str) -> str:
    completed = subprocess.run(
        ("git", *args), cwd=project, text=True, capture_output=True, check=False
    )
    if completed.returncode != 0:
        raise RuntimeError(completed.stderr.strip() or "git command failed")
    return completed.stdout.strip()


def _git_bytes(project: Path, *args: str) -> bytes:
    completed = subprocess.run(
        ("git", *args), cwd=project, capture_output=True, check=False
    )
    if completed.returncode != 0:
        raise RuntimeError(completed.stderr.decode(errors="replace").strip() or "git command failed")
    return completed.stdout


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _safe_ref(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", value).strip("-") or "detached"


def _assert_clean_named_branch(project: Path, baseline_ref: str) -> tuple[str, str, str]:
    branch = _git(project, "branch", "--show-current")
    if not branch:
        raise RuntimeError("exploration snapshot requires a named Git branch")
    dirty_lines = [
        line for line in _git(project, "status", "--porcelain", "--untracked-files=all").splitlines()
        if not line.endswith(" .se-workspace.toml") and not line.endswith("/.se-workspace.toml")
    ]
    if dirty_lines:
        raise RuntimeError(
            "exploration snapshot requires a clean worktree; commit or remove pending changes first"
        )
    head = _git(project, "rev-parse", "HEAD")
    baseline = _git(project, "rev-parse", baseline_ref)
    completed = subprocess.run(
        ("git", "merge-base", "--is-ancestor", baseline, head),
        cwd=project,
        capture_output=True,
        check=False,
    )
    if completed.returncode != 0:
        raise RuntimeError(f"baseline {baseline_ref!r} is not an ancestor of HEAD")
    return branch, head, baseline


def _history(project: Path, baseline: str, head: str) -> dict[str, object]:
    all_commits = tuple(
        line
        for line in _git(
            project, "rev-list", "--reverse", "--topo-order", f"{baseline}..{head}"
        ).splitlines()
        if line
    )
    first_parent = tuple(
        line
        for line in _git(
            project, "rev-list", "--reverse", "--first-parent", f"{baseline}..{head}"
        ).splitlines()
        if line
    )
    graph: list[dict[str, object]] = []
    merge_commits: list[str] = []
    for commit in all_commits:
        parent_line = _git(project, "show", "-s", "--format=%H %P", commit).split()
        parents = parent_line[1:]
        if len(parents) > 1:
            merge_commits.append(commit)
        graph.append(
            {
                "commit": commit,
                "parents": parents,
                "subject": _git(project, "show", "-s", "--format=%s", commit),
                "author_name": _git(project, "show", "-s", "--format=%an", commit),
                "author_email": _git(project, "show", "-s", "--format=%ae", commit),
            }
        )
    linear = not merge_commits and all_commits == first_parent
    return {
        "branch_commits": list(all_commits),
        "first_parent_commits": list(first_parent),
        "merge_commits": merge_commits,
        "history_shape": "linear" if linear else "contains-merges-or-side-history",
        "linear": linear,
        "commit_graph": graph,
    }


def _write_restore_guide(path: Path) -> None:
    path.write_text(
        """# Exploration history restore\n\n"
        "The source tree in this snapshot intentionally has no `.git` directory.\n\n"
        "## Exact branch restoration\n\n"
        "Use the bundled repository object database:\n\n"
        "```bash\n"
        "python scripts/restore_exploration_snapshot.py --snapshot <snapshot.zip> --clone-to <destination>\n"
        "```\n\n"
        "This preserves the original commit hashes and branch history.\n\n"
        "## Promotion from an authoritative main checkout\n\n"
        "Extract `EXPLORATION_HISTORY/history.bundle`, fetch the exploration ref into a temporary remote ref, "
        "then create `promote/<scope>` from main and cherry-pick only selected non-merge commits. "
        "Histories containing merges should normally be cleaned or reimplemented.\n\n"
        "## Tree-only fallback\n\n"
        "`cumulative.patch` reconstructs the final tree but does not preserve commit boundaries. "
        "For a linear branch, `format-patch/` can recreate the commit sequence on an equivalent baseline with `git am`.\n"
        """,
        encoding="utf-8",
    )


def build_snapshot(
    project: Path,
    output: Path,
    *,
    baseline_ref: str,
    record: Path | None = None,
) -> dict[str, object]:
    project = project.resolve()
    output = output.resolve()
    try:
        output.relative_to(project)
    except ValueError:
        pass
    else:
        raise RuntimeError("exploration snapshot output must be outside the project tree")
    metadata = tomllib.loads((project / "pyproject.toml").read_text(encoding="utf-8"))
    version = str(metadata["project"]["version"])
    branch, head, baseline = _assert_clean_named_branch(project, baseline_ref)
    history = _history(project, baseline, head)
    head_tree = _git(project, "rev-parse", f"{head}^{{tree}}")
    record_payload: dict[str, object] | None = None
    record_sha256: str | None = None
    if record is not None:
        record = record.expanduser().resolve()
        record_payload = json.loads(record.read_text(encoding="utf-8"))
        if record_payload.get("schema") != "se-exploration-handoff-v2":
            raise RuntimeError("exploration snapshot requires a v2 exploration record")
        expected = {
            "branch": branch,
            "head_commit": head,
            "baseline_commit": baseline,
            "history_shape": history["history_shape"],
        }
        stale = {
            key: (record_payload.get(key), value)
            for key, value in expected.items()
            if record_payload.get(key) != value
        }
        if stale:
            raise RuntimeError(f"exploration record does not match current branch identity: {stale}")
        record_sha256 = _sha256(record)

    with tempfile.TemporaryDirectory(prefix="se-exploration-snapshot-") as temp_name:
        temp = Path(temp_name)
        root = temp / f"se_v{version.replace('.', '')}_{_safe_ref(branch)}_{head[:12]}"
        _copy_project(project, root)
        history_root = root / "EXPLORATION_HISTORY"
        history_root.mkdir(parents=True)

        bundle = history_root / "history.bundle"
        subprocess.run(
            ("git", "bundle", "create", str(bundle), branch),
            cwd=project,
            check=True,
            capture_output=True,
        )
        subprocess.run(
            ("git", "bundle", "verify", str(bundle)),
            cwd=project,
            check=True,
            capture_output=True,
        )

        cumulative = history_root / "cumulative.patch"
        cumulative.write_bytes(_git_bytes(project, "diff", "--binary", "--full-index", baseline, head))
        graph_path = history_root / "commit_graph.json"
        graph_path.write_text(
            json.dumps(history["commit_graph"], ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        guide = history_root / "RESTORE.md"
        _write_restore_guide(guide)

        series: list[dict[str, str]] = []
        if bool(history["linear"]):
            series_root = history_root / "format-patch"
            series_root.mkdir()
            subprocess.run(
                (
                    "git", "format-patch", "--binary", "--full-index", "--no-signature",
                    "--output-directory", str(series_root), f"{baseline}..{head}",
                ),
                cwd=project,
                check=True,
                capture_output=True,
            )
            for path in sorted(series_root.glob("*.patch")):
                series.append(
                    {
                        "path": path.relative_to(root).as_posix(),
                        "sha256": _sha256(path),
                    }
                )

        manifest: dict[str, object] = {
            "schema": SNAPSHOT_SCHEMA,
            "project_version": version,
            "artifact_role": "portable-exploration-history-and-source-snapshot",
            "contains_git_directory": False,
            "git_history_included": True,
            "git_history_restorable": True,
            "branch": branch,
            "head_commit": head,
            "head_tree": head_tree,
            "baseline_ref": baseline_ref,
            "baseline_commit": baseline,
            "branch_commits": history["branch_commits"],
            "first_parent_commits": history["first_parent_commits"],
            "merge_commits": history["merge_commits"],
            "history_shape": history["history_shape"],
            "integration_disposition": "hold",
            "mainline_release": False,
            "version_bump_required": False,
            "history_transport": {
                "git_bundle": {
                    "path": bundle.relative_to(root).as_posix(),
                    "sha256": _sha256(bundle),
                    "self_contained": True,
                    "preserves_original_commit_hashes": True,
                },
                "cumulative_binary_patch": {
                    "path": cumulative.relative_to(root).as_posix(),
                    "sha256": _sha256(cumulative),
                    "preserves_commit_boundaries": False,
                },
                "format_patch_series": series,
                "commit_graph": {
                    "path": graph_path.relative_to(root).as_posix(),
                    "sha256": _sha256(graph_path),
                },
            },
            "promotion_instruction": (
                "restore/fetch the bundled history, create promote/<scope> from authoritative main, "
                "then cherry-pick -n selected non-merge commits or reimplement one coherent change"
            ),
            "merge_history_promotion_policy": (
                "reimplement-or-clean-history" if history["merge_commits"] else "ordered-cherry-pick-or-reimplement"
            ),
            "promotion_transport": {
                "bundle_ref": f"refs/heads/{branch}",
                "suggested_fetch_ref": f"refs/remotes/exploration/{_safe_ref(branch)}",
                "selected_commits_must_follow_record_order": True,
                "whole_branch_merge_forbidden": True,
            },
        }
        if record is not None:
            manifest["exploration_record"] = {
                "name": record.name,
                "sha256": record_sha256,
                "schema": record_payload["schema"] if record_payload else None,
            }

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
    return {
        **manifest,
        "output": str(output),
        "file_count": len(files),
    }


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
