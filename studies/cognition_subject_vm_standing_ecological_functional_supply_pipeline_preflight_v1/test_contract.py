from preflight import build_preflight
R=build_preflight()
def test_zero_science(): assert R['simulation_runs']==R['simulation_step_calls']==R['fresh_scientific_runs']==0
def test_budget(): assert R['standing_births_total']==576 and R['ecological_births_total']==420 and R['endpoint_count']==192
def test_roles(): assert R['profile_contract']['standing_owner_probability']==0.75 and R['profile_contract']['ecological_owner_probability']==0.01 and R['profile_contract']['standing_role']=='outcome-free entry only'
def test_boundary(): assert R['pipeline_contract']['standing_to_ecological_structural_boundary_exact'] and R['pipeline_contract']['ecological_boundary_dynamic_state_zero']
def test_snapshot_replay(): assert R['pipeline_contract']['snapshot_byte_repeat_exact'] and R['pipeline_contract']['snapshot_roundtrip_exact'] and R['pipeline_contract']['functional_replay_pre_post_snapshot_exact']
def test_no_functional_gate(): assert not R['pipeline_contract']['functional_result_used_as_gate'] and not R['fresh_execution_authorized']

def test_persisted_report_canonical_matches_rebuild():
    import json
    from pathlib import Path
    p=Path(__file__).with_name('preflight.json')
    assert json.loads(p.read_text())['canonical_sha256']==R['canonical_sha256']
