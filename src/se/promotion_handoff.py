"""Portable promotion handoffs that bind tree patches to Git histories.

A patch intentionally carries only a tree delta.  This module packages that
patch together with two independent history transports:

* a promotion Git bundle containing the accepted mainline commit(s); and
* the original portable exploration snapshot containing the source branch.

The manifest binds selected exploration commits, promotion commits, trees and
artifact checksums so a patch is never mistaken for a complete history record.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile

PROMOTION_HANDOFF_SCHEMA = "se-promotion-handoff-v1"
VERIFY_REPORT_SCHEMA = "se-promotion-handoff-verify-report-v1"
RESTORE_REPORT_SCHEMA = "se-promotion-handoff-restore-report-v1"
_ALLOWED_MODES = {"preserve-selected", "squash-selected", "reimplemented"}
_ALLOWED_TREE_RELATIONS = {"exact", "non-exact-reviewed"}
_FIXED_ZIP_TIME = (2020, 1, 1, 0, 0, 0)


def _run(
    cwd: Path,
    *args: str,
    text: bool = True,
    check: bool = True,
) -> subprocess.CompletedProcess[str] | subprocess.CompletedProcess[bytes]:
    completed = subprocess.run(
        args,
        cwd=cwd,
        text=text,
        capture_output=True,
        check=False,
    )
    if check and completed.returncode != 0:
        stderr = completed.stderr if text else completed.stderr.decode(errors="replace")
        raise RuntimeError(stderr.strip() or f"command failed: {' '.join(args)}")
    return completed


def _git(project: Path, *args: str) -> str:
    return str(_run(project, "git", *args).stdout).strip()


def _git_bytes(project: Path, *args: str) -> bytes:
    return bytes(_run(project, "git", *args, text=False).stdout)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _safe_name(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", value).strip("-") or "promotion"


def _zip_write_tree(root: Path, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(root.rglob("*"), key=lambda item: item.relative_to(root).as_posix()):
            if path.is_dir():
                continue
            relative = f"{root.name}/{path.relative_to(root).as_posix()}"
            info = zipfile.ZipInfo(relative, _FIXED_ZIP_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o100644 << 16)
            archive.writestr(info, path.read_bytes())


def _snapshot_manifest(snapshot: Path) -> tuple[str, dict[str, object]]:
    with zipfile.ZipFile(snapshot) as archive:
        names = archive.namelist()
        matches = [name for name in names if name.endswith("/EXPLORATION_HANDOFF.json")]
        if len(matches) != 1:
            raise ValueError("exploration snapshot must contain exactly one EXPLORATION_HANDOFF.json")
        name = matches[0]
        manifest = json.loads(archive.read(name))
    if manifest.get("schema") != "se-exploration-snapshot-v2":
        raise ValueError("promotion handoff requires a v2 exploration snapshot")
    if not manifest.get("git_history_restorable"):
        raise ValueError("exploration snapshot does not contain restorable Git history")
    return name.rsplit("/", 1)[0], manifest


def _resolve_snapshot_commit(value: str, branch_commits: list[str]) -> str:
    matches = [commit for commit in branch_commits if commit == value or commit.startswith(value)]
    if len(matches) != 1:
        raise ValueError(f"selected commit is absent or ambiguous in exploration snapshot: {value}")
    return matches[0]


def _ordered_subset(selected: list[str], branch_commits: list[str]) -> bool:
    positions = []
    for commit in selected:
        if commit not in branch_commits:
            return False
        positions.append(branch_commits.index(commit))
    return len(positions) == len(set(positions)) and positions == sorted(positions)


def _restore_nested_exploration(snapshot: Path, destination: Path) -> dict[str, object]:
    root, manifest = _snapshot_manifest(snapshot)
    if destination.exists() and any(destination.iterdir()):
        raise ValueError(f"destination is not empty: {destination}")
    bundle_relative = str(manifest["history_transport"]["git_bundle"]["path"])
    with tempfile.TemporaryDirectory(prefix="se-nested-exploration-restore-") as temp_name:
        temp = Path(temp_name)
        bundle = temp / "history.bundle"
        with zipfile.ZipFile(snapshot) as archive:
            bundle.write_bytes(archive.read(f"{root}/{bundle_relative}"))
        destination.parent.mkdir(parents=True, exist_ok=True)
        _run(temp, "git", "clone", "--no-checkout", str(bundle), str(destination))
        branch = str(manifest["branch"])
        head = str(manifest["head_commit"])
        if _run(
            destination,
            "git",
            "show-ref",
            "--verify",
            "--quiet",
            f"refs/heads/{branch}",
            check=False,
        ).returncode == 0:
            _run(destination, "git", "switch", branch)
        else:
            _run(destination, "git", "switch", "-c", branch, head)
        baseline_ref = str(manifest["baseline_ref"])
        baseline_commit = str(manifest["baseline_commit"])
        if baseline_ref != branch and _run(
            destination,
            "git",
            "show-ref",
            "--verify",
            "--quiet",
            f"refs/heads/{baseline_ref}",
            check=False,
        ).returncode != 0:
            _run(destination, "git", "branch", baseline_ref, baseline_commit)
        _run(destination, "git", "remote", "remove", "origin")
    restored_head = _git(destination, "rev-parse", "HEAD")
    restored_tree = _git(destination, "rev-parse", "HEAD^{tree}")
    if restored_head != manifest["head_commit"] or restored_tree != manifest["head_tree"]:
        raise RuntimeError("restored exploration branch identity does not match manifest")
    return {
        "branch": manifest["branch"],
        "head_commit": restored_head,
        "head_tree": restored_tree,
        "passed": True,
    }


def _assert_clean(project: Path) -> None:
    dirty = [
        line
        for line in _git(project, "status", "--porcelain", "--untracked-files=all").splitlines()
        if not line.endswith(" .se-workspace.toml") and not line.endswith("/.se-workspace.toml")
    ]
    if dirty:
        raise RuntimeError("promotion handoff requires a clean worktree")


def _normalize_promotion_branch(project: Path, promotion_ref: str) -> str:
    """Return a restorable local branch name for a promotion ref.

    A symbolic ``HEAD`` is convenient at pack time but is not a legal branch
    name to recreate during restore.  Resolve it eagerly and reject detached
    HEADs so the manifest never stores an ambiguous pseudo-ref.
    """

    candidate = promotion_ref.strip()
    if not candidate:
        raise ValueError("promotion ref must not be empty")
    if candidate == "HEAD":
        symbolic = _run(
            project,
            "git",
            "symbolic-ref",
            "--quiet",
            "--short",
            "HEAD",
            check=False,
        )
        if symbolic.returncode != 0 or not str(symbolic.stdout).strip():
            raise ValueError(
                "promotion_ref=HEAD requires an attached named local branch; "
                "detached HEAD cannot be packaged as a restorable promotion"
            )
        candidate = str(symbolic.stdout).strip()
    if candidate.startswith("refs/heads/"):
        candidate = candidate[len("refs/heads/") :]
    if not candidate or candidate == "HEAD":
        raise ValueError("promotion ref must resolve to a named local branch")
    exists = _run(
        project,
        "git",
        "show-ref",
        "--verify",
        "--quiet",
        f"refs/heads/{candidate}",
        check=False,
    )
    if exists.returncode != 0:
        raise ValueError(
            "promotion ref must name a local branch (or attached HEAD): "
            f"{promotion_ref}"
        )
    return candidate


def package_promotion_handoff(
    project: Path,
    output: Path,
    *,
    baseline_ref: str,
    promotion_ref: str,
    exploration_snapshot: Path,
    selected_commits: list[str],
    promotion_mode: str,
    tree_relation: str,
    rationale: str,
    exploration_record: Path | None = None,
) -> dict[str, object]:
    project = project.expanduser().resolve()
    output = output.expanduser().resolve()
    exploration_snapshot = exploration_snapshot.expanduser().resolve()
    _assert_clean(project)
    if promotion_mode not in _ALLOWED_MODES:
        raise ValueError(f"unsupported promotion mode: {promotion_mode}")
    if tree_relation not in _ALLOWED_TREE_RELATIONS:
        raise ValueError(f"unsupported tree relation: {tree_relation}")
    if not selected_commits:
        raise ValueError("at least one selected exploration commit is required")
    if not rationale.strip():
        raise ValueError("promotion handoff requires a non-empty rationale")

    promotion_branch = _normalize_promotion_branch(project, promotion_ref)
    baseline_commit = _git(project, "rev-parse", f"{baseline_ref}^{{commit}}")
    promotion_commit = _git(project, "rev-parse", f"{promotion_branch}^{{commit}}")
    ancestor = _run(
        project,
        "git",
        "merge-base",
        "--is-ancestor",
        baseline_commit,
        promotion_commit,
        check=False,
    )
    if ancestor.returncode != 0:
        raise ValueError("promotion baseline is not an ancestor of promotion head")
    baseline_tree = _git(project, "rev-parse", f"{baseline_commit}^{{tree}}")
    promotion_tree = _git(project, "rev-parse", f"{promotion_commit}^{{tree}}")
    promotion_commits = [
        line
        for line in _git(
            project,
            "rev-list",
            "--reverse",
            "--topo-order",
            f"{baseline_commit}..{promotion_commit}",
        ).splitlines()
        if line
    ]
    if not promotion_commits:
        raise ValueError("promotion range contains no commits")

    _, snapshot = _snapshot_manifest(exploration_snapshot)
    branch_commits = [str(value) for value in snapshot["branch_commits"]]
    merge_commits = {str(value) for value in snapshot["merge_commits"]}
    selected_commits = [
        _resolve_snapshot_commit(value, branch_commits) for value in selected_commits
    ]
    if not _ordered_subset(selected_commits, branch_commits):
        raise ValueError("selected commits must be a unique ordered subset of exploration branch commits")
    selected_merges = [value for value in selected_commits if value in merge_commits]
    if selected_merges:
        raise ValueError(f"merge commits cannot be direct promotion selections: {selected_merges}")
    if tree_relation == "exact" and promotion_tree != str(snapshot["head_tree"]):
        raise ValueError("exact tree relation requires promotion tree == exploration head tree")

    with tempfile.TemporaryDirectory(prefix="se-promotion-handoff-") as temp_name:
        temp = Path(temp_name)
        root = temp / f"se_promotion_{_safe_name(promotion_branch)}_{promotion_commit[:12]}"
        artifacts = root / "artifacts"
        artifacts.mkdir(parents=True)

        patch = artifacts / "promotion.patch"
        patch.write_bytes(
            _git_bytes(
                project,
                "diff",
                "--binary",
                "--full-index",
                baseline_commit,
                promotion_commit,
            )
        )
        bundle = artifacts / "promotion.bundle"
        _run(project, "git", "bundle", "create", str(bundle), promotion_branch)
        _run(project, "git", "bundle", "verify", str(bundle))
        nested_snapshot = artifacts / "exploration_snapshot.zip"
        shutil.copy2(exploration_snapshot, nested_snapshot)

        record_relative: str | None = None
        record_sha256: str | None = None
        if exploration_record is not None:
            exploration_record = exploration_record.expanduser().resolve()
            record_target = artifacts / "exploration_record.json"
            shutil.copy2(exploration_record, record_target)
            record_relative = record_target.relative_to(root).as_posix()
            record_sha256 = _sha256(record_target)

        manifest: dict[str, object] = {
            "schema": PROMOTION_HANDOFF_SCHEMA,
            "artifact_role": "promotion-tree-and-history-handoff",
            "project_version": snapshot.get("project_version"),
            "patch_carries_commit_history": False,
            "patch_is_complete_handoff": False,
            "portable_history_is_required": True,
            "baseline": {
                "ref": baseline_ref,
                "commit": baseline_commit,
                "tree": baseline_tree,
            },
            "promotion": {
                "ref": promotion_branch,
                "commit": promotion_commit,
                "tree": promotion_tree,
                "commits": promotion_commits,
                "mode": promotion_mode,
            },
            "exploration": {
                "branch": snapshot["branch"],
                "head_commit": snapshot["head_commit"],
                "head_tree": snapshot["head_tree"],
                "baseline_commit": snapshot["baseline_commit"],
                "history_shape": snapshot["history_shape"],
                "branch_commits": branch_commits,
                "selected_commits": selected_commits,
            },
            "tree_relation": tree_relation,
            "tree_relation_verified": tree_relation == "exact",
            "rationale": rationale.strip(),
            "artifacts": {
                "promotion_patch": {
                    "path": patch.relative_to(root).as_posix(),
                    "sha256": _sha256(patch),
                    "preserves_commit_history": False,
                },
                "promotion_bundle": {
                    "path": bundle.relative_to(root).as_posix(),
                    "sha256": _sha256(bundle),
                    "preserves_promotion_commit_hashes": True,
                },
                "exploration_snapshot": {
                    "path": nested_snapshot.relative_to(root).as_posix(),
                    "sha256": _sha256(nested_snapshot),
                    "preserves_exploration_commit_hashes": True,
                },
            },
            "exploration_record": (
                {"path": record_relative, "sha256": record_sha256}
                if record_relative is not None
                else None
            ),
            "verification_contract": {
                "apply_patch_from_bundled_baseline_and_compare_promotion_tree": True,
                "verify_promotion_bundle": True,
                "verify_nested_exploration_snapshot": True,
                "restore_both_histories": True,
            },
        }
        (root / "PROMOTION_HANDOFF.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        (root / "VERIFY.md").write_text(
            "# Promotion handoff\n\n"
            "`promotion.patch` only carries the accepted tree delta. "
            "It is not a commit-history archive.\n\n"
            "Verify the complete handoff:\n\n"
            "```bash\n"
            "se-promotion-handoff verify --handoff <handoff.zip>\n"
            "```\n\n"
            "Restore both exact histories:\n\n"
            "```bash\n"
            "se-promotion-handoff restore --handoff <handoff.zip> \\\n"
            "  --promotion-clone-to <promotion-repo> \\\n"
            "  --exploration-clone-to <exploration-repo>\n"
            "```\n",
            encoding="utf-8",
        )
        _zip_write_tree(root, output)

    report = verify_promotion_handoff(output)
    report["output"] = str(output)
    return report


def _load_handoff(handoff: Path) -> tuple[str, dict[str, object]]:
    with zipfile.ZipFile(handoff) as archive:
        matches = [name for name in archive.namelist() if name.endswith("/PROMOTION_HANDOFF.json")]
        if len(matches) != 1:
            raise ValueError("handoff must contain exactly one PROMOTION_HANDOFF.json")
        name = matches[0]
        manifest = json.loads(archive.read(name))
    if manifest.get("schema") != PROMOTION_HANDOFF_SCHEMA:
        raise ValueError("unsupported promotion handoff schema")
    return name.rsplit("/", 1)[0], manifest


def verify_promotion_handoff(handoff: Path) -> dict[str, object]:
    handoff = handoff.expanduser().resolve()
    root, manifest = _load_handoff(handoff)
    artifacts = manifest["artifacts"]
    with tempfile.TemporaryDirectory(prefix="se-promotion-verify-") as temp_name:
        temp = Path(temp_name)
        extracted: dict[str, Path] = {}
        with zipfile.ZipFile(handoff) as archive:
            for key in ("promotion_patch", "promotion_bundle", "exploration_snapshot"):
                spec = artifacts[key]
                member = f"{root}/{spec['path']}"
                target = temp / Path(str(spec["path"])).name
                target.write_bytes(archive.read(member))
                if _sha256(target) != spec["sha256"]:
                    raise RuntimeError(f"artifact checksum mismatch: {key}")
                extracted[key] = target

        _, snapshot = _snapshot_manifest(extracted["exploration_snapshot"])
        exploration = manifest["exploration"]
        for key in ("branch", "head_commit", "head_tree", "baseline_commit", "history_shape"):
            if exploration[key] != snapshot[key]:
                raise RuntimeError(f"nested exploration identity mismatch: {key}")
        if list(exploration["branch_commits"]) != list(snapshot["branch_commits"]):
            raise RuntimeError("nested exploration commit graph mismatch")
        if not _ordered_subset(
            [str(value) for value in exploration["selected_commits"]],
            [str(value) for value in exploration["branch_commits"]],
        ):
            raise RuntimeError("selected exploration commit order is invalid")

        verify_repo = temp / "bundle-verify"
        verify_repo.mkdir()
        _run(verify_repo, "git", "init", "-q")
        _run(verify_repo, "git", "bundle", "verify", str(extracted["promotion_bundle"]))
        promotion_repo = temp / "promotion"
        _run(temp, "git", "clone", "--no-checkout", str(extracted["promotion_bundle"]), str(promotion_repo))
        baseline_commit = str(manifest["baseline"]["commit"])
        promotion_commit = str(manifest["promotion"]["commit"])
        promotion_tree = str(manifest["promotion"]["tree"])
        for commit in (baseline_commit, promotion_commit):
            if _run(promotion_repo, "git", "cat-file", "-e", f"{commit}^{{commit}}", check=False).returncode != 0:
                raise RuntimeError(f"promotion bundle is missing commit: {commit}")
        _run(promotion_repo, "git", "checkout", "--detach", baseline_commit)
        _run(promotion_repo, "git", "apply", "--index", str(extracted["promotion_patch"]))
        patched_tree = _git(promotion_repo, "write-tree")
        if patched_tree != promotion_tree:
            raise RuntimeError("promotion patch does not reconstruct the declared promotion tree")
        if manifest["tree_relation"] == "exact" and promotion_tree != snapshot["head_tree"]:
            raise RuntimeError("exact exploration/promotion tree relation is false")

    return {
        "schema": VERIFY_REPORT_SCHEMA,
        "handoff": str(handoff),
        "baseline_commit": manifest["baseline"]["commit"],
        "promotion_commit": manifest["promotion"]["commit"],
        "promotion_tree": manifest["promotion"]["tree"],
        "exploration_head_commit": manifest["exploration"]["head_commit"],
        "selected_exploration_commits": manifest["exploration"]["selected_commits"],
        "promotion_commits": manifest["promotion"]["commits"],
        "patch_reconstructs_promotion_tree": True,
        "promotion_history_restorable": True,
        "exploration_history_restorable": True,
        "passed": True,
    }


def restore_promotion_handoff(
    handoff: Path,
    promotion_destination: Path,
    exploration_destination: Path,
) -> dict[str, object]:
    verification = verify_promotion_handoff(handoff)
    root, manifest = _load_handoff(handoff)
    promotion_destination = promotion_destination.expanduser().resolve()
    exploration_destination = exploration_destination.expanduser().resolve()
    for destination in (promotion_destination, exploration_destination):
        if destination.exists() and any(destination.iterdir()):
            raise ValueError(f"destination is not empty: {destination}")
    with tempfile.TemporaryDirectory(prefix="se-promotion-restore-") as temp_name:
        temp = Path(temp_name)
        artifacts = manifest["artifacts"]
        with zipfile.ZipFile(handoff) as archive:
            promotion_bundle = temp / "promotion.bundle"
            promotion_bundle.write_bytes(
                archive.read(f"{root}/{artifacts['promotion_bundle']['path']}")
            )
            snapshot = temp / "exploration_snapshot.zip"
            snapshot.write_bytes(
                archive.read(f"{root}/{artifacts['exploration_snapshot']['path']}")
            )
        promotion_destination.parent.mkdir(parents=True, exist_ok=True)
        _run(temp, "git", "clone", "--no-checkout", str(promotion_bundle), str(promotion_destination))
        promotion_ref = str(manifest["promotion"]["ref"])
        promotion_commit = str(manifest["promotion"]["commit"])
        if _run(
            promotion_destination,
            "git",
            "show-ref",
            "--verify",
            "--quiet",
            f"refs/heads/{promotion_ref}",
            check=False,
        ).returncode == 0:
            _run(promotion_destination, "git", "switch", promotion_ref)
        else:
            _run(promotion_destination, "git", "switch", "-c", promotion_ref, promotion_commit)
        _run(promotion_destination, "git", "remote", "remove", "origin")
        exploration_report = _restore_nested_exploration(snapshot, exploration_destination)

    restored_promotion = _git(promotion_destination, "rev-parse", "HEAD")
    if restored_promotion != manifest["promotion"]["commit"]:
        raise RuntimeError("restored promotion commit does not match manifest")
    return {
        "schema": RESTORE_REPORT_SCHEMA,
        "handoff": str(handoff),
        "promotion_destination": str(promotion_destination),
        "promotion_commit": restored_promotion,
        "exploration_destination": str(exploration_destination),
        "exploration_commit": exploration_report["head_commit"],
        "verification": verification,
        "passed": True,
    }
