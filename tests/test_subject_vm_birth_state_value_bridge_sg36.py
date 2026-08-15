from pathlib import Path

from se.experiments.subject_vm_birth_state_value_bridge_sg36 import (
    ARMS,
    BIRTH_PLACEMENTS,
    DevelopmentParameters,
    FOLLOWUP_TICKS,
    _arm_contract,
)


def test_sg36_birth_bridge_contract_is_fixed_and_sign_diagnostic_only() -> None:
    p=DevelopmentParameters(); p.validate()
    assert BIRTH_PLACEMENTS == tuple(range(8))
    assert FOLLOWUP_TICKS == 300
    assert ARMS == ("static-positive-newborn","neutral-newborn-sham","static-negative-newborn")
    assert _arm_contract("static-positive-newborn") == ("static-positive",False)
    assert _arm_contract("neutral-newborn-sham") == ("static-positive",True)
    assert _arm_contract("static-negative-newborn") == ("static-negative",False)


def test_sg36_intervention_is_post_birth_and_does_not_write_body_state() -> None:
    source=Path("src/se/experiments/subject_vm_birth_state_value_bridge_sg36.py").read_text(encoding="utf-8")
    assert "sim.last_birth_allocation" in source
    assert "base.clone" in source
    assert "newborn_body_state_unchanged" in source
    assert "sim.entities.energy[rows]" not in source
    assert '"correct_sign_used": False' in source
    assert '"fitness_selector_used": False' in source


def test_sg36_preinjection_exactness_is_a_hard_guard() -> None:
    source=Path("src/se/experiments/subject_vm_birth_state_value_bridge_sg36.py").read_text(encoding="utf-8")
    assert "pre_injection_projection_sha256" in source
    assert "SG-36 clone changed pre-injection state" in source
    assert '"pre_injection_exact_across_arms": True' in source

def test_sg36_frozen_development_has_matched_state_and_measurable_exposure() -> None:
    import json
    report=json.loads(Path("studies/d1z_subject_vm_birth_state_value_bridge_sg36_v1/development/sg36_development_report.json").read_text(encoding="utf-8"))
    assert report["formal"] is False
    assert [s["seed"] for s in report["sources"]] == [36001,36002]
    expected=[(4,4),(4,3)]
    for source,(eligible_placements,attempt_placements) in zip(report["sources"],expected,strict=True):
        assert len(source["bundles"]) == 8
        assert all(b["pre_injection_exact_across_arms"] and b["newborn_state_matched_across_arms"] for b in source["bundles"])
        neutral=[b["arms"]["neutral-newborn-sham"] for b in source["bundles"]]
        assert sum(a["focal_reproduction_eligible_decisions"] > 0 for a in neutral) == eligible_placements
        assert sum(a["focal_reproduction_attempts"] > 0 for a in neutral) == attempt_placements
        assert all(a["value_inheritance_mismatch"] == 0 and a["acquisition_gate_mismatch"] == 0 for b in source["bundles"] for a in b["arms"].values())

def test_sg36_formal_gate_separates_exposure_from_lineage_ordering() -> None:
    from se.experiments.subject_vm_birth_state_value_bridge_sg36 import (
        FORMAL_DIRECTIONAL_SOURCE_COUNT, FORMAL_MEAN_EFFECT_MIN,
        FORMAL_MIN_ATTEMPTED_PLACEMENTS, FORMAL_MIN_EXPOSED_PLACEMENTS,
        FORMAL_REQUIRED_EXPOSURE_SOURCES, assess_formal_report,
    )
    assert (FORMAL_MIN_EXPOSED_PLACEMENTS,FORMAL_MIN_ATTEMPTED_PLACEMENTS,FORMAL_REQUIRED_EXPOSURE_SOURCES)==(3,2,7)
    assert (FORMAL_DIRECTIONAL_SOURCE_COUNT,FORMAL_MEAN_EFFECT_MIN)==(6,0.10)
    good=[]
    for seed in range(8):
        good.append({
            "seed":seed,"structural_health":True,"exposure_qualified":True,
            "mean_effects":{"static_positive_vs_neutral":0.2,"neutral_vs_static_negative":0.2,"static_positive_vs_static_negative":0.4}
        })
    assert assess_formal_report({"sources":good})["status"] == "QUALIFIED-FOUNDER-TO-NEWBORN-RARE-LINEAGE-GRADIENT-BRIDGE"
    sparse=[dict(v) for v in good]; sparse[0]=dict(sparse[0],exposure_qualified=False); sparse[1]=dict(sparse[1],exposure_qualified=False)
    assert assess_formal_report({"sources":sparse})["status"] == "NOT-QUALIFIED-NEWBORN-STATE-EXPOSURE"

def test_sg36_target_verifier_binds_base_config_identity() -> None:
    source=Path("src/se/experiments/subject_vm_birth_state_value_bridge_sg36.py").read_text(encoding="utf-8")
    assert 'target["base_config_path"]' in source
    assert 'target["base_config_sha256"]' in source


def test_sg36_frozen_formal_negative_is_not_rewritten_as_exposure_failure() -> None:
    import json
    assessment=json.loads(Path("studies/d1z_subject_vm_birth_state_value_bridge_sg36_v1/formal/sg36_formal_assessment.json").read_text(encoding="utf-8"))
    report=json.loads(Path("studies/d1z_subject_vm_birth_state_value_bridge_sg36_v1/formal/sg36_formal_report.json").read_text(encoding="utf-8"))
    assert assessment["status"] == "NOT-QUALIFIED-NEWBORN-STATE-SELECTION-GRADIENT"
    assert assessment["structural_health_count"] == 8
    assert assessment["exposure_qualified_source_count"] == 7
    assert [assessment["contrasts"][k]["positive_source_count"] for k in ("static_positive_vs_neutral","neutral_vs_static_negative","static_positive_vs_static_negative")] == [5,4,4]
    neutral_exposed=sum(s["neutral_exposed_placement_count"] for s in report["sources"])
    neutral_attempted=sum(s["neutral_attempted_placement_count"] for s in report["sources"])
    assert (neutral_exposed,neutral_attempted) == (38,36)
    assert assessment["evolved_context_value_qualified"] is False
