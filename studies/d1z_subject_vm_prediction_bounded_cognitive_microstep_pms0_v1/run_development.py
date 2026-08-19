from __future__ import annotations

import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from se.experiments import subject_vm_prediction_bounded_cognitive_microstep as exp


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--project', type=Path, default=Path('.'))
    parser.add_argument('--target', type=Path, required=True)
    parser.add_argument('--output-root', type=Path, required=True)
    parser.add_argument('--max-workers', type=int, required=True)
    parser.add_argument('--overwrite', action='store_true')
    args = parser.parse_args()
    verification = exp.verify_target(project=args.project, target=args.target)
    raw = args.output_root / 'raw'
    raw.mkdir(parents=True, exist_ok=True)

    def run(seed: int) -> int:
        output = raw / f'seed_{seed}.json'
        if output.exists() and not args.overwrite:
            return seed
        record = exp.run_record(
            project=args.project,
            seed=seed,
            target_sha256=verification['target_sha256'],
            output_root=args.output_root,
        )
        output.write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n')
        return seed

    with ThreadPoolExecutor(max_workers=max(1, args.max_workers)) as pool:
        list(pool.map(run, exp.DEVELOPMENT_SEEDS))
    report = exp.assemble(
        project=args.project,
        target=args.target,
        raw_root=raw,
        output=args.output_root / 'development_report.json',
    )
    print(json.dumps(report, ensure_ascii=False))


if __name__ == '__main__':
    main()
