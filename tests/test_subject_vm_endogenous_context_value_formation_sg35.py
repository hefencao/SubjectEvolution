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
