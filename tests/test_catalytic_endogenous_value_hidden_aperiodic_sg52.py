from __future__ import annotations

from se.experiments import catalytic_endogenous_value_hidden_aperiodic_sg52 as sg52b
from se.experiments import catalytic_hidden_aperiodic_feedback_identifiability_sg52 as sg52a


def test_sg52b_uses_same_hidden_schedule_owner() -> None:
    p = sg52b.parameters()
    first = sg52b._context_schedule(52101, p)
    second = sg52a.hidden_schedule(52101, p.cycles)
    assert first["fingerprint"] == second["fingerprint"]
    assert first["balanced_high_low"] is True
    assert first["subject_visible"] is False
    assert first["feedback_consumer"] is False


def test_sg52b_contest_slot_uses_hidden_regime_but_not_subject_path() -> None:
    p = sg52b.parameters()
    assert isinstance(sg52b._contest_slot(52101, 0, 0, p), bool)
    context = sg52b._context_schedule(52101, p)
    assert context["policy_consumer"] is False
    assert context["subject_graph_consumer"] is False


def test_sg52b_development_identity_is_frozen() -> None:
    assert sg52b.DEVELOPMENT_SEEDS == (52101, 52102)
    assert sg52b.DEVELOPMENT_CYCLES == 512
    p = sg52b.parameters()
    assert p.founders == 64
    assert p.objects_per_cycle == 32
    assert p.experience_density_multiplier == 2
