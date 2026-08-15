from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def _worker(project: Path, output_root: Path, source: int, evaluation: int, variant: int, mode: str, scratch: Path) -> None:
    sys.path.insert(0, str(project / "src"))
    from se.experiments import subject_vm_f1_local_thought_learning_capacity_sg48 as m
    from se.experiments.subject_vm_short_paired_study import _write_json

    p = m.Parameters(); p.validate()
    generated = m._generate_f1_variants(source_seed=source, runtime_dir=scratch / "variant_generation", p=p)
    selected = generated["variants"][variant]
    record = m._run_variant_world(
        variant=selected,
        source_seed=source,
        evaluation_seed=evaluation,
        mode=mode,
        output_root=scratch / "world",
        p=p,
    )
    key = f"{source}__v{variant}__{mode}"
    _write_json(output_root / "records" / f"{key}.json", record)


def _assemble(project: Path, output_root: Path) -> None:
    sys.path.insert(0, str(project / "src"))
    from se.experiments import subject_vm_f1_local_thought_learning_capacity_sg48 as m

    def load_record(*, variant, source_seed, evaluation_seed, mode, output_root: Path, p):
        key = f"{source_seed}__v{int(variant['variant'])}__{mode}"
        path = final_root / "records" / f"{key}.json"
        if not path.is_file():
            raise RuntimeError(f"SG-48 missing completed record during assembly: {key}")
        record = json.loads(path.read_text(encoding="utf-8"))
        expected = (int(source_seed), int(evaluation_seed), int(variant["variant"]), mode, variant["structure_sha256"])
        actual = (
            int(record["source_seed"]), int(record["evaluation_seed"]), int(record["variant"]),
            record["thought_mode"], record["structure_sha256"],
        )
        if actual != expected:
            raise RuntimeError(f"SG-48 record identity mismatch: {key}")
        return record

    final_root = output_root
    original = m._run_variant_world
    m._run_variant_world = load_record
    try:
        report = m.run_development(output_root=output_root, p=m.Parameters())
    finally:
        m._run_variant_world = original
    if int(report["record_count"]) != 16:
        raise RuntimeError("SG-48 assembler did not consume exactly 16 records")


def main() -> None:
    parser = argparse.ArgumentParser(description="SG-48 fresh-process common-garden development operator")
    parser.add_argument("--project", type=Path, default=Path("."))
    parser.add_argument("--output-root", type=Path, required=True)
    parser.add_argument("--max-workers", type=int, required=True)
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--source", type=int, help=argparse.SUPPRESS)
    parser.add_argument("--evaluation", type=int, help=argparse.SUPPRESS)
    parser.add_argument("--variant", type=int, help=argparse.SUPPRESS)
    parser.add_argument("--mode", help=argparse.SUPPRESS)
    parser.add_argument("--scratch", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()

    project = args.project.resolve(); output = args.output_root.resolve()
    if args.worker:
        if None in (args.source, args.evaluation, args.variant, args.mode, args.scratch):
            raise ValueError("SG-48 worker arguments incomplete")
        _worker(project, output, int(args.source), int(args.evaluation), int(args.variant), str(args.mode), args.scratch)
        return

    if args.max_workers <= 0:
        raise ValueError("--max-workers must be positive")
    # Direct full rerun only: the operator never resumes a partial evidence directory.
    if output.exists() and any(output.iterdir()):
        raise RuntimeError("SG-48 output-root must be empty; remove it and run the full 16-world panel fresh")
    (output / "records").mkdir(parents=True, exist_ok=True)
    (output / "logs").mkdir(parents=True, exist_ok=True)

    tasks = [
        (source, evaluation, variant, mode)
        for source, evaluation in ((48001, 48101), (48002, 48102))
        for variant in range(4)
        for mode in ("identity", "zero-content-control")
    ]
    active: list[tuple[str, subprocess.Popen, object, Path]] = []
    cursor = 0
    env = dict(os.environ)
    env["PYTHONPATH"] = str(project / "src") + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    script = Path(__file__).resolve()

    while cursor < len(tasks) or active:
        while cursor < len(tasks) and len(active) < args.max_workers:
            source, evaluation, variant, mode = tasks[cursor]; cursor += 1
            key = f"{source}__v{variant}__{mode}"
            scratch = Path(tempfile.mkdtemp(prefix=f"sg48_{source}_v{variant}_"))
            log = (output / "logs" / f"{key}.stderr.log").open("w", encoding="utf-8")
            cmd = [
                sys.executable, str(script), "--worker", "--project", str(project), "--output-root", str(output),
                "--max-workers", "1", "--source", str(source), "--evaluation", str(evaluation),
                "--variant", str(variant), "--mode", mode, "--scratch", str(scratch),
            ]
            proc = subprocess.Popen(cmd, cwd=project, env=env, stdout=subprocess.DEVNULL, stderr=log, text=True)
            active.append((key, proc, log, scratch))
        remaining = []
        for key, proc, log, scratch in active:
            rc = proc.poll()
            if rc is None:
                remaining.append((key, proc, log, scratch)); continue
            log.close()
            shutil.rmtree(scratch, ignore_errors=True)
            if rc != 0:
                error_path = output / "logs" / f"{key}.stderr.log"
                tail = error_path.read_text(encoding="utf-8", errors="replace")[-4000:]
                raise RuntimeError(f"SG-48 worker failed {key}: {tail}")
        active = remaining
        if active:
            time.sleep(0.05)

    completed = list((output / "records").glob("*.json"))
    if len(completed) != 16:
        raise RuntimeError(f"SG-48 expected 16 completed records, found {len(completed)}")
    _assemble(project, output)


if __name__ == "__main__":
    main()
