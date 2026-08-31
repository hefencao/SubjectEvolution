from __future__ import annotations
import json
from pathlib import Path
import sys
import pytest
STUDY=Path(__file__).resolve().parent; PROJECT=STUDY.parents[1]; sys.path.insert(0,str(STUDY))
import contract as C
import run_panel as RP

def snap(*,cdf,probs,action,u=.45,key=7,svm=None,combined=None,intent=None):
    n=len(cdf); svm=[0.0]*n if svm is None else svm; combined=[0.0]*n if combined is None else combined
    return {"entity_id":1,"subject_id":11,"world_row":0,"subject_vm_logits":svm,"combined_logits":combined,"action_mask":[True]*n,"probabilities":probs,"cumulative_probabilities":cdf,"random_key_uint64":key,"uniform_draw":u,"draw_index":0,"sampled_action":action,"recomputed_action":action,"canonical_intent":intent}

def test_fresh_family_geometry_and_static_supply():
    assert C.STRUCTURE_CANDIDATE_SEEDS==tuple(range(355101,355125))
    assert C.WORLD_SEEDS==tuple(range(355201,355233)) and C.ASSIGNMENT_SEEDS==tuple(range(355301,355333))
    audit=json.loads((STUDY/'fresh_seed_audit.json').read_text()); assert audit['all_candidate_seeds_unused'] is True and audit['collisions']==[] and audit['selected_family']=='355xxx'
    assert [x['family'] for x in audit['rejected_candidate_families']]==[f'{x}xxx' for x in range(351,355)]

def test_v2_supply_is_42_and_first24_unique():
    d,_,total=C.selected_structure_descriptors(); assert total==32 and len(d)==24 and len({x['structural_sha256'] for x in d})==24
    assert C.canonical_sha256(d)=='b6492fdc8b1872aeb79e82fc3ad943c3c06f55271418ca441b85fd987b1e6a32'
    assert all(x['affordance_schema']==C.STATIC_AFFORDANCE_SCHEMA for x in d)

def test_materialized_panel_rechecks_v2_and_hashes():
    d,_,_=C.selected_structure_descriptors(); arrays,hashes=C.materialize_structure_arrays(d)
    assert len(hashes)==24 and len(set(hashes))==24 and set(arrays)==set(C.AFF._candidate_runtime(d[0]['candidate_seed']).storage.structural_array_names())

def test_world_assignments_are_unique_and_permutations():
    assert len(C.WORLD_SPECS)==32 and len({x['world_seed'] for x in C.WORLD_SPECS})==32 and len({x['assignment_seed'] for x in C.WORLD_SPECS})==32
    for seed in C.ASSIGNMENT_SEEDS: assert sorted(C.assignment_indices(seed))==list(range(24))

def test_margin_metric_exact_boundary_crossing():
    n=snap(cdf=[.2,.5,1.0],probs=[.2,.3,.5],action=1,svm=[0,0,0],combined=[0,0,0],intent={'a':1})
    l=snap(cdf=[.2,.4,1.0],probs=[.2,.2,.6],action=2,svm=[0,.1,0],combined=[0,.1,0],intent={'a':2})
    m=C.compact_margin_metrics(l,n)
    assert m['sampled_action_diverged'] is True and m['canonical_intent_diverged'] is True
    assert m['boundary_flip_indices']==[1] and m['action_index_delta_from_boundaries']==1
    assert m['neutral_nearest_boundary_margin']==pytest.approx(.05) and m['learned_nearest_boundary_margin']==pytest.approx(.05)
    assert m['probability_total_variation']==pytest.approx(.1) and m['max_abs_cdf_shift']==pytest.approx(.1)

def test_margin_metric_non_cross_keeps_continuous_effect():
    n=snap(cdf=[.2,.5,1.0],probs=[.2,.3,.5],action=1,svm=[0,0,0],combined=[0,0,0])
    l=snap(cdf=[.22,.49,1.0],probs=[.22,.27,.51],action=1,svm=[.01,0,0],combined=[.01,0,0])
    m=C.compact_margin_metrics(l,n)
    assert m['sampled_action_diverged'] is False and m['boundary_flip_count']==0 and m['max_abs_cdf_shift']>0 and m['max_abs_subject_vm_logit_shift']>0

def test_margin_metric_fails_closed_on_random_or_recompute_mismatch():
    n=snap(cdf=[.2,.5,1],probs=[.2,.3,.5],action=1); l=dict(n); l['random_key_uint64']=8
    with pytest.raises(ValueError,match='random key'): C.compact_margin_metrics(l,n)
    l=dict(n); l['recomputed_action']=2
    with pytest.raises(ValueError,match='recomputed'): C.compact_margin_metrics(l,n)

def test_world_summary_uses_offset0_and_first_crossing():
    n=snap(cdf=[.2,.5,1],probs=[.2,.3,.5],action=1); l0=snap(cdf=[.22,.49,1],probs=[.22,.27,.51],action=1)
    l1=snap(cdf=[.2,.4,1],probs=[.2,.2,.6],action=2,intent={'a':2}); n1=snap(cdf=[.2,.5,1],probs=[.2,.3,.5],action=1,intent={'a':1})
    r=[{"tick_offset":0,"treated_owner_key":"1:11","learned":l0,"neutral":n,"action_divergent_owner_keys":[],"intent_divergent_owner_keys":[]},{"tick_offset":1,"treated_owner_key":"1:11","learned":l1,"neutral":n1,"action_divergent_owner_keys":["1:11"],"intent_divergent_owner_keys":["1:11"]}]
    s=C.summarize_world_records(r,'1:11'); assert s['bounded_crossing'] is True and s['first_action_or_intent_divergence']['tick_offset']==1 and s['records_assessed']==2
    assert s['offset0']['sampled_action_diverged'] is False

def test_runner_contract_is_32_worlds_and_16_workers():
    assert len(C.WORLD_SEEDS)==32; assert RP.resolve_max_workers(16,32)==16 and 1<=RP.resolve_max_workers(0,32)<=16
    with pytest.raises(ValueError): RP.resolve_max_workers(8,32)

def test_probe_uses_compact_stateless_recompute_not_persistent_full_trace():
    text=(STUDY/'run_probe.py').read_text()
    assert '_compact_policy_snapshot' in text and '_earliest_policy_difference' in text
    assert 'enable_categorical_sampling_trace' not in text and 'categorical_sampling_trace.jsonl' not in text
    assert 'neutralize_treated_learned_state' in text and 'future_learning_enabled_both_branches' in text

def test_target_sources_unique_and_present():
    paths=C.target_source_paths(); assert len(paths)==len(set(paths)) and all((PROJECT/x).is_file() for x in paths)
    assert 'docs/迭代/v0.389_fresh_replacement_v2_B0_all_anchor_policy_margin资格预注册.md' in paths

def test_target_dry_build_has_no_sim_and_no_selection_or_tuning():
    t=C.build_target(project=PROJECT)
    assert t['mechanical_preflight']=={'preregistration_simulation_runs':0,'shared_runtime_change':False}
    assert t['diagnostic_contract']['world_count']==32 and t['diagnostic_contract']['min_evaluable_worlds']==24 and t['diagnostic_contract']['selection_qualification'] is False
    assert t['branch_contract']['post_intervention_ticks']==16 and t['branch_contract']['persistent_full_multi_owner_categorical_trace'] is False
    assert t['margin_contract']['primary_surface'].startswith('offset0') and t['margin_contract']['no_effect_threshold'] is True
    assert t['execution_contract']['max_workers_allowed']==[0,16] and t['execution_contract']['partial_resume_or_rerun'] is False

def test_probe_separates_target_verification_summary_from_payload():
    text=(STUDY/'run_probe.py').read_text()
    assert '_validated_target_payload' in text
    assert 'frozen=verify_target' not in text.replace(' ', '')

def test_validated_target_payload_reads_json_after_summary_verification(tmp_path):
    import run_probe as R
    payload=C.build_target(project=PROJECT)
    target=tmp_path/'target.json'
    target.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    calls=[]
    def verifier(*,project,target):
        calls.append((project,target))
        return {
            'study_id':C.STUDY_ID,
            'target_sha256':payload['canonical_sha256'],
            'source_identity_count':len(payload['source_identity']),
            'world_count':32,
            'panel_sha256':payload['structure_panel']['selected_panel_sha256'],
        }
    loaded=R._validated_target_payload(target=target,verifier=verifier)
    assert calls==[(PROJECT,target)]
    assert loaded['canonical_sha256']==payload['canonical_sha256']
    assert loaded['structure_panel']['selected_panel_sha256']==payload['structure_panel']['selected_panel_sha256']
    assert len(loaded['structure_panel']['selected_descriptors'])==24

def test_replacement_science_and_payload_plumbing_ast_exact_to_repaired_v1():
    import ast
    parent=PROJECT/'studies/d1z_subject_vm_v2_b0_all_anchor_policy_margin_v1'
    def funcs(path):
        tree=ast.parse(path.read_text())
        return {n.name:ast.dump(n,include_attributes=False) for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
    c1,c2=funcs(parent/'contract.py'),funcs(STUDY/'contract.py')
    for name in ('compact_margin_metrics','summarize_world_records'):
        assert c2[name]==c1[name]
    r1,r2=funcs(parent/'run_probe.py'),funcs(STUDY/'run_probe.py')
    for name in ('_validated_target_payload','_install_panel','_extend_birth_structure_identity','_compact_owner','_divergent_owner_keys','run_world'):
        assert r2[name]==r1[name]
