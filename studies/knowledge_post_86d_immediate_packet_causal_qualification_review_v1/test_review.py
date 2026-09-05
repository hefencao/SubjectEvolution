from studies.knowledge_post_86d_immediate_packet_causal_qualification_review_v1.review import (
    CLASSIFICATION, NEXT, build_review,
)


def test_source_facts_and_contracts_pass_without_simulation() -> None:
    r=build_review()
    assert r["classification"] == CLASSIFICATION
    assert r["next_p0"] == NEXT
    assert r["source_fact_passed"] == r["source_fact_total"] == 9
    assert r["contract_passed"] == r["contract_total"] == 12
    assert r["simulation_runs"] == r["simulation_step_calls"] == r["fresh_scientific_runs"] == 0
    assert r["shared_runtime_change"] is False
    assert r["new_mechanism"] is False


def test_primary_cut_is_post_receipt_and_preserves_non_ingress_owners() -> None:
    p=build_review()["causal_design"]["primary_pair"]
    assert "after physical receipt" in p["common_state"]
    assert "packet admission/storage/energy charge" in p["common_state"]
    assert "only the current EpistemicIngressBatch" in p["cut"]
    assert "downstream SubjectVM node/trace state delta" in p["primary"]
    assert "not sufficient" in p["direct_input_contribution"]


def test_candidate_supply_is_structural_and_outcome_free() -> None:
    d=build_review()["causal_design"]
    assert "schema-factorized-operations" in d["candidate_supply"]
    assert "genotype/structure" in d["candidate_supply"]
    assert "never inspect packet outcome" in d["candidate_supply"]
    assert d["strata"] == ["presence-address", "thought-token-coordinate-address"]


def test_content_and_transport_are_support_cuts_not_claim_expansion() -> None:
    d=build_review()["causal_design"]
    assert "sign-opposite" in d["support"]["content"]
    assert "presence remains present" in d["support"]["content"]
    assert "epistemic sidecar absent" in d["support"]["transport"]
    assert "not required" in d["support"]["action"]
    assert "does not qualify ecological benefit" in d["claim_boundary"]
    assert "long-term reservoir readback" in d["claim_boundary"]
