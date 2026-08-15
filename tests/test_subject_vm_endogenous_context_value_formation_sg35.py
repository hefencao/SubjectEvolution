import numpy as np

from se.experiments.subject_vm_endogenous_context_value_formation_sg35 import (
    ACTION_NODES,
    ARMS,
    CONTEXT_GRID,
    DevelopmentParameters,
    PHENOTYPE_NAMES,
    _phenotype_name,
    _topology_evolution,
)
from se.policy import Action


def test_sg35_action_substrate_and_controls_are_symmetric_and_value_free() -> None:
    assert ACTION_NODES == tuple(range(len(Action)))
    assert ARMS == ("mutation-intact", "mutation-write-cut", "mutation-fact-cut", "zero-mutation-intact")
    assert CONTEXT_GRID == (0.1, 0.3, 0.5, 0.7, 0.9)
    assert PHENOTYPE_NAMES == (
        "neutral", "static-positive", "static-negative", "crossing-increasing", "crossing-decreasing", "other"
    )


def test_sg35_reuses_sg31_ordinary_mutation_owner_only() -> None:
    p=DevelopmentParameters(); p.validate(); cfg=_topology_evolution(p,enabled=True)
    assert cfg.mutation_probability == 0.75
    assert cfg.edge_parameter_probability == 0.65
    assert cfg.node_modulation_probability == 0.65
    assert cfg.node_expression_probability == 0.0
    assert cfg.node_input_probability == 0.0
    assert cfg.node_output_probability == 0.0
    assert cfg.edge_expression_probability == 0.0
    assert cfg.edge_routing_probability == 0.0


def test_sg35_observer_phenotype_labels_are_exhaustive_not_targets() -> None:
    assert _phenotype_name(np.zeros(5)) == "neutral"
    assert _phenotype_name(np.ones(5)) == "static-positive"
    assert _phenotype_name(-np.ones(5)) == "static-negative"
    assert _phenotype_name(np.asarray([-1.0,-0.5,0.0,0.5,1.0])) == "crossing-increasing"
    assert _phenotype_name(np.asarray([1.0,0.5,0.0,-0.5,-1.0])) == "crossing-decreasing"
    assert _phenotype_name(np.asarray([0.0,0.1,0.2,0.3,0.4])) == "other"


def test_sg35_feedback_exposure_audit_is_observer_only_contract() -> None:
    # Exposure accounting may describe which already-existing phenotype received
    # ordinary feedback, but it is never a mutation/selection input or target.
    from pathlib import Path
    source = Path("src/se/experiments/subject_vm_endogenous_context_value_formation_sg35.py").read_text(encoding="utf-8")
    assert '"phenotype_feedback_audit"' in source
    assert '"nonneutral_feedback_exposure"' in source
    assert '"phenotype_action_resolution_audit"' in source
    assert 'observer_output_enters_subject_path":False' in source
    assert "correct_sign_used\":False" in source
    assert "correct_action_used\":False" in source


def test_sg35_frozen_300tick_development_is_sparse_exposure_diagnostic() -> None:
    import json
    from pathlib import Path
    report=json.loads(Path("studies/d1z_subject_vm_endogenous_context_value_formation_sg35_v1/development/sg35_300tick_development_report.json").read_text(encoding="utf-8"))
    assert report["formal"] is False
    assert [s["seed"] for s in report["sources"]] == [35011,35012]
    expected=[(10,4,2),(12,1,1)]
    for source,(births,events,entities) in zip(report["sources"],expected,strict=True):
        intact=source["arms"]["mutation-intact"]
        cut=source["arms"]["mutation-write-cut"]
        fact=source["arms"]["mutation-fact-cut"]
        zero=source["arms"]["zero-mutation-intact"]
        exp=intact["nonneutral_feedback_exposure"]
        assert (exp["births"],exp["feedback_routed_events"],exp["unique_feedback_entities"]) == (births,events,entities)
        assert exp["feedback_routed_events"] == exp["nonzero_modulation_events"] == exp["plasticity_update_events"]
        assert intact["nonneutral_parent_inheritance"]["same_phenotype_fraction"] == 1.0
        assert fact["nonneutral_feedback_exposure"]["feedback_routed_events"] == 0
        assert fact["nonneutral_feedback_exposure"]["plasticity_update_events"] == 0
        assert cut["write_cut_retained_learning_zero"] is True
        assert zero["birth_phenotypes"]["neutral"] == zero["total_births"]
        assert sum(zero["birth_phenotypes"][k] for k in PHENOTYPE_NAMES if k != "neutral") == 0


def test_sg35_long_horizon_development_changes_only_seed_and_horizon_contract() -> None:
    from dataclasses import asdict
    from se.experiments.subject_vm_endogenous_context_value_formation_sg35 import (
        LONG_HORIZON_DEVELOPMENT_SEEDS,
        LONG_HORIZON_TICKS,
        _long_horizon_parameters,
    )
    assert LONG_HORIZON_DEVELOPMENT_SEEDS == (35111,35112)
    assert LONG_HORIZON_TICKS == 500
    base=asdict(DevelopmentParameters())
    long=asdict(_long_horizon_parameters())
    assert long.pop("seeds") == LONG_HORIZON_DEVELOPMENT_SEEDS
    assert long.pop("horizon_ticks") == LONG_HORIZON_TICKS
    base.pop("seeds"); base.pop("horizon_ticks")
    assert long == base
