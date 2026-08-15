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


def test_sg39_experience_development_changes_only_training_count() -> None:
    from dataclasses import asdict
    from se.experiments.subject_vm_original_attribution_experience_sg39 import ExperienceParameters,HORIZONS,DEVELOPMENT_SEEDS
    from se.experiments.subject_vm_original_thought_attribution_sg38 import Parameters as SG38Parameters
    assert HORIZONS == (48,96,192)
    assert DEVELOPMENT_SEEDS == (39001,39002)
    base=asdict(SG38Parameters(seeds=(39001,)))
    for horizon in HORIZONS:
        p=ExperienceParameters(seeds=(39001,),training_episodes=horizon); p.validate()
        d=asdict(p)
        assert d.pop("training_episodes") == horizon
        b=dict(base); b.pop("training_episodes")
        assert d == b


def test_sg39_frozen_development_rejects_more_experience_as_sufficient_fix() -> None:
    d=json.loads(Path("studies/d1z_subject_vm_original_attribution_experience_sg39_v1/development/development_report.json").read_text(encoding="utf-8"))
    assert d["record_count"] == 24
    assert d["first_48_episode_prefix_exact_across_horizons"] is True
    by={s["horizon"]:s for s in d["summaries"]}
    assert by[192]["mean_absolute_noncausal_action_loss_correlation"] < by[48]["mean_absolute_noncausal_action_loss_correlation"]
    assert by[192]["mean_absolute_noncausal_edge_alignment"] > by[48]["mean_absolute_noncausal_edge_alignment"]
    assert by[192]["mean_absolute_noncausal_physical_gain"] > by[48]["mean_absolute_noncausal_physical_gain"]
    assert by[192]["noncausal_gain_bound_pass_count"] < by[48]["noncausal_gain_bound_pass_count"]
    assert all(s["causal_gain_floor_pass_count"] == 8 and s["causal_edge_floor_pass_count"] == 8 and s["pre_delayed_write_exact_count"] == 8 for s in d["summaries"])
