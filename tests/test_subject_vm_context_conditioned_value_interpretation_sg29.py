import json
from pathlib import Path

from se.experiments.subject_vm_context_conditioned_value_interpretation_sg29 import (
    BASE_CONFIG,
    Parameters,
    _run_seed,
    _source_assessment,
    verify_target,
)

TARGET = "protocols/targets/subject_vm_context_conditioned_value_interpretation_sg29_v1.json"


def test_sg29_target_is_preregistered_and_source_bound() -> None:
    p, identity = verify_target(TARGET)
    assert len(p.seeds) == 8
    assert p.subjects == 128
    assert identity["target_schema"].endswith("sg29-target-v1")


def test_sg29_one_source_closes_context_fact_plasticity_chain() -> None:
    p, _ = verify_target(TARGET)
    one = Parameters(**{**p.__dict__, "seeds": (p.seeds[0],)})
    arms = _run_seed((str(Path(BASE_CONFIG).resolve()), int(one.seeds[0]), one))
    assessment = _source_assessment(int(one.seeds[0]), arms, one)
    assert assessment["qualified"] is True
    intact = arms["intact"]
    assert intact["low_modulation"] == {"count": 64, "min": -1.0, "max": -1.0, "mean": -1.0}
    assert intact["high_modulation"] == {"count": 64, "min": 1.0, "max": 1.0, "mean": 1.0}
    assert intact["same_context_selected_probability_delta_low_pair"]["max"] < 0.0
    assert intact["same_context_selected_probability_delta_high_pair"]["min"] > 0.0
    assert intact["opposite_context_selected_probability_delta_pair"]["max"] == 0.0
    assert arms["context-input-cut"]["raw_learned_edge_delta_l1"] == 0.0
    assert arms["fact-path-cut"]["raw_learned_edge_delta_l1"] == 0.0
    assert arms["plasticity-write-cut"]["retained_learned_edge_delta_l1"] == 0.0


def test_sg29_target_does_not_name_correct_action_or_value_sign() -> None:
    target = json.loads(Path(TARGET).read_text(encoding="utf-8"))
    contract = target["scientific_boundary"]
    assert contract["objective_fact_encodes_good_bad"] is False
    assert contract["correct_action_in_subject_path"] is False
    assert contract["experiment_side_context_sign_selector"] is False
    assert contract["controlled_graph_fixture_is_evolved_value_claim"] is False


def test_sg29_readme_preserves_unified_graph_scope() -> None:
    text = Path("studies/d1z_subject_vm_context_conditioned_value_interpretation_sg29_v1/README.md").read_text(encoding="utf-8")
    assert "主体图统一能力实验重新对齐" in text
    assert "body-energy-ratio" in text
    assert "resolution_energy_cost = +1" in text
    assert "controlled-value middleware" in text
    assert "不得把 positive result" in text


def test_sg29_frozen_formal_qualifies_component_not_evolved_value() -> None:
    assessment = json.loads(
        Path("studies/d1z_subject_vm_context_conditioned_value_interpretation_sg29_v1/formal/sg29_formal_assessment.json").read_text(encoding="utf-8")
    )
    assert assessment["qualified"] is True
    assert assessment["qualified_source_count"] == assessment["source_count"] == 8
    assert assessment["status"] == "QUALIFIED-CONTEXT-CONDITIONED-GRAPH-OWNED-VALUE-INTERPRETATION-COMPONENT"
    assert assessment["evolved_context_value_qualified"] is False
    assert assessment["designer_reward_used"] is False
    assert assessment["correct_action_used_in_subject_path"] is False
    assert all(source["qualified"] for source in assessment["sources"])
