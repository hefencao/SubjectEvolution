from __future__ import annotations

import argparse
import json

from studies.knowledge_first_newborn_energy_reserve_time_profile_panel_v1.contract import (
    MAX_WORKERS,
    PANEL_SEEDS,
    RESULT_ROOT,
    TARGET_PATH,
    verify_target,
)
from studies.knowledge_first_newborn_energy_reserve_time_profile_panel_v1.run_panel import run_sources


def run_panel(*, max_workers: int):
    verification = verify_target(TARGET_PATH, require_result_root_absent=True)
    target = json.loads(TARGET_PATH.read_text())
    jobs = [
        (int(seed), panel)
        for panel, seeds in PANEL_SEEDS.items()
        for seed in seeds
    ]
    result = run_sources(
        jobs=jobs,
        result_root=RESULT_ROOT,
        max_workers=max_workers,
        target_sha256=target["canonical_sha256"],
    )
    result["target_verification"] = verification
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--validate-only", action="store_true")
    group.add_argument("--run-panel", action="store_true")
    parser.add_argument("--max-workers", type=int, default=MAX_WORKERS)
    args = parser.parse_args()
    if not 1 <= args.max_workers <= MAX_WORKERS:
        raise SystemExit(f"--max-workers must be within1..{MAX_WORKERS}")
    if args.validate_only:
        print(json.dumps(verify_target(TARGET_PATH), ensure_ascii=False, sort_keys=True))
        return
    print(json.dumps(run_panel(max_workers=args.max_workers), ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
