from __future__ import annotations

from se.git_governance import progress_status_violation_reason


def test_progress_commit_requires_atomic_project_status_update() -> None:
    reason = progress_status_violation_reason(
        "[MAIN-EXP] thought-event: freeze evidence",
        ("src/se/experiments/example.py", "tests/test_example.py"),
    )
    assert reason is not None
    assert "PROJECT_STATUS.md" in reason


def test_progress_commit_accepts_status_plus_substantive_change() -> None:
    assert progress_status_violation_reason(
        "[EVOLVE-SUBJECT] thought-event: add mechanism",
        ("src/se/subject_vm/example.py", "docs/PROJECT_STATUS.md"),
    ) is None


def test_status_only_commit_is_forbidden_even_for_doc_governance() -> None:
    reason = progress_status_violation_reason(
        "[DOC-GOV] status: catch up project status",
        ("docs/PROJECT_STATUS.md",),
    )
    assert reason is not None
    assert "status-only" in reason


def test_doc_governance_is_allowed_when_status_accompanies_real_governance() -> None:
    assert progress_status_violation_reason(
        "[DOC-GOV] authority: reorganize document ownership",
        ("docs/PROJECT_GOVERNANCE.md", "docs/PROJECT_STATUS.md"),
    ) is None


def test_release_commit_is_not_forced_to_mutate_project_status() -> None:
    assert progress_status_violation_reason(
        "[RELEASE] handoff: assemble disaster recovery artifacts",
        ("docs/CHANGELOG.md",),
    ) is None
