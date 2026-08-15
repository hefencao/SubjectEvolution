import numpy as np

from se.experiments.subject_vm_rare_reproduction_sign_invasion_sg25 import _focal_entities
from se.experiments.subject_vm_rare_value_invasion_frequency_sg34 import (
    ARMS,
    RARE_FOCAL_COUNT,
    _arm_contract,
    _rare_focal_entities,
)


def test_sg34_rare_focal_is_single_nested_sg32_assignment() -> None:
    ids = np.arange(1001, 1049, dtype=np.uint64)
    for seed in (34001, 34002, 948602059):
        rare = _rare_focal_entities(ids, seed)
        standing = _focal_entities(ids, seed)
        assert len(rare) == RARE_FOCAL_COUNT == 1
        assert rare.issubset(standing)


def test_sg34_arms_preserve_empirical_probe_not_correct_value_label() -> None:
    assert ARMS == ("static-positive-rare", "neutral-rare-sham", "static-negative-rare")
    assert _arm_contract("static-positive-rare") == ("static-positive", False)
    assert _arm_contract("static-negative-rare") == ("static-negative", False)
    assert _arm_contract("neutral-rare-sham") == ("static-positive", True)
