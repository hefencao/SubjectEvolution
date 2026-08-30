from __future__ import annotations
import ast, hashlib, json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import pytest

STUDY=Path(__file__).resolve().parent; PROJECT=STUDY.parents[1]
import sys
sys.path.insert(0,str(STUDY))
import contract as C
import run_panel as RP
import run_probe as PROBE

P1_SHA='155e89da912fe302b28f227949c4039c49f174672c0f784faa8b40cec31c54f2'
P2_SHA='248edf1956c700bafe3b766ba4938ca72052fecb312eb43d6ecdbf94d0e4547b'

def _funcs(path:Path):
    return {n.name:n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef)}
def _ast_eq(a,b): return ast.dump(a,include_attributes=False)==ast.dump(b,include_attributes=False)

def _report(block,assignment,cell,counts=None,valid=True):
    counts={} if counts is None else counts
    return {
      'schema':C.ARM_SCHEMA,'block_id':block['id'],'panel':block['panel'],'cohort':block['cohort'],'world_seed':block['world_seed'],'assignment_seed':block['assignment_seed'],'replacement_seed':block['replacement_seed'],'assignment':assignment,'cell':cell,
      'ticks_recorded':C.PANEL_TICKS,'world_identity_sha256':f"w{block['world_seed']}",'structure_panel_sha256':f"panel-{block['panel']}",'structure_panel_descriptor_sha256':P1_SHA if block['panel']=='P1' else P2_SHA,
      'treatment_structure_index_by_lineage':{'1':0},'reciprocal_assignment_integrity':valid,'initial_static_policy_learning_affordance_all':valid,
      'descendant_parent_births_by_treatment_structure_index':{str(k):v for k,v in counts.items()},'parent_child_identity_all':valid,'newborn_acquired_delta_zero_all':valid,'inherit_structure_on_birth':True,'observer_lineage_or_structure_feedback':False,'designer_fitness_or_reward':False,
      'parent_copy_pre_replacement_all':valid,'neutral_replacement_count':0 if cell=='H1' else 1,'birth_count':1 if cell=='H0' else 0,
      'neutral_replacement_parent_identity_different_all':True,'neutral_replacement_source_panel_all':True,'neutral_replacement_static_positive_all':True,'neutral_replacement_nonstructural_unchanged_all':True,'neutral_replacement_before_next_activation_all':True,
    }

def test_fresh_seed_geometry_and_uniqueness():
    vals=[*range(131101,131133),*range(131201,131209),*range(131301,131309),*range(131401,131409)]
    assert len(vals)==56 and len(set(vals))==56
    audit=json.loads((STUDY/'fresh_seed_audit.json').read_text()); assert audit['candidate_seeds']==vals and audit['collisions']==[] and audit['all_candidate_seeds_unused'] is True

def test_block_geometry_is_two_panels_disjoint_cohorts():
    assert len(C.BLOCKS)==8 and len({b['world_seed'] for b in C.BLOCKS})==8
    assert [(b['panel'],b['cohort']) for b in C.BLOCKS]==[('P1','A'),('P1','A'),('P1','B'),('P1','B'),('P2','A'),('P2','A'),('P2','B'),('P2','B')]

def test_p1_static_positive_supply_and_frozen_panel_sha():
    d,_,total=C.selected_panel_descriptors('P1'); assert total==38 and len(d)==24 and len({x['structural_sha256'] for x in d})==24 and C.panel_descriptor_sha('P1')==P1_SHA

def test_p2_static_positive_supply_and_frozen_panel_sha():
    d,_,total=C.selected_panel_descriptors('P2'); assert total==34 and len(d)==24 and len({x['structural_sha256'] for x in d})==24 and C.panel_descriptor_sha('P2')==P2_SHA

def test_static_classifier_is_reused_from_v0342_owner():
    assert C.STATIC_PATH.name=='contract.py' and 'generation1_structural_learning_affordance_reacquisition_v1' in str(C.STATIC_PATH)
    assert C.STATIC.STATIC_AFFORDANCE_SCHEMA==C.STATIC_AFFORDANCE_SCHEMA

def test_v3_primary_contract_functions_are_ast_exact():
    new=_funcs(STUDY/'contract.py'); old=_funcs(PROJECT/'studies/d1z_subject_vm_selection_integrated_colocalization_v3/contract.py')
    for name in ('structure_pairs','heredity_on','sign','D','C','I','aligned_nonzero'):
        assert _ast_eq(new[name],old[name]),name

def test_v3_assignment_and_replacement_functions_are_ast_exact():
    new=_funcs(STUDY/'contract.py'); old=_funcs(PROJECT/'studies/d1z_subject_vm_selection_integrated_colocalization_v3/run_probe.py')
    for name in ('assignment_indices','reciprocal_ok','replacement_index'):
        assert _ast_eq(new[name],old[name]),name

def test_reciprocal_assignment_integrity():
    for seed in range(131301,131309): assert C.reciprocal_ok(C.assignment_indices(seed,'A'),C.assignment_indices(seed,'B'))

def test_replacement_always_excludes_parent_identity():
    for parent in range(24):
        for eid in (1,17,999999):
            x=C.replacement_index(child_entity_id=eid,replacement_seed=131401,parent_structure_index=parent); assert 0<=x<24 and x!=parent

def test_materialized_panels_are_exact_and_static_positive():
    for panel in ('P1','P2'):
        d,_,_=C.selected_panel_descriptors(panel); arrays,hashes=C.materialize_panel_arrays(panel,d); assert len(hashes)==24 and len(set(hashes))==24 and set(arrays)==set(C.STATIC._candidate_runtime(d[0]['candidate_seed']).storage.structural_array_names())

def test_assess_block_valid_h0_static_positive_replacement():
    b=C.BLOCKS[0]; reps={(a,c):_report(b,a,c,{0:2,1:1}) for a in C.ASSIGNMENTS for c in C.CELLS}; out=C.assess_block(reps,b['id']); assert out['integrity_ok'] and out['H0_static_positive_neutral_replacement_valid']

def test_assess_block_fails_closed_when_h0_replacement_not_static_positive():
    b=C.BLOCKS[0]; reps={(a,c):_report(b,a,c,{0:2,1:1}) for a in C.ASSIGNMENTS for c in C.CELLS}; reps[('A','H0')]['neutral_replacement_static_positive_all']=False; assert C.assess_block(reps,b['id'])['integrity_ok'] is False

def test_zero_birth_integrity_is_vacuously_valid():
    b=C.BLOCKS[0]; reps={(a,c):_report(b,a,c,{}) for a in C.ASSIGNMENTS for c in C.CELLS}
    for a in C.ASSIGNMENTS: reps[(a,'H0')]['birth_count']=0; reps[(a,'H0')]['neutral_replacement_count']=0
    assert C.assess_block(reps,b['id'])['integrity_ok'] is True

def _synthetic_blocks(supported=True,invalid=False):
    out=[]
    for b in C.BLOCKS:
        pairs=[]
        for pi,(s1,s2) in enumerate(C.structure_pairs()):
            if pi==0 and supported:
                ch1=0.5; ch0=0.0 if b['cohort']=='A' else 0.0
            else: ch1=ch0=0.0
            pairs.append({'pair_ordinal':pi,'structures':[s1,s2],'C_H1':ch1,'C_H0':ch0})
        out.append({'block_id':b['id'],'panel':b['panel'],'cohort':b['cohort'],'integrity_ok':not invalid,'pair_results':pairs})
    return out

def test_assemble_panel_supported_when_both_panels_recur():
    r=C.assemble_panel(_synthetic_blocks(True,False)); assert r['status']=='REPEATABLE_CAPABILITY_QUALIFIED_STRUCTURE_SELECTION_LEVERAGE' and r['capability_qualified_selection_leverage_supported'] is True and r['selection_qualification'] is False

def test_assemble_panel_non_support_is_valid():
    r=C.assemble_panel(_synthetic_blocks(False,False)); assert r['status']=='NOT_SUPPORTED_OR_INCONCLUSIVE' and r['invalid_block_count']==0 and r['capability_qualified_selection_leverage_supported'] is False

def test_assemble_panel_invalid_fails_closed():
    r=C.assemble_panel(_synthetic_blocks(True,True)); assert r['status']=='INVALID_FAIL_CLOSED' and r['invalid_block_count']==8 and r['capability_qualified_selection_leverage_supported'] is False

def test_selection_qualification_is_never_granted_by_this_diagnostic():
    assert C.assemble_panel(_synthetic_blocks(True,False))['selection_qualification'] is False

def test_runner_has_exactly_32_jobs():
    assert len(RP.jobs())==32 and len(set(RP.jobs()))==32

def test_resolve_max_workers_allows_only_zero_or_sixteen(monkeypatch):
    monkeypatch.setattr(RP.os,'cpu_count',lambda:64); assert RP.resolve_max_workers(0,32)==16 and RP.resolve_max_workers(16,32)==16
    with pytest.raises(ValueError): RP.resolve_max_workers(8,32)

def test_close_before_rename_finalization(tmp_path):
    order=[]
    class Owner:
        def close(self): order.append('close')
    sim=SimpleNamespace(knowledge=Owner(),evolution_progress=None,metrics=None)
    partial=tmp_path/'p'; final=tmp_path/'f'; partial.mkdir(); PROBE.finalize_arm_directory(partial=partial,final=final,simulation=sim); order.append('after'); assert final.is_dir() and not partial.exists() and order==['close','after']

def test_probe_contains_no_exact_branch_or_clone_path():
    text=(STUDY/'run_probe.py').read_text(); assert 'mediation_branches' not in text and '.clone(' not in text and 'neutralize_treated_learned_state' not in text

def test_target_source_paths_are_unique_and_include_authority():
    paths=C.target_source_paths(); assert len(paths)==len(set(paths)); assert 'docs/迭代/v0.345_capability_qualified_standing_variation_Selection_leverage资格预注册.md' in paths
