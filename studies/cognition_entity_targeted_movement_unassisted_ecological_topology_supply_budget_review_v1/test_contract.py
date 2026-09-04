import json
from pathlib import Path

from review import build_review, canonical_sha256

HERE = Path(__file__).resolve().parent


def test_tracked_review_rebuilds_exactly():
    tracked = json.loads((HERE / 'review.json').read_text())
    assert build_review() == tracked
    unsigned = dict(tracked)
    digest = unsigned.pop('canonical_sha256')
    assert canonical_sha256(unsigned) == digest


def test_budget_authority_is_exact_logged_422_mass_not_1024_extrapolation():
    d = build_review()
    a = d['source_authority']
    assert a['accepted_births_through_tick1000_total'] == 1676
    assert a['accepted_births_through_tick1000_min'] == 45
    assert a['accepted_births_through_tick1000_max'] == 65
    assert a['unlogged_tail_steps_per_source'] == 24
    assert a['unlogged_tail_births_inferred'] is False
    s = d['candidate_realistic_neutral_schedule']
    assert sum(s['source_balanced_opportunities']) == 1676
    assert s['source_balanced_opportunities'].count(53) == 12
    assert s['source_balanced_opportunities'].count(52) == 20
    assert max(x['maximum_opportunities_per_lineage'] for x in s['lineage_schedule']) == 3


def test_optimistic_identifiability_is_too_low_for_fresh_lottery_panel():
    d = build_review()
    c = d['optimistic_identifiability_ceiling']
    assert c['external_current_input_expected_hits'] < 0.1
    assert c['external_current_input_probability_at_least_one'] < 0.10
    assert c['direct_same_host_matching_expected_hits'] < 0.003
    assert c['direct_same_host_matching_probability_at_least_one'] < 0.003
    assert d['decision']['fresh_ecological_supply_preregistration_authorized'] is False
    assert d['decision']['million_birth_inverse_motif_budget_authorized'] is False
