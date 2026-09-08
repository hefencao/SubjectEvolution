from studies.cognition_subject_vm_post86d_share_functional_cohistory_wide_grid_v1.preflight import build_preflight, validate_preflight

def test_preflight_contract():
 v=build_preflight(); validate_preflight(v); assert v['simulation_runs']==0 and v['fresh_scientific_runs']==0
