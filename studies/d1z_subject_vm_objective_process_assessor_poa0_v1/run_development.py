from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import importlib.util
import json
from pathlib import Path
import sys

from se.experiments.subject_vm_short_paired_study import _write_json

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("pred_oa0_development_contract", HERE / "contract.py")
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("cannot load PRED-OA0 contract")
contract = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = contract
SPEC.loader.exec_module(contract)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", default=".")
    parser.add_argument("--target", required=True)
    parser.add_argument("--output-root", required=True)
    parser.add_argument("--max-workers", type=int, required=True)
    args = parser.parse_args()

    project = Path(args.project).resolve()
    target = Path(args.target)
    target = target if target.is_absolute() else project / target
    output = Path(args.output_root)
    output = output if output.is_absolute() else project / output
    if output.exists():
        raise FileExistsError(f"PRED-OA0 requires a fresh empty output root: {output}")
    output.mkdir(parents=True, exist_ok=False)
    raw = output / "raw"
    raw.mkdir()
    verified = contract.verify_target(project=project, target=target)

    def one(seed: int) -> tuple[int, str]:
        record = contract.run_record(seed=seed, target_sha256=verified["target_sha256"])
        _write_json(raw / f"seed_{seed}.json", record)
        return seed, str(record["assessment"]["status"])

    with ThreadPoolExecutor(max_workers=max(1, int(args.max_workers))) as executor:
        results = list(executor.map(one, contract.DEVELOPMENT_SEEDS))
    report = contract.assemble_development(
        project=project,
        target=target,
        raw_root=raw,
        output=output / "development_report.json",
    )
    _write_json(
        output / "execution.json",
        {
            "schema": "se-subject-vm-pred-oa0-development-execution-v1",
            "stage": contract.STAGE,
            "target_sha256": verified["target_sha256"],
            "seeds": list(contract.DEVELOPMENT_SEEDS),
            "max_workers": max(1, int(args.max_workers)),
            "results": [{"seed": seed, "status": status} for seed, status in results],
        },
    )
    print(
        json.dumps(
            {
                "target_sha256": verified["target_sha256"],
                "all_supported": report["all_supported"],
                "report": str(output / "development_report.json"),
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
