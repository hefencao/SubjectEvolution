from __future__ import annotations

import json
from pathlib import Path

from studies.cognition_subject_vm_post86d_compositional_drive_evolvability_boundary_review_v1.review import build_review

HERE = Path(__file__).resolve().parent


def test_review_exact() -> None:
    value = build_review()
    assert value == json.loads((HERE / "review.json").read_text())
    assert value["source_fact_passed"] == value["source_fact_total"]
    assert value["review_contract_passed"] == value["review_contract_total"]
    assert value["capacity_review"]["representation_hard_capacity_gap_identified"] is False
    assert value["innovation_review"]["innovation_drive_alignment_sparse_supported"] is True
    assert value["innovation_review"]["innovation_mechanism_missing_identified"] is False
    assert value["selection_review"]["v0465_stable_general_positive_selection_gradient_supported"] is False
    assert value["next_observer_contract"]["profile"] == "ORDINARY_86D_KNOWLEDGE_OFF_U0"
    assert value["new_mechanism_admitted"] is False
    assert value["simulation_runs"] == 0
