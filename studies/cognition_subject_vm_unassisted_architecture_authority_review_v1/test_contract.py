import json
from pathlib import Path
import review
S=Path(__file__).resolve().parent

def test_rebuild_exact(): assert review.build_review()==json.loads((S/'review.json').read_text())
def test_existing_baseline_not_new_gene():
 d=review.build_review(); b=d['existing_fixed_capacity_baseline']; assert (b['physical_node_capacity'],b['physical_edge_capacity'])==(16,16); assert b['founder_expressed_nodes']==b['founder_expressed_edges']==0; assert b['whole_node_inheritance'] and b['whole_edge_inheritance']; assert d['mechanism_dispositions']['new_whole_node_gene'].startswith('REJECT_REDUNDANT')
def test_route_nonregression_and_no_fresh():
 d=review.build_review(); assert d['historical_authority_recovery']['v0465_intervention_debt_review_already_existed']; assert d['historical_authority_recovery']['route_level_authority_propagation_failed_later']; assert d['decision']['do_not_run_fresh']; assert d['simulation_runs']==0
def test_next_is_internal_representation_boundary(): assert review.build_review()['decision']['next_p0']=='REVIEW_GENERIC_SUBJECT_VM_INTERNAL_COMPOSITIONAL_REPRESENTATION_BOUNDARY_SOURCE_FIRST'
