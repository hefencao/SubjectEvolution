from __future__ import annotations

import ast
import json
from pathlib import Path

import review


def test_source_first_zero_simulation() -> None:
    tree = ast.parse(Path(review.__file__).read_text())
    assert not any(isinstance(n, ast.Name) and n.id == 'Simulation' for n in ast.walk(tree))
    r = review.build()
    assert r['execution_boundary']['simulation_step_calls'] == 0
    assert r['execution_boundary']['shared_runtime_changes'] == 0


def test_only_natal_dispersal_reaches_mechanical_preflight() -> None:
    r = review.build()
    decisions = {x['candidate']: x['decision'] for x in r['owner_comparison']}
    assert decisions['inherited_energy_costed_isotropic_natal_dispersal'] == 'ADMIT_MECHANICAL_PREFLIGHT_ONLY'
    assert decisions['fixed_newborn_jitter_increase'].startswith('REJECT')
    assert decisions['adult_locomotion_envelope_expansion'].startswith('REJECT')
    assert decisions['active_mate_search_or_mutual_target'].startswith('HOLD')


def test_preflight_contract_is_role_neutral_costed_append_only() -> None:
    c = review.build()['admitted_preflight_contract']
    assert c['schema_default'] == 'disabled'
    assert 'append-only' in c['genome_ownership']
    assert 'caller-order-neutral' in c['two_parent_ownership']
    assert 'isotropic' in c['direction_owner']
    assert 'nonzero' in c['physical_cost']
    assert c['shared_runtime_implementation_authorized'] is False
    assert c['fresh_scientific_panel_authorized'] is False


def test_no_oracle_or_parameter_rescue_is_admitted() -> None:
    r = review.build()
    joined = ' | '.join(r['rejected_shortcuts']).lower()
    assert 'genotype-distance' in joined and 'lineage' in joined and 'fitness' in joined
    assert 'pairing-radius' in joined and 'density' in joined and 'mutation' in joined
    assert r['execution_boundary']['selection_qualification'] is False
    assert r['execution_boundary']['V7_authorized'] is False


def test_report_bytes_match_recomputed() -> None:
    p = Path(review.__file__).with_name('review.json')
    assert json.loads(p.read_text()) == review.build()
