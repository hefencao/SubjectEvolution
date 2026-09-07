from __future__ import annotations

import json
from pathlib import Path

from studies.knowledge_natural_horizontal_u0_composition_review_v1.review import build_candidate, build_review

HERE = Path(__file__).resolve().parent


def test_review_exact() -> None:
    value = build_review()
    assert value == json.loads((HERE / "review.json").read_text())
    assert value["source_fact_passed"] == value["source_fact_total"]
    assert value["review_contract_passed"] == value["review_contract_total"]
    assert value["u0_subject_vm"]["NGLK_enabled"] is False
    assert value["u0_subject_vm"]["topology"]["node_input_address_mutation_schema"] == "legacy-flat-v1"
    assert value["next_preflight_contract"]["schema_factorized_operations_treatment"] is False
    assert value["world_scientific_scale_selected"] is False
    assert value["new_mechanism_admitted"] is False
    assert value["simulation_runs"] == 0


def test_candidate_valid_and_minimum_surface() -> None:
    base, candidate = build_candidate()
    assert base.information == candidate.information
    assert base.policy == candidate.policy
    assert base.entities == candidate.entities
    assert candidate.subject_vm.node_local_mutation_linkage.enabled is False
    assert candidate.subject_vm.epistemic_readback.enabled is False
