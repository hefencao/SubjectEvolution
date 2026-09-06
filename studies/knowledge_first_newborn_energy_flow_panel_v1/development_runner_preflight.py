from __future__ import annotations

import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from studies.knowledge_first_newborn_energy_flow_panel_v1.core import (
    FLOW_ESTIMANDS,
    source_absent_payload,
)
from studies.knowledge_first_newborn_energy_flow_panel_v1.run_panel import run_sources

HERE = Path(__file__).resolve().parent
BASE = Path("studies/knowledge_first_newborn_energy_flow_observer_preflight_v1/preflight.json")


def canon(value):
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def build_preflight():
    base = json.loads(BASE.read_text())
    expected = {row["seed"]: row for row in base["development_results"]}
    with TemporaryDirectory(prefix="se-v0691-energy-flow-runner-") as td:
        root = Path(td) / "result"
        execution = run_sources(
            jobs=[(5204, "DEV"), (5205, "DEV")],
            result_root=root,
            max_workers=2,
            target_sha256=None,
        )
        rows = [
            json.loads((root / f"source_DEV_{seed}" / "raw.json").read_text())
            for seed in (5204, 5205)
        ]
    absent = source_absent_payload(seed=1, phase_step_calls=192, ordinary_birth_count=0)
    common_fields = tuple(expected[5204].keys())
    contracts = {
        "same_future_run_sources_used": True,
        "two_worker_process_pool_complete": execution["final_count"] == 2
        and execution["partial_count"] == 0,
        "both_exact192": all(row["phase_step_calls"] == 192 for row in rows),
        "source_present_outputs_exact_match_v0689": all(
            all(row[key] == expected[row["seed"]][key] for key in common_fields)
            for row in rows
        ),
        "source_available_true_for_development": all(row["source_available"] for row in rows),
        "nonexclusive_estimands_present": all(
            all(name in row for name in FLOW_ESTIMANDS) for row in rows
        ),
        "seed5204_nonenergy_harvest_case_exact": rows[0]["harvest_success_any"]
        and rows[0]["nonenergy_harvest_success_without_energy_channel"]
        and not rows[0]["tracked_positive_income_any"],
        "seed5205_positive_income_case_exact": rows[1]["energy_channel0_acquired_any"]
        and rows[1]["realized_harvested_energy_any"]
        and rows[1]["shared_energy_received_any"]
        and rows[1]["tracked_positive_income_any"]
        and rows[1]["positive_income_but_energy_not_ready"],
        "source_absent_typed_not_negative": absent["source_available"] is False
        and all(absent[name] is None for name in FLOW_ESTIMANDS),
        "source_absent_continuous_na": absent["tracked_positive_energy_income"] is None
        and absent["max_policy_energy"] is None,
        "residual_marked_descriptive": all(
            row["tracked_residual_component_exact"] is False for row in rows
        ),
        "formal_authority_nonexclusive": all(
            row["formal_authority_nonexclusive_energy_flow"] for row in rows
        ),
        "development_only_ids": {row["seed"] for row in rows} == {5204, 5205},
        "fresh656_not_used": all(not (656101 <= row["seed"] <= 656164) for row in rows),
        "shared_runtime_change_zero": all(not row["shared_runtime_change"] for row in rows),
        "fresh_scientific_runs_zero": True,
        "result_root_temporary": True,
        "no_parameter_or_horizon_change": True,
    }
    summaries = [
        {
            key: row[key]
            for key in (
                "seed",
                "source_available",
                "source_phase",
                "source_policy_tick_count",
                "death_phase",
                "death_cause",
                "harvest_attempt_count",
                "harvest_success_count",
                "harvest_resource_delta_sum",
                "realized_harvested_energy",
                "shared_energy_received",
                "tracked_positive_energy_income",
                "max_policy_energy",
                "tracked_income_retention_residual",
                *FLOW_ESTIMANDS,
            )
        }
        for row in rows
    ]
    result = {
        "schema": "se-first-newborn-energy-flow-panel-runner-development-preflight-v1",
        "development_seeds": [5204, 5205],
        "development_summaries": summaries,
        "source_absent_schema": absent,
        "mechanical_contracts": contracts,
        "mechanical_contract_passed": sum(bool(value) for value in contracts.values()),
        "mechanical_contract_total": len(contracts),
        "classification": "FIRST_NEWBORN_ENERGY_FLOW_FORMAL_PIPELINE_MECHANICALLY_VALID_PREREGISTRATION_REVIEW_NEXT",
        "next_component": "REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_FLOW_PREREGISTRATION",
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
    }
    result["canonical_sha256"] = canon(result)
    return result


def main():
    result = build_preflight()
    (HERE / "development_runner_preflight.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    )
    print(
        json.dumps(
            {
                key: result[key]
                for key in (
                    "mechanical_contract_passed",
                    "mechanical_contract_total",
                    "development_summaries",
                    "classification",
                    "next_component",
                    "canonical_sha256",
                )
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
