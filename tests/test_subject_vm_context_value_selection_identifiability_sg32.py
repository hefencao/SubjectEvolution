import numpy as np

from se.experiments.subject_vm_context_value_selection_identifiability_sg32 import (
    CANDIDATES,
    CROSSING_CONTEXT_CENTER,
    DEVELOPMENT_SEEDS,
    _candidate_contract,
    _expected_modulation,
)
from se.experiments.subject_vm_denovo_context_joint_value_formation_sg19 import Parameters


def test_sg32_candidate_panel_is_sign_symmetric_and_has_neutral_midpoint_crossings() -> None:
    p = Parameters(seeds=(DEVELOPMENT_SEEDS[0],))
    assert CANDIDATES == ("static-positive", "static-negative", "crossing-increasing", "crossing-decreasing")
    assert CROSSING_CONTEXT_CENTER == 0.5
    for positive, negative in (("static-positive", "static-negative"), ("crossing-increasing", "crossing-decreasing")):
        pc = _candidate_contract(positive, p)
        nc = _candidate_contract(negative, p)
        assert pc[:2] == nc[:2]
        assert pc[2] == -nc[2]
        for ratio in (0.25, 0.5, 0.75):
            assert np.isclose(_expected_modulation(positive, ratio, p), -_expected_modulation(negative, ratio, p), atol=1e-7)
    assert _expected_modulation("static-positive", 0.25, p) > 0
    assert _expected_modulation("static-negative", 0.75, p) < 0
    assert np.isclose(_expected_modulation("crossing-increasing", 0.5, p), 0.0, atol=1e-7)
    assert _expected_modulation("crossing-increasing", 0.25, p) < 0
    assert _expected_modulation("crossing-increasing", 0.75, p) > 0
    assert _expected_modulation("crossing-decreasing", 0.25, p) > 0
    assert _expected_modulation("crossing-decreasing", 0.75, p) < 0


def test_sg32_candidate_contract_contains_no_declared_correct_phenotype() -> None:
    # The fixture enumerates the symmetric panel; winner identity belongs only
    # to later cross-source fitness assessment.
    assert set(CANDIDATES) == {"static-positive", "static-negative", "crossing-increasing", "crossing-decreasing"}
