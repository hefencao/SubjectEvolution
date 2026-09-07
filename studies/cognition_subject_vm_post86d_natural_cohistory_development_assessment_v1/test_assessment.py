from studies.cognition_subject_vm_post86d_natural_cohistory_development_assessment_v1.assessment import build_assessment

def test_assessment_contract():
 v=build_assessment();assert v['source_fact_passed']==v['source_fact_total']==16;assert v['assessment_contract_passed']==v['assessment_contract_total']==20;assert v['formed_births']['total']==18;assert v['formed_births']['driven']==5;assert v['formed_births']['accepted_parent_births']==0
