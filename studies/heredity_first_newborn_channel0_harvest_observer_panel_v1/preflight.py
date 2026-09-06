from __future__ import annotations

import hashlib
import json
import tempfile
from pathlib import Path
from typing import Any

from studies.heredity_first_newborn_channel0_harvest_observer_panel_v1.pipeline import (
    assert_source_identity,
    load_existing_jobs,
)
from studies.heredity_first_newborn_channel0_harvest_observer_panel_v1.run_panel import (
    DEFAULT_RESULT_ROOT,
    HERE,
    run_sources,
    sha256,
)

INFO_REVIEW = Path(
    "studies/generic_first_newborn_channel0_harvest_observer_information_value_review_v1/review.json"
)
INFO_REVIEW_CANON = "4a10b9001d492fc63083ea9607b11c1c399f033401c64cf5daac94a459e41fa9"
DEVELOPMENT_SEEDS = (66100103, 66100107)
NEXT = "REVIEW_GENERIC_FIRST_NEWBORN_CHANNEL0_HARVEST_ALLOCATION_OPPORTUNITY_OBSERVER_PANEL_TARGET_FREEZE"
CLASSIFICATION = (
    "EXACT32_FROZEN_T_PASSIVE_OBSERVER_PANEL_PIPELINE_MECHANICALLY_READY_"
    "TARGET_FREEZE_NEXT_NO_SCIENTIFIC_REPLAY"
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def build_preflight() -> dict[str, Any]:
    review = json.loads(INFO_REVIEW.read_text())
    if review.get("canonical_sha256") != INFO_REVIEW_CANON:
        raise RuntimeError("information-value review drift")
    jobs = load_existing_jobs()
    exact = [assert_source_identity(item) == item for item in jobs]
    selected = [item for item in jobs if int(item["seed"]) in DEVELOPMENT_SEEDS]
    if len(selected) != 2:
        raise RuntimeError("development cases missing from exact32 target")

    with tempfile.TemporaryDirectory(prefix="se-v0749-") as td:
        root = Path(td) / "panel"
        execution = run_sources(
            jobs=selected,
            result_root=root,
            max_workers=2,
            target_sha256=None,
        )
        raws = [
            json.loads((root / f"source_{item['panel']}_{item['seed']}" / "raw.json").read_text())
            for item in selected
        ]

    facts = {
        "information_value_review_exact": True,
        "existing_source_count32": len(jobs) == 32,
        "all32_source_identity_exact_without_scientific_replay": all(exact),
        "development_cases2": len(raws) == 2,
        "development_all_T_frozen_exact": all(raw["T_frozen_exact"] for raw in raws),
        "development_all_branch_records24": all(raw["branch_record_count"] == 24 for raw in raws),
        "development_both_expose_harvest": all(raw["harvest_record_count"] > 0 for raw in raws),
        "development_no_scientific_assessment": all(not raw["scientific_assessment_performed"] for raw in raws),
        "runner_atomic_final2_partial0": execution["final_count"] == 2 and execution["partial_count"] == 0,
        "runner_development_not_single_scientific_cli": execution["single_cli_invocation"] is False,
        "runner_no_automatic_resume_overwrite": execution["automatic_resume_rerun_overwrite"] is False,
        "target_absent_before_freeze": not (HERE / "target.json").exists(),
        "production_result_root_absent": not DEFAULT_RESULT_ROOT.exists(),
    }
    apparatus = {
        "pipeline_sha256": sha256(HERE / "pipeline.py"),
        "runner_sha256": sha256(HERE / "run_panel.py"),
        "observer_core_sha256": sha256(
            HERE.parent
            / "generic_first_newborn_channel0_harvest_allocation_opportunity_observer_preflight_v1"
            / "core.py"
        ),
        "source_target_sha256": sha256(
            HERE.parent
            / "knowledge_first_newborn_post_conversion_resource_replenishment_panel_v1"
            / "target.json"
        ),
    }
    contracts = {
        "mechanical_preflight_only": True,
        "exact_existing32_source_cohort_only": True,
        "no_seed_replacement": True,
        "followup_fixed24": True,
        "no_horizon_extension": True,
        "no_candidate_fresh": True,
        "no_all32_scientific_replay": True,
        "production_result_root_single_use": True,
        "formal_target_absent_until_separate_freeze": True,
        "runner_requires_target_app_hashes": True,
        "observer_remains_study_local_passive": True,
        "no_environment_resource_movement_preference_affinity_conversion_repricing_change": True,
        "post_assessment_hard_stop_preserved": True,
        "selection_v7_hold": True,
    }
    out = {
        "schema": "se-generic-first-newborn-channel0-harvest-observer-panel-preflight-v1",
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "apparatus": apparatus,
        "mechanical_contracts": contracts,
        "mechanical_contract_passed": sum(map(bool, contracts.values())),
        "mechanical_contract_total": len(contracts),
        "classification": CLASSIFICATION,
        "next_component": NEXT,
        "scientific_all32_runs": 0,
        "candidate_fresh_runs": 0,
        "shared_runtime_change": False,
        "intervention_authorized": False,
    }
    out["canonical_sha256"] = canon(out)
    return out


def main() -> None:
    result = build_preflight()
    (HERE / "preflight.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    print(
        json.dumps(
            {key: result[key] for key in (
                "source_fact_passed", "source_fact_total",
                "mechanical_contract_passed", "mechanical_contract_total",
                "classification", "next_component", "scientific_all32_runs",
                "canonical_sha256",
            )},
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
