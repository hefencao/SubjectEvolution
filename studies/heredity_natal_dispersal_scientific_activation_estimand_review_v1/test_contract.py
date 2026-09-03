from __future__ import annotations
import json
from pathlib import Path
import run_review as R


def test_review_rebuilds_exact() -> None:
    existing=json.loads((R.STUDY/'review.json').read_text())
    assert R.build()==existing
    assert existing['review_canonical_sha256']==R.canonical({k:v for k,v in existing.items() if k!='review_canonical_sha256'})


def test_zero_simulation_boundary() -> None:
    r=R.build(); e=r['execution_boundary']
    assert e['simulation_runs']==e['simulation_step_calls']==e['fresh_seed_reads']==e['formal_source_reruns']==0
    assert e['shared_runtime_changes']==e['parameter_changes']==0
    assert e['selection_qualification'] is e['V7_authorized'] is False


def test_calibration_is_source_owned_not_outcome_tuned() -> None:
    p=R.build()['physical_calibration']
    assert p['first_activation_max_distance_cells']==1.0
    assert p['first_activation_max_distance_world_units']==p['cell_width_world_units']==4.0
    assert p['first_activation_energy_per_distance']==p['ordinary_neutral_locomotion_energy_per_world_unit']
    assert p['mechanical_fixture_max_distance_used_as_science_parameter'] is False
    assert p['mechanical_fixture_energy_per_distance_used_as_science_parameter'] is False
    assert p['nearest_different_class_distance_used_to_choose_dose'] is False
    assert 0.0 < p['max_distance_debit_fraction_of_newborn_endowment'] < 0.25


def test_same_enabled_config_cut_is_only_admitted_design() -> None:
    rows={x['design']:x['decision'] for x in R.build()['arm_design_comparison']}
    assert rows['canonical_disabled_vs_enabled_config']=='REJECT_AS_FIRST_CAUSAL_ARM'
    assert rows['enabled_config_fixed_zero_or_low_tail_control']=='REJECT'
    assert rows['same_enabled_config_expression_cut']=='ADMIT_MECHANICAL_PREFLIGHT_ONLY'
    c=R.build()['prospective_causal_contract']
    assert c['tail_genotype_mutation_recombination_same_both_arms'] is True
    assert c['expression_cut_mechanically_qualified'] is c['fresh_science_authorized'] is False


def test_estimands_keep_mechanism_and_ecology_separate() -> None:
    layers=R.build()['estimand_layers']
    assert layers['spatial_mechanism'] and layers['ecological_cost'] and layers['heredity_consequence_secondary_only']
    assert 'not a substitute' in layers['rule']


def test_next_is_preflight_not_science_execution() -> None:
    r=R.build()
    assert r['next_component']==R.NEXT
    assert R.NEXT.startswith('PREFLIGHT_')
    assert r['prospective_causal_contract']['fresh_science_authorized'] is False
