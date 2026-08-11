#!/usr/bin/env python3
"""Run one declared pytest suite in deterministic isolated subprocesses."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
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


def run(
    project: Path,
    shards: int,
    report: Path | None,
    *,
    suite: str = "core",
    files_per_process: int = 12,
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
    shard_count = max(1, min(int(shards), len(files)))
    groups = [files[index::shard_count] for index in range(shard_count)]
    started = time.perf_counter()
    results: list[dict[str, object]] = []
    passed = True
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
            shard_returncode = 0
            for batch_index, batch in enumerate(batches, start=1):
                command = [sys.executable, "-m", "pytest", "-q", *map(str, batch)]
                log_path = log_dir / f"shard-{index + 1}-batch-{batch_index}.log"
                batch_started = time.perf_counter()
                with log_path.open("wb") as stream:
                    process = subprocess.Popen(
                        command,
                        cwd=project,
                        env=os.environ.copy(),
                        stdout=stream,
                        stderr=subprocess.STDOUT,
                    )
                    next_heartbeat = time.monotonic() + 30.0
                    while process.poll() is None:
                        time.sleep(0.25)
                        if time.monotonic() >= next_heartbeat:
                            names = ", ".join(str(path.relative_to(project)) for path in batch)
                            print(
                                f"pytest shard {index + 1}/{shard_count} "
                                f"batch {batch_index}/{len(batches)} still running: {names}",
                                flush=True,
                            )
                            next_heartbeat = time.monotonic() + 30.0
                    returncode = int(process.returncode)
                stdout = log_path.read_text(encoding="utf-8", errors="replace")
                relative = [str(path.relative_to(project)) for path in batch]
                print(
                    f"[{index + 1}/{shard_count} batch {batch_index}/{len(batches)}] "
                    f"{len(batch)} files: rc={returncode}",
                    flush=True,
                )
                batch_results.append(
                    {
                        "test_files": relative,
                        "returncode": returncode,
                        "elapsed_seconds": time.perf_counter() - batch_started,
                        "stdout_tail": stdout.splitlines()[-8:],
                    }
                )
                if returncode != 0:
                    shard_returncode = returncode
                    passed = False
                    print(stdout, end="" if stdout.endswith("\n") else "\n")
                    break
            results.append(
                {
                    "shard": index + 1,
                    "returncode": shard_returncode,
                    "test_file_count": len(group),
                    "test_files": [str(path.relative_to(project)) for path in group],
                    "batch_results": batch_results,
                    "stdout_tail": (
                        batch_results[-1]["stdout_tail"] if batch_results else []
                    ),
                }
            )
            if shard_returncode != 0:
                break
    payload = {
        "passed": passed,
        "schema": "deterministic-pytest-file-shards-v1",
        "execution_mode": "sequential-bounded-batch-subprocesses-v2",
        "files_per_process": int(files_per_process),
        "source_tree_sha256": source_tree_fingerprint(project),
        "python": sys.executable,
        "suite": suite,
        "suite_counts": suite_counts(discovered),
        "discovered_test_file_count": len(discovered),
        "shard_count": shard_count,
        "test_file_count": len(files),
        "elapsed_seconds": time.perf_counter() - started,
        "shards": results,
    }
    print(json.dumps(payload, ensure_ascii=False))
    if report is not None:
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if passed else 1


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", default=".")
    parser.add_argument("--shards", type=int, default=3)
    parser.add_argument("--report")
    parser.add_argument("--suite", choices=TEST_SUITES, default="core")
    parser.add_argument("--files-per-process", type=int, default=12)
    args = parser.parse_args()
    raise SystemExit(
        run(
            Path(args.project),
            args.shards,
            Path(args.report) if args.report else None,
            suite=args.suite,
            files_per_process=args.files_per_process,
        )
    )


if __name__ == "__main__":
    main()
