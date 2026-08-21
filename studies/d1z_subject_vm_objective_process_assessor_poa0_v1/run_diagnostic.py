from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import importlib.util
from pathlib import Path
import sys

from se.experiments.subject_vm_short_paired_study import _write_json

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("pred_oa0_contract", HERE / "contract.py")
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("cannot load PRED-OA0 contract")
contract = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = contract
SPEC.loader.exec_module(contract)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    parser.add_argument("--max-workers", type=int, required=True)
    args = parser.parse_args()
    output = Path(args.output)
    if output.exists():
        raise FileExistsError(f"PRED-OA0 diagnostic output already exists: {output}")
    with ThreadPoolExecutor(max_workers=max(1, int(args.max_workers))) as executor:
        records = list(
            executor.map(
                lambda seed: contract.run_record(seed=int(seed)),
                contract.DIAGNOSTIC_SEEDS,
            )
        )
    _write_json(output, contract.assemble_diagnostic(records))


if __name__ == "__main__":
    main()
