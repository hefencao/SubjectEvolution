from studies.knowledge_unified_structured_propagation_admission_v1.review import CLASSIFICATION, build_review


def test_source_audit_closes_existing_owner_composition_and_identifies_three_open_seams() -> None:
    review = build_review()
    assert review["classification"] == CLASSIFICATION
    assert all(review["findings"].values())
    assert set(review["retained_owners"]) == {
        "physical_delivery",
        "copy_storage",
        "local_verification",
        "heritable_machinery_capacity",
    }
    assert set(review["open_design_seams"]) == {
        "physical_packet",
        "subject_owned_content_selection",
        "epistemic_graph_ingress",
    }
    assert review["next_p0"] == "DESIGN_UNIFIED_SUBJECT_GRAPH_KNOWLEDGE_PACKET_STORAGE_AND_EPISTEMIC_INGRESS"


def test_review_does_not_promote_legacy_parallel_routes_or_knowledge_off_gate() -> None:
    review = build_review()
    controls = review["control_only_or_reference"]
    assert "parallel delivery" in controls["legacy_direct_knowledge_transfer"]
    assert "direct Action residual" in controls["legacy_sparse_policy_residual"]
    assert "do not promote" in review["content_boundary"]["legacy_variable_latent_schema"]
    assert "ablation/control" in review["sequencing"][-1]
