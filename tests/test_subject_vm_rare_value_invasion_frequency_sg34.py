import numpy as np

from se.experiments.subject_vm_rare_reproduction_sign_invasion_sg25 import _focal_entities
from se.experiments.subject_vm_rare_value_invasion_frequency_sg34 import (
    ARMS,
    RARE_FOCAL_COUNT,
    RARE_PLACEMENTS,
    _arm_contract,
    _rare_focal_entities,
)


def test_sg34_rare_focal_is_single_nested_sg32_assignment() -> None:
    ids = np.arange(1001, 1049, dtype=np.uint64)
    for seed in (34001, 34002, 948602059):
        standing = _focal_entities(ids, seed)
        rare_union = set()
        for placement_index in RARE_PLACEMENTS:
            rare = _rare_focal_entities(ids, seed, placement_index)
            assert len(rare) == RARE_FOCAL_COUNT == 1
            assert rare.issubset(standing)
            rare_union |= rare
        assert rare_union == standing


def test_sg34_arms_preserve_empirical_probe_not_correct_value_label() -> None:
    assert ARMS == ("static-positive-rare", "neutral-rare-sham", "static-negative-rare")
    assert _arm_contract("static-positive-rare") == ("static-positive", False)
    assert _arm_contract("static-negative-rare") == ("static-negative", False)
    assert _arm_contract("neutral-rare-sham") == ("static-positive", True)

def test_sg34_single_placement_development_is_frozen_as_exposure_failure_not_selection_negative() -> None:
    import json
    from pathlib import Path
    d = json.loads(Path(
        "studies/d1z_subject_vm_rare_value_invasion_frequency_sg34_v1/development/sg34_single_placement_development_report.json"
    ).read_text(encoding="utf-8"))
    assert d["formal"] is False
    assert d["all_structural_health"] is True
    assert d["all_rare_focal_nested_in_sg32"] is True
    zero = next(source for source in d["sources"] if source["seed"] == 34001)
    assert all(zero["raw"][arm]["births"]["focal"] == 0 for arm in ARMS)
    assert zero["static_positive"]["final_effect_vs_neutral"] == 0.0
    assert zero["static_negative"]["final_effect_vs_neutral"] == 0.0

def test_sg34_uses_all_eight_frozen_sg32_founders_as_separate_rare_worlds() -> None:
    assert RARE_PLACEMENTS == tuple(range(8))

def test_sg34_replicated_rare_exposure_covers_frozen_eight_founder_set() -> None:
    import json
    from pathlib import Path
    d = json.loads(Path(
        "studies/d1z_subject_vm_rare_value_invasion_frequency_sg34_v1/development/sg34_placement_development_report.json"
    ).read_text(encoding="utf-8"))
    assert d["formal"] is False
    assert d["rare_frequency_per_world"] == "1/48"
    assert d["placement_count_per_source"] == 8
    assert d["all_founder_unions_exact"] is True
    by_seed = {source["seed"]: source for source in d["sources"]}
    assert by_seed[34001]["exposed_placement_count"] == 7
    assert by_seed[34001]["total_focal_births"] == 34
    assert by_seed[34002]["exposed_placement_count"] == 8
    assert by_seed[34002]["total_focal_births"] == 67
