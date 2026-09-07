import json

from studies.knowledge_natural_horizontal_token_content_effect_panel_v1.contract import (
    BREADTH_FLOOR,
    LOG_ROOT,
    MAXIMUM_TOTAL_WORLD_STEPS,
    RESULT_ROOT,
    SEEDS,
    SOURCE_COUNT,
    TARGET_PATH,
    verify_target,
)


def test_frozen_target_identity_and_roots() -> None:
    value = verify_target(TARGET_PATH, require_result_roots_absent=True)
    target = json.loads(TARGET_PATH.read_text())
    assert value["independent_source_count"] == SOURCE_COUNT == 32
    assert list(SEEDS) == list(range(76900101, 76900133))
    assert target["maximum_total_world_steps"] == MAXIMUM_TOTAL_WORLD_STEPS == 6144
    assert target["breadth_floor"] == BREADTH_FLOOR == 8
    assert value["result_root_absent"] and value["log_root_absent"]
    assert not RESULT_ROOT.exists() and not LOG_ROOT.exists()
    assert target["runner_contract"]["raw_execution_does_not_classify_zero_sparse_broad"] is True
    assert target["fresh_execution_before_canonical_target"] == 0
