from __future__ import annotations

from se.experiments import catalytic_endogenous_value_feedback_ingress_cut_sg52 as sg52c
from se.experiments import catalytic_endogenous_value_hidden_aperiodic_sg52 as sg52b


def test_sg52c_reuses_frozen_sg52b_world_identity() -> None:
    p = sg52b.parameters()
    assert p.cycles == 512
    assert sg52c.DEVELOPMENT_SEEDS == sg52b.DEVELOPMENT_SEEDS
    assert sg52c._regime_high is sg52b._regime_high
    assert sg52c._contest_slot is sg52b._contest_slot


def test_sg52c_parent_is_frozen_sg52b_negative() -> None:
    assert sg52c.PARENT_AUTHORITY == "3aa366cf571ff6be58aeb8502d421f8acb978698"
