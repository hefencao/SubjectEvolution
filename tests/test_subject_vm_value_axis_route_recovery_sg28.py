from pathlib import Path

import numpy as np

from se.experiments.subject_vm_value_axis_route_recovery_sg28 import SCHEMA, STATUS, audit

SG19 = "studies/d1z_subject_vm_denovo_context_joint_value_formation_sg19_v1/formal/sg19_formal_assessment.json"
SG25 = "studies/d1z_subject_vm_rare_reproduction_sign_invasion_sg25_v1/formal/sg25_formal_assessment.json"


def test_sg28_freezes_sign_agnostic_route_recovery_from_frozen_evidence(tmp_path: Path) -> None:
    out = audit(sg19_assessment_path=SG19, sg25_assessment_path=SG25, output=tmp_path / "sg28.json")
    assert out["schema"] == SCHEMA
    assert out["status"] == STATUS
    assert out["observer_only"] is True and out["reruns_world"] is False
    acq = out["sg19_axis_evidence"]["acquisition"]
    rep = out["sg19_axis_evidence"]["reproduction"]
    assert acq["learning_specific_gap_positive_count"] == 8
    assert np.isclose(acq["mean_learning_specific_enrichment_gap"], 0.6542121650694709)
    assert rep["learning_specific_gap_positive_count"] == 5
    assert rep["learning_specific_gap_negative_count"] == 3
    assert np.isclose(rep["mean_learning_specific_enrichment_gap"], 0.03243215118215121)
    assert rep["positive_enrichment_positive_count"] == 3


def test_sg28_does_not_relabel_reproduction_cost_or_rescue_positive_sign(tmp_path: Path) -> None:
    out = audit(sg19_assessment_path=SG19, sg25_assessment_path=SG25, output=tmp_path / "sg28.json")
    fact = out["reproduction_objective_fact"]
    assert fact["fact_coordinate"] == "resolution_energy_cost"
    assert fact["objective_fact_encodes_good_bad"] is False
    assert fact["fixed_positive_sign_is_value_authority"] is False
    surface = out["sg25_controlled_reproduction_sign_surface"]
    assert surface["positive_vs_neutral_positive_count"] == 3
    assert surface["negative_vs_neutral_negative_count"] == 7
    assert surface["stable_winner_sign"] is None
    assert surface["winner_candidates"] == {"positive": False, "negative": False, "neutral": False}
    route = out["route_decision"]
    assert route["static_reproduction_positive_is_known_correct_direction"] is False
    assert route["continue_later_turnover_as_primary_value_system_route"] is False


def test_sg28_readme_preserves_realign_boundaries() -> None:
    text = Path("studies/d1z_subject_vm_value_axis_route_recovery_sg28_v1/README.md").read_text(encoding="utf-8")
    assert "Objective-Fact `resolution_energy_cost`" in text
    assert "不重跑世界" in text
    assert "context-conditioned graph-owned value interpretation" in text
    assert "SG-26 / SG-27" in text
