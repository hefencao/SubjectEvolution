from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from contract import *


def test_identity_budget_is_frozen_and_windows_do_not_overlap():
    assert SOURCES==(178101,178105,178109,178113,178117,178121,178125,178129)
    assert FOUNDERS_PER_SOURCE==512 and REPLACEMENT_GENERATIONS==3 and FINAL_FOUNDER_COUNT==4096 and FIXED_BIRTHS==12288
    windows=[set(range(s+1,s+4)) for s in SOURCES]
    assert sum(map(len,windows))==len(set().union(*windows))==24
    a=json.loads((STUDY/'fresh_identity_audit.json').read_text())
    assert a['selected_source_git_exact_token_hits']==a['selected_source_external_exact_token_hits']==0
    assert a['descendant_entity_git_exact_token_hits']==a['descendant_entity_external_exact_token_hits']==0
    assert a['descendant_subject_git_exact_token_hits']==a['descendant_subject_external_exact_token_hits']==0
    assert a['fresh_structure_supply_read_during_audit'] is a['fresh_mutation_supply_read_during_audit'] is False


def test_founder_identity_reproduces_candidate_subject_registration():
    e,s=founder_identities(8)
    assert e.tolist()==list(range(1,9))
    assert s.tolist()==[1_000_000_000+2*i for i in range(8)]


def test_standing_profile_and_classifier_are_exact_v0448_owners():
    cfg=standing_config(); t=cfg.topology_evolution
    assert t.mutation_probability==0.75
    assert (t.node_input_probability,t.node_modulation_probability,t.node_trace_probability)==(0.65,0.65,0.65)
    assert (t.node_expression_probability,t.edge_expression_probability,t.node_output_probability)==(0.0,0.0,0.0)
    assert cfg.feedback_ingress.evolution.mutation_probability==0.75
    assert cfg.feedback_plasticity.evolution.mutation_probability==0.75
    assert tuple(V2.active_query_token_ports())==(20,)


def test_historical_mechanics_preserve_action_carrier_without_fresh_panel_read():
    r=run_source(5201,count=8)
    assert r['fixed_births']==24 and len(r['generation_records'])==3
    assert all(x['carrier_exact_count']==8 for x in r['generation_records'])
    assert r['simulation_runs']==0 and r['selection_parent_choice'] is False


def test_frozen_target_and_single_use_result_are_compatible():
    p=STUDY/'target.json'
    assert p.exists()
    t=json.loads(p.read_text()); verify_target(t)
    assert t['fixed_births']==12288 and len(t['source_identity'])==18
    if RESULT_ROOT.exists():
        r=json.loads((RESULT_ROOT/'result.json').read_text())
        assert r['target_canonical_sha256']==t['canonical_sha256']
        assert r['target_file_sha256']==file_sha256(p)
        assert r['fixed_births']==12288 and r['final_founder_count']==4096
        assert r['simulation_runs']==r['simulation_step_calls']==0
        assert r['selection_parent_choice'] is r['selection_qualification'] is r['V7_authorized'] is False
