from studies.knowledge_compositional_transfer_apparatus_result_review_v1.review import build_review, validate_review


def test_review_facts_and_selected_route() -> None:
    value = build_review()
    validate_review(value)
    assert value["source_fact_passed"] == 17
    assert value["route_review"]["D_FIRST_DONOR_SOURCE_HEALTH"]["information_value"] == "HIGHEST"


def test_full_capstone_is_not_selected_before_d() -> None:
    value = build_review()
    assert value["route_review"]["FULL_CAPSTONE_NOW"]["decision"] == "REJECT_NOW"
    assert "32-world" in value["route_review"]["FULL_CAPSTONE_NOW"]["reason"]
    assert "8-arm" in value["route_review"]["FULL_CAPSTONE_NOW"]["reason"]


def test_d_contract_keeps_source_absence_and_no_replacement() -> None:
    contract = build_review()["next_contract"]
    assert contract["source_absent_valid"] is True
    assert contract["no_seed_replacement"] is True
    assert contract["no_run_until_success"] is True
    assert contract["not_yet_freezing"][0] == "fresh formal seed family"


def test_forced_token_is_not_the_next_question() -> None:
    value = build_review()
    assert value["route_review"]["FORCED_TOKEN_OR_T_ONLY"]["information_value"] == "REDUNDANT_WITH_V0632"


def test_review_is_zero_simulation_and_no_mechanism() -> None:
    value = build_review()
    assert value["simulation_runs"] == 0
    assert value["simulation_step_calls"] == 0
    assert value["fresh_scientific_runs"] == 0
    assert value["shared_runtime_change"] is False
