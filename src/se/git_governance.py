"""Git commit-cohesion rules for project progress and status documentation."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
import subprocess

PROGRESS_COMMIT_TYPES = frozenset(
    {
        "MAIN-EXP",
        "BRANCH-EXP",
        "PARAM-EXP",
        "EVOLVE-ENV",
        "EVOLVE-SUBJECT",
        "ENGINEERING",
        "DOC-GOV",
    }
)
PROJECT_STATUS_PATH = "docs/PROJECT_STATUS.md"
_TITLE_RE = re.compile(r"^\[(?P<type>[A-Z-]+)\]\s+[^:]+:\s+.+$")


@dataclass(frozen=True)
class CommitCohesionViolation:
    commit: str
    title: str
    reason: str


def commit_type(title: str) -> str | None:
    match = _TITLE_RE.match(str(title).strip())
    return None if match is None else match.group("type")


def progress_status_violation_reason(title: str, changed_paths: tuple[str, ...]) -> str | None:
    """Return a violation reason for one commit, or ``None`` when allowed.

    Every substantive project-progress commit must carry the current status change
    atomically.  A dedicated documentation-governance commit may exist, but it may
    not be a PROJECT_STATUS-only afterthought.
    """
    kind = commit_type(title)
    paths = tuple(dict.fromkeys(str(path) for path in changed_paths if str(path)))
    if kind not in PROGRESS_COMMIT_TYPES:
        return None
    if PROJECT_STATUS_PATH not in paths:
        return f"[{kind}] project-progress commit must update {PROJECT_STATUS_PATH} atomically"
    if set(paths) == {PROJECT_STATUS_PATH}:
        return f"[{kind}] status-only commit is forbidden; status must accompany substantive progress"
    return None


def _git(project: Path, *args: str) -> str:
    completed = subprocess.run(
        ("git", *args), cwd=project, text=True, capture_output=True, check=False
    )
    if completed.returncode != 0:
        raise ValueError(completed.stderr.strip() or f"git {' '.join(args)} failed")
    return completed.stdout.strip()


def inspect_progress_status_commits(project: str | Path, baseline_ref: str) -> tuple[CommitCohesionViolation, ...]:
    root = Path(project).resolve()
    commits = [
        line for line in _git(root, "rev-list", "--reverse", f"{baseline_ref}..HEAD").splitlines() if line
    ]
    violations: list[CommitCohesionViolation] = []
    for commit in commits:
        title = _git(root, "show", "-s", "--format=%s", commit)
        paths = tuple(
            line
            for line in _git(root, "diff-tree", "--no-commit-id", "--name-only", "-r", commit).splitlines()
            if line
        )
        reason = progress_status_violation_reason(title, paths)
        if reason is not None:
            violations.append(CommitCohesionViolation(commit=commit, title=title, reason=reason))
    return tuple(violations)
