"""Tiered validation plans for exploration, scoped code and release work.

Validation depth is an explicit operator choice.  Scientific task labels do not
implicitly require the full repository test suite, and packaging a branch
snapshot does not turn an exploration into a mainline release.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import subprocess
import sys
from typing import Iterable

VALIDATION_PLAN_SCHEMA = "se-validation-plan-v1"
VALIDATION_PROFILES = (
    "exploration",
    "docs",
    "parameter",
    "scoped",
    "integration",
    "full",
    "release",
)


_FULL_REQUIRED_PREFIXES = (
    "src/se/runtime/",
)

_EXPLORATION_BRANCH_PREFIXES = ("branch-exp/", "param-exp/")
_EXPLORATION_CANONICAL_PATHS = frozenset({
    "AGENTS.md",
    "docs/PROJECT_STATUS.md",
    "docs/PROJECT_GOVERNANCE.md",
    "docs/WORKFLOW_PROFILES.md",
    "docs/TESTING.md",
    "pyproject.toml",
    "src/se/__init__.py",
})
_EXPLORATION_CANONICAL_PREFIXES = ("state/", "docs/alignment/", "docs/results/", ".agents/skills/")

_FULL_REQUIRED_EXACT_PATHS = frozenset({
    "src/se/checkpointing.py",
    "src/se/config_identity.py",
    "src/se/random_api.py",
    "src/se/subject_vm/activation.py",
    "src/se/subject_vm/config.py",
    "src/se/subject_vm/feedback_ingress.py",
    "src/se/subject_vm/feedback_plasticity.py",
    "src/se/subject_vm/lifecycle.py",
    "src/se/subject_vm/modulation.py",
    "src/se/subject_vm/policy_decision_eligibility.py",
    "src/se/subject_vm/runtime.py",
    "src/se/subject_vm/storage.py",
    "src/se/subject_vm/thought_event.py",
    "src/se/subject_vm/trace.py",
})

_DOC_TESTS = (
    "tests/test_documentation_governance.py",
    "tests/test_version_consistency.py",
    "tests/test_reporting_snapshot.py",
)

_INTEGRATION_CONTRACT_TESTS = (
    "tests/test_documentation_governance.py",
    "tests/test_version_consistency.py",
    "tests/test_reporting_snapshot.py",
    "tests/test_study_command_scripts.py",
    "tests/test_workspace_command.py",
    "tests/test_project_archive.py",
    "tests/test_exact_patch_replay.py",
)


@dataclass(frozen=True)
class ValidationStep:
    name: str
    command: tuple[str, ...]


def _dedupe(values: Iterable[str]) -> tuple[str, ...]:
    result: list[str] = []
    seen: set[str] = set()
    for value in values:
        if value not in seen:
            seen.add(value)
            result.append(value)
    return tuple(result)


def _git_changed_paths(project: Path, baseline_ref: str) -> tuple[str, ...]:
    if not (project / ".git").exists():
        raise ValueError("--allow-no-tests requires a Git checkout for impact inspection")
    commands = (
        ("git", "diff", "--name-only", f"{baseline_ref}...HEAD"),
        ("git", "diff", "--name-only"),
        ("git", "diff", "--cached", "--name-only"),
        ("git", "ls-files", "--others", "--exclude-standard"),
    )
    changed: set[str] = set()
    for command in commands:
        completed = subprocess.run(
            command, cwd=project, text=True, capture_output=True, check=False
        )
        if completed.returncode != 0:
            raise ValueError(completed.stderr.strip() or "could not inspect Git changes")
        changed.update(line.strip() for line in completed.stdout.splitlines() if line.strip())
    return tuple(sorted(changed))


def _full_required_changes(project: Path, baseline_ref: str) -> tuple[str, ...]:
    changed = _git_changed_paths(project, baseline_ref)
    return tuple(
        path
        for path in changed
        if path in _FULL_REQUIRED_EXACT_PATHS
        or any(path.startswith(prefix) for prefix in _FULL_REQUIRED_PREFIXES)
    )


def _current_branch(project: Path) -> str:
    completed = subprocess.run(
        ("git", "branch", "--show-current"),
        cwd=project,
        text=True,
        capture_output=True,
        check=False,
    )
    if completed.returncode != 0:
        raise ValueError(completed.stderr.strip() or "could not inspect Git branch")
    return completed.stdout.strip()


def _assert_exploration_scope(project: Path, baseline_ref: str) -> None:
    if not (project / ".git").exists():
        raise ValueError("exploration validation requires a Git checkout")
    branch = _current_branch(project)
    if not any(branch.startswith(prefix) for prefix in _EXPLORATION_BRANCH_PREFIXES):
        raise ValueError(
            "exploration validation is HOLD-only and requires branch-exp/ or param-exp/ branch"
        )
    changed = _git_changed_paths(project, baseline_ref)
    canonical = [
        path
        for path in changed
        if path in _EXPLORATION_CANONICAL_PATHS
        or any(path.startswith(prefix) for prefix in _EXPLORATION_CANONICAL_PREFIXES)
    ]
    if canonical:
        raise ValueError(
            "exploration validation must not mutate canonical status/state/version/authority; "
            f"canonical changes found: {canonical}"
        )


def _assert_profile_covers_impact(project: Path, baseline_ref: str, profile: str) -> None:
    if profile in {"exploration", "full", "release"} or not (project / ".git").exists():
        return
    required = _full_required_changes(project, baseline_ref)
    if required:
        raise ValueError(
            "shared runtime/checkpoint/config impact requires --profile full; "
            f"FULL-required changes found: {list(required)}"
        )


def _assert_no_test_parameter_scope(project: Path, baseline_ref: str) -> None:
    changed = _git_changed_paths(project, baseline_ref)
    executable_prefixes = ("src/", "scripts/", "tests/")
    executable_roots = {"Makefile", "pyproject.toml"}
    disallowed = [
        path
        for path in changed
        if path in executable_roots
        or path.startswith(executable_prefixes)
        or Path(path).suffix in {".py", ".sh", ".ps1"}
    ]
    if disallowed:
        raise ValueError(
            "--allow-no-tests is limited to non-executable parameter/data/document changes; "
            f"executable changes found: {disallowed}"
        )


def validation_plan(
    project: Path,
    *,
    profile: str,
    tests: Iterable[str] = (),
    allow_no_tests: bool = False,
    baseline_ref: str = "main",
    test_report: Path | None = None,
    max_new_batches: int | None = 1,
) -> tuple[ValidationStep, ...]:
    project = project.resolve()
    if profile not in VALIDATION_PROFILES:
        raise ValueError(f"unsupported validation profile: {profile!r}")
    explicit = _dedupe(str(Path(item)) for item in tests)
    if profile == "exploration":
        _assert_exploration_scope(project, baseline_ref)
    _assert_profile_covers_impact(project, baseline_ref, profile)
    if profile in {"exploration", "parameter", "scoped", "integration"} and not explicit and not allow_no_tests:
        raise ValueError(
            f"{profile} validation requires at least one explicit --test or --allow-no-tests"
        )
    if allow_no_tests:
        if profile not in {"exploration", "parameter"}:
            raise ValueError("--allow-no-tests is only valid for exploration or parameter profiles")
        _assert_no_test_parameter_scope(project, baseline_ref)

    python = sys.executable
    steps: list[ValidationStep] = []
    if (project / ".git").exists():
        steps.append(ValidationStep("git-diff-check", ("git", "diff", "--check")))
        if profile != "exploration":
            steps.append(
                ValidationStep(
                    "progress-status-commit-cohesion",
                    (
                        python,
                        "scripts/check_progress_status_commit_cohesion.py",
                        "--project",
                        ".",
                        "--baseline-ref",
                        str(baseline_ref),
                    ),
                )
            )
    if profile != "exploration":
        steps.append(
            ValidationStep(
                "version-consistency",
                (python, "scripts/check_version_consistency.py", "--project", ".", "--baseline-ref", str(baseline_ref)),
            )
        )

    if profile == "exploration":
        selected = explicit
    elif profile == "docs":
        selected = _DOC_TESTS
    elif profile == "parameter":
        selected = explicit
    elif profile == "scoped":
        selected = _dedupe((*explicit, *_DOC_TESTS))
    elif profile == "integration":
        selected = _dedupe((*explicit, *_INTEGRATION_CONTRACT_TESTS))
    elif profile == "full":
        full_report = test_report or Path(".validation/FULL_TEST_REPORT.json")
        command = [
            python,
            "scripts/run_test_shards.py",
            "--project",
            ".",
            "--shards",
            "5",
            "--suite",
            "core",
            "--batch-timeout-seconds",
            "90",
            "--report",
            str(full_report),
            "--resume",
        ]
        if max_new_batches is not None:
            if int(max_new_batches) < 1:
                raise ValueError("max_new_batches must be positive when provided")
            command.extend(("--max-new-batches", str(int(max_new_batches))))
        steps.append(ValidationStep("full-test-shards", tuple(command)))
        return tuple(steps)
    else:  # release
        full_report = test_report or Path(".validation/FINAL_TEST_REPORT.json")
        steps.extend(
            (
                ValidationStep(
                    "full-test-shards",
                    (
                        python,
                        "scripts/run_test_shards.py",
                        "--project",
                        ".",
                        "--shards",
                        "5",
                        "--suite",
                        "core",
                        "--batch-timeout-seconds",
                        "90",
                        "--report",
                        str(full_report),
                        "--resume",
                    ),
                ),
                ValidationStep("cpu-parity", (python, "-m", "pytest", "-q", "tests/test_parity.py")),
                ValidationStep(
                    "portable-docs",
                    (python, "scripts/verify_portable_docs.py", "--project", "."),
                ),
                ValidationStep(
                    "release-artifact-audit",
                    (
                        python,
                        "scripts/run_release_check.py",
                        "--project",
                        ".",
                        "--test-report",
                        str(full_report),
                        "--report",
                        ".validation/RELEASE_CHECK_REPORT.json",
                    ),
                ),
            )
        )
        return tuple(steps)

    if selected:
        steps.append(
            ValidationStep(
                f"pytest-{profile}",
                (python, "-m", "pytest", "-q", *selected),
            )
        )
    return tuple(steps)


def run_validation_plan(project: Path, steps: Iterable[ValidationStep]) -> list[dict[str, object]]:
    project = project.resolve()
    results: list[dict[str, object]] = []
    for step in steps:
        completed = subprocess.run(
            step.command,
            cwd=project,
            text=True,
            capture_output=True,
            check=False,
        )
        result = {
            "name": step.name,
            "command": list(step.command),
            "returncode": int(completed.returncode),
            "stdout_tail": completed.stdout.splitlines()[-40:],
            "stderr_tail": completed.stderr.splitlines()[-40:],
        }
        results.append(result)
        if completed.returncode != 0:
            break
    return results
