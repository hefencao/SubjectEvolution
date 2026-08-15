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
    assert 'checkpoints["300"] == frozen["payload"]' in source
    assert "SG-37 300-tick checkpoint diverged from frozen SG-36 arm" in source
    assert "SG-37 assembled 300 source report diverged from frozen SG-36 report" in source
