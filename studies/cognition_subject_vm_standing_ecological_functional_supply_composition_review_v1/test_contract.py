from review import build_review

def r(): return build_review()
def test_zero_science(): assert r()['fresh_scientific_runs']==0 and r()['simulation_runs']==0
def test_current_candidate():
 c=r()['current_candidate']; assert c['input_width']==462 and c['trace_width']==24 and c['standing_owner_probability']==0.75 and c['ecological_owner_probability']==0.01 and c['study_local_overlay_required']
def test_v563_mechanics():
 m=r()['current_operations_mechanics']; assert m['standing_owner_hits']==3059 and m['standing_realized_input_mutations']==2320 and m['ecological_is_standing_subset'] and m['paired_topology_mismatches']==0
def test_historical_standing():
 h=r()['historical_production_standing']; assert h['fixed_births']==6144 and h['final_structures']==2048 and h['node_trace_mutations']==3012
def test_portability_boundary():
 p=r()['portability']; assert p['generic_trace_sampler_and_trace_supply_evidence_reusable'] and not p['historical_input_coordinate_prevalence_reusable']
def test_next_gate(): assert r()['composition_decision']['next_p0']=='PREFLIGHT_GENERIC_SUBJECT_VM_STANDING_PLUS_ECOLOGICAL_FUNCTIONAL_SUPPLY_PIPELINE'
