from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
import sys
import time

import pytest


ROOT = Path(__file__).resolve().parents[1]


def _module():
    scripts = ROOT / "scripts"
    path = scripts / "run_test_shards.py"
    spec = importlib.util.spec_from_file_location("run_test_shards", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(scripts))
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path.pop(0)
    return module


def _write_test_project(root: Path, name: str, body: str) -> Path:
    project = root / name
    tests = project / "tests"
    tests.mkdir(parents=True)
    (tests / "test_case.py").write_text(body, encoding="utf-8")
    return project


def test_core_batch_timeout_is_bounded_and_reported(tmp_path: Path) -> None:
    module = _module()
    project = _write_test_project(
        tmp_path,
        "timeout-project",
        "import time\n\ndef test_hang():\n    time.sleep(30)\n",
    )
    report = tmp_path / "timeout-report.json"
    started = time.monotonic()
    rc = module.run(
        project,
        1,
        report,
        suite="all",
        files_per_process=1,
        batch_timeout_seconds=0.5,
    )
    elapsed = time.monotonic() - started
    assert rc == 1
    assert elapsed < 5.0
    payload = json.loads(report.read_text(encoding="utf-8"))
    batch = payload["shards"][0]["batch_results"][0]
    assert batch["returncode"] == 124
    assert batch["timed_out"] is True
    assert batch["timeout_seconds"] == pytest.approx(0.5)
    assert any("TEST BATCH TIMEOUT" in line for line in batch["stdout_tail"])


def test_successful_batch_cleans_leaked_descendants(tmp_path: Path, monkeypatch) -> None:
    module = _module()
    marker = tmp_path / "leaked-child-ran.txt"
    monkeypatch.setenv("SE_TEST_LEAK_MARKER", str(marker))
    project = _write_test_project(
        tmp_path,
        "leak-project",
        """import os\nimport subprocess\nimport sys\n\ndef test_spawn_leaked_child():\n    marker = os.environ['SE_TEST_LEAK_MARKER']\n    code = \"import pathlib,time; time.sleep(1.0); pathlib.Path(%r).write_text('leaked')\" % marker\n    subprocess.Popen(\n        [sys.executable, '-c', code],\n        stdin=subprocess.DEVNULL,\n        stdout=subprocess.DEVNULL,\n        stderr=subprocess.DEVNULL,\n        close_fds=True,\n    )\n""",
    )
    rc = module.run(
        project,
        1,
        None,
        suite="all",
        files_per_process=1,
        batch_timeout_seconds=5.0,
    )
    assert rc == 0
    time.sleep(1.3)
    assert not marker.exists()


def test_suite_defaults_keep_core_deadline_shorter_than_research() -> None:
    module = _module()
    assert module._resolved_batch_timeout_seconds("core", None) == pytest.approx(90.0)
    assert module._resolved_batch_timeout_seconds("research", None) == pytest.approx(900.0)
    assert module._resolved_batch_timeout_seconds("hardware", None) == pytest.approx(900.0)
    with pytest.raises(ValueError, match="must be positive"):
        module._resolved_batch_timeout_seconds("core", 0.0)


def test_resume_reuses_only_compatible_passed_batches(tmp_path: Path) -> None:
    module = _module()
    marker = tmp_path / "first-count.txt"
    project = tmp_path / "resume-project"
    tests = project / "tests"
    tests.mkdir(parents=True)
    (tests / "test_a_first.py").write_text(
        """from pathlib import Path\n\ndef test_first():\n    path = Path(%r)\n    count = int(path.read_text()) if path.exists() else 0\n    path.write_text(str(count + 1))\n""" % str(marker),
        encoding="utf-8",
    )
    (tests / "test_b_second.py").write_text("def test_second():\n    assert True\n", encoding="utf-8")
    report = tmp_path / "resume.json"
    assert module.run(
        project,
        1,
        report,
        suite="all",
        files_per_process=1,
        batch_timeout_seconds=5.0,
    ) == 0
    assert marker.read_text() == "1"
    payload = json.loads(report.read_text(encoding="utf-8"))
    # Simulate an external interruption after the first passing batch.
    payload["complete"] = False
    payload["passed"] = False
    payload["shards"][0]["batch_results"] = payload["shards"][0]["batch_results"][:1]
    report.write_text(json.dumps(payload), encoding="utf-8")
    assert module.run(
        project,
        1,
        report,
        suite="all",
        files_per_process=1,
        batch_timeout_seconds=5.0,
        resume=True,
    ) == 0
    assert marker.read_text() == "1"
    resumed = json.loads(report.read_text(encoding="utf-8"))
    assert resumed["complete"] is True and resumed["passed"] is True
    assert resumed["shards"][0]["batch_results"][0]["resumed"] is True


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


def test_resume_skips_incremental_report_rewrites_for_reused_batches(
    tmp_path: Path, monkeypatch
) -> None:
    module = _module()
    project = tmp_path / "resume-write-project"
    tests = project / "tests"
    tests.mkdir(parents=True)
    for name in ("test_a.py", "test_b.py", "test_c.py"):
        (tests / name).write_text("def test_ok():\n    assert True\n", encoding="utf-8")
    report = tmp_path / "resume-write.json"
    assert module.run(
        project, 1, report, suite="all", files_per_process=1, batch_timeout_seconds=5.0
    ) == 0

    writes: list[bool] = []
    original = module._write_report

    def counted(path, *, payload):
        writes.append(bool(payload.get("complete")))
        return original(path, payload=payload)

    monkeypatch.setattr(module, "_write_report", counted)
    assert module.run(
        project, 1, report, suite="all", files_per_process=1,
        batch_timeout_seconds=5.0, resume=True
    ) == 0
    # All three batches were already durable. Resume should only emit the final
    # completion record, not rewrite the growing report once per reused batch.
    assert writes == [True]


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
