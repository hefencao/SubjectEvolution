from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from studies.heredity_first_newborn_channel0_harvest_observer_panel_v1.pipeline import (
    SOURCE_TARGET,
    SOURCE_TARGET_CANONICAL_SHA256,
    canon,
    load_existing_jobs,
)
from studies.heredity_first_newborn_channel0_harvest_observer_panel_v1.run_panel import (
    DEFAULT_RESULT_ROOT,
    HERE,
    sha256,
)

BASELINE_REF = "36b135439dac850eede57dbb0467e0ab4aff299b"
PREFLIGHT_CANONICAL_SHA256 = "8c63062b9b57dd00862d12abfe6e52fa5e9745e74e94051dce6bf2c9fa24b6e4"
INFORMATION_VALUE_CANONICAL_SHA256 = "4a10b9001d492fc63083ea9607b11c1c399f033401c64cf5daac94a459e41fa9"
SCHEMA = "se-generic-first-newborn-channel0-harvest-observer-target-v1"


def build_target() -> dict[str, Any]:
    jobs = load_existing_jobs()
    target = {
        "schema": SCHEMA,
        "study_id": "SUBJECT-GENERIC-FIRST-NEWBORN-CHANNEL0-HARVEST-OBSERVER-PANEL-V1",
        "baseline_ref": BASELINE_REF,
        "source_target_canonical_sha256": SOURCE_TARGET_CANONICAL_SHA256,
        "source_target_file_sha256": sha256(SOURCE_TARGET),
        "preflight_canonical_sha256": PREFLIGHT_CANONICAL_SHA256,
        "information_value_review_canonical_sha256": INFORMATION_VALUE_CANONICAL_SHA256,
        "source_count": 32,
        "followup_steps": 24,
        "arm": "T_ONLY_CONVERSION_CAP_REMOVAL_WITH_PASSIVE_RESOLVER_OBSERVER",
        "cohort_contract": {
            "cohort": "exact existing outcome-independent32 first-newborn natural-saturation frozen sources",
            "source_replacement": False,
            "horizon_extension": False,
            "fresh_supply": False,
            "primary_denominator": "all real source HARVEST events in the exact24-step frozen-T followup",
            "support_strata": ["P1/P2", "gross-insufficient25", "gross-sufficient5"],
        },
        "primary_readouts": [
            "channel0_immediate_opportunity positive/zero and distribution",
            "channel0_local_fair_share distribution",
            "effective channel0 preference probability p0",
            "inherited-affinity baseline channel0 probability and contextual delta_p0",
            "sum(p0) expected selected-channel0 count vs realized selected-channel0 count",
            "selected-other with positive channel0 immediate opportunity",
            "channel0 counterfactual request clipped by storage room",
            "actual gathered channel0 positive",
        ],
        "apparatus": {
            "pipeline_sha256": sha256(HERE / "pipeline.py"),
            "runner_sha256": sha256(HERE / "run_panel.py"),
            "observer_core_sha256": sha256(
                HERE.parent
                / "generic_first_newborn_channel0_harvest_allocation_opportunity_observer_preflight_v1"
                / "core.py"
            ),
        },
        "execution_contract": {
            "single_use_result_root": str(DEFAULT_RESULT_ROOT),
            "max_workers": 16,
            "single_cli_invocation": True,
            "automatic_resume_rerun_overwrite": False,
            "scientific_assessment_separate": True,
        },
        "interpretation_contract": {
            "generic_lifecycle_only": True,
            "knowledge_readback_negative": False,
            "environment_resource_intervention_authorized": False,
            "movement_sensing_intervention_authorized": False,
            "harvest_preference_intervention_authorized": False,
            "affinity_intervention_authorized": False,
            "conversion_or_repricing_authorized": False,
            "selection_v7_authorized": False,
            "post_assessment_hard_stop": "choose exactly one owner/source review branch or pause generic lifecycle; no automatic deeper observer panel",
        },
        "sources": jobs,
    }
    target["canonical_sha256"] = canon(target)
    return target


def main() -> None:
    target = build_target()
    (HERE / "target.json").write_text(
        json.dumps(target, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    print(
        json.dumps(
            {
                "source_count": target["source_count"],
                "followup_steps": target["followup_steps"],
                "baseline_ref": target["baseline_ref"],
                "result_root": target["execution_contract"]["single_use_result_root"],
                "canonical_sha256": target["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
