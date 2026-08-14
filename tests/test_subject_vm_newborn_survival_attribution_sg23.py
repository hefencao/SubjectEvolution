from se.experiments.subject_vm_newborn_survival_attribution_sg23 import ARMS, FORMAL_SEEDS, _sg22_frozen_effects


def test_sg23_reuses_exact_sg22_source_panel_and_only_two_conservative_variants():
    assert len(FORMAL_SEEDS) == 8
    assert set(ARMS) == {
        "conservative-0.63-mixed", "conservative-0.63-sham",
        "conservative-0.90-mixed", "conservative-0.90-sham",
    }
    effects = _sg22_frozen_effects()
    assert set(effects) == set(FORMAL_SEEDS)
    assert sum(v > 0 for v in effects.values()) == 4


def test_sg23_is_observer_contract_not_new_qualification():
    text = open("studies/d1z_subject_vm_newborn_survival_attribution_sg23_v1/README.md", encoding="utf-8").read()
    assert "Observer-only" in text
    assert "makes no capability qualification claim" in text
    assert "bit-equivalent" in text


def test_sg23_frozen_audit_excludes_immediate_cold_start_without_qualifying_capability():
    import json
    d=json.load(open('studies/d1z_subject_vm_newborn_survival_attribution_sg23_v1/audit/sg23_attribution_assessment.json'))
    assert d['audit_arms_exact']==32==d['audit_arms_total']
    assert d['birth_phase_mod4_values']==[0]
    assert d['first_acquisition_wait_ticks_values']==[2]
    inv=d['absolute_early_invariants']
    assert inv['maximum_death_before_first_acq_fraction']==0
    assert inv['maximum_energy_death_within_8_ticks_fraction']==0
    assert inv['maximum_abs_first_acq_edge_delta_pre']==0
    assert inv['first_acq_success_given_attempt_values']==[1.0]
    assert inv['maximum_second_attempt_minus_success_fraction_abs']==0
    assert d['qualified_capability_claim'] is False
