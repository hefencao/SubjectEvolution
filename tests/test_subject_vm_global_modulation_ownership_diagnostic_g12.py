from se.experiments.subject_vm_global_modulation_ownership_diagnostic_g12 import run

def test_g12_zero_objective_action_reader_exposes_global_mean_coupling():
    r=run()
    assert r['status']=='QUALIFIED-GLOBAL-MEAN-MODULATION-OWNERSHIP-COUPLING'
    assert r['same_initial_policy_decision'] is True
    assert r['control']['modulation_abs_mean']==0.0
    assert r['control']['learned_edge_delta_abs_sum']==0.0
    assert r['augmented']['modulation_abs_mean']>0.0
    assert r['augmented']['learned_edge_delta_abs_sum']>0.0
