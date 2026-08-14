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
