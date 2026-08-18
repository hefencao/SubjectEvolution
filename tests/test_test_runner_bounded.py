from __future__ import annotations

import json
from pathlib import Path

import pytest
from tests._test_runner_helpers import ROOT, runner_module, write_test_project

_module = runner_module
_write_test_project = write_test_project

def test_git_heavy_exact_replay_file_isolated_without_leaving_core_tier(tmp_path: Path) -> None:
    module = _module()
    group = [
        tmp_path / "test_a.py",
        tmp_path / "test_exact_patch_replay.py",
        tmp_path / "test_b.py",
        tmp_path / "test_c.py",
    ]
    batches = module._split_batches(group, 3)
    assert [[path.name for path in batch] for batch in batches] == [
        ["test_a.py"],
        ["test_exact_patch_replay.py"],
        ["test_b.py", "test_c.py"],
    ]


def test_bounded_slice_checkpoints_then_resume_completes(tmp_path: Path) -> None:
    module = _module()
    project = tmp_path / "bounded-slice-project"
    tests = project / "tests"
    tests.mkdir(parents=True)
    for name in ("test_a.py", "test_b.py", "test_c.py"):
        (tests / name).write_text("def test_ok():\n    assert True\n", encoding="utf-8")
    report = tmp_path / "bounded-slice.json"

    assert module.run(
        project, 1, report, suite="all", files_per_process=1,
        batch_timeout_seconds=5.0, max_new_batches=1
    ) == 0
    first = json.loads(report.read_text(encoding="utf-8"))
    assert first["complete"] is False
    assert first["planned_batch_count"] == 3
    assert first["completed_batch_count"] == 1

    assert module.run(
        project, 1, report, suite="all", files_per_process=1,
        batch_timeout_seconds=5.0, resume=True, max_new_batches=1
    ) == 0
    second = json.loads(report.read_text(encoding="utf-8"))
    assert second["complete"] is False
    assert second["completed_batch_count"] == 2

    assert module.run(
        project, 1, report, suite="all", files_per_process=1,
        batch_timeout_seconds=5.0, resume=True, max_new_batches=1
    ) == 0
    final = json.loads(report.read_text(encoding="utf-8"))
    assert final["complete"] is True and final["passed"] is True
    assert final["completed_batch_count"] == final["planned_batch_count"] == 3


def test_bounded_slice_requires_positive_batch_limit(tmp_path: Path) -> None:
    module = _module()
    project = _write_test_project(tmp_path, "bad-slice", "def test_ok():\n    assert True\n")
    with pytest.raises(ValueError, match="max_new_batches must be positive"):
        module.run(project, 1, None, suite="all", max_new_batches=0)
