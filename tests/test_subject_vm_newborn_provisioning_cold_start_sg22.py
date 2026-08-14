from se.experiments.subject_vm_newborn_provisioning_cold_start_sg22 import Parameters,_variant_config,_physics

def test_sg22_preserves_parent_debit_and_eligibility_while_only_treatment_increases_endowment():
 p=Parameters(seeds=(32001,)); p.validate(); L=_physics(_variant_config(32001,p,'legacy')); C=_physics(_variant_config(32001,p,'conservative-0.63')); T=_physics(_variant_config(32001,p,'conservative-0.90'))
 assert abs(L['parent_debit']-1.4)<1e-6 and abs(C['parent_debit']-1.4)<1e-6 and abs(T['parent_debit']-1.4)<1e-6
 assert abs(L['eligibility_requirement']-2.8)<1e-6 and abs(C['eligibility_requirement']-2.8)<1e-6 and abs(T['eligibility_requirement']-2.8)<1e-6
 assert abs(L['newborn_endowment']-0.63)<1e-6 and abs(C['newborn_endowment']-0.63)<1e-6 and abs(T['newborn_endowment']-0.90)<1e-6

def test_sg22_formal_requires_compatibility_and_positive_increment():
 import json
 q=json.loads(open('protocols/targets/subject_vm_newborn_provisioning_cold_start_sg22_v1.json').read())['qualification']
 assert q['required_compatibility_sources']==8
 assert q['minimum_positive_final_increment_sources']==6
 assert q['minimum_mean_final_log_increment']==0.05
