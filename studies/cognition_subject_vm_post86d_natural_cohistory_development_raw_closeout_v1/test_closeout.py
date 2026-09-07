from studies.cognition_subject_vm_post86d_natural_cohistory_development_raw_closeout_v1.closeout import build_closeout

def test_closeout_contract():
 v=build_closeout(); assert v['source_fact_passed']==v['source_fact_total']==14; assert v['closeout_contract_passed']==v['closeout_contract_total']==12; assert not v['scientific_distribution_aggregated']; assert v['world_count']==128
