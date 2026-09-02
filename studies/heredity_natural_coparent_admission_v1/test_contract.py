from __future__ import annotations

import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("coparent_review", HERE / "run_review.py")
assert SPEC is not None and SPEC.loader is not None
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def test_source_review_is_zero_simulation_and_prefers_reciprocal_pairing() -> None:
    review = MODULE.build_review()
    assert review["simulation_runs"] == 0
    assert review["simulation_step_calls"] == 0
    decisions = {row["id"]: row["decision"] for row in review["candidate_ranking"]}
    assert decisions["reciprocal-accepted-reproduce-local-pairing"].startswith("ADMIT")
    assert decisions["passive-local-eligible-donor"] == "HOLD"
    assert decisions["global-random-or-semantic-genetic-distance-mate"] == "REJECT_FIRST_IMPLEMENTATION"


def test_reciprocal_contract_is_role_neutral_and_cost_conserving() -> None:
    review = MODULE.build_review()
    contract = review["admitted_reciprocal_contract"]
    assert contract["one_to_one_per_tick"] is True
    assert contract["lineage_filter"] is False
    assert contract["fitness_filter"] is False
    assert contract["query_goal_probe_filter"] is False
    assert contract["paired_birth_count_change"] == 0
    assert contract["paired_request_cost_change"] == 0
    assert contract["unpaired_birth_semantics"] == "remain ordinary single-parent births"


def test_current_birth_abi_needs_mixed_parentage_before_natural_pairing() -> None:
    review = MODULE.build_review()
    assert review["abi_gap"]["mixed_single_and_two_parent_births_required"] is True
    assert review["abi_gap"]["current_v1_plan_supports_mixed_batch"] is False
    assert review["opportunity_gate"]["required_before_runtime_pairing"] is True


def test_sparse_world_density_context_prevents_assuming_coparent_supply() -> None:
    review = MODULE.build_review()
    rows = {row["label"]: row for row in review["density_context"]}
    assert 2.2 < rows["mvp-short-replay-like"]["uniform_random_expected_other_entities_in_3x3"] < 2.3
    assert rows["subject-vm-sparse-40"]["uniform_random_expected_other_entities_in_3x3"] < 0.1
    assert rows["subject-vm-sparse-64"]["uniform_random_expected_other_entities_in_3x3"] < 0.15
