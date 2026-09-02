from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("runtime_pairing_review", HERE / "run_review.py")
assert SPEC is not None and SPEC.loader is not None
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def _saved() -> dict:
    value = json.loads((HERE / "review.json").read_text())
    unsigned = dict(value)
    recorded = unsigned.pop("canonical_sha256")
    actual = hashlib.sha256(
        json.dumps(unsigned, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    assert recorded == actual
    return value


def test_review_is_zero_simulation_and_frozen_dependency_bound() -> None:
    value = _saved()
    assert value["simulation_runs"] == value["simulation_step_calls"] == 0
    assert value["fresh_supply_runs"] == value["runtime_changes"] == 0
    dep = value["frozen_dependencies"]
    assert dep["primary_classification"] == "PRIMARY_NONZERO_LOCAL_RECIPROCAL_OPPORTUNITY"
    assert dep["primary_canonical_pairs"] == 2
    assert dep["posthoc_adequacy_threshold"] is False
    MODULE.frozen_dependencies()


def test_only_post_resolver_preallocation_transformer_is_admitted() -> None:
    value = _saved()
    decisions = {x["id"]: x["decision"] for x in value["insertion_candidates"]}
    assert decisions["post-resolver-pre-birth-allocation-pure-request-transformer"] == "ADMIT_ENGINEERING"
    assert decisions["inside-action-conflict-resolver-before-or-during-capacity-arbitration"] == "REJECT"
    assert decisions["post-birth-allocation-parentage-rewrite"] == "REJECT"
    assert decisions["post-commit-genetic-parentage-rewrite"] == "REJECT"


def test_pairing_schema_is_exact_local_role_neutral_and_parameter_free() -> None:
    value = _saved()
    producer = value["admitted_producer_contract"]
    pairing = value["pairing_contract"]
    assert producer["config_default"] == "disabled"
    assert producer["enabled_schema"] == MODULE.PAIRING_SCHEMA
    assert producer["additional_radius_parameter"] is False
    assert producer["pair_probability_parameter"] is False
    assert producer["mate_preference_parameter"] is False
    assert pairing["locality"] == "periodic wrapped Chebyshev cell distance <= 1 (fixed 3x3 neighborhood)"
    for key in ("lineage_filter", "genotype_filter", "fitness_filter", "social_filter", "knowledge_filter", "goal_or_query_filter"):
        assert pairing[key] is False
    MODULE.source_token_audit()


def test_physical_birth_and_cost_ownership_is_unchanged() -> None:
    value = _saved()["birth_and_cost_contract"]
    for key in (
        "birth_count_changed", "accepted_request_rows_changed", "physical_parent_rows_changed",
        "physical_parent_position_endowment_owner_changed", "capacity_arbitration_changed",
        "resolution_energy_cost_changed", "ordinary_parent_energy_debit_changed",
        "ordinary_parent_fertility_debit_changed", "passive_donor",
    ):
        assert value[key] is False
    assert value["paired_actor_existing_births_preserved"] is True
    assert value["unpaired_births"] == "remain exact single-parent"


def test_ancestry_is_endpoint_observer_not_selection_or_lineage_owner() -> None:
    value = _saved()["ancestry_observer_contract"]
    assert value["simulation_endpoint"] == "last_birth_ancestry_events"
    assert value["legacy_lineage_id_used"] is False
    assert value["selection_progress_consumes_event"] is False
    assert value["persistent_unbounded_ancestry_dag"] is False
    assert value["reset_on_no_birth"] is True


def test_engineering_admission_does_not_authorize_scientific_activation() -> None:
    value = _saved()
    admission = value["admission"]
    assert admission["producer_engineering_admitted"] is True
    assert admission["next_engineering"] == "ENGINEER_DEFAULT_OFF_LOCAL_RECIPROCAL_ACCEPTED_REPRODUCTION_PAIRING_PRODUCER"
    assert admission["planned_engineering_version"] == "0.276.0"
    assert admission["bounded_full_required"] is True
    assert admission["scientific_runtime_activation_authorized"] is False
    boundary = value["boundaries"]
    assert boundary["posthoc_supply_threshold"] is False
    assert boundary["selection_qualification"] is boundary["V7_authorized"] is False
