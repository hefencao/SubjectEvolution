from review import build_review
import json
from pathlib import Path
V=build_review()
def test_formal_preserved_and_chart_bound():
 assert V['formal_assessment']['source_support_count']==0
 assert V['decision']['formal_diagonal_negative_preserved'] is True
 assert V['decision']['diagonal_matching_is_chart_bound'] is True
def test_structural_path_exactly_matches_formal_causal_chart():
 c=V['selected_4_coordinate_chart'];assert c['path_matrix_equals_causal_nonzero_matrix'] is True;assert c['identity_diagonal_pair_count']==0
def test_global_permutation_identity_is_unique_zero():
 c=V['selected_4_coordinate_chart'];assert c['identity_is_unique_zero_of_24'] is True;assert c['exact_global_permutation_zero_fraction']==1/24
def test_ecological_continuation_did_not_create_both_endpoint_mismatch():
 r=V['retention'];assert r['both_endpoint_count']==10;assert r['both_endpoints_with_ecological_input_or_trace_edit']==0
def test_full24_posthoc_transfer_exists():
 x=V['full_24d_posthoc_diagnostic'];assert x['source_support_count']==19;assert x['endpoint_support_count']==29;assert x['nonzero_causal_entries']==45;assert x['rank_distribution']=={'0':739,'1':29}
def test_no_engineering_or_fresh_authorized():
 d=V['decision'];assert d['general_functional_transfer_negative_supported'] is False;assert d['cross_field_address_linkage_engineering_authorized'] is False;assert d['fresh_execution_authorized'] is False
