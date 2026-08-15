import json
from pathlib import Path

import numpy as np

from se.experiments.subject_vm_context_value_selection_conversion_sg33 import assemble


def test_sg33_frozen_sg32_decomposition_localizes_selection_loss_after_birth() -> None:
    out = Path("/tmp/sg33-selection-conversion-test.json")
    audit = assemble(
        report_path="studies/d1z_subject_vm_context_value_selection_identifiability_sg32_v1/formal/sg32_formal_report.json",
        assessment_path="studies/d1z_subject_vm_context_value_selection_identifiability_sg32_v1/formal/sg32_formal_assessment.json",
        output=out,
    )
    assert audit["status"] == "OBSERVER-ROUTE-RECOVERY-PROXIMAL-BIRTH-WINNER-LOST-BEFORE-LINEAGE"
    assert audit["observer_only"] is True
    assert audit["world_rerun"] is False
    assert audit["birth_stable_winner_candidates"] == ["static-positive"]
    assert audit["frozen_final_stable_winner_candidates"] == []
    assert audit["route_recovery"]["proximal_birth_selection_gradient_established"] is True
    assert audit["route_recovery"]["selection_loss_localized_after_birth_leverage"] is True
    assert audit["route_recovery"]["lifecycle_owner_qualified"] is False
    assert audit["route_recovery"]["frequency_dependence_qualified"] is False
    sp = audit["birth_pairwise_winner_assessment"]["static-positive"]["rivals"]
    assert sp["neutral"]["positive_source_count"] == 7
    assert np.isclose(sp["neutral"]["mean_log_effect"], 0.10156658224790582)
    assert sp["neutral"]["passed"] is True
    assert all(item["passed"] for item in sp.values())
    assert audit["birth_top_source_counts"]["static-positive"] == 7
    assert audit["final_top_source_counts"]["static-positive"] == 3
