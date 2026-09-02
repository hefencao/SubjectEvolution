from __future__ import annotations
import importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('r',HERE/'run_review.py'); M=importlib.util.module_from_spec(s); assert s and s.loader; s.loader.exec_module(M)

def test_zero_simulation_and_frozen_identity():
 r=M.build_review(); assert r['simulation_runs']==r['simulation_step_calls']==r['fresh_sources_executed']==r['result_root_writes']==0
 assert r['frozen_identity']['result_summary_file_sha256']==M.EXPECTED_RESULT_FILE

def test_capacity_is_binding_not_resource_rejection():
 r=M.build_review(); a=r['reproduction_acceptance_aggregate_1000tick_coverage']
 assert a['reproduction_proposals']==247945 and a['accepted']==1712
 assert a['rejected_capacity']==246233 and a['rejected_resource']==0 and a['rejected_other']==0
 assert a['capacity_reject_fraction_of_proposals']>0.99 and a['accepted_equals_available_slots'] is True

def test_multi_accepted_ticks_are_rare_and_cross_edge_zero():
 r=M.build_review(); c=r['full_1024tick_cooccurrence']
 assert c['ticks_total']==32768 and c['ticks_with_at_least_two_accepted']==221
 assert c['ticks_with_cross_contact_and_at_least_two_accepted']==115
 assert c['cross_lineage_accepted_edges']==0 and c['canonical_cross_lineage_pairs']==0

def test_production_order_is_post_capacity_pairing_without_lineage_selector():
 r=M.build_review(); o=r['production_order']
 assert o['pairing_can_see_capacity_rejected_candidates'] is False
 assert o['pairing_reads_lineage_or_genotype'] is False
 assert 'globally ordered' in o['capacity_acceptance']

def test_next_action_is_observer_only_not_repair():
 r=M.build_review(); d=r['decision']
 assert d['next_component']=='PREREGISTER_FRESH_LOCAL_REPRODUCTION_ACCEPTANCE_COOCCURRENCE_FUNNEL_AUDIT'
 assert d['next_runtime_or_ecology_change'] is False
 assert d['admit_pair_aware_capacity_change_now'] is False
 assert d['admit_population_or_density_change_now'] is False
 assert d['adequacy_threshold'] is None
 assert d['selection_qualification'] is False and d['V7_authorized'] is False
