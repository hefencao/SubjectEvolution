from pathlib import Path

from studies.knowledge_epistemic_readback_natural_structural_supply_v1.contract import (
    DOWNSTREAM_SOURCE_SUPPORT_FLOOR_PER_PANEL,
    FIXED_BIRTHS,
    FOUNDER_COUNT,
    PANEL_SEEDS,
    PROJECT,
    RESULT_ROOT,
    TRAJECTORY_COUNT,
    build_target,
    ecological_readback_subject_vm_config,
    verify_target,
)

TARGET = Path(__file__).resolve().parent / 'target.json'


def test_target_identity_and_budget_are_frozen() -> None:
    v = verify_target(project=PROJECT, target=TARGET)
    assert v['independent_sources'] == 64
    assert v['trajectories'] == TRAJECTORY_COUNT == 6144
    assert v['fixed_births'] == FIXED_BIRTHS == 18432
    assert FOUNDER_COUNT == 1536
    assert PANEL_SEEDS['P1'] == tuple(range(650101, 650133))
    assert PANEL_SEEDS['P2'] == tuple(range(650133, 650165))


def test_target_rebuilds_exactly_without_consuming_fresh_supply() -> None:
    built = build_target(project=PROJECT)
    frozen = __import__('json').loads(TARGET.read_text(encoding='utf-8'))
    assert built == frozen
    assert built['execution_contract']['fresh_supply_runs_before_clean_prereg_commit'] == 0
    assert built['execution_contract']['simulation_runs'] == 0
    assert built['execution_contract']['simulation_step_calls'] == 0
    assert not RESULT_ROOT.exists()


def test_ecological_profile_reuses_existing_generic_scale() -> None:
    cfg = ecological_readback_subject_vm_config()
    assert cfg.topology_evolution.mutation_probability == 0.01
    assert cfg.feedback_ingress.evolution.mutation_probability == 0.01
    assert cfg.feedback_plasticity.evolution.mutation_probability == 0.01
    assert cfg.epistemic_readback.evolution.mutation_probability == 0.01
    assert cfg.epistemic_readback.evolution.port_mutation_probability == 0.65
    assert cfg.epistemic_readback.evolution.query_gate_mutation_probability == 0.65
    assert cfg.epistemic_readback.evolution.request_gate_mutation_probability == 0.65


def test_execution_has_no_positive_gate_and_downstream_readiness_is_source_level() -> None:
    target = __import__('json').loads(TARGET.read_text(encoding='utf-8'))
    e = target['estimands']
    assert e['minimum_positive_required_for_valid_execution'] == 0
    assert e['downstream_runtime_request_readiness_floor_per_32_source_panel'] == DOWNSTREAM_SOURCE_SUPPORT_FLOOR_PER_PANEL == 8
    assert target['independent_source_unit'] == 'seed'
    assert e['no_pool_widening'] and e['no_horizon_extension'] and e['no_seed_replacement']
    assert e['zero_result_is_not_impossible_supply']


def test_claim_boundary_stops_before_request_hit_and_utility() -> None:
    target = __import__('json').loads(TARGET.read_text(encoding='utf-8'))
    assert target['runtime_request_qualification'] is False
    assert target['knowledge_utility_qualification'] is False
    assert target['selection_qualification'] is False
    assert target['V7_authorized'] is False
