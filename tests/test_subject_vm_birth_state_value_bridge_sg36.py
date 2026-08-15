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
