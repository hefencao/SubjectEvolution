from __future__ import annotations
import importlib.util, json
from pathlib import Path
import numpy as np
import pytest

HERE=Path(__file__).resolve().parent

def _load(name:str,file:str):
    spec=importlib.util.spec_from_file_location(name,HERE/file); mod=importlib.util.module_from_spec(spec); assert spec and spec.loader; spec.loader.exec_module(mod); return mod
C=_load('acceptance_contract','contract.py'); R=_load('acceptance_runner','run_audit.py')


def test_fresh_seed_audit_budget_and_root_are_frozen_without_execution():
    a=json.loads((HERE/'fresh_seed_audit.json').read_text())
    assert a['selected_family']=='409xxx' and a['candidate_seeds']==list(range(409101,409133))
    assert a['git_independent_selected_family_hits']==a['external_bounded_selected_family_hits']==0 and a['all_candidate_seeds_unused'] is True
    assert a['historical_science_used_for_seed_selection'] is False and a['simulation_runs_during_audit']==a['simulation_step_calls_during_audit']==0
    assert C.SEEDS==tuple(range(409101,409133)) and C.TICKS==1024 and C.MAXIMUM_TOTAL_WORLD_STEPS==32768
    assert not C.RESULT_ROOT.exists()


def test_cross_lineage_classifier_is_nested_structural_only():
    cases=[
        ((0,0,0,0,0,0),C.STAGE_NO_CONTACT),((5,0,0,0,0,0),C.STAGE_CONTACT),((5,2,0,0,0,0),C.STAGE_ELIGIBLE),
        ((5,2,1,0,0,0),C.STAGE_INTENT),((5,2,1,1,0,0),C.STAGE_CANDIDATE),((5,2,1,1,1,0),C.STAGE_ACCEPTED),((5,2,1,1,1,1),C.STAGE_CANONICAL),
    ]
    for vals,status in cases:
        d=C.classify_cross_lineage_funnel(contact=vals[0],both_eligible=vals[1],both_intent=vals[2],both_candidate=vals[3],both_accepted=vals[4],canonical=vals[5])
        assert d['status']==status and d['adequacy_threshold'] is None and d['adequacy_claim'] is False and d['automatic_mechanism_change'] is False
        assert d['selection_qualification'] is False and d['V7_authorized'] is False
    with pytest.raises(ValueError): C.classify_cross_lineage_funnel(contact=1,both_eligible=2,both_intent=0,both_candidate=0,both_accepted=0,canonical=0)


def test_pure_local_pair_stage_counts_are_role_neutral_and_nested():
    rows=np.asarray([0,1,2,3],dtype=np.int32); cells=np.asarray([0,1,100,100],dtype=np.int32)
    pairs=R._local_unordered_pairs(rows,cells,grid_x=64,grid_y=64)
    assert pairs==[(0,1),(2,3)]
    counts=R._stage_pair_counts(pairs,eligible={0,1,2,3},final_intent={0,1,2},candidate={0,1,2},accepted={0,2},canonical=set())
    assert counts=={'LOCAL_CONTACT':2,'BOTH_REPRODUCTION_ELIGIBLE':2,'BOTH_FINAL_REPRODUCE_INTENT':1,'BOTH_VALID_CAPACITY_CANDIDATE':1,'BOTH_ACCEPTED_AFTER_CAPACITY':0,'CANONICAL_RECIPROCAL_PAIR':0}


def test_recording_resolver_source_contract_calls_production_and_keeps_prefix_semantics():
    text=(HERE/'run_audit.py').read_text()
    assert 'self._inner.resolve(snapshot, intents, harvest_allocator)' in text
    assert 'ordered = original_order(candidates, carrier_ids' in text
    assert 'accepted_source_rows, expected_accepted' in text
    assert 'return plan' in text
    assert 'return requests' in text
    assert 'lineage_affects_any_decision' not in text


def test_target_contract_locks_real_production_seams_and_no_mechanism_change():
    t=C.build_target()
    assert t['fresh_source_panel']['selected_family']=='409xxx' and t['panel_contract']['maximum_total_world_steps']==32768
    assert t['baseline_context']['runtime_reproduction_genetic_exchange_schema']=='disabled'
    assert t['baseline_context']['reproduction_capacity_arbitration']=='stateless-random-v1'
    assert t['observer_contract']['capacity_order_wrapper'].startswith('study-local wrapper calls original order_reproduction_candidates')
    assert t['observer_contract']['prospective_pairing_returned_to_runtime'] is False
    assert t['observer_contract']['lineage_affects_any_decision'] is False
    assert t['observer_contract']['runtime_changes']==t['observer_contract']['ecology_changes']==0
    assert t['classification_contract']['posthoc_adequacy_threshold'] is False and t['classification_contract']['automatic_mechanism_change'] is False
    assert t['preregistration_execution_audit']=={'simulation_runs':0,'simulation_step_calls':0,'fresh_worlds_executed':0,'future_result_root_created':False}
    paths={x['path'] for x in t['source_identity']}
    assert {'src/se/execution.py','src/se/random_api.py','src/se/runtime/birth_runtime.py','src/se/runtime/reproduction_pairing.py'} <= paths


def test_assessor_is_independent_raw_only_and_runner_never_assesses_science():
    rt=(HERE/'run_audit.py').read_text(); at=(HERE/'independent_assessment.py').read_text()
    assert 'scientific_assessment_performed": False' in rt or 'scientific_assessment_performed\":False' in rt
    assert 'classify_cross_lineage_funnel' not in rt
    assert 'classify_cross_lineage_funnel' in at and "assessment.json" in at
    assert 'adequacy_claim' in at and 'automatic_mechanism_change' in at


def test_frozen_target_verifies_exactly_once_present():
    target=HERE/'target.json'
    if not target.exists():
        return
    info=C.verify_target(target)
    assert info['target_sha256']==json.loads(target.read_text())['canonical_sha256']
    assert info['source_count']==32 and info['ticks_per_source']==1024 and info['maximum_total_world_steps']==32768
    assert info['source_identity_count']>=24
