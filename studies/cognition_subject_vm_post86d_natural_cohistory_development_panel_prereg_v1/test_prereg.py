from studies.cognition_subject_vm_post86d_natural_cohistory_development_panel_prereg_v1.prereg import build_prereg

def test_prereg_contract():
 v=build_prereg(); assert v['source_fact_passed']==v['source_fact_total']==12; assert v['prereg_contract_passed']==v['prereg_contract_total']==22; assert v['target']['world_count']==128; assert v['simulation_runs']==0
