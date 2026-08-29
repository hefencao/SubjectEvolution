from __future__ import annotations
from copy import deepcopy
from pathlib import Path
import json

import pytest

from contract import (
    CONDITIONS, COHORTS, IDENTIFIED_LABEL, MECHANISMS, MAPPINGS, PANEL_SEEDS, PANEL_TICKS,
    assess_seed, assemble_panel, build_target, verify_target,
)
from run_panel import resolve_max_workers
from run_probe import _pairings


def mappings():
    original={str(i):f"S{i:02d}" for i in range(1,25)}
    swap=dict(original)
    for i in range(1,25,2): swap[str(i)],swap[str(i+1)]=original[str(i+1)],original[str(i)]
    return original,swap


def report(seed:int,condition:str):
    mapping,mechanism=condition.split('__',1); original,swap=mappings(); m=original if mapping=='original' else swap
    learning_cut=mechanism=='feedback_plasticity_write_cut'; inheritance_cut=mechanism=='structural_inheritance_cut'
    r={
      'seed':seed,'condition':condition,'ticks_recorded':PANEL_TICKS,'world_identity_sha256':'world','founder_lineages':list(range(1,25)),
      'founder_pairings':[[i,i+1] for i in range(1,25,2)],'structure_by_lineage':m,
      'structure_multiset_sha256':'same','parent_child_identity_all':True,'newborn_acquired_delta_zero_all':True,
      'inherit_structure_on_birth':not inheritance_cut,'structural_parent_copy_all':not inheritance_cut,
      'birth_count':4,'structural_cut_changed_count':2 if inheritance_cut else 0,
      'cumulative_updated_targets':0 if learning_cut else 5,'cumulative_applied_l1_delta':0.0 if learning_cut else 1.0,
      'descendant_parent_births_by_lineage':{},'first_nonzero_learned_state_tick_by_lineage':{},'first_descendant_parent_birth_tick_by_lineage':{},
    }
    return r


def identified_reports(seed:int=97001):
    rs={c:report(seed,c) for c in CONDITIONS}
    # S1 > S2 in both original and swapped intact mappings.
    rs['original__intact']['descendant_parent_births_by_lineage']={'1':3,'2':1}
    rs['pair_swap__intact']['descendant_parent_births_by_lineage']={'1':1,'2':4}
    for c in ('original__intact','pair_swap__intact'):
        rs[c]['first_nonzero_learned_state_tick_by_lineage']={'1':2,'2':3}
        rs[c]['first_descendant_parent_birth_tick_by_lineage']={'1':10,'2':12}
    # Both causal cuts erase the structure-oriented contrast.
    for mech in ('feedback_plasticity_write_cut','structural_inheritance_cut'):
        rs[f'original__{mech}']['descendant_parent_births_by_lineage']={'1':1,'2':1}
        rs[f'pair_swap__{mech}']['descendant_parent_births_by_lineage']={'1':1,'2':1}
    return rs


def test_frozen_panel_shape_and_budget():
    assert PANEL_SEEDS==tuple(range(97001,97009)); assert COHORTS['A']==tuple(range(97001,97005)); assert COHORTS['B']==tuple(range(97005,97009))
    assert len(CONDITIONS)==6 and len(PANEL_SEEDS)*len(CONDITIONS)==48
    assert set(CONDITIONS)=={f'{m}__{x}' for m in MAPPINGS for x in MECHANISMS}



def test_pairings_are_predeclared_adjacent_stable_lineages():
    assert _pairings(list(range(1,25))) == [[i,i+1] for i in range(1,25,2)]
    with pytest.raises(RuntimeError): _pairings(list(range(1,23)))

def test_identified_pair_requires_structure_following_learning_and_heredity_dependence():
    result=assess_seed(identified_reports())
    assert result['integrity_ok'] is True; assert result['identified_pair_count']==1; assert result['identified_seed'] is True
    pair=result['pair_results'][0]; assert pair['status']==IDENTIFIED_LABEL; assert pair['learning_dependent'] and pair['heredity_dependent']


def test_same_lineage_direction_after_swap_does_not_count_as_structure_following():
    rs=identified_reports(); rs['pair_swap__intact']['descendant_parent_births_by_lineage']={'1':4,'2':1}
    result=assess_seed(rs); assert result['pair_results'][0]['status']=='NOT_IDENTIFIED_FITNESS_DOES_NOT_FOLLOW_STRUCTURE_RECODING'


def test_no_learning_dependence_blocks_identification():
    rs=identified_reports()
    rs['original__feedback_plasticity_write_cut']['descendant_parent_births_by_lineage']={'1':3,'2':1}
    rs['pair_swap__feedback_plasticity_write_cut']['descendant_parent_births_by_lineage']={'1':1,'2':4}
    result=assess_seed(rs); assert result['pair_results'][0]['status']=='NOT_IDENTIFIED_NO_LEARNING_DEPENDENCE'


def test_no_heredity_dependence_blocks_identification():
    rs=identified_reports()
    rs['original__structural_inheritance_cut']['descendant_parent_births_by_lineage']={'1':3,'2':1}
    rs['pair_swap__structural_inheritance_cut']['descendant_parent_births_by_lineage']={'1':1,'2':4}
    result=assess_seed(rs); assert result['pair_results'][0]['status']=='NOT_IDENTIFIED_NO_HEREDITY_DEPENDENCE'


def test_learning_must_strictly_precede_descendant_reproduction():
    rs=identified_reports(); rs['original__intact']['first_nonzero_learned_state_tick_by_lineage']={'1':10}; rs['original__intact']['first_descendant_parent_birth_tick_by_lineage']={'1':10}
    result=assess_seed(rs); assert result['pair_results'][0]['status']=='NOT_EVALUABLE_LEARNING_OR_DESCENDANT_OPPORTUNITY'


def test_no_descendant_reproduction_is_opportunity_inconclusive_not_negative_selection():
    rs=identified_reports()
    for c in ('original__intact','pair_swap__intact'): rs[c]['descendant_parent_births_by_lineage']={}
    result=assess_seed(rs); assert result['status']=='INCONCLUSIVE_NO_SELECTION_OPPORTUNITY'; assert result['identified_pair_count']==0


def test_learning_cut_must_be_zero_write():
    rs=identified_reports(); rs['original__feedback_plasticity_write_cut']['cumulative_updated_targets']=1
    result=assess_seed(rs); assert result['integrity_ok'] is False; assert result['status']=='INVALID'


def test_panel_requires_recurrence_in_both_predeclared_cohorts():
    values=[]
    for s in PANEL_SEEDS:
        values.append({'seed':s,'integrity_ok':True,'evaluable_pair_count':1,'identified_pair_count':1 if s in (97001,97005) else 0,'identified_seed':s in (97001,97005)})
    panel=assemble_panel(values); assert panel['repeatable_across_fresh_cohorts'] is True; assert panel['cohorts']['A']['identified_seed_count']==1; assert panel['cohorts']['B']['identified_seed_count']==1
    values[4]['identified_seed']=False; values[4]['identified_pair_count']=0
    assert assemble_panel(values)['repeatable_across_fresh_cohorts'] is False


def test_workers_accept_only_zero_or_sixteen():
    assert 1 <= resolve_max_workers(0,48) <=16; assert resolve_max_workers(16,48)==16
    with pytest.raises(ValueError): resolve_max_workers(8,48)


def test_target_roundtrip_when_frozen_file_exists():
    root=Path(__file__).resolve().parents[2]; target=Path(__file__).with_name('target.json')
    if target.exists(): assert verify_target(project=root,target=target)['seeds']==list(PANEL_SEEDS)
    else: assert build_target(root)['panel']['arm_count']==48
