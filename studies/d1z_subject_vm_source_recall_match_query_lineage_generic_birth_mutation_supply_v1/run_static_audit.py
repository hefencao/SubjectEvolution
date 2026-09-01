"""Single-use zero-Simulation execution for the frozen query-lineage birth-mutation supply target."""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import tempfile
from pathlib import Path

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
TARGET = STUDY / "target.json"


def _load_contract():
    path = STUDY / "contract.py"
    spec = importlib.util.spec_from_file_location(
        "source_recall_query_lineage_birth_mutation_supply_contract_v1", path
    )
    if spec is None or spec.loader is None:
        raise RuntimeError("could not load frozen study contract")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _atomic_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_name, path)
    finally:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=Path, default=TARGET)
    args = parser.parse_args()

    contract = _load_contract()
    target = args.target.resolve()
    verification = contract.verify_target(project=PROJECT, target=target)
    data = json.loads(target.read_text(encoding="utf-8"))
    result_root = Path(data["execution_contract"]["single_use_result_root"])
    if result_root.exists():
        raise RuntimeError(f"single-use result root already exists: {result_root}")

    p1 = contract.audit_panel("P1")
    p2 = contract.audit_panel("P2")
    unsigned = {
        "schema": contract.RESULT_SCHEMA,
        "study_id": contract.STUDY_ID,
        "target_identity": verification["target_sha256"],
        "target_file_sha256": contract.file_sha256(target),
        "source_identity_count": verification["source_count"],
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fixed_parent_structures": contract.TOTAL_PARENT_STRUCTURES,
        "fixed_child_births": contract.TOTAL_CHILD_BIRTHS,
        "panels": {"P1": p1, "P2": p2},
        "no_pool_widening": True,
        "no_result_conditioned_child_extension": True,
        "selection_qualification": False,
        "V7_authorized": False,
        "correlated_motif_mutation_admitted": False,
        "trace_projection_mutation_admitted": False,
        "claim_boundary": data["claim_boundary"],
    }
    result = {**unsigned, "canonical_sha256": contract.canonical_sha256(unsigned)}
    _atomic_json(result_root / "result.json", result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
