"""Portable workspace paths, artifact identities, and operator settings.

Runtime plans store paths relative to an explicit workspace root. This keeps
plans movable between checkouts and versions while preserving content hashes as
the authoritative identity of frozen evidence. Operator-specific external
result and patch directories are stored separately in the ignored
``.se-workspace.toml`` file.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import subprocess
import tomllib
from typing import Any

WORKSPACE_LAYOUT_SCHEMA = "se-workspace-layout-v1"
WORKSPACE_SETTINGS_SCHEMA = "se-workspace-v1"
WORKSPACE_CONFIG_NAME = ".se-workspace.toml"
_WORKSPACE_SETTING_FIELDS = ("result_bundle_dir", "patch_dir")


def workspace_root(path: str | Path | None = None) -> Path:
    return Path(path or ".").resolve()


def portable_path(path: str | Path, *, root: str | Path | None = None) -> str:
    base = workspace_root(root)
    resolved = Path(path)
    if not resolved.is_absolute():
        resolved = base / resolved
    resolved = resolved.resolve()
    try:
        return resolved.relative_to(base).as_posix()
    except ValueError as exc:
        raise ValueError(f"path must be inside workspace root {base}: {resolved}") from exc


def portable_or_absolute(
    path: str | Path,
    *,
    root: str | Path | None = None,
    strict: bool = False,
) -> str:
    try:
        return portable_path(path, root=root)
    except ValueError:
        if strict:
            raise
        return str(resolve_path(path, root=root))


def resolve_path(value: str | Path, *, root: str | Path | None = None) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path.resolve()
    return (workspace_root(root) / path).resolve()


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def artifact_ref(
    path: str | Path,
    *,
    root: str | Path | None = None,
    schema: str | None = None,
    role: str | None = None,
) -> dict[str, Any]:
    resolved = resolve_path(path, root=root)
    payload: dict[str, Any] = {
        "path": portable_path(resolved, root=root),
        "sha256": sha256_file(resolved),
    }
    if schema is not None:
        payload["schema"] = schema
    if role is not None:
        payload["role"] = role
    return payload


def find_project_root(start: str | Path = ".") -> Path:
    current = Path(start).resolve()
    for candidate in (current, *current.parents):
        if (candidate / "pyproject.toml").is_file() and (candidate / "studies").is_dir():
            return candidate
    raise FileNotFoundError(f"could not locate project root from {current}")


def workspace_config_path(project_root: str | Path) -> Path:
    return Path(project_root).resolve() / WORKSPACE_CONFIG_NAME


def _external_workspace_dir(
    root: Path,
    data: dict[str, Any],
    *,
    field: str,
    label: str,
) -> Path | None:
    raw = data.get(field)
    if raw is None:
        return None
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError(f"workspace settings {field} must be a non-empty string")
    destination = Path(raw).expanduser().resolve()
    try:
        destination.relative_to(root)
    except ValueError:
        return destination
    raise ValueError(f"{label} directory must be outside the project tree")


def _read_raw_settings(root: Path) -> dict[str, Any]:
    path = workspace_config_path(root)
    if not path.is_file():
        return {"schema": WORKSPACE_SETTINGS_SCHEMA}
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    if data.get("schema") != WORKSPACE_SETTINGS_SCHEMA:
        raise ValueError(
            f"unsupported workspace settings schema: {data.get('schema')!r}"
        )
    return data


def load_workspace_settings(project_root: str | Path) -> dict[str, Any]:
    root = Path(project_root).resolve()
    path = workspace_config_path(root)
    data = _read_raw_settings(root)
    result_dir = _external_workspace_dir(
        root, data, field="result_bundle_dir", label="result bundle"
    )
    patch_dir = _external_workspace_dir(root, data, field="patch_dir", label="patch")
    return {
        "schema": WORKSPACE_SETTINGS_SCHEMA,
        "project_root": str(root),
        "config_path": str(path),
        # Backward-compatible meaning used by study result-path resolution.
        "configured": result_dir is not None,
        "result_bundle_configured": result_dir is not None,
        "patch_dir_configured": patch_dir is not None,
        "result_bundle_dir": str(result_dir) if result_dir is not None else None,
        "patch_dir": str(patch_dir) if patch_dir is not None else None,
    }


def _configure_workspace_dir(
    project_root: str | Path,
    destination_dir: str | Path,
    *,
    field: str,
    label: str,
) -> dict[str, Any]:
    root = Path(project_root).resolve()
    destination = Path(destination_dir).expanduser().resolve()
    try:
        destination.relative_to(root)
    except ValueError:
        pass
    else:
        raise ValueError(f"{label} directory must be outside the project tree")
    destination.mkdir(parents=True, exist_ok=True)

    existing = _read_raw_settings(root)
    existing[field] = str(destination)
    lines = [f'schema = {json.dumps(WORKSPACE_SETTINGS_SCHEMA)}']
    for name in _WORKSPACE_SETTING_FIELDS:
        value = existing.get(name)
        if isinstance(value, str) and value.strip():
            lines.append(f'{name} = {json.dumps(value)}')
    workspace_config_path(root).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return load_workspace_settings(root)


def configure_result_bundle_dir(
    project_root: str | Path, result_dir: str | Path
) -> dict[str, Any]:
    return _configure_workspace_dir(
        project_root,
        result_dir,
        field="result_bundle_dir",
        label="result bundle",
    )


def configure_patch_dir(
    project_root: str | Path, patch_dir: str | Path
) -> dict[str, Any]:
    return _configure_workspace_dir(
        project_root,
        patch_dir,
        field="patch_dir",
        label="patch",
    )


def configured_path(project_root: str | Path, kind: str) -> Path:
    field_by_kind = {"result": "result_bundle_dir", "patch": "patch_dir"}
    try:
        field = field_by_kind[kind]
    except KeyError as exc:
        raise ValueError(f"unsupported workspace path kind: {kind!r}") from exc
    settings = load_workspace_settings(project_root)
    raw = settings[field]
    if raw is None:
        raise ValueError(f"workspace {kind} directory is not configured")
    return Path(str(raw))


EXPLORATION_RECORD_SCHEMA = "se-exploration-handoff-v2"
EXPLORATION_DISPOSITIONS = ("hold", "promote", "archive")
EXPLORATION_TASK_TYPES = (
    "MAIN-EXP",
    "BRANCH-EXP",
    "PARAM-EXP",
    "EVOLVE-ENV",
    "EVOLVE-SUBJECT",
    "ENGINEERING",
    "DOC-GOV",
)
EXPLORATION_VALIDATION_PROFILES = (
    "exploration",
    "docs",
    "parameter",
    "scoped",
    "integration",
    "full",
    "release",
)
EXPLORATION_OUTCOMES = (
    "no-new-evidence",
    "negative-no-status-change",
    "inconclusive",
    "candidate",
    "important-evidence",
    "reusable-tooling",
)


def exploration_records_dir(project_root: str | Path) -> Path:
    settings = load_workspace_settings(project_root)
    raw = settings["result_bundle_dir"]
    if raw is None:
        raise ValueError("workspace result directory is not configured")
    destination = Path(str(raw)) / "exploration-records"
    destination.mkdir(parents=True, exist_ok=True)
    return destination


def _git_output(project_root: Path, *args: str) -> str:
    completed = subprocess.run(
        ("git", *args),
        cwd=project_root,
        text=True,
        capture_output=True,
        check=False,
    )
    if completed.returncode != 0:
        raise ValueError(completed.stderr.strip() or f"git {' '.join(args)} failed")
    return completed.stdout.strip()


def _record_artifact(path: str | Path) -> dict[str, str]:
    resolved = Path(path).expanduser().resolve()
    if not resolved.is_file():
        raise ValueError(f"exploration evidence file does not exist: {resolved}")
    return {"path": str(resolved), "sha256": sha256_file(resolved)}


def write_exploration_record(
    project_root: str | Path,
    *,
    task_type: str,
    title: str,
    disposition: str,
    outcome: str,
    reason: str,
    baseline_ref: str = "main",
    evidence: tuple[str, ...] = (),
    recommended_commits: tuple[str, ...] = (),
    validation_profile: str | None = None,
) -> dict[str, Any]:
    root = Path(project_root).resolve()
    if task_type not in EXPLORATION_TASK_TYPES:
        raise ValueError(f"unsupported exploration task type: {task_type!r}")
    if disposition not in EXPLORATION_DISPOSITIONS:
        raise ValueError(f"unsupported exploration disposition: {disposition!r}")
    if outcome not in EXPLORATION_OUTCOMES:
        raise ValueError(f"unsupported exploration outcome: {outcome!r}")
    if not title.strip() or not reason.strip():
        raise ValueError("exploration title and reason must be non-empty")
    if validation_profile is not None and validation_profile not in EXPLORATION_VALIDATION_PROFILES:
        raise ValueError(f"unsupported validation profile: {validation_profile!r}")
    if disposition == "promote" and outcome not in {
        "candidate",
        "important-evidence",
        "reusable-tooling",
    }:
        raise ValueError(
            "PROMOTE requires candidate, important-evidence or reusable-tooling outcome"
        )

    branch = _git_output(root, "branch", "--show-current")
    if not branch:
        raise ValueError("exploration record requires a named Git branch")
    dirty_lines = [
        line for line in _git_output(root, "status", "--porcelain", "--untracked-files=all").splitlines()
        if not line.endswith(" .se-workspace.toml") and not line.endswith("/.se-workspace.toml")
    ]
    if dirty_lines:
        raise ValueError(
            "exploration record requires a clean worktree; commit or remove pending changes first"
        )
    head = _git_output(root, "rev-parse", "HEAD")
    baseline = _git_output(root, "rev-parse", baseline_ref)
    ancestry = subprocess.run(
        ("git", "merge-base", "--is-ancestor", baseline, head),
        cwd=root,
        capture_output=True,
        check=False,
    )
    if ancestry.returncode != 0:
        raise ValueError(f"baseline {baseline_ref!r} is not an ancestor of HEAD")
    commits = tuple(
        line
        for line in _git_output(
            root, "rev-list", "--reverse", "--topo-order", f"{baseline}..{head}"
        ).splitlines()
        if line
    )
    first_parent_commits = tuple(
        line
        for line in _git_output(
            root, "rev-list", "--reverse", "--first-parent", f"{baseline}..{head}"
        ).splitlines()
        if line
    )
    merge_commits = tuple(
        commit
        for commit in commits
        if len(_git_output(root, "show", "-s", "--format=%P", commit).split()) > 1
    )
    history_shape = (
        "linear"
        if not merge_commits and commits == first_parent_commits
        else "contains-merges-or-side-history"
    )
    commit_graph = [
        {
            "commit": commit,
            "parents": _git_output(root, "show", "-s", "--format=%P", commit).split(),
            "subject": _git_output(root, "show", "-s", "--format=%s", commit),
        }
        for commit in commits
    ]
    resolved_recommended: list[str] = []
    for commit in recommended_commits:
        resolved = _git_output(root, "rev-parse", commit)
        if resolved not in commits:
            raise ValueError(
                f"recommended commit is not on {baseline_ref}..HEAD: {commit}"
            )
        if resolved in merge_commits:
            raise ValueError(
                "merge commits cannot be recommended for direct promotion; clean or reimplement the accepted change"
            )
        resolved_recommended.append(resolved)
    positions = [commits.index(commit) for commit in resolved_recommended]
    if positions != sorted(positions):
        raise ValueError("recommended commits must follow branch topological order")
    payload: dict[str, Any] = {
        "schema": EXPLORATION_RECORD_SCHEMA,
        "task_type": task_type,
        "title": title.strip(),
        "branch": branch,
        "head_commit": head,
        "baseline_ref": baseline_ref,
        "baseline_commit": baseline,
        "branch_commits": list(commits),
        "first_parent_commits": list(first_parent_commits),
        "merge_commits": list(merge_commits),
        "history_shape": history_shape,
        "branch_commit_graph": commit_graph,
        "recommended_promotion_commits": resolved_recommended,
        "recommended_commit_order_verified": True,
        "promotion_dependency_validation_required": True,
        "integration_disposition": disposition,
        "outcome": outcome,
        "reason": reason.strip(),
        "evidence": [_record_artifact(path) for path in evidence],
        "promotion_validation_profile": validation_profile,
        "mainline_version_bump_authorized": disposition == "promote",
        "merge_whole_exploration_branch": False,
        "record_is_history_transport": False,
        "commit_ids_portable_without_bundle": False,
        "portable_handoff_requires_git_bundle": True,
        "promotion_mode": (
            "ordered-cherry-pick-or-reimplement"
            if history_shape == "linear"
            else "reimplement-or-clean-history"
        ),
        "promotion_instruction": (
            "create promote/<scope> from main; cherry-pick clean selected commits directly, "
            "or cherry-pick -n/reimplement them into one or more coherent promoted commits"
        ),
    }
    safe_branch = re.sub(r"[^A-Za-z0-9._-]+", "-", branch).strip("-") or "detached"
    destination = exploration_records_dir(root) / f"{safe_branch}__{head[:12]}.json"
    destination.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {**payload, "record_path": str(destination)}


def list_exploration_records(project_root: str | Path) -> list[dict[str, Any]]:
    directory = exploration_records_dir(project_root)
    records: list[dict[str, Any]] = []
    for path in sorted(directory.glob("*.json")):
        value = json.loads(path.read_text(encoding="utf-8"))
        if value.get("schema") == EXPLORATION_RECORD_SCHEMA:
            records.append({**value, "record_path": str(path)})
    return records
