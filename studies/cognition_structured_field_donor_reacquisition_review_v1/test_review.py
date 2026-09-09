import json
from pathlib import Path

from studies.cognition_structured_field_donor_reacquisition_review_v1 import review


def test_review_contract_and_canonical_artifact():
    value = review.build_review()
    review.validate_review(value)
    frozen = json.loads((Path(review.__file__).parent / "review.json").read_text())
    assert value == frozen
    assert value["source_fact_passed"] == value["source_fact_total"]
    assert value["review_contract_passed"] == value["review_contract_total"]
    assert value["decision"]["H128_authorized"] is False
    assert value["decision"]["new_runtime_mechanism_authorized"] is False
    assert value["old_source_abi"]["missing_from_old"] == [
        "node_structured_operation_field_readout_coeff"
    ]
    assert value["old_F_reference_geometry"]["strict_unique_winner_ordinals"] == [0, 3]
    assert value["task_blind_founder_source_supply"][
        "E_enum0_3_host_local_eligibility_and_feedback"
    ] > 0
    assert value["task_blind_founder_source_supply"][
        "F_energy_ratio_reference_host_local_eligibility_and_feedback"
    ] > 0
