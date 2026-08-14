from se.experiments.subject_vm_reproduction_conditional_lineage_fitness_sg21 import ARMS, Parameters, _configured

def test_sg21_is_mutation_off_mixed_competition():
    p=Parameters(seeds=(31001,)); p.validate(); cfg=_configured(31001,p,evolve_readout=False)
    assert cfg.subject_vm.topology_evolution.mutation_probability == 0.0
    assert ARMS == ('mixed-acquisition-only-vs-joint-positive','sham-acquisition-only-vs-acquisition-only')

def test_sg21_formal_separates_birth_leverage_from_net_lineage_fitness():
    import json
    t=json.loads(open('protocols/targets/subject_vm_reproduction_conditional_lineage_fitness_sg21_v1.json').read())
    q=t['qualification']
    assert q['minimum_positive_birth_effect_sources']==6
    assert q['minimum_positive_expansion_effect_sources']==6
    assert q['minimum_mean_log_birth_effect']==0.10
    assert q['minimum_mean_log_expansion_effect']==0.10
