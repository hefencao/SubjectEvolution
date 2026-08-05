from pathlib import Path
import json

from se.experiments.subject_vm_thought_event_t19_lineage_frequency import (
    ARMS,
    PHENOTYPES,
    SAFE_SCALE,
    SEEDS,
    ThoughtEventT19Parameters,
)


def test_t19_freezes_shared_sources_safe_scale_and_balanced_phenotypes() -> None:
    parameters = ThoughtEventT19Parameters()
    parameters.validate()
    assert SEEDS == (13801, 13802, 13803)
    assert SAFE_SCALE == 0.0000078125
    assert PHENOTYPES == ("disabled", "low", "medium", "high-cross-region")
    assert ARMS == (
        "accounting-only",
        "physical-heterogeneous",
        "zero-content-equal-cost-control",
        "no-recall-cost-matched-control",
        "physical-equalized-total-cost-control",
    )


def test_t19_definition_freezes_interpretation_and_control_boundaries() -> None:
    definition = json.loads(Path(
        "studies/d1z_subject_vm_thought_event_t19_lineage_frequency_v1/study.json"
    ).read_text())
    authorization = definition["authorization"]
    assert authorization["seed_panel"] == [13801, 13802, 13803]
    assert authorization["replicated_safe_scale"] == SAFE_SCALE
    assert authorization["founder_count_per_phenotype"] == 32
    assert authorization["accounting_physical_zero_content_no_recall_equal_total_controls"] is True
    assert authorization["mutation_after_branch"] is False
    assert authorization["natural_selection_claim"] is False
    assert authorization["cognitive_value_claim"] is False


def test_t19_formal_fixture_freezes_result_boundary() -> None:
    fixture = json.loads(Path(
        "tests/fixtures/thought_event_t19_lineage_frequency.json"
    ).read_text())
    assert fixture["project_version"] == "0.182.0"
    assert fixture["passed"] is False
    assert fixture["status"] == "t19-lineage-frequency-response-not-qualified"
    assert fixture["turnover_and_control_contract"]["replicated_safe_scale"] == SAFE_SCALE
    assert fixture["turnover_and_control_contract"]["all_arms_ready_in_all_sources"] is True
    assert fixture["turnover_and_control_contract"]["content_and_no_recall_controls_exact"] is True
    assert fixture["turnover_and_control_contract"]["equal_total_cost_control_exact"] is True
    assert fixture["lineage_frequency_response"]["direction_complete_seed_count"] == 3
    assert fixture["lineage_frequency_response"]["repeated_checkpoint_support_in_every_seed"] is False
    assert fixture["lineage_frequency_response"]["experimental_physical_cost_mediated_response_observed"] is False
    assert fixture["turnover_and_control_contract"]["branch_mutation_enabled"] is False
    assert fixture["lineage_frequency_response"]["natural_selection_claim_authorized"] is False
    assert fixture["lineage_frequency_response"]["ecological_fitness_claim_authorized"] is False
    assert fixture["lineage_frequency_response"]["cognitive_advantage_claim_authorized"] is False
