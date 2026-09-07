from studies.cognition_subject_vm_post86d_natural_cohistory_panel_pipeline_preflight_v1.preflight import build_preflight

def test_preflight_contract():
 v=build_preflight()
 assert v['source_fact_passed']==v['source_fact_total']==14
 assert v['preflight_contract_passed']==v['preflight_contract_total']==21
 assert v['manifest']['final_count']==4 and v['manifest']['partial_count']==0
 assert not v['scientific_assessment_performed'] and v['fresh_scientific_runs']==0
