import json
from pathlib import Path

from studies.knowledge_natural_horizontal_exposure_panel_v1.contract import (
    MAXIMUM_TOTAL_WORLD_STEPS,
    SEEDS,
    TARGET_PATH,
    verify_target,
)
from studies.knowledge_natural_horizontal_exposure_panel_v1.preregister import build_target


def test_natural_horizontal_exposure_preregistration() -> None:
    tracked = json.loads(TARGET_PATH.read_text())
    assert tracked == build_target()
    verified = verify_target(TARGET_PATH)
    assert verified["target_sha256"] == tracked["canonical_sha256"]
    assert tuple(tracked["seeds"]) == SEEDS == tuple(range(760101, 760133))
    assert tracked["source_count"] == 32
    assert tracked["phase_steps_per_source"] == 192
    assert tracked["maximum_total_world_steps"] == MAXIMUM_TOTAL_WORLD_STEPS == 6144
    assert tracked["all_source_unconditional_denominator"] == 32
    assert tracked["breadth_floor"] == 8
    assert tracked["fresh_identity_clear_on_baseline"] is True
    assert tracked["result_root_absent_at_freeze"] is True
    assert tracked["log_root_absent_at_freeze"] is True
    assert tracked["fresh_execution_before_canonical_preregistration"] == 0
    assert tracked["runner_contract"]["raw_execution_does_not_classify_breadth"] is True
    assert tracked["runner_contract"]["assessment_separate_after_raw_canonical"] is True
    assert tracked["selection_qualification"] is False
    assert tracked["V7_authorized"] is False
