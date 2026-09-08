import json
from pathlib import Path
from studies.knowledge_compositional_formal_d_zero_attempt_source_review_v1.review import build_review, validate_review

HERE = Path(__file__).resolve().parent


def test_zero_attempt_source_review_exact() -> None:
    value = build_review(); validate_review(value)
    assert value == json.loads((HERE / "review.json").read_text())
    assert value["structural_supply"]["formal_136"]["action_argument_target_reference_triple_sources"] == 0
    assert value["structural_supply"]["v0814_all_1024"]["action_argument_target_reference_triple_sources"] == 0
    assert value["formal_raw_attribution"]["E"]["candidate_positive_source_count"] == 6
    assert value["formal_raw_attribution"]["F"]["candidate_positive_source_count"] == 7
    assert value["source_facts"]["no_operation_ABI_negative"] is True
    assert value["next_component"].startswith("PREFLIGHT_GENERIC_SUBJECT_VM_POST86D_PARAMETERIZED_OPERATION_ROLE_COHISTORY")
