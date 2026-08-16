import pytest

from se.experiments.catalytic_hidden_aperiodic_graph_owned_value_longrun_formal_sg52_diagnosis import (
    semantic_context_adaptation,
)
from se.policy import Action


def _record(recoding: str):
    rest = int(Action.REST)
    signal = int(Action.SIGNAL)
    high_i = [0] * len(Action); low_i = [0] * len(Action)
    high_c = [0] * len(Action); low_c = [0] * len(Action)
    # Intact uses REST more in high than low; cut is exactly balanced.
    high_i[rest], high_i[signal] = 8, 2
    low_i[rest], low_i[signal] = 2, 8
    high_c[rest], high_c[signal] = 5, 5
    low_c[rest], low_c[signal] = 5, 5
    return {
        "recoding": recoding,
        "cohort_accounting": {
            "intact": {"response_action_counts_high": high_i, "response_action_counts_low": low_i},
            "write-cut": {"response_action_counts_high": high_c, "response_action_counts_low": low_c},
        },
    }


def test_semantic_context_observer_follows_action_recoding():
    rest = semantic_context_adaptation(_record("rest-contained"))
    signal = semantic_context_adaptation(_record("signal-contained"))
    assert rest["contained_action"] == int(Action.REST)
    assert signal["contained_action"] == int(Action.SIGNAL)
    assert rest["intact_minus_cut_context_adaptation_contrast"] == pytest.approx(0.6)
    assert signal["intact_minus_cut_context_adaptation_contrast"] == pytest.approx(-0.6)
