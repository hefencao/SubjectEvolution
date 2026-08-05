"""Assess T9 bounded hereditary recall-structure substrate smoke."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..experiments.subject_vm_thought_event_t9_evolvable_recall_structure import T9_STUDY_SCHEMA

T9_ASSESSMENT_SCHEMA = "se-subject-vm-thought-event-t9-evolvable-recall-structure-assessment-v1"


def assess(study_report: str | Path, *, output: str | Path, summary_output: str | Path | None = None) -> dict[str, Any]:
    path = Path(study_report).expanduser().resolve()
    report = json.loads(path.read_text(encoding="utf-8"))
    if report.get("schema") != T9_STUDY_SCHEMA:
        raise ValueError("unsupported T9 study schema")
    unsigned = dict(report)
    expected = unsigned.pop("study_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T9 study checksum mismatch")
    records = report["seed_records"]
    if len(records) < 3:
        raise ValueError("T9 assessment requires at least three seeds")

    exact_disabled = all(r["arms"]["disabled-neutral-control"]["exact_inheritance"] for r in records)
    exact_zero = all(r["arms"]["enabled-zero-mutation-control"]["exact_inheritance"] for r in records)
    mutation_changed = all(not r["arms"]["bounded-mutation"]["exact_inheritance"] for r in records)
    clone_checkpoint = all(
        arm["clone_exact"] and arm["checkpoint_exact"]
        for r in records for arm in r["arms"].values()
    )
    mutation_accounting = [r["arms"]["bounded-mutation"]["recall_accounting"] for r in records]
    mutation_counts = {
        "mutated_births": [int(a["mutated_births"]) for a in mutation_accounting],
        "port_mutations": [int(a["port_mutations"]) for a in mutation_accounting],
        "gate_mutations": [int(a["gate_mutations"]) for a in mutation_accounting],
        "routing_mutations": [int(a["routing_mutations"]) for a in mutation_accounting],
    }
    all_fields_mutated = all(min(values) > 0 for values in mutation_counts.values())
    gates = np.asarray([
        gate for r in records for gate in r["arms"]["bounded-mutation"]["child_gates"]
    ], dtype=np.float64)
    bounded = bool(np.all(np.isfinite(gates)) and np.all(gates >= -1.5) and np.all(gates <= 1.5))
    expression = [r["arms"]["bounded-mutation"]["expression"] for r in records]
    expressed = all(int(e["active_child_count"]) > 0 and int(e["expressed_child_count"]) > 0 and float(e["maximum_token_effect"]) > 1e-8 for e in expression)
    maintenance_costed = all(
        int(r["arms"]["enabled-zero-mutation-control"]["recall_accounting"]["counted_structure_maintenance_cost_units"]) > 0
        and int(r["arms"]["bounded-mutation"]["recall_accounting"]["counted_structure_maintenance_cost_units"]) > 0
        and int(r["arms"]["disabled-neutral-control"]["recall_accounting"]["counted_structure_maintenance_cost_units"]) == 0
        for r in records
    )
    neutralized = all(
        int(r["neutralization"]["neutralized_recall_paths"]) >= 2
        and int(r["neutralization"]["neutralized_edges"]) >= 1
        for r in records
    )
    no_rng = all(r["global_rng_consumed_by_mutation"] is False for r in records)
    diversity = len({r["arms"]["bounded-mutation"]["child_structure_sha256"] for r in records}) > 1
    disabled_same = all(
        r["arms"]["disabled-neutral-control"]["child_structure_sha256"]
        == r["arms"]["enabled-zero-mutation-control"]["child_structure_sha256"]
        for r in records
    )

    passed = bool(
        exact_disabled and exact_zero and mutation_changed and clone_checkpoint
        and all_fields_mutated and bounded and expressed and maintenance_costed
        and neutralized and no_rng and diversity and disabled_same
    )
    status = (
        "qualified-bounded-heritable-neutralizable-recall-structure-substrate"
        if passed else "t9-evolvable-recall-structure-contract-failed"
    )
    result: dict[str, Any] = {
        "schema": T9_ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "study_report": path.name,
        "study_sha256": expected,
        "seed_count": len(records),
        "seeds": [int(r["seed"]) for r in records],
        "status": status,
        "passed": passed,
        "mechanism_contract": {
            "disabled_structure_evolution_exact_inheritance": exact_disabled,
            "enabled_zero_mutation_exact_inheritance": exact_zero,
            "bounded_mutation_changes_structure": mutation_changed,
            "port_gate_routing_all_mutate": all_fields_mutated,
            "gate_bounds_preserved": bounded,
            "mutated_structure_is_expressed_by_activation": expressed,
            "clone_and_checkpoint_exact": clone_checkpoint,
            "invalid_structure_deterministically_neutralized": neutralized,
            "structure_maintenance_costed": maintenance_costed,
            "simulation_random_stream_consumed": not no_rng,
            "cross_seed_structure_diversity": diversity,
            "maximum_simultaneous_recall_paths": 1,
            "multi_head_enabled": False,
            "retention_policy_change": False,
        },
        "mutation_counts": mutation_counts,
        "qualification": {
            "mechanism_and_neutrality_smoke_authorized": passed,
            "selection_discovered_useful_recall_claim_authorized": False,
            "thought_chain_emergence_claim_authorized": False,
            "multi_head_authorized": False,
            "retention_promotion_authorized": False,
            "language_authorized": False,
            "next_stage": "T10 source-health and hereditary-variation audit before any selection claim",
        },
        "forbidden_claims": [
            "evolution selected a useful chain of thought",
            "mutation frequency is cognitive value",
            "recall structure is semantic memory",
            "multi-head or retention is now authorized",
        ],
    }
    result["assessment_sha256"] = _canonical_sha256(result)
    _write_json(Path(output), result)
    if summary_output is not None:
        Path(summary_output).write_text(
            "# ThoughtEvent T9 可演化 recall 结构底物\n\n"
            f"状态：`{status}`\n\n"
            "T9 只证明 recall port、gate 与单条 routing 可以在出生时有界 mutation、继承、clone、checkpoint、表达并确定性中和；"
            "没有证明演化选择了有用思维链。\n",
            encoding="utf-8",
        )
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study_report")
    parser.add_argument("--output", required=True)
    parser.add_argument("--summary-output")
    args = parser.parse_args()
    result = assess(args.study_report, output=args.output, summary_output=args.summary_output)
    print(json.dumps({"passed": result["passed"], "status": result["status"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
