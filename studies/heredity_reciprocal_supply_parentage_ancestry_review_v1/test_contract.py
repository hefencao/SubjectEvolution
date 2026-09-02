from __future__ import annotations

import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("reciprocal_supply_review", HERE / "run_review.py")
assert SPEC is not None and SPEC.loader is not None
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def test_review_is_zero_simulation_and_result_identity_bound() -> None:
    review = MODULE.build_review()
    assert review["simulation_runs"] == 0
    assert review["simulation_step_calls"] == 0
    assert review["fresh_supply_runs"] == 0
    assert review["runtime_changes"] == 0
    facts = review["frozen_result_facts"]
    assert facts["primary_classification"] == "PRIMARY_NONZERO_LOCAL_RECIPROCAL_OPPORTUNITY"
    assert facts["primary_canonical_pairs"] == 2
    assert facts["primary_pairable_actor_ticks"] == 4
    assert facts["primary_accepted_actor_ticks"] == 358
    assert facts["no_posthoc_adequacy_threshold"] is True


def test_sparse_mixed_parentage_is_admitted_without_sentinel_or_forced_mate() -> None:
    review = MODULE.build_review()
    decisions = {row["id"]: row["decision"] for row in review["mixed_parentage_candidates"]}
    assert decisions["sparse-request-indexed-two-parent-override-sidecar"] == "ADMIT_ENGINEERING"
    assert decisions["dense-parent-count-with-zero-or-sentinel-second-parent"] == "REJECT"
    contract = review["admitted_mixed_parentage_contract"]
    assert contract["zero_identity_sentinel"] is False
    assert contract["force_unpaired_second_parent"] is False
    assert contract["natural_pairing_producer_added"] is False
    assert contract["runtime_pairing_authorized"] is False


def test_birth_event_ancestry_is_admitted_without_lineage_reinterpretation_or_resident_dag() -> None:
    review = MODULE.build_review()
    decisions = {row["id"]: row["decision"] for row in review["ancestry_candidates"]}
    assert decisions["bounded-per-birth-ancestry-event-from-committed-allocation"] == "ADMIT_ENGINEERING"
    assert decisions["reinterpret-legacy-lineage-id"] == "REJECT"
    contract = review["admitted_ancestry_contract"]
    assert contract["legacy_lineage_id_role"] == "compatibility cohort only"
    assert contract["persistent_runtime_ancestry_dag"] is False
    assert contract["selection_metrics_reinterpreted_now"] is False
    assert contract["single_parent_credit"] == [1.0, 0.0]
    assert contract["two_parent_credit"] == [0.5, 0.5]


def test_result_does_not_result_first_modify_ecology_or_selection() -> None:
    review = MODULE.build_review()
    scale = review["supply_scale_interpretation"]
    assert scale["primary_zero_explanation_closed"] is True
    assert scale["primary_nonzero_is_not_adequacy_qualification"] is True
    assert scale["posthoc_pair_frequency_threshold_allowed"] is False
    assert scale["radius_expansion_admitted"] is False
    assert scale["passive_or_global_donor_admitted"] is False
    assert scale["environment_retuning_admitted_from_this_result"] is False
    boundary = review["boundaries"]
    assert boundary["natural_pairing_producer"] is False
    assert boundary["selection_qualification"] is False
    assert boundary["V7_authorized"] is False


def test_engineering_admission_is_generic_prerequisite_only() -> None:
    review = MODULE.build_review()
    admission = review["engineering_admission"]
    assert admission["admitted"] is True
    assert admission["next_component"] == "ENGINEER_SPARSE_MIXED_GENETIC_PARENTAGE_BIRTH_ABI_AND_ANCESTRY_EVENT"
    assert admission["new_mechanism"] is False
    assert admission["full_validation_required"] is True
    assert admission["engineering_version_epoch_required"] is True
