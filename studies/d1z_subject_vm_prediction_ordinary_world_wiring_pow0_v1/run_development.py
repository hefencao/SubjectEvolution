from __future__ import annotations

import argparse
import json
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from se.experiments import subject_vm_prediction_ordinary_world_wiring_pow0 as exp
from se.experiments.subject_vm_short_paired_study import _write_json


def _worker(job: tuple[str, int, str, str]) -> dict:
    project_s, seed, target_sha256, output_s = job
    return exp.run_record(
        project=Path(project_s),
        seed=int(seed),
        target_sha256=target_sha256,
        output_root=Path(output_s) / "runtime",
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=Path, default=Path("."))
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, required=True)
    parser.add_argument("--max-workers", type=int, required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    project = args.project.resolve()
    target = args.target.resolve()
    output = args.output_root.resolve()
    verification = exp.verify_target(project=project, target=target)
    if not 1 <= args.max_workers <= len(exp.DEVELOPMENT_SEEDS):
        raise ValueError("PRED-OW0 --max-workers out of range")
    if output.exists() and args.overwrite:
        import shutil
        shutil.rmtree(output)
    raw = output / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    jobs = [
        (str(project), int(seed), verification["target_sha256"], str(output))
        for seed in exp.DEVELOPMENT_SEEDS
    ]
    if args.max_workers == 1:
        records = [_worker(job) for job in jobs]
    else:
        with ProcessPoolExecutor(
            max_workers=args.max_workers, mp_context=mp.get_context("spawn")
        ) as pool:
            records = list(pool.map(_worker, jobs))
    for record in records:
        _write_json(raw / f"seed_{record['seed']}.json", record)
    report = exp.assemble(
        project=project,
        target=target,
        raw_root=raw,
        output=output / "development_report.json",
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
