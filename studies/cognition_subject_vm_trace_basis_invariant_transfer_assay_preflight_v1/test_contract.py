from preflight import build_preflight
V=build_preflight()
def test_rank_contract():assert V['fixture_ranks']=={'zero':0,'same_node':1,'rank2':2,'cross_delay0':1,'cross_delay1':1}
def test_wrong_input_zero():assert V['wrong_input_exact_zero'] is True
def test_trace_permutation_invariance():assert all(x['base_rank']==x['trace_permutation_rank'] for x in V['invariance'].values())
def test_invertible_basis_invariance():assert all(x['base_rank']==x['invertible_basis_rank'] for x in V['invariance'].values())
def test_input_permutation_invariance():assert all(x['base_rank']==x['input_slot_permutation_rank'] for x in V['invariance'].values())
def test_no_literal_matching_or_fresh():assert V['estimand']['literal_output_coordinate_matching_required'] is False and V['fresh_execution_authorized'] is False
def test_persisted_identity_matches_rebuild():
 import json
 from pathlib import Path
 p=Path(__file__).with_name('preflight.json');assert json.loads(p.read_text())['canonical_sha256']==V['canonical_sha256']
