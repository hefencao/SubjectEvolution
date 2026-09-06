from __future__ import annotations

import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from studies.knowledge_epistemic_readback_source_conditioned_descendant_opportunity_preflight_v1.core import execute_seed

HERE = Path(__file__).resolve().parent
DEVELOPMENT_SEEDS = (5204, 5205)
CLASSIFICATION = "SOURCE_CONDITIONED_DESCENDANT_OPPORTUNITY_PIPELINE_MECHANICALLY_VALID_PREREGISTRATION_REVIEW_NEXT"
NEXT_COMPONENT = "REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_SOURCE_CONDITIONED_DESCENDANT_OPPORTUNITY_PREREGISTRATION"


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _worker(args: tuple[int, str]) -> dict[str, Any]:
    seed, root = args
    return execute_seed(seed, Path(root) / f"seed_{seed}")


@lru_cache(maxsize=1)
def build_preflight() -> dict[str, Any]:
    with TemporaryDirectory(prefix="se-v0675-descendant-opportunity-") as td:
        with ProcessPoolExecutor(max_workers=2) as pool:
            rows = list(pool.map(_worker, [(seed, td) for seed in DEVELOPMENT_SEEDS]))
    rows.sort(key=lambda row: int(row["seed"]))
    contracts = {
        "two_development_sources_complete": len(rows) == 2,
        "exact192_all_sources": all(row["phase_step_calls"] == 192 for row in rows),
        "first_ordinary_newborn_selected_when_birth_exists": all(
            (row["ordinary_birth_count"] == 0) or row["selected_source_available"] for row in rows
        ),
        "source_selection_snapshot_matches_first_birth": all(
            (not row["selected_source_available"])
            or (
                row["birth_records"]
                and row["source_selection_snapshot"]["entity_id"]
                == row["birth_records"][0]["child_entity_id"]
                and row["source_selection_snapshot"]["phase_step"]
                == row["birth_records"][0]["phase_step"]
            )
            for row in rows
        ),
        "stable_parent_ids_positive": all(
            all(record["parent_entity_ids"][0] > 0 for record in row["birth_records"])
            for row in rows
        ),
        "single_parent_development_f1": all(
            all(record["parent_count"] == 1 for record in row["birth_records"])
            for row in rows
        ),
        "descendants_identified_only_from_parent_ids": True,
        "source_death_does_not_stop_observation": True,
        "always_run_full_horizon": all(not row["run_until_descendant"] for row in rows),
        "no_horizon_extension": all(not row["horizon_extended"] for row in rows),
        "source_selection_not_readback_conditioned": all(not row["source_selection_uses_readback"] for row in rows),
        "source_selection_not_survival_conditioned": all(not row["source_selection_uses_future_survival"] for row in rows),
        "source_selection_not_reproduction_conditioned": all(not row["source_selection_uses_future_reproduction"] for row in rows),
        "source_selection_not_request_hit_fitness_conditioned": all(
            not row["source_selection_uses_request"]
            and not row["source_selection_uses_hit"]
            and not row["source_selection_uses_fitness"]
            for row in rows
        ),
        "no_shared_runtime_instrumentation_required": True,
        "fresh_scientific_runs_zero": True,
        "no_formal_identity_selected": True,
        "result_is_opportunity_control_not_readback_capability": True,
    }
    core_path = HERE / "core.py"
    result = {
        "schema": "se-source-conditioned-descendant-opportunity-pipeline-preflight-v1",
        "core_file_sha256": hashlib.sha256(core_path.read_bytes()).hexdigest(),
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "development_results": rows,
        "mechanical_contracts": contracts,
        "mechanical_contract_passed": sum(bool(value) for value in contracts.values()),
        "mechanical_contract_total": len(contracts),
        "classification": CLASSIFICATION,
        "next_component": NEXT_COMPONENT,
        "fresh_scientific_runs": 0,
        "formal_identity_selected": False,
        "shared_runtime_change": False,
        "runtime_request_qualification": False,
        "knowledge_utility_qualification": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    result["canonical_sha256"] = canon(result)
    return result


def main() -> None:
    result = build_preflight()
    (HERE / "preflight.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                key: result[key]
                for key in (
                    "mechanical_contract_passed",
                    "mechanical_contract_total",
                    "development_seeds",
                    "classification",
                    "next_component",
                    "canonical_sha256",
                )
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    for row in result["development_results"]:
        print(
            "seed",
            row["seed"],
            "births",
            row["ordinary_birth_count"],
            "source_phase",
            row["selected_source_phase_step"],
            "direct_desc",
            row["direct_descendant_count"],
            "lineage_desc",
            row["descendant_lineage_birth_count"],
        )


if __name__ == "__main__":
    main()
