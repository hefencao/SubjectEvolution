from __future__ import annotations

import json
from pathlib import Path
from tests._test_runner_helpers import ROOT, runner_module, write_test_project

_module = runner_module
_write_test_project = write_test_project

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
