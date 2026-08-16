#!/usr/bin/env python3
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def main() -> None:
    parser = argparse.ArgumentParser(description="SG-50 fresh-process formal operator")
    parser.add_argument("--project", type=Path, default=Path("."))
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, required=True)
    parser.add_argument("--max-workers", type=int, default=1)
    args = parser.parse_args()
    project = args.project.resolve()
    target = args.target if args.target.is_absolute() else project / args.target
    output = args.output_root.resolve()
    if output.exists() and any(output.iterdir()):
        raise SystemExit(f"SG-50 formal output root must be empty; partial evidence is never resumed: {output}")
    output.mkdir(parents=True, exist_ok=True)
    (output / "records").mkdir()
    (output / "logs").mkdir()
    payload = json.loads(target.read_text(encoding="utf-8"))
    jobs: list[tuple[str, list[str]]] = []
    for source in payload["sources"]:
        sid = int(source["source_seed"]); trait = int(source["trait_seed"]); eco = int(source["ecology_seed"])
        for variant in range(8):
            for mode in ("identity", "zero-content-control"):
                key = f"{sid}__trait__v{variant}__{mode}"
                jobs.append((key, ["run-trait", "--source-seed", str(sid), "--trait-seed", str(trait), "--variant", str(variant), "--thought-mode", mode]))
        for mode in ("identity", "zero-content-control"):
            key = f"{sid}__ecology__{mode}"
            jobs.append((key, ["run-ecology", "--source-seed", str(sid), "--ecology-seed", str(eco), "--thought-mode", mode]))

    env = os.environ.copy()
    env["PYTHONPATH"] = str(project / "src") + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")

    def run_one(item: tuple[str, list[str]]) -> str:
        key, tail = item
        scratch = Path(tempfile.mkdtemp(prefix=f"sg50_formal_{key}__"))
        log = output / "logs" / f"{key}.stderr.log"
        record = output / "records" / f"{key}.json"
        cmd = [sys.executable, "-m", "se.experiments.subject_vm_f1_local_functional_mechanism_supply_formal_sg50", *tail, "--runtime-root", str(scratch), "--output", str(record)]
        try:
            with log.open("wb") as err:
                subprocess.run(cmd, cwd=project, env=env, stdout=subprocess.DEVNULL, stderr=err, check=True)
        finally:
            shutil.rmtree(scratch, ignore_errors=True)
        return key

    workers = max(1, int(args.max_workers))
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(run_one, job) for job in jobs]
        for future in concurrent.futures.as_completed(futures):
            future.result()
    if len(list((output / "records").glob("*.json"))) != 144:
        raise SystemExit("SG-50 formal did not produce exactly 144 records")
    cmd = [sys.executable, "-m", "se.experiments.subject_vm_f1_local_functional_mechanism_supply_formal_sg50", "assemble", "--project", str(project), "--target", str(target), "--record-dir", str(output / "records"), "--output-root", str(output)]
    subprocess.run(cmd, cwd=project, env=env, check=True)


if __name__ == "__main__":
    main()
