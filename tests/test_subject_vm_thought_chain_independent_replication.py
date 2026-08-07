from __future__ import annotations

import json
from pathlib import Path

from se.experiments.subject_vm_short_paired_study import _canonical_sha256

ROOT = Path(__file__).resolve().parents[1]


def _load(path: str) -> dict:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def test_independent_256_founder_replication_is_canonical_and_bounded() -> None:
    value = _load(
        "tests/fixtures/subject_vm_thought_chain_independent_replication_256_v1.json"
    )
    unsigned = dict(value)
    recorded = unsigned.pop("assessment_sha256")
    assert recorded == _canonical_sha256(unsigned)
    assert value["passed"] is True
    assert value["status"] == (
        "qualified-independent-256-founder-long-horizon-thought-chain-replication"
    )
    identity = value["replication_identity"]
    assert identity["source_panel"] == [14301, 14302, 14303, 14304, 14305, 14306]
    assert identity["scale_repair_source_panel"] == [14201, 14202, 14203, 14204, 14205, 14206]
    assert identity["seed_panels_disjoint"] is True
    assert identity["source_population_exact"] is True
    assert identity["reservoir_partition_exact"] is True
    formal = value["replication_formal_assessment"]
    assert formal["paired_support_contract"]["minimum_common_support_observed"] == 12
    assert formal["mechanism_contract"]["all_four_blocks_passed"] is True
    assert formal["causal_validity_contract"]["reactive_ready_count"] == 30
    assert formal["causal_validity_contract"]["delayed_ready_count"] == 30
    assert formal["registered_ecological_consequence"]["passed"] is True
    assert value["long_horizon_thought_chain_effectiveness_claim_authorized"] is True
    assert value["demographic_benefit_claim_authorized"] is False
    assert value["fitness_or_natural_selection_claim_authorized"] is False
    assert value["communication_panel_authorized"] is False
    assert value["runtime_default_change_authorized"] is False


def test_independent_replication_decision_matches_formal_fixture() -> None:
    decision = _load(
        "protocols/decisions/subject_vm_thought_chain_independent_replication_256_v1.json"
    )
    unsigned = dict(decision)
    recorded = unsigned.pop("decision_sha256")
    assert recorded == _canonical_sha256(unsigned)
    fixture = _load(
        "tests/fixtures/subject_vm_thought_chain_independent_replication_256_v1.json"
    )
    assert decision["passed"] is True
    assert decision["study_sha256"] == fixture["candidate_study_sha256"]
    assert decision["replication_assessment_sha256"] == fixture["assessment_sha256"]
    assert decision["minimum_common_support_observed"] == 12
    assert decision["all_four_mechanism_blocks_passed"] is True
    assert decision["reactive_ready_count"] == 30
    assert decision["delayed_ready_count"] == 30
    bounded = decision["bounded_claim"]
    assert bounded["ordered_own_thought_event_chain_effect_independently_replicated"] is True
    assert bounded["communication"] is False
    assert bounded["single_cue_delayed_contingency_only"] is True
    assert bounded["demographic_benefit_claim_authorized"] is False
    assert bounded["fitness_or_natural_selection_claim_authorized"] is False


def test_epoch_advances_to_signal_mapping_without_broadening_claim() -> None:
    epoch = _load("protocols/epochs/subject_graph_vm_v1.json")
    expected = (
        "communication-c6b-role-neutral-runtime-qualified-c5r-and-target-selection-pending"
    )
    assert epoch["status"] == expected
    assert epoch["current_stage"] == expected
    design = epoch["thought_event_language_design_contract"]
    assert design["status"] == expected
    assert design["long_horizon_1920_effectiveness_qualified"] is True
    assert design["independent_replication_result_available"] is True
    assert design["independent_replication_qualified"] is True
    assert design["communication_interface_signal_event_mapping_qualified"] is True
    assert design["next_implementation_stage"] == (
        "EVOLVE-SUBJECT-C7-subject-owned-receiver-target-selection-plus-MAIN-EXP-C5R-user-local"
    )
    contract = epoch["subject_vm_thought_chain_independent_replication_contract"]
    assert contract["formal_result_available"] is True
    assert contract["effectiveness_qualified"] is True
    assert contract["bounded_no_communication_single_cue_claim"] is True
    assert contract["minimum_common_support_observed"] == 12
    assert contract["demographic_benefit_claim_authorized"] is False
    assert contract["fitness_or_natural_selection_claim_authorized"] is False
    assert contract["communication_panel_authorized"] is False
