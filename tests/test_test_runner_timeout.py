from __future__ import annotations

import json
from pathlib import Path
import time

import pytest
from tests._test_runner_helpers import ROOT, runner_module, write_test_project

_module = runner_module
_write_test_project = write_test_project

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


def test_successful_batch_bypasses_interpreter_shutdown_wait(tmp_path: Path) -> None:
    module = _module()
    project = _write_test_project(
        tmp_path,
        "shutdown-wait-project",
        """import threading
import time

def test_non_daemon_state_after_success():
    thread = threading.Thread(target=lambda: time.sleep(30.0), daemon=False)
    thread.start()
    assert True
""",
    )
    # The pytest result is already final before Python would normally wait for
    # the non-daemon thread during interpreter shutdown.  The batch wrapper
    # exits with pytest's real return code and the outer runner owns cleanup.
    started = time.monotonic()
    rc = module.run(
        project,
        1,
        None,
        suite="all",
        files_per_process=1,
        batch_timeout_seconds=5.0,
    )
    assert rc == 0
    assert time.monotonic() - started < 5.0
