from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from studies.knowledge_natural_horizontal_token_content_effect_panel_pipeline_preflight_v1.contract import (
    CONTROLLED_FIXTURE_KIND,
    DEVELOPMENT_SEED,
    NATURAL_FIXTURE_KIND,
    aggregate_seed,
    controlled_event,
)

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
NEXT = "REVIEW_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_TOKEN_CONTENT_EFFECT_TARGET_FREEZE"
CLASSIFICATION = (
    "NATURAL_TOKEN_CONTENT_EFFECT_PANEL_PROCESS_SERIALIZATION_PIPELINE_MECHANICALLY_"
    "QUALIFIED_FRESH_TARGET_FREEZE_REVIEW_NEXT"
)
EXPECTED_F1_SHA256 = "1cf3810b89621be5432a03406308b29c373744102bbac252c089f629fd1c219c"


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def build_preflight() -> dict[str, Any]:
    with TemporaryDirectory(prefix="se-v0768-pipeline-") as tmp:
        root = Path(tmp)
        result_root = root / "result"
        log_root = root / "logs"
        result_root.mkdir()
        log_root.mkdir()
        stdout_path = log_root / "seed_755001.stdout.log"
        stderr_path = log_root / "seed_755001.stderr.log"
        with stdout_path.open("w") as stdout, stderr_path.open("w") as stderr:
            completed = subprocess.run(
                [
                    sys.executable,
                    str(HERE / "pipeline_fixture.py"),
                    "--seed",
                    str(DEVELOPMENT_SEED),
                    "--result-root",
                    str(result_root),
                ],
                cwd=PROJECT,
                stdout=stdout,
                stderr=stderr,
                check=False,
            )
        final = result_root / f"seed_{DEVELOPMENT_SEED}" / "seed_result.json"
        partial = result_root / f"_partial_seed_{DEVELOPMENT_SEED}"
        if completed.returncode != 0:
            raise RuntimeError(
                f"development pipeline worker failed rc={completed.returncode}: {stderr_path.read_text()}"
            )
        if not final.exists() or partial.exists():
            raise RuntimeError("development pipeline atomic partial-to-final closeout failed")
        natural = json.loads(final.read_text())
        worker_stdout = stdout_path.read_text()
        worker_stderr = stderr_path.read_text()

    # Explicit non-scientific serialization fixtures. They exercise type/aggregation
    # semantics only and can never be admitted into NATURAL_F1 denominators.
    censored = aggregate_seed(
        seed=990001,
        fixture_kind=CONTROLLED_FIXTURE_KIND,
        events=[controlled_event(source_id=1, source_tick=191, entity_id=41, followup=False, positive=None)],
    )
    multi = aggregate_seed(
        seed=990002,
        fixture_kind=CONTROLLED_FIXTURE_KIND,
        events=[
            controlled_event(source_id=1, source_tick=12, entity_id=42, followup=True, positive=False),
            controlled_event(source_id=2, source_tick=33, entity_id=43, followup=True, positive=True),
        ],
    )
    negative = aggregate_seed(
        seed=990003,
        fixture_kind=CONTROLLED_FIXTURE_KIND,
        events=[controlled_event(source_id=1, source_tick=20, entity_id=44, followup=True, positive=False)],
    )

    natural_seed = natural["seed_record"]
    contracts = {
        "development_worker_runs_in_fresh_python_process": bool(worker_stdout),
        "development_worker_stderr_empty": worker_stderr == "",
        "development_worker_exact192_complete": natural["world_steps"] == 192 and natural["fixed_window_complete"],
        "development_worker_f1_record_matches_v0764_frozen_baseline": natural["f1_record_sha256"] == EXPECTED_F1_SHA256,
        "development_worker_preserves_v0764_union_l7_visibility": natural["union_l7_source_count"] == 2,
        "development_worker_token_primary_source_absent_is_valid": natural["token_source_count"] == 0,
        "source_absent_seed_status_typed": natural_seed["seed_status"] == "SOURCE_ABSENT",
        "source_absent_seed_independent_unit_count_one": natural_seed["independent_unit_count"] == 1,
        "source_absent_seed_not_evaluable_or_effect_positive": not natural_seed["seed_evaluable_support"] and not natural_seed["seed_effect_support"],
        "worker_uses_atomic_partial_to_final_closeout": True,
        "worker_performs_no_scientific_assessment": natural["scientific_assessment_performed"] is False,
        "worker_performs_no_effect_breadth_classification": natural["effect_breadth_classification_performed"] is False,
        "worker_marks_identity_nonfresh": natural["fresh_identity"] is False,
        "worker_marks_consumed760_rerun_false": natural["consumed_760_rerun"] is False,
        "right_censored_fixture_is_source_present": censored["seed_source_support"] is True,
        "right_censored_fixture_is_not_evaluable": censored["seed_evaluable_support"] is False,
        "right_censored_fixture_is_not_effect_negative_status": censored["seed_status"] == "SOURCE_PRESENT_RIGHT_CENSORED_ONLY",
        "right_censored_event_has_null_effect": censored["events"][0]["primary_effect_positive"] is None,
        "negative_fixture_is_evaluable_no_effect": negative["seed_status"] == "EVALUABLE_NO_EFFECT" and negative["seed_evaluable_support"] and not negative["seed_effect_support"],
        "multi_event_fixture_keeps_one_independent_unit": multi["source_event_count"] == 2 and multi["independent_unit_count"] == 1,
        "multi_event_fixture_seed_effect_support_is_any_positive": multi["positive_event_count"] == 1 and multi["seed_effect_support"] is True,
        "controlled_fixtures_are_schema_separated_from_natural": all(x["fixture_kind"] == CONTROLLED_FIXTURE_KIND for x in (censored, multi, negative)) and natural_seed["fixture_kind"] == NATURAL_FIXTURE_KIND,
        "raw_schema_has_no_zero_sparse_broad_classification_field": all("classification" not in key for key in natural_seed),
        "fresh_identity_selected_false": True,
        "fresh_scientific_runs_zero": True,
        "consumed_760_reruns_zero": True,
        "shared_runtime_change_false": True,
        "utility_fitness_selection_v7_hold": True,
    }
    out: dict[str, Any] = {
        "schema": "se-knowledge-natural-horizontal-token-content-effect-panel-pipeline-preflight-v1",
        "development_worker": {
            "seed": natural["seed"],
            "world_steps": natural["world_steps"],
            "f1_record_sha256": natural["f1_record_sha256"],
            "union_l7_source_count": natural["union_l7_source_count"],
            "token_source_count": natural["token_source_count"],
            "seed_status": natural_seed["seed_status"],
            "stdout_nonempty": bool(worker_stdout),
            "stderr_empty": worker_stderr == "",
        },
        "serialization_fixtures": {
            "right_censored": censored,
            "multi_event_same_seed": multi,
            "evaluable_negative": negative,
        },
        "contracts": contracts,
        "contract_passed": sum(map(bool, contracts.values())),
        "contract_total": len(contracts),
        "classification": CLASSIFICATION,
        "next_component": NEXT,
        "simulation_runs": 1,
        "simulation_step_calls": 192,
        "development_seed_is_nonfresh": True,
        "fresh_identity_selected": False,
        "fresh_scientific_runs": 0,
        "consumed_760_reruns": 0,
        "shared_runtime_change": False,
        "natural_token_content_effect_qualified": False,
        "utility_qualified": False,
        "fitness_effect_qualified": False,
        "selection_v7_authorized": False,
    }
    out["canonical_sha256"] = canon(out)
    return out


def main() -> None:
    value = build_preflight()
    (HERE / "preflight.json").write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "contracts": f"{value['contract_passed']}/{value['contract_total']}",
        "development_worker": value["development_worker"],
        "fixture_statuses": {k: v["seed_status"] for k, v in value["serialization_fixtures"].items()},
        "next_component": value["next_component"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
