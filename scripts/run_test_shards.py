#!/usr/bin/env python3
"""Run one declared pytest suite in deterministic isolated subprocesses."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time

try:
    from .source_fingerprint import source_tree_fingerprint
    from .test_tiers import TEST_SUITES, select_test_files, suite_counts
except ImportError:  # direct script execution
    from source_fingerprint import source_tree_fingerprint
    from test_tiers import TEST_SUITES, select_test_files, suite_counts


_BATCH_TIMEOUT_RETURN_CODE = 124
_DEFAULT_BATCH_TIMEOUT_SECONDS = {
    "core": 90.0,
    "research": 900.0,
    "hardware": 900.0,
    "all": 900.0,
}


def _resolved_batch_timeout_seconds(suite: str, requested: float | None) -> float:
    value = _DEFAULT_BATCH_TIMEOUT_SECONDS[suite] if requested is None else float(requested)
    if not value > 0.0:
        raise ValueError("batch_timeout_seconds must be positive")
    return value


def _terminate_process_group(process: subprocess.Popen[bytes]) -> None:
    """Best-effort cleanup for pytest and any descendants it leaked.

    Each pytest batch starts a fresh process group/session.  Cleaning the group
    after *successful* batches is intentional: historical tests can spawn
    workers that outlive the pytest parent and otherwise contaminate the next
    batch.
    """

    if os.name == "posix":
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        return
    if process.poll() is None:
        process.kill()




def _resume_batch_results(
    report: Path | None,
    *,
    enabled: bool,
    source_tree_sha256: str,
    suite: str,
    shard_count: int,
    files_per_process: int,
    batch_timeout_seconds: float,
) -> dict[tuple[str, ...], dict[str, object]]:
    if not enabled or report is None or not report.exists():
        return {}
    try:
        payload = json.loads(report.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    compatible = (
        payload.get("source_tree_sha256") == source_tree_sha256
        and payload.get("suite") == suite
        and int(payload.get("shard_count", -1)) == int(shard_count)
        and int(payload.get("files_per_process", -1)) == int(files_per_process)
        and float(payload.get("batch_timeout_seconds", -1.0)) == float(batch_timeout_seconds)
    )
    if not compatible:
        print("existing test report is not resume-compatible; starting fresh", flush=True)
        return {}
    reusable: dict[tuple[str, ...], dict[str, object]] = {}
    for shard in payload.get("shards", []):
        for batch in shard.get("batch_results", []):
            files = tuple(str(item) for item in batch.get("test_files", []))
            if files and int(batch.get("returncode", 1)) == 0 and not bool(batch.get("timed_out")):
                reusable[files] = dict(batch)
    if reusable:
        print(f"resuming {len(reusable)} previously passed pytest batches", flush=True)
    return reusable


def _write_report(
    report: Path | None,
    *,
    payload: dict[str, object],
) -> None:
    if report is None:
        return
    report.parent.mkdir(parents=True, exist_ok=True)
    temporary = report.with_suffix(report.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(report)


def run(
    project: Path,
    shards: int,
    report: Path | None,
    *,
    suite: str = "core",
    files_per_process: int = 12,
    batch_timeout_seconds: float | None = None,
    resume: bool = False,
) -> int:
    project = project.resolve()
    discovered = sorted((project / "tests").glob("test_*.py"))
    if not discovered:
        raise RuntimeError("no tests/test_*.py files found")
    files = select_test_files(discovered, suite)
    if not files:
        raise RuntimeError(f"test suite {suite!r} selected no files")
    if int(files_per_process) < 1:
        raise ValueError("files_per_process must be positive")
    resolved_timeout = _resolved_batch_timeout_seconds(suite, batch_timeout_seconds)
    shard_count = max(1, min(int(shards), len(files)))
    groups = [files[index::shard_count] for index in range(shard_count)]
    started = time.perf_counter()
    source_sha256 = source_tree_fingerprint(project)
    reusable = _resume_batch_results(
        report,
        enabled=resume,
        source_tree_sha256=source_sha256,
        suite=suite,
        shard_count=shard_count,
        files_per_process=int(files_per_process),
        batch_timeout_seconds=resolved_timeout,
    )
    results: list[dict[str, object]] = []
    passed = True

    def payload(*, complete: bool) -> dict[str, object]:
        return {
            "passed": bool(passed and complete),
            "complete": bool(complete),
            "schema": "deterministic-pytest-file-shards-v2",
            "execution_mode": "sequential-bounded-batch-subprocesses-v3",
            "files_per_process": int(files_per_process),
            "batch_timeout_seconds": resolved_timeout,
            "source_tree_sha256": source_sha256,
            "python": sys.executable,
            "suite": suite,
            "suite_counts": suite_counts(discovered),
            "discovered_test_file_count": len(discovered),
            "shard_count": shard_count,
            "test_file_count": len(files),
            "elapsed_seconds": time.perf_counter() - started,
            "shards": results,
        }
    # Shards are deterministic reporting groups. Each group is split into small
    # bounded pytest processes so process-global state left by one historical
    # test cannot accumulate across a long shard. A bounded batch avoids the
    # startup cost of one process per file while preserving isolation.
    with tempfile.TemporaryDirectory(prefix="se-test-shards-") as temporary:
        log_dir = Path(temporary)
        for index, group in enumerate(groups):
            batches = [
                group[offset : offset + int(files_per_process)]
                for offset in range(0, len(group), int(files_per_process))
            ]
            print(
                f"starting pytest shard {index + 1}/{shard_count} "
                f"({len(group)} files in {len(batches)} isolated batches)",
                flush=True,
            )
            batch_results: list[dict[str, object]] = []
            shard_result: dict[str, object] = {
                "shard": index + 1,
                "returncode": 0,
                "test_file_count": len(group),
                "test_files": [str(path.relative_to(project)) for path in group],
                "batch_results": batch_results,
                "stdout_tail": [],
            }
            results.append(shard_result)
            shard_returncode = 0
            for batch_index, batch in enumerate(batches, start=1):
                relative = [str(path.relative_to(project)) for path in batch]
                key = tuple(relative)
                prior = reusable.get(key)
                if prior is not None:
                    reused = dict(prior)
                    reused["resumed"] = True
                    reused["prior_elapsed_seconds"] = reused.get("elapsed_seconds", 0.0)
                    reused["elapsed_seconds"] = 0.0
                    batch_results.append(reused)
                    shard_result["stdout_tail"] = reused.get("stdout_tail", [])
                    print(
                        f"[{index + 1}/{shard_count} batch {batch_index}/{len(batches)}] "
                        f"{len(batch)} files: resumed rc=0",
                        flush=True,
                    )
                    _write_report(report, payload=payload(complete=False))
                    continue
                command = [sys.executable, "-m", "pytest", "-q", *map(str, batch)]
                log_path = log_dir / f"shard-{index + 1}-batch-{batch_index}.log"
                batch_started = time.perf_counter()
                timed_out = False
                with log_path.open("wb") as stream:
                    process = subprocess.Popen(
                        command,
                        cwd=project,
                        env=os.environ.copy(),
                        stdout=stream,
                        stderr=subprocess.STDOUT,
                        start_new_session=(os.name == "posix"),
                    )
                    deadline = time.monotonic() + resolved_timeout
                    next_heartbeat = time.monotonic() + 30.0
                    while process.poll() is None:
                        now = time.monotonic()
                        if now >= deadline:
                            timed_out = True
                            _terminate_process_group(process)
                            try:
                                process.wait(timeout=5.0)
                            except subprocess.TimeoutExpired:
                                process.kill()
                                process.wait(timeout=5.0)
                            break
                        time.sleep(0.25)
                        if time.monotonic() >= next_heartbeat:
                            names = ", ".join(str(path.relative_to(project)) for path in batch)
                            print(
                                f"pytest shard {index + 1}/{shard_count} "
                                f"batch {batch_index}/{len(batches)} still running "
                                f"(deadline={resolved_timeout:g}s): {names}",
                                flush=True,
                            )
                            next_heartbeat = time.monotonic() + 30.0
                    if timed_out:
                        returncode = _BATCH_TIMEOUT_RETURN_CODE
                    else:
                        returncode = int(process.returncode)
                    # A passing pytest parent may still have leaked descendants.
                    _terminate_process_group(process)
                stdout = log_path.read_text(encoding="utf-8", errors="replace")
                if timed_out:
                    stdout += (
                        "\nTEST BATCH TIMEOUT: "
                        f"exceeded {resolved_timeout:g}s; pytest process group terminated.\n"
                    )
                print(
                    f"[{index + 1}/{shard_count} batch {batch_index}/{len(batches)}] "
                    f"{len(batch)} files: rc={returncode}",
                    flush=True,
                )
                batch_results.append(
                    {
                        "test_files": relative,
                        "returncode": returncode,
                        "timed_out": timed_out,
                        "timeout_seconds": resolved_timeout,
                        "elapsed_seconds": time.perf_counter() - batch_started,
                        "stdout_tail": stdout.splitlines()[-8:],
                        "resumed": False,
                    }
                )
                shard_result["stdout_tail"] = batch_results[-1]["stdout_tail"]
                _write_report(report, payload=payload(complete=False))
                if returncode != 0:
                    shard_returncode = returncode
                    passed = False
                    print(stdout, end="" if stdout.endswith("\n") else "\n")
                    break
            shard_result["returncode"] = shard_returncode
            if shard_returncode != 0:
                break
    final_payload = payload(complete=True)
    print(json.dumps(final_payload, ensure_ascii=False))
    _write_report(report, payload=final_payload)
    return 0 if passed else 1


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", default=".")
    parser.add_argument("--shards", type=int, default=3)
    parser.add_argument("--report")
    parser.add_argument("--suite", choices=TEST_SUITES, default="core")
    parser.add_argument("--files-per-process", type=int, default=12)
    parser.add_argument(
        "--batch-timeout-seconds",
        type=float,
        help="hard deadline per isolated pytest batch (suite-specific default when omitted)",
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        help="reuse passed batches from a compatible incremental report",
    )
    args = parser.parse_args()
    raise SystemExit(
        run(
            Path(args.project),
            args.shards,
            Path(args.report) if args.report else None,
            suite=args.suite,
            files_per_process=args.files_per_process,
            batch_timeout_seconds=args.batch_timeout_seconds,
            resume=args.resume,
        )
    )


if __name__ == "__main__":
    main()
