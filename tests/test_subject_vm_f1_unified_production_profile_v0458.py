from __future__ import annotations

from dataclasses import asdict, replace
import importlib.util
from pathlib import Path

from se.experiments import catalytic_feedback_network_incubation_f1 as F1
from se.subject_vm import (
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_FEEDBACK_INPUT_PORT_SCHEMA,
    SUBJECT_VM_NODE_LOCAL_MUTATION_LINKAGE_SCHEMA,
    SubjectVMNodeLocalMutationLinkageConfig,
    unified_subject_vm_capability_config,
)

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, relative: str):
    path = ROOT / relative
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _project_pre_migration_activation(current, historical):
    return replace(
        current,
        activation=replace(
            current.activation,
            input_port_schema=historical.activation.input_port_schema,
            candidate_argument_token_ports=historical.activation.candidate_argument_token_ports,
        ),
    )


def test_production_unified_capability_differs_from_v0458_only_by_admitted_migration() -> None:
    frozen = _load(
        "v0458_frozen_modern_owner",
        "studies/d1z_subject_vm_source_recall_match_query_capable_static_preconditioned_mediation_v2/contract.py",
    )
    current = unified_subject_vm_capability_config()
    historical = frozen.subject_vm_config()
    assert current.activation.input_port_schema == (
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_FEEDBACK_INPUT_PORT_SCHEMA
    )
    assert current.activation.candidate_argument_token_ports == (16, 17, 18, 22, 23)
    assert historical.activation.candidate_argument_token_ports == (16, 17, 18)
    assert asdict(_project_pre_migration_activation(current, historical)) == asdict(historical)


def test_f1_profiles_match_reviewed_modern_composition_plus_nglk_exactly() -> None:
    reviewed = _load(
        "v0458_reviewed_f1_composition",
        "studies/d1z_subject_vm_modern_f1_ecology_config_composition_review_v1/contract.py",
    )
    p = F1.Parameters()
    for profile in ("none", "standing", "ecological"):
        expected = replace(
            reviewed.composed_subject_vm_config(profile),
            node_local_mutation_linkage=SubjectVMNodeLocalMutationLinkageConfig(
                schema=SUBJECT_VM_NODE_LOCAL_MUTATION_LINKAGE_SCHEMA,
                enabled=True,
            ),
        )
        actual = F1._subject_vm_config(
            p, plasticity_enabled=True, mutation_profile=profile
        )
        assert actual.activation.input_port_schema == (
            SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_FEEDBACK_INPUT_PORT_SCHEMA
        )
        assert actual.activation.candidate_argument_token_ports == (16, 17, 18, 22, 23)
        assert asdict(_project_pre_migration_activation(actual, expected)) == asdict(expected)


def test_f1_standing_and_ecological_share_capability_and_preserve_rates() -> None:
    p = F1.Parameters()
    standing = F1._subject_vm_config(
        p, plasticity_enabled=True, mutation_profile="standing"
    )
    ecological = F1._subject_vm_config(
        p, plasticity_enabled=True, mutation_profile="ecological"
    )
    assert standing.activation == ecological.activation
    assert standing.trace == ecological.trace
    assert standing.thought_event == ecological.thought_event
    assert standing.node_local_mutation_linkage == ecological.node_local_mutation_linkage
    assert standing.node_local_mutation_linkage.enabled is True
    assert standing.topology_evolution.mutation_probability == 0.75
    assert ecological.topology_evolution.mutation_probability == 0.01
    assert standing.feedback_ingress.evolution.mutation_probability == 0.75
    assert ecological.feedback_ingress.evolution.mutation_probability == 0.01
    assert standing.feedback_plasticity.evolution.mutation_probability == 0.75
    assert ecological.feedback_plasticity.evolution.mutation_probability == 0.01
    for cfg in (standing, ecological):
        top = cfg.topology_evolution
        assert top.node_expression_probability == 0.0
        assert top.edge_expression_probability == 0.0
        assert top.node_output_probability == 0.0
        assert top.node_input_probability == 0.65
        assert top.node_trace_probability == 0.65
        assert top.node_modulation_probability == 0.65


def test_actual_f1_formal_and_standing_paths_consume_same_production_builder() -> None:
    source = (ROOT / "src/se/experiments/catalytic_feedback_network_incubation_f1.py").read_text(
        encoding="utf-8"
    )
    selection = (
        ROOT
        / "src/se/experiments/catalytic_feedback_network_incubation_f1_within_world_selection.py"
    ).read_text(encoding="utf-8")
    assert 'subject_vm=_subject_vm_config(' in source
    assert 'mutation_profile="ecological"' in source
    assert 'variation_cfg = _subject_vm_config(' in source
    assert 'mutation_profile="standing"' in source
    assert '_formal_cfg,' in selection
    assert '_prime_learning_standing_variation,' in selection
    assert 'cfg = _formal_cfg(seed=seed, p=p)' in selection
    assert '_prime_learning_standing_variation(sim, donors, seed=seed, p=p)' in selection


def test_production_profile_has_no_study_import_and_global_nglk_remains_default_off() -> None:
    profile_source = (ROOT / "src/se/subject_vm/profiles.py").read_text(encoding="utf-8")
    f1_source = (
        ROOT / "src/se/experiments/catalytic_feedback_network_incubation_f1.py"
    ).read_text(encoding="utf-8")
    assert "studies/" not in profile_source
    assert "studies/" not in f1_source
    assert SubjectVMNodeLocalMutationLinkageConfig().enabled is False
    assert unified_subject_vm_capability_config().node_local_mutation_linkage.enabled is False
