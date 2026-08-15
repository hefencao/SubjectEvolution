from pathlib import Path

from se.experiments.subject_vm_birth_state_horizon_audit_sg37 import CHECKPOINTS, MAX_FOLLOWUP_TICKS


def test_sg37_horizon_contract_only_extends_observation() -> None:
    assert CHECKPOINTS == (300, 450, 600)
    assert MAX_FOLLOWUP_TICKS == 600
    source = Path("src/se/experiments/subject_vm_birth_state_horizon_audit_sg37.py").read_text(encoding="utf-8")
    assert "checkpoint_300_exact_frozen_sg36" in source
    assert "assess_formal_report" in source
    assert "OBSERVER-HORIZON-STABLE-SG36-BOUNDARY" in source
    assert "newborn_energy" not in source
    assert "mutation_rate" not in source


def test_sg37_requires_frozen_arm_exactness_before_extension_is_accepted() -> None:
    source = Path("src/se/experiments/subject_vm_birth_state_horizon_audit_sg37.py").read_text(encoding="utf-8")
    assert 'checkpoint_300_sha256 == expected_checkpoint_300_payload_sha256' in source
    assert "SG-37 300-tick checkpoint diverged from frozen SG-36 arm" in source
    assert 'checkpoint_300_payload_sha256' in source
    assert "SG-37 assembled 300 source report diverged from frozen SG-36 report" in source


def test_sg37_frozen_development_keeps_300_exact_and_records_survivor_drift() -> None:
    import json
    report=json.loads(Path("studies/d1z_subject_vm_birth_state_horizon_audit_sg37_v1/development/sg37_horizon_development_report.json").read_text(encoding="utf-8"))
    assert report["status"] == "DEVELOPMENT-HORIZON-SENSITIVITY-OBSERVED"
    assert report["checkpoint_300_exact_arm_count"] == 6
    by_placement={r["placement"]:r for r in report["records"]}
    assert all(abs(by_placement[0]["checkpoints"][cp]["static_positive_vs_neutral"]) < 1e-12 for cp in ("300","450","600"))
    p7=by_placement[7]["checkpoints"]
    assert p7["300"]["static_positive_vs_neutral"] > 0.0
    assert p7["600"]["static_positive_vs_neutral"] < -0.20
    assert p7["600"]["neutral_vs_static_negative"] > 0.70


def test_sg37_formal_operator_is_fresh_full_rerun_capable() -> None:
    source=Path("studies/d1z_subject_vm_birth_state_horizon_audit_sg37_v1/run_formal_fresh_processes.py").read_text(encoding="utf-8")
    assert "--max-workers" in source
    assert "dest.unlink()" in source
    assert "expected_worlds" in source
    assert "assemble" in source


def test_sg37_target_verifier_binds_sg36_target_and_development_identity() -> None:
    source=Path("src/se/experiments/subject_vm_birth_state_horizon_audit_sg37.py").read_text(encoding="utf-8")
    assert "verify_sg36_target" in source
    assert 'target["sg36_target_sha256"]' in source
    assert 'target["development_report_sha256"]' in source


def test_sg37_frozen_target_binds_full_192_world_panel() -> None:
    from se.experiments.subject_vm_birth_state_horizon_audit_sg37 import verify_target
    target=verify_target("protocols/targets/subject_vm_birth_state_horizon_audit_sg37_v1.json")
    assert target["target_sha256"] == "90a3fa34de4c11f57b2bd96eb563192dba185236a40a82ba548b290618e6a5f6"
    assert target["checkpoints"] == [300,450,600]
    assert len(target["checkpoint_300_payload_sha256"]) == 192


def test_sg37_frozen_formal_keeps_gate_boundary_stable_without_claiming_effect_convergence() -> None:
    import json
    report=json.loads(Path("studies/d1z_subject_vm_birth_state_horizon_audit_sg37_v1/formal/sg37_horizon_audit_report.json").read_text(encoding="utf-8"))
    assert report["status"] == "OBSERVER-HORIZON-STABLE-SG36-BOUNDARY"
    assert report["checkpoint_300_exact_arm_count"] == 192
    assert report["checkpoint_300_source_report_exact"] is True
    cps={c["checkpoint"]:c for c in report["checkpoints"]}
    assert [cps[cp]["sg36_gate_status"] for cp in (300,450,600)] == ["NOT-QUALIFIED-NEWBORN-STATE-SELECTION-GRADIENT"]*3
    a600=cps[600]["sg36_gate_assessment"]
    assert a600["exposure_qualified_source_count"] == 7
    assert [a600["contrasts"][k]["positive_source_count"] for k in ("static_positive_vs_neutral","neutral_vs_static_negative","static_positive_vs_static_negative")] == [3,6,5]
    assert a600["contrasts"]["neutral_vs_static_negative"]["mean_effect"] < 0.10
    assert all(not a600["contrasts"][k]["passes"] for k in a600["contrasts"])
    assert report["claim_boundary"].startswith("horizon sufficiency")
