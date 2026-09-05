from studies.knowledge_post_packet_integration_order_review_v1.review import (
    CLASSIFICATION,
    NEXT,
    build_review,
)


def test_source_facts_all_pass_and_review_is_zero_simulation() -> None:
    review = build_review()
    assert review["source_fact_passed"] == review["source_fact_total"] == 14
    assert review["classification"] == CLASSIFICATION
    assert review["next_p0"] == NEXT
    assert review["simulation_runs"] == 0
    assert review["simulation_step_calls"] == 0
    assert review["fresh_scientific_runs"] == 0
    assert review["shared_runtime_change"] is False


def test_post_packet_geometry_distinguishes_runtime_width_from_heritable_addressability() -> None:
    g = build_review()["input_geometry"]
    assert g["current_462"]["width"] == 462
    assert g["fact_only_86"]["width"] == 86
    assert g["current_plus_epistemic_width"] == 487
    assert g["fact_only_plus_epistemic_width"] == 111
    assert g["current_plus_epistemic_descriptor_error"] == (
        "unclassified SubjectVM input port: epistemic-packet-present"
    )
    assert g["fact_only_plus_epistemic_descriptor_error"] == (
        "unclassified SubjectVM input port: epistemic-packet-present"
    )


def test_462_to_86_keeps_top_level_factorized_family_geometry() -> None:
    g = build_review()["input_geometry"]
    assert g["current_462"]["root_child_counts"] == g["fact_only_86"]["root_child_counts"]
    assert g["current_462"]["root_child_counts"] == {
        "base": 16,
        "entity-reference": 5,
        "objective-item": 4,
        "relation-reference": 1,
    }
    assert g["current_462"]["root_coordinate_counts"]["objective-item"] == 404
    assert g["fact_only_86"]["root_coordinate_counts"]["objective-item"] == 28


def test_common_precondition_reconstructs_86d_from_new_main_not_dirty_branch() -> None:
    d = build_review()["dependency_decision"]
    common = " ".join(d["common_precondition"])
    assert "canonical 0.285.0 main" in common
    assert "111D" in common
    assert "without merging the old dirty WIP" in common
    assert "bounded FULL" in common


def test_knowledge_off_baseline_and_knowledge_on_lane_are_not_serially_coupled() -> None:
    d = build_review()["dependency_decision"]
    off = " ".join(d["knowledge_off_lane_after_86d"])
    on = " ".join(d["knowledge_on_lane_after_86d"])
    assert "knowledge remains OFF" in off
    assert "not blocked on reservoir work" in off
    assert "heritable input-address family" in on
    assert "immediate packet causal qualification" in on
    assert "stored-copy content-addressed reservoir readback" in on
    assert "integrated Knowledge-ON evolution" in on


def test_no_fresh_knowledge_on_before_addressability_and_no_fake_reservoir_claim() -> None:
    d = build_review()["dependency_decision"]
    blocked = " ".join(d["do_not_do_next"])
    assert "do not spend fresh Knowledge-ON ecological budget" in blocked
    assert "not heritably addressable" in blocked
    assert "do not treat persistent payload storage as an already queryable long-term reservoir" in blocked


def test_future_epistemic_descriptor_constraint_is_role_neutral_and_width_stable() -> None:
    text = build_review()["dependency_decision"]["epistemic_descriptor_future_constraint"]
    assert "independent top-level epistemic family" in text
    assert "does not depend on 462D versus 86D coordinate count" in text
    assert "instead of assigning semantic weights" in text
