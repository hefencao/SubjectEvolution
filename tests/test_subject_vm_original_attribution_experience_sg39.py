import json
from pathlib import Path


def test_sg39_frozen_observer_points_to_experience_component_not_proxy_route() -> None:
    d=json.loads(Path("studies/d1z_subject_vm_original_attribution_experience_sg39_v1/observer/sg39_sg38_formal_experience_diagnosis.json").read_text(encoding="utf-8"))
    assert d["status"] == "OBSERVER-FINITE-EXPERIENCE-CONFOUNDING-STRONGLY-SUPPORTED"
    assert d["record_count"] == 32
    assert d["sg30_subject_episode_samples_per_record"] == 1536
    assert d["sg38_subject_episode_samples_per_record"] == 48
    assert d["correlation_to_noncausal_edge_alignment"]["pearson"] < -0.90
    assert d["correlation_to_noncausal_edge_alignment"]["r_squared"] > 0.85
    assert d["correlation_to_noncausal_physical_gain"]["pearson"] < -0.90
    assert d["interpretation_boundary"]["finite_experience_confounding_is_proven_sufficient_cause"] is False
    assert d["interpretation_boundary"]["structural_temporal_credit_defect_is_proven"] is False
    assert d["interpretation_boundary"]["observer_enters_subject_path"] is False
