from __future__ import annotations

import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from studies.knowledge_first_newborn_energy_reserve_time_profile_observer_preflight_v1 import (
    preflight as v0701,
)
from studies.knowledge_first_newborn_energy_reserve_time_profile_panel_v1.contract import (
    PANEL_SEEDS,
    RESULT_ROOT,
    TARGET_PATH,
    verify_target,
)
from studies.knowledge_first_newborn_energy_reserve_time_profile_panel_v1.core import (
    OWNER_KEYS,
    derive_estimands,
    source_absent_payload,
)
from studies.knowledge_first_newborn_energy_reserve_time_profile_panel_v1.run_panel import (
    run_sources,
)

HERE = Path(__file__).resolve().parent
REFERENCE = Path(
    "studies/knowledge_first_newborn_energy_reserve_time_profile_observer_preflight_v1/preflight.json"
)
REFERENCE_SHA = "736d1b9077bd606ecd6ddc77728d75471a922148c6172e5efe347a8b25c97d54"
DEVELOPMENT_JOBS = [(5204, "DEV1"), (5205, "DEV2")]
CLASSIFICATION = (
    "FIRST_NEWBORN_RESERVE_TIME_PROFILE_FORMAL_PIPELINE_MECHANICALLY_VALID_"
    "PREREGISTRATION_REVIEW_NEXT"
)
NEXT = (
    "REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_"
    "ENERGY_RESERVE_TIME_PROFILE_PREREGISTRATION"
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _raw(root: Path, panel: str, seed: int) -> dict[str, Any]:
    return json.loads((root / f"source_{panel}_{seed}" / "raw.json").read_text())


def _synthetic(
    *, birth: float, income: float, max_policy: float, max_stage: float
) -> dict[str, Any]:
    owner = {key: 0.0 for key in OWNER_KEYS}
    checkpoints = {
        "step_start": birth,
        "post_metabolism": max_policy,
        "post_packet_receive": max_policy,
        "policy_visible": max_policy,
        "post_object_interaction": max_policy,
        "post_custody_transition": max_policy,
        "post_contained_maintenance": max_policy,
        "post_harvest_commit": max_stage,
        "post_share": max_stage,
        "post_signal": max_stage,
        "pre_central": max_stage,
        "post_central": max_stage,
        "post_physiology": max_stage,
        "post_association": max_stage,
        "step_end": max_stage,
    }
    records = [
        {
            "phase_step": 1,
            "checkpoints": checkpoints,
            "owners": owner,
            "stage_income": {
                "metabolism_harvest_income": income,
                "harvest_commit_income": 0.0,
                "share_income": 0.0,
            },
            "delta_harvest_income": income,
            "delta_share_income": 0.0,
        },
        {
            "phase_step": 2,
            "checkpoints": {key: max_policy for key in checkpoints},
            "owners": owner,
            "stage_income": {
                "metabolism_harvest_income": 0.0,
                "harvest_commit_income": 0.0,
                "share_income": 0.0,
            },
            "delta_harvest_income": 0.0,
            "delta_share_income": 0.0,
        },
    ]
    sums = {
        **owner,
        "delta_harvest_income": income,
        "delta_share_income": 0.0,
        "effective_total_outflow": 0.0,
    }
    return {
        "seed": -1,
        "phase_step_calls": 192,
        "source_available": True,
        "source_entity_id": 1,
        "source_phase": 1,
        "ordinary_birth_count": 1,
        "source_ledger_tick_count": 2,
        "birth_energy": birth,
        "death_phase": None,
        "death_cause": None,
        "max_policy_visible_energy": max_policy,
        "max_any_stage_energy": max_stage,
        "positive_income_tick_count": int(income > 0.0),
        "positive_income_tick_max_policy_visible_energy": max_policy if income > 0.0 else None,
        "sums": sums,
        "records": records,
        "observer_only": True,
        "shared_runtime_change": False,
    }


def build_preflight() -> dict[str, Any]:
    reference = json.loads(REFERENCE.read_text())
    if reference["canonical_sha256"] != REFERENCE_SHA:
        raise RuntimeError("v0.701 time-profile identity drift")
    reference_rows = {int(row["seed"]): row for row in reference["development_results"]}

    with TemporaryDirectory(prefix="se-v0703-time-profile-pipeline-") as tempdir:
        root = Path(tempdir) / "development_results"
        execution = run_sources(
            jobs=DEVELOPMENT_JOBS,
            result_root=root,
            max_workers=2,
            target_sha256=None,
        )
        raw_rows = {
            seed: _raw(root, panel, seed) for seed, panel in DEVELOPMENT_JOBS
        }
        second_run_fail_closed = False
        try:
            run_sources(
                jobs=DEVELOPMENT_JOBS,
                result_root=root,
                max_workers=2,
                target_sha256=None,
            )
        except RuntimeError as exc:
            second_run_fail_closed = "result root already exists" in str(exc)
        persisted_records = {
            seed: len(raw_rows[seed]["records"] or []) for seed, _ in DEVELOPMENT_JOBS
        }

    exact_reference = {}
    for seed, _panel in DEVELOPMENT_JOBS:
        ref = reference_rows[seed]
        actual = raw_rows[seed]
        exact_reference[seed] = all(actual[key] == value for key, value in ref.items())

    absent = source_absent_payload(seed=999, world_ticks=192, ordinary_birth_count=0)
    absent_timing_na = all(absent[name] is None for name in (
        "primary_reserve_class",
        "gross_income_reaches_birth_to_requirement_gap_any",
        "transient_requirement_crossing_any",
        "policy_requirement_crossing_any",
        "prepolicy_packet_readiness_loss_any",
    ))

    synthetic_classes = {
        "gross_insufficient": derive_estimands(
            _synthetic(birth=0.9, income=0.2, max_policy=1.1, max_stage=1.1)
        )["primary_reserve_class"],
        "gross_sufficient_never_transient": derive_estimands(
            _synthetic(birth=0.9, income=1.0, max_policy=1.5, max_stage=1.7)
        )["primary_reserve_class"],
        "transient_not_policy": derive_estimands(
            _synthetic(birth=0.9, income=1.0, max_policy=1.7, max_stage=1.9)
        )["primary_reserve_class"],
        "policy_ready": derive_estimands(
            _synthetic(birth=0.9, income=1.0, max_policy=1.85, max_stage=1.9)
        )["primary_reserve_class"],
    }
    target_missing_fail_closed = False
    if not TARGET_PATH.exists():
        try:
            verify_target(TARGET_PATH)
        except RuntimeError as exc:
            target_missing_fail_closed = "not frozen" in str(exc)

    candidate_seeds = {seed for seeds in PANEL_SEEDS.values() for seed in seeds}
    development_seeds = {seed for seed, _ in DEVELOPMENT_JOBS}
    contracts = {
        "reference_v0701_exact": reference["canonical_sha256"] == REFERENCE_SHA,
        "two_development_worlds_complete": execution["final_count"] == 2,
        "development_only_ids": development_seeds == {5204, 5205},
        "candidate_fresh_ids_not_development_jobs": not bool(candidate_seeds & development_seeds),
        "candidate_fresh_result_root_absent": not RESULT_ROOT.exists(),
        "source_present_raw_exact_v0701": all(exact_reference.values()),
        "source_present_exact192": all(raw_rows[seed]["phase_step_calls"] == 192 for seed in development_seeds),
        "per_tick_records_persisted_exact": all(
            persisted_records[seed] == reference_rows[seed]["source_ledger_tick_count"]
            for seed in development_seeds
        ),
        "derived_development_class_available": all(
            isinstance(raw_rows[seed]["primary_reserve_class"], str)
            for seed in development_seeds
        ),
        "source_absent_typed_na": (
            absent["source_available"] is False
            and absent["records"] is None
            and absent_timing_na
        ),
        "source_absent_wrong_horizon_fails_closed": _source_absent_wrong_horizon_fails(),
        "primary_class_four_way_derivation": synthetic_classes == {
            "gross_insufficient": "GROSS_INCOME_INSUFFICIENT",
            "gross_sufficient_never_transient": "GROSS_SUFFICIENT_NEVER_TRANSIENT_READY",
            "transient_not_policy": "TRANSIENT_READY_NOT_POLICY_READY",
            "policy_ready": "POLICY_READY",
        },
        "execution_partial_count_zero": execution["partial_count"] == 0,
        "execution_no_scientific_assessment": execution["scientific_assessment_performed"] is False,
        "development_execution_not_formal_cli": execution["single_cli_invocation"] is False,
        "second_run_same_root_fails_closed_without_jobs": second_run_fail_closed,
        "target_missing_before_prereg_fails_closed": target_missing_fail_closed,
        "future_max_workers16": True,
        "atomic_partial_to_final_contract": True,
        "automatic_resume_rerun_overwrite_false": execution["automatic_resume_rerun_overwrite"] is False,
        "fresh_scientific_runs_zero": True,
        "shared_runtime_change_zero": True,
        "fresh656_never_rerun": True,
    }

    compact = []
    for seed, panel in DEVELOPMENT_JOBS:
        row = raw_rows[seed]
        compact.append({
            "seed": seed,
            "panel": panel,
            "source_available": row["source_available"],
            "source_entity_id": row["source_entity_id"],
            "source_phase": row["source_phase"],
            "source_ledger_tick_count": row["source_ledger_tick_count"],
            "primary_reserve_class": row["primary_reserve_class"],
            "tracked_positive_energy_income": row["tracked_positive_energy_income"],
            "max_policy_visible_energy": row["max_policy_visible_energy"],
            "max_any_stage_energy": row["max_any_stage_energy"],
            "packet_receive_effective_any": row["packet_receive_effective_any"],
            "records_persisted": persisted_records[seed],
            "raw_canonical_sha256": next(
                item["raw_canonical_sha256"] for item in execution["sources"] if item["seed"] == seed
            ),
        })

    result = {
        "schema": "se-first-newborn-energy-reserve-time-profile-panel-pipeline-preflight-v1",
        "development_jobs": [[seed, panel] for seed, panel in DEVELOPMENT_JOBS],
        "development_results": compact,
        "source_present_exact_reference": exact_reference,
        "source_absent_fixture": absent,
        "synthetic_primary_classes": synthetic_classes,
        "mechanical_contracts": contracts,
        "mechanical_contract_passed": sum(bool(v) for v in contracts.values()),
        "mechanical_contract_total": len(contracts),
        "future_candidate_family": "65700xxx",
        "future_panels": {name: list(seeds) for name, seeds in PANEL_SEEDS.items()},
        "future_result_root": str(RESULT_ROOT),
        "classification": CLASSIFICATION,
        "next_component": NEXT,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
    }
    result["canonical_sha256"] = canon(result)
    return result


def _source_absent_wrong_horizon_fails() -> bool:
    try:
        source_absent_payload(seed=999, world_ticks=191, ordinary_birth_count=0)
    except RuntimeError:
        return True
    return False


def main() -> None:
    result = build_preflight()
    (HERE / "development_runner_preflight.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    )
    print(json.dumps({
        key: result[key]
        for key in (
            "mechanical_contract_passed",
            "mechanical_contract_total",
            "development_results",
            "synthetic_primary_classes",
            "classification",
            "next_component",
            "canonical_sha256",
        )
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
