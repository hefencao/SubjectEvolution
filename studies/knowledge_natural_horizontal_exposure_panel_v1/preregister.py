from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

from contract import (
    BASELINE,
    BREADTH_FLOOR,
    LAYER_IDS,
    LOG_ROOT,
    MAXIMUM_TOTAL_WORLD_STEPS,
    PHASE_STEPS_PER_SOURCE,
    PROJECT,
    RESULT_ROOT,
    SEEDS,
    SOURCE_COUNT,
    STUDY,
    TARGET_PATH,
    TARGET_SCHEMA,
    canonical_sha256,
    file_sha256,
)

SOURCE_PATHS = (
    "studies/knowledge_natural_horizontal_exposure_panel_v1/contract.py",
    "studies/knowledge_natural_horizontal_exposure_panel_v1/run_panel.py",
    "studies/knowledge_natural_horizontal_exposure_panel_v1/preregister.py",
    "studies/knowledge_natural_horizontal_exposure_pipeline_preflight_v1/preflight.py",
    "studies/knowledge_natural_horizontal_exposure_panel_design_review_v1/review.py",
    "studies/knowledge_epistemic_address_profile_composition_preflight_v1/preflight.py",
    "src/se/experiments/catalytic_feedback_network_incubation_f1.py",
    "src/se/runtime/sim.py",
    "src/se/runtime/signalling.py",
    "src/se/information.py",
    "src/se/knowledge/epistemic.py",
    "src/se/subject_vm/input_address_mutation.py",
)


def fresh_identity_clear() -> bool:
    for seed in SEEDS:
        proc = subprocess.run(
            [
                "git",
                "grep",
                "-n",
                "-w",
                str(seed),
                BASELINE,
                "--",
                "studies",
                "state",
                "docs",
                "tests",
                "src",
            ],
            cwd=PROJECT,
            text=True,
            capture_output=True,
        )
        if proc.returncode not in (0, 1):
            raise RuntimeError(proc.stderr)
        if proc.returncode == 0:
            return False
    return True


def build_target() -> dict[str, Any]:
    if not fresh_identity_clear():
        raise RuntimeError("fresh 760101..760132 family collides with frozen baseline")
    source_sha = {relative: file_sha256(PROJECT / relative) for relative in SOURCE_PATHS}
    target: dict[str, Any] = {
        "schema": TARGET_SCHEMA,
        "baseline": BASELINE,
        "seeds": list(SEEDS),
        "source_count": SOURCE_COUNT,
        "phase_steps_per_source": PHASE_STEPS_PER_SOURCE,
        "maximum_total_world_steps": MAXIMUM_TOTAL_WORLD_STEPS,
        "source_unit": "FULL_EXACT_F1_SEED_TRAJECTORY",
        "layer_ids": list(LAYER_IDS),
        "all_source_unconditional_denominator": SOURCE_COUNT,
        "breadth_floor": BREADTH_FLOOR,
        "l7_classification": {
            "BROAD": "source_support >= 8/32",
            "SPARSE": "source_support in 1..7/32",
            "ZERO": "source_support = 0/32",
            "INVALID": "frozen identity/config/horizon/observer/accounting contract fails",
        },
        "bottleneck_attribution": {
            "SENDER_LIMITED": "L3 source support < 8/32",
            "TRANSPORT_OR_ADMISSION_LIMITED": "L3 >= 8/32 and L5 < 8/32",
            "ADDRESS_SUPPLY_LIMITED": "L5 >= 8/32 and L6 < 8/32",
            "RECIPIENT_ALIGNMENT_LIMITED": "L5 >= 8/32 and L6 >= 8/32 and L7 < 8/32",
            "NO_BREADTH_BOTTLENECK": "L3,L5,L6,L7 each >= 8/32",
        },
        "no_rescue": [
            "no seed replacement",
            "no source-pool extension",
            "no run-until-positive",
            "no horizon extension beyond exact192 phase steps",
            "no mutation-rate change",
            "no preplanted epistemic address",
            "no forced SIGNAL or receiver target",
            "no later readback",
            "no utility/fitness/Selection/V7 gate",
        ],
        "runner_contract": {
            "arm": "intact-lifetime-plasticity",
            "one_fresh_python_process_per_seed": True,
            "single_use_result_root": True,
            "partial_to_final_atomic_seed_closeout": True,
            "raw_execution_does_not_classify_breadth": True,
            "assessment_separate_after_raw_canonical": True,
            "max_workers_allowed": [0, 16],
        },
        "result_root": str(RESULT_ROOT),
        "log_root": str(LOG_ROOT),
        "result_root_absent_at_freeze": True,
        "log_root_absent_at_freeze": True,
        "fresh_identity_clear_on_baseline": True,
        "fresh_execution_before_canonical_preregistration": 0,
        "source_sha256": source_sha,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    target["canonical_sha256"] = canonical_sha256(target)
    return target


def main() -> None:
    if RESULT_ROOT.exists():
        raise RuntimeError("fresh formal result root must be absent at target freeze")
    if LOG_ROOT.exists():
        raise RuntimeError("fresh formal log root must be absent at target freeze")
    if TARGET_PATH.exists():
        raise FileExistsError("target already exists; preregistration is immutable")
    target = build_target()
    TARGET_PATH.write_text(json.dumps(target, ensure_ascii=False, indent=2) + "\n")
    print(
        json.dumps(
            {
                "fresh_seed_range": [SEEDS[0], SEEDS[-1]],
                "source_count": SOURCE_COUNT,
                "world_step_budget": MAXIMUM_TOTAL_WORLD_STEPS,
                "source_identity_count": len(target["source_sha256"]),
                "canonical_sha256": target["canonical_sha256"],
            }
        )
    )


if __name__ == "__main__":
    main()
