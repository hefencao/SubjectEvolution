from __future__ import annotations

import json
from pathlib import Path

from se.experiments.subject_vm_short_paired_study import _canonical_sha256

ROOT = Path(__file__).resolve().parents[1]


def _json(path: str) -> dict:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def test_registry_freezes_profiles_and_forbids_outcome_selection() -> None:
    registry = _json("protocols/targets/subject_vm_sg04_multi_history_aggregation_v1.json")
    recorded = registry.pop("registry_sha256")
    assert recorded == _canonical_sha256(registry)
    assert [item["name"] for item in registry["profiles"]] == [
        "top1-primary",
        "duplicate-primary-control",
        "zero-contrast-secondary-control",
        "equal-fact-mean",
        "equal-proposal-mean",
    ]
    assert registry["forbidden"]["similarity_weighted_proposal_strength"] is True
    assert registry["forbidden"]["choose_profile_from_outcomes"] is True


def test_formal_contract_qualifies_one_proposal_not_placement() -> None:
    assessment = _json("tests/fixtures/sg04_multi_history_aggregation.json")
    assert assessment["passed"] is True
    assert assessment["status"] == (
        "sg04-one-proposal-contract-qualified-normalization-placement-sensitive-runtime-cost-debit-missing"
    )
    integrity = assessment["integrity_contract"]
    assert integrity["duplicate_primary_exact_target_count"] == 20
    assert integrity["zero_contrast_secondary_exact_target_count"] == 20
    assert integrity["top1_runtime_reconstructed_target_count"] == 20
    assert integrity["equal_fact_runtime_reconstructed_target_count"] == 20
    contract = assessment["aggregation_contract"]
    assert contract["one_proposal_contract_qualified"] is True
    assert contract["normalization_placement_robust_source_count"] == 2
    assert contract["normalization_placement_qualified"] is False
    assert contract["equal_proposal_vs_equal_fact_vector_changed_target_count"] == 16
    assert contract["equal_proposal_vs_equal_fact_bounded_delta_sign_changed_target_count"] == 2
    assert contract["equal_proposal_vs_equal_fact_transaction_changed_target_count"] == 3


def test_cost_contract_is_count_only_and_runtime_remains_blocked() -> None:
    assessment = _json("tests/fixtures/sg04_multi_history_aggregation.json")
    costs = assessment["operation_count_contract"]
    assert costs["additional_distinct_reference_reads_top2_over_top1"] == 1
    assert costs["additional_fact_coordinate_reads_top2_over_top1"] == 21
    assert costs["count_only_not_energy_debit"] is True
    assert costs["runtime_physical_cost_debit_present"] is False
    assert assessment["runtime_multi_history_authorized"] is False
    assert assessment["runtime_cost_debit_authorized"] is False


def test_decision_and_epoch_freeze_runtime_block() -> None:
    decision = _json("protocols/decisions/subject_vm_sg04_multi_history_aggregation_v1.json")
    unsigned = dict(decision)
    recorded = unsigned.pop("decision_sha256")
    assert recorded == _canonical_sha256(unsigned)
    assert decision["one_proposal_contract_qualified"] is True
    assert decision["normalization_placement_qualified"] is False
    assert decision["runtime_multi_history_authorized"] is False
    epoch = _json("protocols/epochs/subject_graph_vm_v1.json")
    assert epoch["status"] == (
        "sg04-extra-fact-read-physical-debit-qualified-normalization-placement-unresolved-turnover-not-qualified"
    )
    contract = epoch["subject_vm_sg04_multi_history_aggregation_contract"]
    assert contract["runtime_physical_cost_debit_present"] is True
    assert contract["runtime_multi_history_authorized"] is False
