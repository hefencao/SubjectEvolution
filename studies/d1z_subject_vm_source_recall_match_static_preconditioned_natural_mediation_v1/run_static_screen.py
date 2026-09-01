"""Execute the frozen zero-Simulation static candidate screen exactly once."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil

from contract import (
    PANEL_SEEDS, SCREEN_SCHEMA, STATIC_SCREEN_RESULT_ROOT, STUDY, STUDY_ID,
    canonical_sha256, screen_panel, verify_candidate_target,
)


def main() -> int:
    target = STUDY / "candidate_target.json"
    verified = verify_candidate_target(target=target)
    root = STATIC_SCREEN_RESULT_ROOT
    partial = root.with_name(root.name + "_partial")
    if root.exists() or partial.exists():
        raise RuntimeError("single-use static screen root/partial already exists; rerun/resume forbidden")
    partial.mkdir(parents=True)
    try:
        unsigned = {
            "schema": SCREEN_SCHEMA,
            "study_id": STUDY_ID,
            "candidate_target_sha256": verified["target_sha256"],
            "simulation_runs": 0,
            "simulation_step_calls": 0,
            "world_or_fitness_outcome_used": False,
            "panels": {panel:screen_panel(panel) for panel in PANEL_SEEDS},
            "selection_is_structural_precondition_only": True,
            "selection_is_positive_fitness_trait": False,
            "no_pool_widening": True,
        }
        result = {**unsigned, "canonical_sha256":canonical_sha256(unsigned)}
        (partial / "result.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        os.replace(partial, root)
        print(json.dumps({"result":str(root / 'result.json'),"canonical_sha256":result["canonical_sha256"]}))
        return 0
    except Exception:
        if partial.exists():
            shutil.rmtree(partial)
        raise


if __name__ == "__main__":
    raise SystemExit(main())
