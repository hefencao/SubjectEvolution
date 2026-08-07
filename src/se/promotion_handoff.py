"""Portable promotion handoffs with exact in-place Git ref restoration.

A patch carries a tree delta, not Git history.  A complete handoff therefore
binds three independent representations:

* Git bundles are the authoritative transport for original commit objects,
  hashes, parents and branch tips.
* Binary/format patches are review and replay fallbacks.  They do not preserve
  original commit identities and cannot generally preserve merge topology.
* A generated restore plan imports the exact promotion and exploration refs
  into an existing repository without checking out either branch or creating
  additional repositories.

The older clone-based restore remains available as ``clone-histories`` for
isolated inspection, but it is no longer the default restore semantics.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tempfile
import zipfile

PROMOTION_HANDOFF_SCHEMA = "se-promotion-handoff-v2"
LEGACY_PROMOTION_HANDOFF_SCHEMA = "se-promotion-handoff-v1"
_SUPPORTED_HANDOFF_SCHEMAS = {
    PROMOTION_HANDOFF_SCHEMA,
    LEGACY_PROMOTION_HANDOFF_SCHEMA,
}
VERIFY_REPORT_SCHEMA = "se-promotion-handoff-verify-report-v2"
RESTORE_REPORT_SCHEMA = "se-promotion-handoff-restore-report-v2"
CLONE_REPORT_SCHEMA = "se-promotion-handoff-clone-report-v1"
UPGRADE_REPORT_SCHEMA = "se-promotion-handoff-upgrade-report-v1"
_ALLOWED_MODES = {"preserve-selected", "squash-selected", "reimplemented"}
_ALLOWED_TREE_RELATIONS = {"exact", "non-exact-reviewed"}
_FIXED_ZIP_TIME = (2020, 1, 1, 0, 0, 0)


def _run(
    cwd: Path,
    *args: str,
    text: bool = True,
    check: bool = True,
    input_text: str | None = None,
) -> subprocess.CompletedProcess[str] | subprocess.CompletedProcess[bytes]:
    completed = subprocess.run(
        args,
        cwd=cwd,
        text=text,
        input=input_text,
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


def _canonical_sha256(value: object) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _safe_name(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", value).strip("-") or "promotion"


def _zip_write_tree(root: Path, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(
        output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9
    ) as archive:
        for path in sorted(
            root.rglob("*"), key=lambda item: item.relative_to(root).as_posix()
        ):
            if path.is_dir():
                continue
            relative = f"{root.name}/{path.relative_to(root).as_posix()}"
            info = zipfile.ZipInfo(relative, _FIXED_ZIP_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            executable = (
                path.parent.name == "commands"
                and path.suffix in {".py", ".sh"}
            )
            mode = 0o755 if executable else 0o644
            info.external_attr = ((stat.S_IFREG | mode) << 16)
            archive.writestr(info, path.read_bytes())


def _snapshot_manifest(snapshot: Path) -> tuple[str, dict[str, object]]:
    with zipfile.ZipFile(snapshot) as archive:
        matches = [
            name
            for name in archive.namelist()
            if name.endswith("/EXPLORATION_HANDOFF.json")
        ]
        if len(matches) != 1:
            raise ValueError(
                "exploration snapshot must contain exactly one EXPLORATION_HANDOFF.json"
            )
        name = matches[0]
        manifest = json.loads(archive.read(name))
    if manifest.get("schema") != "se-exploration-snapshot-v2":
        raise ValueError("promotion handoff requires a v2 exploration snapshot")
    if not manifest.get("git_history_restorable"):
        raise ValueError("exploration snapshot does not contain restorable Git history")
    return name.rsplit("/", 1)[0], manifest


def _extract_snapshot_bundle(snapshot: Path, destination: Path) -> dict[str, object]:
    root, manifest = _snapshot_manifest(snapshot)
    spec = manifest["history_transport"]["git_bundle"]
    member = f"{root}/{spec['path']}"
    with zipfile.ZipFile(snapshot) as archive:
        destination.write_bytes(archive.read(member))
    if _sha256(destination) != spec["sha256"]:
        raise RuntimeError("exploration bundle checksum mismatch")
    return manifest


def _copy_snapshot_patch_series(
    snapshot: Path,
    destination: Path,
) -> list[dict[str, str]]:
    root, manifest = _snapshot_manifest(snapshot)
    series = list(manifest["history_transport"].get("format_patch_series", []))
    copied: list[dict[str, str]] = []
    if not series:
        return copied
    destination.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(snapshot) as archive:
        for index, item in enumerate(series, start=1):
            member = f"{root}/{item['path']}"
            target = destination / f"{index:04d}-{Path(str(item['path'])).name}"
            target.write_bytes(archive.read(member))
            checksum = _sha256(target)
            if checksum != item["sha256"]:
                raise RuntimeError("exploration format-patch checksum mismatch")
            copied.append(
                {
                    "path": target.as_posix(),
                    "sha256": checksum,
                }
            )
    return copied


def _resolve_snapshot_commit(value: str, branch_commits: list[str]) -> str:
    matches = [
        commit
        for commit in branch_commits
        if commit == value or commit.startswith(value)
    ]
    if len(matches) != 1:
        raise ValueError(
            f"selected commit is absent or ambiguous in exploration snapshot: {value}"
        )
    return matches[0]


def _ordered_subset(selected: list[str], branch_commits: list[str]) -> bool:
    positions = []
    for commit in selected:
        if commit not in branch_commits:
            return False
        positions.append(branch_commits.index(commit))
    return len(positions) == len(set(positions)) and positions == sorted(positions)


def _assert_clean(project: Path) -> None:
    dirty = [
        line
        for line in _git(
            project, "status", "--porcelain", "--untracked-files=all"
        ).splitlines()
        if not line.endswith(" .se-workspace.toml")
        and not line.endswith("/.se-workspace.toml")
    ]
    if dirty:
        raise RuntimeError("promotion handoff requires a clean worktree")


def _normalize_promotion_branch(project: Path, promotion_ref: str) -> str:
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


def _history_descriptor(project: Path, baseline: str, head: str) -> dict[str, object]:
    commits = [
        line
        for line in _git(
            project, "rev-list", "--reverse", "--topo-order", f"{baseline}..{head}"
        ).splitlines()
        if line
    ]
    merges = [
        line
        for line in _git(
            project, "rev-list", "--reverse", "--merges", f"{baseline}..{head}"
        ).splitlines()
        if line
    ]
    return {
        "commits": commits,
        "merge_commits": merges,
        "history_shape": "linear" if not merges else "contains-merges",
    }


def _write_format_patch_series(
    project: Path,
    *,
    baseline: str,
    head: str,
    destination: Path,
) -> list[dict[str, str]]:
    history = _history_descriptor(project, baseline, head)
    if history["merge_commits"]:
        return []
    destination.mkdir(parents=True, exist_ok=True)
    _run(
        project,
        "git",
        "format-patch",
        "--binary",
        "--full-index",
        "--no-signature",
        "--output-directory",
        str(destination),
        f"{baseline}..{head}",
    )
    return [
        {
            "path": path.as_posix(),
            "sha256": _sha256(path),
        }
        for path in sorted(destination.glob("*.patch"))
    ]


def _handoff_identity(manifest: dict[str, object]) -> str:
    value = {
        "baseline": manifest["baseline"]["commit"],
        "promotion": manifest["promotion"]["commit"],
        "exploration": manifest["exploration"]["head_commit"],
        "promotion_ref": manifest["promotion"]["ref"],
        "exploration_ref": manifest["exploration"]["branch"],
    }
    return _canonical_sha256(value)[:20]


def _restore_script_text(manifest: dict[str, object]) -> str:
    promotion_ref = str(manifest["promotion"]["ref"])
    promotion_commit = str(manifest["promotion"]["commit"])
    exploration_ref = str(manifest["exploration"]["branch"])
    exploration_commit = str(manifest["exploration"]["head_commit"])
    baseline_commit = str(manifest["baseline"]["commit"])
    handoff_id = str(manifest["handoff_id"])
    promotion_bundle = str(manifest["artifacts"]["promotion_bundle"]["path"])
    exploration_bundle = str(manifest["artifacts"]["exploration_bundle"]["path"])
    return f'''#!/usr/bin/env python3
"""Import this handoff's exact refs into an existing Git repository."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import subprocess
import sys

PROMOTION_REF = {promotion_ref!r}
PROMOTION_COMMIT = {promotion_commit!r}
EXPLORATION_REF = {exploration_ref!r}
EXPLORATION_COMMIT = {exploration_commit!r}
BASELINE_COMMIT = {baseline_commit!r}
HANDOFF_ID = {handoff_id!r}
PROMOTION_BUNDLE = {promotion_bundle!r}
EXPLORATION_BUNDLE = {exploration_bundle!r}


def run(cwd: Path, *args: str, check: bool = True, input_text: str | None = None):
    result = subprocess.run(args, cwd=cwd, text=True, input=input_text, capture_output=True)
    if check and result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "command failed: " + " ".join(args))
    return result


def ref_value(project: Path, ref: str):
    result = run(project, "git", "show-ref", "--verify", "--hash", ref, check=False)
    return result.stdout.strip() if result.returncode == 0 else None


def reflog_exists(project: Path, ref: str) -> bool:
    return run(project, "git", "reflog", "exists", ref, check=False).returncode == 0


def reflog_message(project: Path, ref: str):
    if not reflog_exists(project, ref):
        return None
    result = run(project, "git", "reflog", "show", "-1", "--format=%gs", ref, check=False)
    return result.stdout.strip() if result.returncode == 0 else None


def symbolic_head(project: Path):
    result = run(project, "git", "symbolic-ref", "--quiet", "HEAD", check=False)
    return result.stdout.strip() if result.returncode == 0 else None


def needs_reflog_repair(project: Path, ref: str) -> bool:
    value = reflog_message(project, ref)
    return value is None or not value.strip()


def repair_reflog(project: Path, ref: str, target: str, message: str) -> None:
    if ref_value(project, ref) != target:
        raise RuntimeError("cannot repair reflog for non-exact ref: " + ref)
    if symbolic_head(project) == ref:
        raise RuntimeError(
            "cannot repair missing handoff reflog for checked-out ref: " + ref
            + "; switch to another branch and rerun restore"
        )
    run(project, "git", "update-ref", "-d", ref, target)
    run(project, "git", "update-ref", "--create-reflog", "-m", message, ref, target)
    if ref_value(project, ref) != target or not reflog_exists(project, ref):
        raise RuntimeError("failed to repair handoff reflog for ref: " + ref)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", default=".")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    project = Path(args.project).resolve()
    root = Path(__file__).resolve().parents[1]
    run(project, "git", "rev-parse", "--git-dir")
    refs = {{
        f"refs/heads/{{PROMOTION_REF}}": PROMOTION_COMMIT,
        f"refs/heads/{{EXPLORATION_REF}}": EXPLORATION_COMMIT,
        f"refs/se/handoffs/{{HANDOFF_ID}}/baseline": BASELINE_COMMIT,
        f"refs/se/handoffs/{{HANDOFF_ID}}/promotion": PROMOTION_COMMIT,
        f"refs/se/handoffs/{{HANDOFF_ID}}/exploration": EXPLORATION_COMMIT,
    }}
    message = f"SubjectEvolution handoff restore {{HANDOFF_ID}}"
    conflicts = []
    actions = {{}}
    for ref, target in refs.items():
        current = ref_value(project, ref)
        if current is None:
            actions[ref] = "create-with-reflog"
        elif current == target:
            actions[ref] = (
                "repair-legacy-reflog"
                if needs_reflog_repair(project, ref)
                else "already-present-with-reflog"
            )
        else:
            conflicts.append({{"ref": ref, "current": current, "target": target}})
    if conflicts:
        raise RuntimeError("ref conflicts: " + json.dumps(conflicts, indent=2))
    unsafe = [
        ref for ref, action in actions.items()
        if action == "repair-legacy-reflog" and symbolic_head(project) == ref
    ]
    if unsafe:
        raise RuntimeError("reflog repair would touch checked-out ref: " + json.dumps(unsafe))
    report = {{
        "handoff_id": HANDOFF_ID,
        "project": str(project),
        "refs": refs,
        "actions": actions,
        "dry_run": args.dry_run,
        "reflog_policy": {{
            "original_operator_reflog_reconstructed": False,
            "synthetic_restore_reflog_required": True,
            "message": message,
        }},
    }}
    if args.dry_run:
        print(json.dumps(report, indent=2))
        return
    head_before = run(project, "git", "rev-parse", "HEAD").stdout.strip()
    branch_before = symbolic_head(project)
    status_before = run(project, "git", "status", "--porcelain", "--untracked-files=all").stdout
    run(project, "git", "bundle", "unbundle", str(root / PROMOTION_BUNDLE))
    run(project, "git", "bundle", "unbundle", str(root / EXPLORATION_BUNDLE))
    commands = ["start"]
    for ref, target in refs.items():
        commands.append(
            f"create {{ref}} {{target}}"
            if actions[ref] == "create-with-reflog"
            else f"verify {{ref}} {{target}}"
        )
    commands.extend(["prepare", "commit"])
    run(
        project,
        "git",
        "update-ref",
        "--create-reflog",
        "-m",
        message,
        "--stdin",
        input_text="\\n".join(commands) + "\\n",
    )
    for ref, target in refs.items():
        if actions[ref] == "repair-legacy-reflog":
            repair_reflog(project, ref, target, message)
    reflogs = {{}}
    for ref, target in refs.items():
        if ref_value(project, ref) != target or not reflog_exists(project, ref):
            raise RuntimeError("restore failed to preserve ref/reflog: " + ref)
        latest = reflog_message(project, ref)
        reflogs[ref] = {{
            "exists": True,
            "latest_message": latest,
            "synthetic_restore_entry": latest == message,
        }}
    if run(project, "git", "rev-parse", "HEAD").stdout.strip() != head_before:
        raise RuntimeError("restore unexpectedly moved HEAD")
    if symbolic_head(project) != branch_before:
        raise RuntimeError("restore unexpectedly switched branches")
    if run(project, "git", "status", "--porcelain", "--untracked-files=all").stdout != status_before:
        raise RuntimeError("restore unexpectedly changed the worktree")
    report["reflogs"] = reflogs
    report["passed"] = True
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
'''


def _write_command_files(root: Path, manifest: dict[str, object]) -> None:
    commands = root / "commands"
    commands.mkdir(parents=True, exist_ok=True)
    restore_py = commands / "restore_refs.py"
    restore_py.write_text(_restore_script_text(manifest), encoding="utf-8")
    restore_py.chmod(0o755)
    restore_sh = commands / "restore_refs.sh"
    restore_sh.write_text(
        '#!/usr/bin/env sh\nset -eu\nSCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)\npython3 "$SCRIPT_DIR/restore_refs.py" --project "${1:-.}"\n',
        encoding="utf-8",
    )
    restore_sh.chmod(0o755)
    (commands / "restore_refs.ps1").write_text(
        '$ErrorActionPreference = "Stop"\n$Project = if ($args.Count -gt 0) { $args[0] } else { "." }\npython "$PSScriptRoot/restore_refs.py" --project $Project\n',
        encoding="utf-8",
    )
    refs = {
        f"refs/heads/{manifest['promotion']['ref']}": manifest["promotion"]["commit"],
        f"refs/heads/{manifest['exploration']['branch']}": manifest["exploration"]["head_commit"],
    }
    (commands / "IMPORT_PLAN.json").write_text(
        json.dumps(
            {
                "schema": "se-promotion-handoff-import-plan-v1",
                "handoff_id": manifest["handoff_id"],
                "default_operation": "import-exact-refs-into-existing-repository",
                "cross_version_restore_entrypoint": "commands/restore_refs.py",
                "repository_cli_requires_compatible_restore_implementation": True,
                "worktree_changed": False,
                "head_changed": False,
                "refs": refs,
                "commands": [
                    "git bundle verify artifacts/promotion.bundle",
                    "git bundle verify artifacts/exploration.bundle",
                    "git bundle unbundle artifacts/promotion.bundle",
                    "git bundle unbundle artifacts/exploration.bundle",
                    "git update-ref --create-reflog -m <handoff-restore> --stdin  # atomic create/verify transaction",
                ],
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    (commands / "GIT_COMMANDS.md").write_text(
        f"""# Exact ref import commands

Run from the extracted handoff directory.  This self-contained script is the
canonical cross-version restore entrypoint: it carries the restore semantics of
the Handoff that produced it, even when the target repository still has an
older `se.cmd.promotion_handoff`.  The script performs conflict checks and an
atomic ref transaction:

```bash
python commands/restore_refs.py --project /path/to/existing/SubjectEvolution
```

Dry run:

```bash
python commands/restore_refs.py --project /path/to/existing/SubjectEvolution --dry-run
```

Expected exact branches:

- `refs/heads/{manifest['promotion']['ref']}` → `{manifest['promotion']['commit']}`
- `refs/heads/{manifest['exploration']['branch']}` → `{manifest['exploration']['head_commit']}`

The script imports objects with `git bundle unbundle`; it does not checkout a
branch, move `HEAD`, alter the index, or modify the worktree.  Each restored
ref receives a synthetic reflog entry carrying the Handoff ID.  This does not
reconstruct the original operator/HEAD reflog from another machine.
""",
        encoding="utf-8",
    )


def _write_patch_limitations(root: Path, manifest: dict[str, object]) -> None:
    (root / "PATCH_REPLAY_LIMITATIONS.md").write_text(
        """# Patch replay limitations

The patch files are optional review/replay fallbacks.  They are not the
authoritative history transport.

Risks and limitations:

1. `git am` or `git apply` recreates commits with different commit hashes;
2. format-patch does not preserve merge topology and is omitted for histories
   containing merges;
3. GPG signatures, the original operator/HEAD reflog, remote refs and
   unreachable objects are not reproduced; exact ref restore creates only a
   synthetic Handoff audit reflog entry on each restored ref;
4. baseline drift, line-ending conversion, file-mode changes, submodules, LFS
   pointers and binary conflict resolution can make patch replay fail or yield
   a different tree;
5. shell command files are platform-sensitive and can partially update refs if
   rewritten without the generated conflict checks;
6. applying patches changes the worktree, unlike exact bundle ref import.

For a Handoff being restored into an older project baseline, use the embedded
`commands/restore_refs.py`; it is the canonical cross-version entrypoint and
carries the producing Handoff's restore/reflog semantics.  The repository CLI
`se-promotion-handoff restore` is equivalent only after the target repository
already contains this Handoff implementation or a newer compatible one.  Use
patches only when intentionally rebuilding a new, non-identical history on a
verified equivalent baseline.
""",
        encoding="utf-8",
    )


def _artifact_spec(path: Path, root: Path, **extra: object) -> dict[str, object]:
    return {
        "path": path.relative_to(root).as_posix(),
        "sha256": _sha256(path),
        **extra,
    }


def _relativize_series(
    series: list[dict[str, str]], root: Path
) -> list[dict[str, str]]:
    return [
        {
            "path": Path(item["path"]).relative_to(root).as_posix(),
            "sha256": item["sha256"],
        }
        for item in series
    ]


def _finalize_v2_root(root: Path, manifest: dict[str, object]) -> None:
    manifest["handoff_id"] = _handoff_identity(manifest)
    manifest["restore_contract"] = {
        "default_mode": "import-exact-refs-into-existing-repository",
        "cross_version_restore_entrypoint": "commands/restore_refs.py",
        "repository_cli_requires_compatible_restore_implementation": True,
        "creates_new_repositories": False,
        "moves_head": False,
        "changes_worktree": False,
        "conflicting_ref_policy": "fail-without-overwrite",
        "synthetic_restore_reflog_entries": True,
        "original_operator_reflog_reconstructed": False,
        "legacy_missing_or_empty_reflog_repair": "delete-and-recreate-exact-noncheckedout-ref",
        "legacy_clone_mode_available": True,
    }
    _write_command_files(root, manifest)
    _write_patch_limitations(root, manifest)
    manifest["generated_commands"] = {
        "restore_script": _artifact_spec(
            root / "commands" / "restore_refs.py", root
        ),
        "shell_wrapper": _artifact_spec(
            root / "commands" / "restore_refs.sh", root
        ),
        "powershell_wrapper": _artifact_spec(
            root / "commands" / "restore_refs.ps1", root
        ),
        "import_plan": _artifact_spec(
            root / "commands" / "IMPORT_PLAN.json", root
        ),
    }
    (root / "PROMOTION_HANDOFF.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (root / "VERIFY.md").write_text(
        """# Promotion handoff

Restore exact refs into the current repository without checkout.  When the
target repository is an older baseline, the canonical cross-version entrypoint
is the self-contained script embedded in this Handoff:

```bash
python commands/restore_refs.py --project /path/to/existing/repository --dry-run
python commands/restore_refs.py --project /path/to/existing/repository
```

If the target repository already contains this Handoff implementation or a
newer compatible one, the repository CLI may also be used:

```bash
se-promotion-handoff verify --handoff <handoff.zip>
se-promotion-handoff restore --handoff <handoff.zip> --project .
```

Each restored branch/audit ref receives a synthetic reflog entry carrying the
Handoff ID.  The current `HEAD` reflog and the original operator reflog from the
source machine are intentionally not reconstructed.

Only use `clone-histories` when two isolated review repositories are explicitly
wanted.  Patch files are non-authoritative replay fallbacks; see
`PATCH_REPLAY_LIMITATIONS.md`.
""",
        encoding="utf-8",
    )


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
    if (
        _run(
            project,
            "git",
            "merge-base",
            "--is-ancestor",
            baseline_commit,
            promotion_commit,
            check=False,
        ).returncode
        != 0
    ):
        raise ValueError("promotion baseline is not an ancestor of promotion head")
    baseline_tree = _git(project, "rev-parse", f"{baseline_commit}^{{tree}}")
    promotion_tree = _git(project, "rev-parse", f"{promotion_commit}^{{tree}}")
    promotion_history = _history_descriptor(
        project, baseline_commit, promotion_commit
    )
    promotion_commits = list(promotion_history["commits"])
    if not promotion_commits:
        raise ValueError("promotion range contains no commits")

    _, snapshot = _snapshot_manifest(exploration_snapshot)
    branch_commits = [str(value) for value in snapshot["branch_commits"]]
    merge_commits = {str(value) for value in snapshot["merge_commits"]}
    selected_commits = [
        _resolve_snapshot_commit(value, branch_commits) for value in selected_commits
    ]
    if not _ordered_subset(selected_commits, branch_commits):
        raise ValueError(
            "selected commits must be a unique ordered subset of exploration branch commits"
        )
    selected_merges = [value for value in selected_commits if value in merge_commits]
    if selected_merges:
        raise ValueError(
            f"merge commits cannot be direct promotion selections: {selected_merges}"
        )
    if tree_relation == "exact" and promotion_tree != str(snapshot["head_tree"]):
        raise ValueError(
            "exact tree relation requires promotion tree == exploration head tree"
        )

    with tempfile.TemporaryDirectory(prefix="se-promotion-handoff-") as temp_name:
        temp = Path(temp_name)
        root = temp / f"se_promotion_{_safe_name(promotion_branch)}_{promotion_commit[:12]}"
        artifacts = root / "artifacts"
        patches = root / "patches"
        artifacts.mkdir(parents=True)
        patches.mkdir(parents=True)

        promotion_patch = artifacts / "promotion.patch"
        promotion_patch.write_bytes(
            _git_bytes(
                project,
                "diff",
                "--binary",
                "--full-index",
                baseline_commit,
                promotion_commit,
            )
        )
        promotion_bundle = artifacts / "promotion.bundle"
        _run(
            project,
            "git",
            "bundle",
            "create",
            str(promotion_bundle),
            promotion_branch,
        )
        _run(project, "git", "bundle", "verify", str(promotion_bundle))

        nested_snapshot = artifacts / "exploration_snapshot.zip"
        shutil.copy2(exploration_snapshot, nested_snapshot)
        exploration_bundle = artifacts / "exploration.bundle"
        _extract_snapshot_bundle(exploration_snapshot, exploration_bundle)

        promotion_series = _write_format_patch_series(
            project,
            baseline=baseline_commit,
            head=promotion_commit,
            destination=patches / "promotion",
        )
        exploration_series = _copy_snapshot_patch_series(
            exploration_snapshot, patches / "exploration"
        )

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
            "artifact_role": "promotion-tree-exact-ref-and-replay-handoff",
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
                "merge_commits": promotion_history["merge_commits"],
                "history_shape": promotion_history["history_shape"],
                "mode": promotion_mode,
            },
            "exploration": {
                "branch": snapshot["branch"],
                "head_commit": snapshot["head_commit"],
                "head_tree": snapshot["head_tree"],
                "baseline_commit": snapshot["baseline_commit"],
                "history_shape": snapshot["history_shape"],
                "branch_commits": branch_commits,
                "merge_commits": list(snapshot["merge_commits"]),
                "selected_commits": selected_commits,
            },
            "tree_relation": tree_relation,
            "tree_relation_verified": tree_relation == "exact",
            "rationale": rationale.strip(),
            "artifacts": {
                "promotion_patch": _artifact_spec(
                    promotion_patch,
                    root,
                    preserves_commit_history=False,
                ),
                "promotion_bundle": _artifact_spec(
                    promotion_bundle,
                    root,
                    preserves_promotion_commit_hashes=True,
                ),
                "exploration_bundle": _artifact_spec(
                    exploration_bundle,
                    root,
                    preserves_exploration_commit_hashes=True,
                ),
                "exploration_snapshot": _artifact_spec(
                    nested_snapshot,
                    root,
                    preserves_exploration_commit_hashes=True,
                ),
                "promotion_format_patch_series": {
                    "available": bool(promotion_series),
                    "preserves_original_commit_hashes": False,
                    "items": _relativize_series(promotion_series, root),
                },
                "exploration_format_patch_series": {
                    "available": bool(exploration_series),
                    "preserves_original_commit_hashes": False,
                    "items": _relativize_series(exploration_series, root),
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
                "verify_direct_exploration_bundle": True,
                "verify_nested_exploration_snapshot": True,
                "restore_exact_refs_into_existing_repository": True,
                "legacy_clone_histories_available": True,
            },
        }
        _finalize_v2_root(root, manifest)
        _zip_write_tree(root, output)

    report = verify_promotion_handoff(output)
    report["output"] = str(output)
    return report


def _load_handoff(handoff: Path) -> tuple[str, dict[str, object]]:
    with zipfile.ZipFile(handoff) as archive:
        matches = [
            name
            for name in archive.namelist()
            if name.endswith("/PROMOTION_HANDOFF.json")
        ]
        if len(matches) != 1:
            raise ValueError(
                "handoff must contain exactly one PROMOTION_HANDOFF.json"
            )
        name = matches[0]
        manifest = json.loads(archive.read(name))
    if manifest.get("schema") not in _SUPPORTED_HANDOFF_SCHEMAS:
        raise ValueError("unsupported promotion handoff schema")
    return name.rsplit("/", 1)[0], manifest


def _extract_spec(
    archive: zipfile.ZipFile,
    *,
    root: str,
    spec: dict[str, object],
    destination: Path,
) -> None:
    destination.write_bytes(archive.read(f"{root}/{spec['path']}"))
    if _sha256(destination) != spec["sha256"]:
        raise RuntimeError(f"artifact checksum mismatch: {spec['path']}")


def _extract_restore_artifacts(
    handoff: Path,
    destination: Path,
) -> tuple[dict[str, object], dict[str, Path]]:
    root, manifest = _load_handoff(handoff)
    artifacts = manifest["artifacts"]
    extracted: dict[str, Path] = {}
    with zipfile.ZipFile(handoff) as archive:
        for key in ("promotion_patch", "promotion_bundle", "exploration_snapshot"):
            target = destination / Path(str(artifacts[key]["path"])).name
            _extract_spec(
                archive,
                root=root,
                spec=artifacts[key],
                destination=target,
            )
            extracted[key] = target
        if "exploration_bundle" in artifacts:
            target = destination / "exploration.bundle"
            _extract_spec(
                archive,
                root=root,
                spec=artifacts["exploration_bundle"],
                destination=target,
            )
            extracted["exploration_bundle"] = target
        else:
            target = destination / "exploration.bundle"
            _extract_snapshot_bundle(extracted["exploration_snapshot"], target)
            extracted["exploration_bundle"] = target
    return manifest, extracted


def _bundle_has_ref(bundle: Path, ref: str, commit: str) -> bool:
    result = _run(
        bundle.parent,
        "git",
        "bundle",
        "list-heads",
        str(bundle),
        check=True,
    )
    return any(
        line.split(maxsplit=1) == [commit, ref]
        for line in str(result.stdout).splitlines()
        if line.strip()
    )


def verify_promotion_handoff(handoff: Path) -> dict[str, object]:
    handoff = handoff.expanduser().resolve()
    with tempfile.TemporaryDirectory(prefix="se-promotion-verify-") as temp_name:
        temp = Path(temp_name)
        manifest, extracted = _extract_restore_artifacts(handoff, temp)

        _, snapshot = _snapshot_manifest(extracted["exploration_snapshot"])
        exploration = manifest["exploration"]
        for key in (
            "branch",
            "head_commit",
            "head_tree",
            "baseline_commit",
            "history_shape",
        ):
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
        _run(
            verify_repo,
            "git",
            "bundle",
            "verify",
            str(extracted["promotion_bundle"]),
        )
        _run(
            verify_repo,
            "git",
            "bundle",
            "verify",
            str(extracted["exploration_bundle"]),
        )
        if not _bundle_has_ref(
            extracted["promotion_bundle"],
            f"refs/heads/{manifest['promotion']['ref']}",
            str(manifest["promotion"]["commit"]),
        ):
            raise RuntimeError("promotion bundle does not expose the declared branch ref")
        if not _bundle_has_ref(
            extracted["exploration_bundle"],
            f"refs/heads/{manifest['exploration']['branch']}",
            str(manifest["exploration"]["head_commit"]),
        ):
            raise RuntimeError("exploration bundle does not expose the declared branch ref")

        promotion_repo = temp / "promotion"
        _run(
            temp,
            "git",
            "clone",
            "--no-checkout",
            str(extracted["promotion_bundle"]),
            str(promotion_repo),
        )
        baseline_commit = str(manifest["baseline"]["commit"])
        promotion_commit = str(manifest["promotion"]["commit"])
        promotion_tree = str(manifest["promotion"]["tree"])
        for commit in (baseline_commit, promotion_commit):
            if (
                _run(
                    promotion_repo,
                    "git",
                    "cat-file",
                    "-e",
                    f"{commit}^{{commit}}",
                    check=False,
                ).returncode
                != 0
            ):
                raise RuntimeError(f"promotion bundle is missing commit: {commit}")
        _run(promotion_repo, "git", "checkout", "--detach", baseline_commit)
        _run(
            promotion_repo,
            "git",
            "apply",
            "--index",
            str(extracted["promotion_patch"]),
        )
        patched_tree = _git(promotion_repo, "write-tree")
        if patched_tree != promotion_tree:
            raise RuntimeError(
                "promotion patch does not reconstruct the declared promotion tree"
            )
        if manifest["tree_relation"] == "exact" and promotion_tree != snapshot["head_tree"]:
            raise RuntimeError("exact exploration/promotion tree relation is false")

        if manifest["schema"] == PROMOTION_HANDOFF_SCHEMA:
            root, _ = _load_handoff(handoff)
            with zipfile.ZipFile(handoff) as archive:
                for spec in manifest.get("generated_commands", {}).values():
                    data = archive.read(f"{root}/{spec['path']}")
                    if hashlib.sha256(data).hexdigest() != spec["sha256"]:
                        raise RuntimeError("generated restore command checksum mismatch")
                for key in (
                    "promotion_format_patch_series",
                    "exploration_format_patch_series",
                ):
                    series = manifest["artifacts"].get(key, {})
                    for item in series.get("items", []):
                        data = archive.read(f"{root}/{item['path']}")
                        if hashlib.sha256(data).hexdigest() != item["sha256"]:
                            raise RuntimeError(f"{key} checksum mismatch")

    return {
        "schema": VERIFY_REPORT_SCHEMA,
        "handoff": str(handoff),
        "handoff_schema": manifest["schema"],
        "handoff_id": manifest.get("handoff_id", _handoff_identity(manifest)),
        "baseline_commit": manifest["baseline"]["commit"],
        "promotion_commit": manifest["promotion"]["commit"],
        "promotion_tree": manifest["promotion"]["tree"],
        "exploration_head_commit": manifest["exploration"]["head_commit"],
        "selected_exploration_commits": manifest["exploration"]["selected_commits"],
        "promotion_commits": manifest["promotion"]["commits"],
        "patch_reconstructs_promotion_tree": True,
        "promotion_history_restorable": True,
        "exploration_history_restorable": True,
        "exact_ref_import_supported": True,
        "synthetic_restore_reflog_supported": True,
        "original_operator_reflog_reconstructed": False,
        "passed": True,
    }


def _ref_value(project: Path, ref: str) -> str | None:
    result = _run(
        project,
        "git",
        "show-ref",
        "--verify",
        "--hash",
        ref,
        check=False,
    )
    if result.returncode != 0:
        return None
    return str(result.stdout).strip()


def _reflog_exists(project: Path, ref: str) -> bool:
    return (
        _run(project, "git", "reflog", "exists", ref, check=False).returncode == 0
    )


def _reflog_latest_message(project: Path, ref: str) -> str | None:
    if not _reflog_exists(project, ref):
        return None
    result = _run(
        project,
        "git",
        "reflog",
        "show",
        "-1",
        "--format=%gs",
        ref,
        check=False,
    )
    if result.returncode != 0:
        return None
    return str(result.stdout).strip()


def _current_symbolic_ref(project: Path) -> str | None:
    result = _run(
        project,
        "git",
        "symbolic-ref",
        "--quiet",
        "HEAD",
        check=False,
    )
    if result.returncode != 0:
        return None
    value = str(result.stdout).strip()
    return value or None


def _handoff_reflog_message(handoff_id: str) -> str:
    return f"SubjectEvolution handoff restore {handoff_id}"


def _needs_reflog_repair(project: Path, ref: str) -> bool:
    message = _reflog_latest_message(project, ref)
    return message is None or not message.strip()


def _repair_exact_ref_reflog(
    project: Path,
    *,
    ref: str,
    target: str,
    message: str,
) -> None:
    if _ref_value(project, ref) != target:
        raise RuntimeError(f"cannot repair reflog for non-exact ref: {ref}")
    if _current_symbolic_ref(project) == ref:
        raise RuntimeError(
            f"cannot repair missing handoff reflog for checked-out ref: {ref}; "
            "switch to another branch and rerun restore"
        )
    # Legacy v2 restore could create an exact ref with an empty/missing reflog.
    # Deleting and immediately recreating that exact audit ref is recoverable:
    # if interrupted between the two commands, rerunning restore observes an
    # absent ref and recreates it from the verified handoff bundle.  HEAD, the
    # index and the worktree are never touched.
    _run(project, "git", "update-ref", "-d", ref, target)
    _run(
        project,
        "git",
        "update-ref",
        "--create-reflog",
        "-m",
        message,
        ref,
        target,
    )
    if _ref_value(project, ref) != target or not _reflog_exists(project, ref):
        raise RuntimeError(f"failed to repair handoff reflog for ref: {ref}")


def _import_ref_transaction(
    project: Path,
    refs: dict[str, str],
    *,
    handoff_id: str,
) -> tuple[dict[str, str], dict[str, dict[str, object]]]:
    actions: dict[str, str] = {}
    conflicts: list[dict[str, str]] = []
    reflog_message = _handoff_reflog_message(handoff_id)
    for ref, target in refs.items():
        current = _ref_value(project, ref)
        if current is None:
            actions[ref] = "create-with-reflog"
        elif current == target:
            actions[ref] = (
                "repair-legacy-reflog"
                if _needs_reflog_repair(project, ref)
                else "already-present-with-reflog"
            )
        else:
            conflicts.append({"ref": ref, "current": current, "target": target})
    if conflicts:
        raise RuntimeError(
            "handoff ref conflicts; no refs were changed: "
            + json.dumps(conflicts, ensure_ascii=False, indent=2)
        )
    current_ref = _current_symbolic_ref(project)
    unsafe_repairs = [
        ref
        for ref, action in actions.items()
        if action == "repair-legacy-reflog" and ref == current_ref
    ]
    if unsafe_repairs:
        raise RuntimeError(
            "handoff reflog repair would touch the checked-out ref; no refs were changed: "
            + json.dumps(unsafe_repairs, ensure_ascii=False)
        )

    commands = ["start"]
    for ref, target in refs.items():
        if actions[ref] == "create-with-reflog":
            commands.append(f"create {ref} {target}")
        else:
            commands.append(f"verify {ref} {target}")
    commands.extend(["prepare", "commit"])
    _run(
        project,
        "git",
        "update-ref",
        "--create-reflog",
        "-m",
        reflog_message,
        "--stdin",
        input_text="\n".join(commands) + "\n",
    )

    for ref, target in refs.items():
        if actions[ref] == "repair-legacy-reflog":
            _repair_exact_ref_reflog(
                project, ref=ref, target=target, message=reflog_message
            )

    reflogs: dict[str, dict[str, object]] = {}
    for ref, target in refs.items():
        current = _ref_value(project, ref)
        exists = _reflog_exists(project, ref)
        latest = _reflog_latest_message(project, ref)
        if current != target:
            raise RuntimeError(f"handoff restore lost exact ref after reflog write: {ref}")
        if not exists:
            raise RuntimeError(f"handoff restore did not create reflog: {ref}")
        reflogs[ref] = {
            "exists": True,
            "latest_message": latest,
            "synthetic_restore_entry": latest == reflog_message,
        }
    return actions, reflogs


def import_promotion_handoff_refs(
    handoff: Path,
    project: Path,
    *,
    dry_run: bool = False,
) -> dict[str, object]:
    """Import exact promotion/exploration refs into an existing repository.

    The operation imports bundle objects and atomically creates/verifies branch
    refs.  It never checks out either branch, moves HEAD, changes the index, or
    modifies the worktree.  Conflicting existing refs abort before any ref
    update and are never overwritten implicitly.
    """

    handoff = handoff.expanduser().resolve()
    project = project.expanduser().resolve()
    _run(project, "git", "rev-parse", "--git-dir")
    verification = verify_promotion_handoff(handoff)
    root, manifest = _load_handoff(handoff)
    handoff_id = str(manifest.get("handoff_id", _handoff_identity(manifest)))
    refs = {
        f"refs/heads/{manifest['promotion']['ref']}": str(
            manifest["promotion"]["commit"]
        ),
        f"refs/heads/{manifest['exploration']['branch']}": str(
            manifest["exploration"]["head_commit"]
        ),
        f"refs/se/handoffs/{handoff_id}/baseline": str(
            manifest["baseline"]["commit"]
        ),
        f"refs/se/handoffs/{handoff_id}/promotion": str(
            manifest["promotion"]["commit"]
        ),
        f"refs/se/handoffs/{handoff_id}/exploration": str(
            manifest["exploration"]["head_commit"]
        ),
    }
    conflicts = []
    actions = {}
    for ref, target in refs.items():
        current = _ref_value(project, ref)
        if current is None:
            actions[ref] = "create-with-reflog"
        elif current == target:
            actions[ref] = (
                "repair-legacy-reflog"
                if _needs_reflog_repair(project, ref)
                else "already-present-with-reflog"
            )
        else:
            conflicts.append({"ref": ref, "current": current, "target": target})
    if conflicts:
        raise RuntimeError(
            "handoff ref conflicts; no objects or refs were imported: "
            + json.dumps(conflicts, ensure_ascii=False, indent=2)
        )
    report: dict[str, object] = {
        "schema": RESTORE_REPORT_SCHEMA,
        "operation": "import-exact-refs-into-existing-repository",
        "handoff": str(handoff),
        "handoff_id": handoff_id,
        "project": str(project),
        "refs": refs,
        "actions": actions,
        "dry_run": bool(dry_run),
        "head_moved": False,
        "worktree_changed": False,
        "new_repositories_created": False,
        "reflog_policy": {
            "original_operator_reflog_reconstructed": False,
            "synthetic_restore_reflog_required": True,
            "message": _handoff_reflog_message(handoff_id),
        },
        "verification": verification,
    }
    if dry_run:
        report["passed"] = True
        return report

    head_before = _git(project, "rev-parse", "HEAD")
    branch_before = _run(
        project,
        "git",
        "symbolic-ref",
        "--quiet",
        "--short",
        "HEAD",
        check=False,
    ).stdout
    status_before = _git(project, "status", "--porcelain", "--untracked-files=all")
    with tempfile.TemporaryDirectory(prefix="se-promotion-import-") as temp_name:
        temp = Path(temp_name)
        _, extracted = _extract_restore_artifacts(handoff, temp)
        _run(
            project,
            "git",
            "bundle",
            "unbundle",
            str(extracted["promotion_bundle"]),
        )
        _run(
            project,
            "git",
            "bundle",
            "unbundle",
            str(extracted["exploration_bundle"]),
        )
        for commit in refs.values():
            if (
                _run(
                    project,
                    "git",
                    "cat-file",
                    "-e",
                    f"{commit}^{{commit}}",
                    check=False,
                ).returncode
                != 0
            ):
                raise RuntimeError(f"imported bundles are missing declared commit: {commit}")
        actions, reflogs = _import_ref_transaction(
            project, refs, handoff_id=handoff_id
        )

    if _git(project, "rev-parse", "HEAD") != head_before:
        raise RuntimeError("handoff restore unexpectedly moved HEAD")
    branch_after = _run(
        project,
        "git",
        "symbolic-ref",
        "--quiet",
        "--short",
        "HEAD",
        check=False,
    ).stdout
    if branch_after != branch_before:
        raise RuntimeError("handoff restore unexpectedly switched branches")
    if _git(project, "status", "--porcelain", "--untracked-files=all") != status_before:
        raise RuntimeError("handoff restore unexpectedly changed the worktree")

    git_dir = Path(_git(project, "rev-parse", "--absolute-git-dir"))
    metadata_dir = git_dir / "se-handoffs" / handoff_id
    metadata_dir.mkdir(parents=True, exist_ok=True)
    (metadata_dir / "PROMOTION_HANDOFF.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (metadata_dir / "SOURCE_HANDOFF.sha256").write_text(
        f"{_sha256(handoff)}  {handoff.name}\n", encoding="utf-8"
    )
    report["actions"] = actions
    report["reflogs"] = reflogs
    report["metadata_dir"] = str(metadata_dir)
    report["passed"] = True
    (metadata_dir / "IMPORT_REPORT.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return report


def _restore_nested_exploration(snapshot: Path, destination: Path) -> dict[str, object]:
    root, manifest = _snapshot_manifest(snapshot)
    if destination.exists() and any(destination.iterdir()):
        raise ValueError(f"destination is not empty: {destination}")
    bundle_relative = str(manifest["history_transport"]["git_bundle"]["path"])
    with tempfile.TemporaryDirectory(
        prefix="se-nested-exploration-restore-"
    ) as temp_name:
        temp = Path(temp_name)
        bundle = temp / "history.bundle"
        with zipfile.ZipFile(snapshot) as archive:
            bundle.write_bytes(archive.read(f"{root}/{bundle_relative}"))
        destination.parent.mkdir(parents=True, exist_ok=True)
        _run(
            temp,
            "git",
            "clone",
            "--no-checkout",
            str(bundle),
            str(destination),
        )
        branch = str(manifest["branch"])
        head = str(manifest["head_commit"])
        if (
            _run(
                destination,
                "git",
                "show-ref",
                "--verify",
                "--quiet",
                f"refs/heads/{branch}",
                check=False,
            ).returncode
            == 0
        ):
            _run(destination, "git", "switch", branch)
        else:
            _run(destination, "git", "switch", "-c", branch, head)
        baseline_ref = str(manifest["baseline_ref"])
        baseline_commit = str(manifest["baseline_commit"])
        if baseline_ref != branch and (
            _run(
                destination,
                "git",
                "show-ref",
                "--verify",
                "--quiet",
                f"refs/heads/{baseline_ref}",
                check=False,
            ).returncode
            != 0
        ):
            _run(destination, "git", "branch", baseline_ref, baseline_commit)
        _run(destination, "git", "remote", "remove", "origin")
    restored_head = _git(destination, "rev-parse", "HEAD")
    restored_tree = _git(destination, "rev-parse", "HEAD^{tree}")
    if restored_head != manifest["head_commit"] or restored_tree != manifest["head_tree"]:
        raise RuntimeError(
            "restored exploration branch identity does not match manifest"
        )
    return {
        "branch": manifest["branch"],
        "head_commit": restored_head,
        "head_tree": restored_tree,
        "passed": True,
    }


def clone_promotion_handoff_histories(
    handoff: Path,
    promotion_destination: Path,
    exploration_destination: Path,
) -> dict[str, object]:
    """Clone two isolated repositories for review (legacy behavior)."""

    verification = verify_promotion_handoff(handoff)
    root, manifest = _load_handoff(handoff)
    promotion_destination = promotion_destination.expanduser().resolve()
    exploration_destination = exploration_destination.expanduser().resolve()
    for destination in (promotion_destination, exploration_destination):
        if destination.exists() and any(destination.iterdir()):
            raise ValueError(f"destination is not empty: {destination}")
    with tempfile.TemporaryDirectory(prefix="se-promotion-clone-") as temp_name:
        temp = Path(temp_name)
        _, extracted = _extract_restore_artifacts(handoff, temp)
        promotion_destination.parent.mkdir(parents=True, exist_ok=True)
        _run(
            temp,
            "git",
            "clone",
            "--no-checkout",
            str(extracted["promotion_bundle"]),
            str(promotion_destination),
        )
        promotion_ref = str(manifest["promotion"]["ref"])
        promotion_commit = str(manifest["promotion"]["commit"])
        if (
            _run(
                promotion_destination,
                "git",
                "show-ref",
                "--verify",
                "--quiet",
                f"refs/heads/{promotion_ref}",
                check=False,
            ).returncode
            == 0
        ):
            _run(promotion_destination, "git", "switch", promotion_ref)
        else:
            _run(
                promotion_destination,
                "git",
                "switch",
                "-c",
                promotion_ref,
                promotion_commit,
            )
        _run(promotion_destination, "git", "remote", "remove", "origin")
        exploration_report = _restore_nested_exploration(
            extracted["exploration_snapshot"], exploration_destination
        )
    restored_promotion = _git(promotion_destination, "rev-parse", "HEAD")
    if restored_promotion != manifest["promotion"]["commit"]:
        raise RuntimeError("restored promotion commit does not match manifest")
    return {
        "schema": CLONE_REPORT_SCHEMA,
        "operation": "clone-two-isolated-history-repositories",
        "handoff": str(handoff),
        "promotion_destination": str(promotion_destination),
        "promotion_commit": restored_promotion,
        "exploration_destination": str(exploration_destination),
        "exploration_commit": exploration_report["head_commit"],
        "verification": verification,
        "passed": True,
    }


# Backward-compatible Python API name.  CLI restore now means in-place ref import.
def restore_promotion_handoff(
    handoff: Path,
    promotion_destination: Path,
    exploration_destination: Path,
) -> dict[str, object]:
    return clone_promotion_handoff_histories(
        handoff, promotion_destination, exploration_destination
    )


def _generate_v2_from_existing(
    handoff: Path,
    output: Path,
) -> dict[str, object]:
    verification = verify_promotion_handoff(handoff)
    _, old_manifest = _load_handoff(handoff)
    with tempfile.TemporaryDirectory(prefix="se-handoff-upgrade-") as temp_name:
        temp = Path(temp_name)
        old_manifest, extracted = _extract_restore_artifacts(handoff, temp)
        root = temp / (
            f"se_promotion_{_safe_name(str(old_manifest['promotion']['ref']))}_"
            f"{str(old_manifest['promotion']['commit'])[:12]}"
        )
        artifacts_dir = root / "artifacts"
        patches_dir = root / "patches"
        artifacts_dir.mkdir(parents=True)
        patches_dir.mkdir(parents=True)
        promotion_patch = artifacts_dir / "promotion.patch"
        promotion_bundle = artifacts_dir / "promotion.bundle"
        exploration_bundle = artifacts_dir / "exploration.bundle"
        nested_snapshot = artifacts_dir / "exploration_snapshot.zip"
        shutil.copy2(extracted["promotion_patch"], promotion_patch)
        shutil.copy2(extracted["promotion_bundle"], promotion_bundle)
        shutil.copy2(extracted["exploration_bundle"], exploration_bundle)
        shutil.copy2(extracted["exploration_snapshot"], nested_snapshot)

        promotion_repo = temp / "promotion-repo"
        _run(
            temp,
            "git",
            "clone",
            "--no-checkout",
            str(promotion_bundle),
            str(promotion_repo),
        )
        promotion_series = _write_format_patch_series(
            promotion_repo,
            baseline=str(old_manifest["baseline"]["commit"]),
            head=str(old_manifest["promotion"]["commit"]),
            destination=patches_dir / "promotion",
        )
        exploration_series = _copy_snapshot_patch_series(
            nested_snapshot, patches_dir / "exploration"
        )

        record_spec = old_manifest.get("exploration_record")
        record_relative = None
        record_sha = None
        if isinstance(record_spec, dict) and record_spec.get("path"):
            old_root, _ = _load_handoff(handoff)
            with zipfile.ZipFile(handoff) as archive:
                target = artifacts_dir / "exploration_record.json"
                target.write_bytes(
                    archive.read(f"{old_root}/{record_spec['path']}")
                )
            record_relative = target.relative_to(root).as_posix()
            record_sha = _sha256(target)

        manifest = dict(old_manifest)
        manifest["schema"] = PROMOTION_HANDOFF_SCHEMA
        manifest["artifact_role"] = "promotion-tree-exact-ref-and-replay-handoff"
        manifest["artifacts"] = {
            "promotion_patch": _artifact_spec(
                promotion_patch, root, preserves_commit_history=False
            ),
            "promotion_bundle": _artifact_spec(
                promotion_bundle,
                root,
                preserves_promotion_commit_hashes=True,
            ),
            "exploration_bundle": _artifact_spec(
                exploration_bundle,
                root,
                preserves_exploration_commit_hashes=True,
            ),
            "exploration_snapshot": _artifact_spec(
                nested_snapshot,
                root,
                preserves_exploration_commit_hashes=True,
            ),
            "promotion_format_patch_series": {
                "available": bool(promotion_series),
                "preserves_original_commit_hashes": False,
                "items": _relativize_series(promotion_series, root),
            },
            "exploration_format_patch_series": {
                "available": bool(exploration_series),
                "preserves_original_commit_hashes": False,
                "items": _relativize_series(exploration_series, root),
            },
        }
        manifest["exploration_record"] = (
            {"path": record_relative, "sha256": record_sha}
            if record_relative is not None
            else None
        )
        manifest["verification_contract"] = {
            "apply_patch_from_bundled_baseline_and_compare_promotion_tree": True,
            "verify_promotion_bundle": True,
            "verify_direct_exploration_bundle": True,
            "verify_nested_exploration_snapshot": True,
            "restore_exact_refs_into_existing_repository": True,
            "legacy_clone_histories_available": True,
        }
        _finalize_v2_root(root, manifest)
        _zip_write_tree(root, output)
    upgraded = verify_promotion_handoff(output)
    return {
        "schema": UPGRADE_REPORT_SCHEMA,
        "source_handoff": str(handoff),
        "source_schema": verification["handoff_schema"],
        "output": str(output),
        "output_schema": PROMOTION_HANDOFF_SCHEMA,
        "output_sha256": _sha256(output),
        "verification": upgraded,
        "passed": True,
    }


def upgrade_promotion_handoff(handoff: Path, output: Path) -> dict[str, object]:
    handoff = handoff.expanduser().resolve()
    output = output.expanduser().resolve()
    _, manifest = _load_handoff(handoff)
    if manifest["schema"] == PROMOTION_HANDOFF_SCHEMA:
        raise ValueError("handoff is already v2")
    return _generate_v2_from_existing(handoff, output)


__all__ = [
    "PROMOTION_HANDOFF_SCHEMA",
    "VERIFY_REPORT_SCHEMA",
    "RESTORE_REPORT_SCHEMA",
    "package_promotion_handoff",
    "verify_promotion_handoff",
    "import_promotion_handoff_refs",
    "clone_promotion_handoff_histories",
    "restore_promotion_handoff",
    "upgrade_promotion_handoff",
]
