import json
from pathlib import Path

from preflight import build_preflight, canonical_sha256

HERE = Path(__file__).resolve().parent


def test_tracked_preflight_rebuilds_exactly():
    tracked = json.loads((HERE / 'preflight.json').read_text())
    assert build_preflight() == tracked
    unsigned = dict(tracked)
    digest = unsigned.pop('canonical_sha256')
    assert canonical_sha256(unsigned) == digest


def test_legacy_flat_fails_width_and_disable_invariance():
    d = build_preflight()['candidate_results']['legacy-flat']
    assert d['all_current_coordinates_reachable'] is True
    assert d['unrelated_top_family_width_expansion_invariant'] is False
    assert d['nested_sibling_width_expansion_invariant'] is False
    assert d['disable_width_invariant'] is False
    assert d['mechanical_invariants_pass'] is False


def test_shallow_factorization_fixes_top_level_but_not_nested_dilution():
    d = build_preflight()['candidate_results']['shallow-family-member']
    assert d['unrelated_top_family_width_expansion_invariant'] is True
    assert d['disable_width_invariant'] is True
    assert d['nested_sibling_width_expansion_invariant'] is False
    assert d['mechanical_invariants_pass'] is False


def test_schema_tree_passes_frozen_mechanical_invariants_without_selecting_q():
    r = build_preflight()
    d = r['candidate_results']['schema-tree']
    assert d['all_current_coordinates_reachable'] is True
    assert all(d['slot_symmetry'].values())
    assert d['unrelated_top_family_width_expansion_invariant'] is True
    assert d['nested_sibling_width_expansion_invariant'] is True
    assert d['disable_width_invariant'] is True
    assert d['resolved_current_names_to_flat_ports_exact'] is True
    assert d['mechanical_invariants_pass'] is True
    assert r['qualified_candidates'] == ['schema-tree']
    assert r['primary']['production_sampler_probability_selected'] is False
    assert r['decision']['shared_engineering_authorized'] is False
