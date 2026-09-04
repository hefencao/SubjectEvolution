from pathlib import Path
import subprocess

import pytest

from se.validation import validation_plan


ROOT = Path(__file__).resolve().parents[1]


def _names(plan: tuple[object, ...]) -> list[str]:
    return [getattr(step, "name") for step in plan]


def _git(project: Path, *args: str) -> None:
    subprocess.run(("git", *args), cwd=project, check=True, capture_output=True)


def _parameter_project(tmp_path: Path, changed: str) -> Path:
    project = tmp_path / "project"
    (project / "studies").mkdir(parents=True)
    (project / "scripts").mkdir()
    (project / "docs").mkdir()
    (project / "src/se").mkdir(parents=True)
    (project / "pyproject.toml").write_text(
        '[project]\nname = "example"\nversion = "0.0.0"\n', encoding="utf-8"
    )
    (project / "scripts/check_version_consistency.py").write_text("print('{}')\n")
    (project / "docs/PROJECT_STATUS.md").write_text("版本：**0.0.0**\n")
    (project / "src/se/__init__.py").write_text('__version__ = "0.0.0"\n')
    _git(project, "init", "-q")
    _git(project, "config", "user.name", "Test")
    _git(project, "config", "user.email", "test@example.com")
    _git(project, "add", "-A")
    _git(project, "commit", "-q", "-m", "baseline")
    _git(project, "branch", "-M", "main")
    _git(project, "switch", "-q", "-c", "param-exp/example")
    target = project / changed
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("changed\n")
    return project



def test_exploration_profile_allows_hold_branch_shared_code_with_only_explicit_tests(tmp_path: Path) -> None:
    project = _parameter_project(tmp_path, "src/se/runtime/example.py")
    plan = validation_plan(
        project,
        profile="exploration",
        tests=("tests/test_validation_profiles.py",),
        baseline_ref="main",
    )
    assert _names(plan) == ["git-diff-check", "pytest-exploration"]
    command = plan[-1].command
    assert "tests/test_validation_profiles.py" in command
    assert "scripts/run_test_shards.py" not in command


def test_exploration_profile_rejects_accepted_branch_and_canonical_state_churn(tmp_path: Path) -> None:
    accepted = _parameter_project(tmp_path, "src/se/runtime/example.py")
    _git(accepted, "branch", "-m", "evolve-subject/example")
    with pytest.raises(ValueError, match="HOLD-only"):
        validation_plan(
            accepted,
            profile="exploration",
            tests=("tests/test_validation_profiles.py",),
            baseline_ref="main",
        )

    canonical = _parameter_project(tmp_path / "canonical", "docs/PROJECT_STATUS.md")
    with pytest.raises(ValueError, match="must not mutate canonical"):
        validation_plan(canonical, profile="exploration", allow_no_tests=True, baseline_ref="main")


def test_exploration_allow_no_tests_is_limited_to_non_executable_changes(tmp_path: Path) -> None:
    data = _parameter_project(tmp_path / "data", "studies/example/parameter.json")
    plan = validation_plan(data, profile="exploration", allow_no_tests=True, baseline_ref="main")
    assert _names(plan) == ["git-diff-check"]

    code = _parameter_project(tmp_path / "code", "src/se/runtime/example.py")
    with pytest.raises(ValueError, match="executable changes found"):
        validation_plan(code, profile="exploration", allow_no_tests=True, baseline_ref="main")

def test_parameter_validation_requires_explicit_scope_or_safe_no_test_declaration(
    tmp_path: Path,
) -> None:
    project = _parameter_project(tmp_path, "configs/value.json")
    with pytest.raises(ValueError, match="requires at least one explicit"):
        validation_plan(project, profile="parameter")
    plan = validation_plan(project, profile="parameter", allow_no_tests=True)
    assert _names(plan) == ["git-diff-check", "progress-status-commit-cohesion", "version-consistency"]


def test_parameter_no_test_declaration_rejects_executable_changes(tmp_path: Path) -> None:
    project = _parameter_project(tmp_path, "src/se/runtime_change.py")
    with pytest.raises(ValueError, match="executable changes found"):
        validation_plan(project, profile="parameter", allow_no_tests=True)


def test_parameter_validation_runs_only_declared_tests(tmp_path: Path) -> None:
    project = _parameter_project(tmp_path, "configs/value.json")
    plan = validation_plan(
        project,
        profile="parameter",
        tests=("tests/test_subject_vm_thought_event_t28_dose_exposure_panel.py",),
    )
    assert _names(plan)[-2:] == ["version-consistency", "pytest-parameter"]
    command = plan[-1].command
    assert "tests/test_subject_vm_thought_event_t28_dose_exposure_panel.py" in command
    assert "tests/test_parity.py" not in command
    assert "scripts/run_test_shards.py" not in command


def test_integration_validation_adds_shared_contracts_without_full_shards(
    tmp_path: Path,
) -> None:
    project = _parameter_project(tmp_path, "configs/value.json")
    plan = validation_plan(
        project,
        profile="integration",
        tests=("tests/test_validation_profiles.py",),
    )
    command = plan[-1].command
    assert "tests/test_workspace_command.py" in command
    assert "tests/test_project_archive.py" in command
    assert "tests/test_validation_profiles.py" in command
    assert all("run_test_shards.py" not in part for part in command)


def test_full_and_release_are_explicit_escalations() -> None:
    full = validation_plan(ROOT, profile="full")
    release = validation_plan(ROOT, profile="release")
    assert "full-test-shards" in _names(full)
    full_command = next(step.command for step in full if step.name == "full-test-shards")
    assert "--suite" in full_command
    assert full_command[full_command.index("--suite") + 1] == "core"
    assert "--batch-timeout-seconds" in full_command
    assert full_command[full_command.index("--batch-timeout-seconds") + 1] == "90"
    assert "--report" in full_command
    assert "--resume" in full_command
    assert "--max-new-batches" in full_command
    assert full_command[full_command.index("--max-new-batches") + 1] == "1"
    assert _names(release)[-5:] == [
        "version-consistency",
        "full-test-shards",
        "cpu-parity",
        "portable-docs",
        "release-artifact-audit",
    ]


def test_integration_rejects_full_required_shared_runtime_change(tmp_path: Path) -> None:
    project = _parameter_project(tmp_path, "src/se/runtime/example.py")
    with pytest.raises(ValueError, match="requires --profile full"):
        validation_plan(
            project,
            profile="integration",
            tests=("tests/test_validation_profiles.py",),
            baseline_ref="main",
        )
    full = validation_plan(project, profile="full", baseline_ref="main")
    command = next(step.command for step in full if step.name == "full-test-shards")
    assert "--max-new-batches" in command


def test_scoped_rejects_subject_vm_policy_eligibility_change(tmp_path: Path) -> None:
    project = _parameter_project(tmp_path, "src/se/subject_vm/policy_decision_eligibility.py")
    with pytest.raises(ValueError, match="FULL-required changes found"):
        validation_plan(
            project,
            profile="scoped",
            tests=("tests/test_validation_profiles.py",),
            baseline_ref="main",
        )
