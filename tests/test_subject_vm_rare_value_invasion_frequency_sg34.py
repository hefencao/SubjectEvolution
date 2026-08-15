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


def _synthetic_source(seed: int, pos_birth: float, neg_birth: float, pos_final: float, neg_final: float, freq_final: float, freq_conv: float):
    return {
        "seed": seed,
        "structural_health": True,
        "founder_union_equals_sg32_focal_set": True,
        "neutral_exposed_placement_count": 8,
        "rare_aggregate": {
            "positive_birth_effect": pos_birth,
            "negative_birth_effect": neg_birth,
            "positive_vs_negative_birth_effect": pos_birth-neg_birth,
            "positive_final_effect": pos_final,
            "negative_final_effect": neg_final,
            "positive_vs_negative_final_effect": pos_final-neg_final,
        },
        "frequency_comparison": {
            "positive_final_frequency_gain": freq_final,
            "positive_post_birth_conversion_frequency_gain": freq_conv,
        },
    }


def test_sg34_gate_reuses_directional_and_mean_strength_for_rare_ordering() -> None:
    from se.experiments.subject_vm_rare_value_invasion_frequency_sg34 import _gate
    values=[0.2]*6+[-0.05]*2
    g=_gate(values,minimum_directional_sources=6,minimum_mean_log_effect=0.10)
    assert g["positive_source_count"] == 6
    assert g["passed"] is True
    weak=_gate([0.11]*6+[-0.11]*2,minimum_directional_sources=6,minimum_mean_log_effect=0.10)
    assert weak["positive_source_count"] == 6
    assert weak["passed"] is False

def test_sg34_formal_target_is_frozen_and_reuses_sg32_seeds() -> None:
    import json
    from pathlib import Path
    from se.experiments.subject_vm_rare_value_invasion_frequency_sg34 import _load_formal_target
    path=Path("protocols/targets/subject_vm_rare_value_invasion_frequency_sg34_v1.json")
    target=_load_formal_target(path)
    sg32=json.loads(Path("protocols/targets/subject_vm_context_value_selection_identifiability_sg32_v1.json").read_text(encoding="utf-8"))
    assert target["formal_seeds"] == sg32["formal_seeds"]
    assert target["placements"] == list(range(8))
    assert target["formal_arms"] == list(ARMS)
    q=target["qualification"]
    assert q["required_structural_sources"] == 8
    assert q["required_exposure_sources"] == 8
    assert q["minimum_exposed_placements_per_source"] == 6
    assert q["minimum_directional_sources"] == 6
    assert q["minimum_mean_log_effect"] == 0.10
    assert target["correct_sign_used"] is False
    assert target["fitness_selector_used"] is False

def test_sg34_local_run_contract_requires_frozen_target_and_full_panel() -> None:
    from pathlib import Path
    text=Path("studies/d1z_subject_vm_rare_value_invasion_frequency_sg34_v1/LOCAL_RUN_COMMANDS.md").read_text(encoding="utf-8")
    assert "subject_vm_rare_value_invasion_frequency_sg34_v1.json" in text
    assert "--max-workers 24" in text
    assert "192/192" in text
    assert "不是 evidence" in text

def test_sg34_formal_result_is_frozen_as_rare_lineage_gradient_not_evolved_value() -> None:
    import json
    from pathlib import Path
    assessment = json.loads(Path(
        "studies/d1z_subject_vm_rare_value_invasion_frequency_sg34_v1/formal/sg34_formal_assessment.json"
    ).read_text(encoding="utf-8"))
    assert assessment["status"] == "QUALIFIED-RARE-INVASION-LINEAGE-GRADIENT"
    assert assessment["source_count"] == 8
    assert assessment["structural_health_count"] == 8
    assert assessment["exposure_qualified_source_count"] == 8
    assert assessment["rare_birth_ordering_qualified"] is True
    assert assessment["rare_lineage_ordering_qualified"] is True
    assert assessment["negative_frequency_dependent_conversion_qualified"] is False
    for gate in assessment["birth_ordering_gates"].values():
        assert gate["positive_source_count"] == 8
        assert gate["passed"] is True
    for gate in assessment["final_lineage_ordering_gates"].values():
        assert gate["positive_source_count"] == 8
        assert gate["passed"] is True
    assert assessment["frequency_conversion_gates"]["positive_final_rare_minus_standing"]["passed"] is False
    assert assessment["frequency_conversion_gates"]["positive_post_birth_conversion_rare_minus_standing"]["passed"] is False
    assert assessment["evolved_context_value_qualified"] is False
    assert assessment["correct_sign_used"] is False
    assert assessment["fitness_selector_used"] is False
