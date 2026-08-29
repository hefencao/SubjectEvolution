from __future__ import annotations
from pathlib import Path
import pytest
from contract import ASSIGNMENTS,BLOCKS,CELLS,IDENTIFIED_LABEL,STRUCTURE_PANELS,aligned_nonzero,assess_block,assemble_panel,build_target,heredity_on,learning_on,verify_target
from run_panel import jobs,resolve_max_workers
from run_probe import assignment_indices,reciprocal_ok,replacement_index

def report(block,assignment,cell):
 b=next(x for x in BLOCKS if x['id']==block);perm=assignment_indices(b['assignment_seed'],assignment);h0=not heredity_on(cell);l0=not learning_on(cell)
 return {'block_id':block,'panel':b['panel'],'cohort':b['cohort'],'world_seed':b['world_seed'],'assignment_seed':b['assignment_seed'],'replacement_seed':b['replacement_seed'],'structure_seed':STRUCTURE_PANELS[b['panel']],'assignment':assignment,'cell':cell,'ticks_recorded':256,'world_identity_sha256':'w','structure_panel_sha256':'p','treatment_structure_index_by_lineage':{str(i+1):perm[i] for i in range(24)},'reciprocal_assignment_integrity':True,'parent_child_identity_all':True,'newborn_acquired_delta_zero_all':True,'inherit_structure_on_birth':True,'parent_copy_pre_replacement_all':True,'birth_count':4,'neutral_replacement_count':4 if h0 else 0,'neutral_replacement_parent_identity_different_all':True,'neutral_replacement_source_panel_all':True,'neutral_replacement_nonstructural_unchanged_all':True,'neutral_replacement_before_next_activation_all':True,'cumulative_updated_targets':0 if l0 else 5,'cumulative_applied_l1_delta':0.0 if l0 else 1.0,'observer_lineage_or_structure_feedback':False,'designer_fitness_or_reward':False,'descendant_parent_births_by_treatment_structure_index':{},'first_nonzero_learned_state_tick_by_treatment_structure_index':{},'first_descendant_parent_birth_tick_by_treatment_structure_index':{}}
def block_reports(block):return {(a,c):report(block,a,c) for a in ASSIGNMENTS for c in CELLS}
def set_pair(rs,cell,a_counts,b_counts,temporal=False):
 rs[('A',cell)]['descendant_parent_births_by_treatment_structure_index']={'0':a_counts[0],'1':a_counts[1]};rs[('B',cell)]['descendant_parent_births_by_treatment_structure_index']={'0':b_counts[0],'1':b_counts[1]}
 if cell=='L1H1' and temporal:
  for a in ASSIGNMENTS:rs[(a,cell)]['first_nonzero_learned_state_tick_by_treatment_structure_index']={'0':2};rs[(a,cell)]['first_descendant_parent_birth_tick_by_treatment_structure_index']={'0':10}
def identified_block(block):
 rs=block_reports(block)
 set_pair(rs,'L1H1',(3,1),(3,1),True)   # C11=.5
 set_pair(rs,'L0H1',(1,1),(1,1))        # C01=0
 set_pair(rs,'L1H0',(3,1),(1,1))        # C10=.25
 set_pair(rs,'L0H0',(1,1),(1,1))        # C00=0; J=.25
 return rs
def test_budget_and_fresh_seed_owners():
 assert STRUCTURE_PANELS=={'P1':97401,'P2':97402};assert len(BLOCKS)==8;assert len(jobs())==64;assert {b['world_seed'] for b in BLOCKS}==set(range(97501,97509));assert {b['assignment_seed'] for b in BLOCKS}==set(range(97601,97609));assert {b['replacement_seed'] for b in BLOCKS}==set(range(97701,97709))
def test_cells_form_complete_2x2():
 assert CELLS==('L1H1','L0H1','L1H0','L0H0');assert [(learning_on(c),heredity_on(c)) for c in CELLS]==[(True,True),(False,True),(True,False),(False,False)]
def test_reciprocal_assignments_exact():
 for b in BLOCKS:
  a=assignment_indices(b['assignment_seed'],'A');q=assignment_indices(b['assignment_seed'],'B');assert reciprocal_ok(a,q);assert sorted(a)==sorted(q)==list(range(24))
def test_replacement_index_is_deterministic_and_excludes_parent():
 for parent in range(24):
  a=replacement_index(child_entity_id=123,replacement_seed=97701,parent_structure_index=parent);b=replacement_index(child_entity_id=123,replacement_seed=97701,parent_structure_index=parent);assert a==b and 0<=a<24 and a!=parent
def test_zero_denominator_is_zero_not_missing():
 p=assess_block(block_reports('P1A1'),'P1A1')['pair_results'][0];assert p['C_L1H1']==0 and p['D_L1H1']==[0.0,0.0]
def test_block_allows_reciprocal_placement_sign_flip():
 rs=block_reports('P1A1');set_pair(rs,'L1H1',(4,1),(2,3),True);p=assess_block(rs,'P1A1')['pair_results'][0];assert p['D_L1H1'][0]>0 and p['D_L1H1'][1]<0 and p['C_L1H1']>0 and p['I_L1H1']!=0
def test_learning_off_cells_must_be_zero_write():
 rs=identified_block('P1A1');rs[('A','L0H0')]['cumulative_updated_targets']=1;assert assess_block(rs,'P1A1')['integrity_ok'] is False
def test_h0_requires_functional_neutral_replacement_for_every_birth():
 rs=identified_block('P1A1');rs[('A','L1H0')]['neutral_replacement_count']=3;assert assess_block(rs,'P1A1')['integrity_ok'] is False
def test_panel_identifies_joint_interaction_in_both_structure_panels():
 vals=[assess_block(identified_block(b['id']),b['id']) for b in BLOCKS];p=assemble_panel(vals);assert p['repeatable_across_fresh_structure_panels'] is True;assert p['identified_pair_count']==2;pair=p['structure_panels']['P1']['pairs'][0];assert pair['status']==IDENTIFIED_LABEL;assert pair['primary_C11_recurrence'] and pair['Learning_contribution_under_H'] and pair['identity_heredity_contribution_under_L'] and pair['joint_interaction_supported']
def test_joint_interaction_is_required_not_two_separate_main_effects():
 vals=[]
 for b in BLOCKS:
  rs=identified_block(b['id']);set_pair(rs,'L0H1',(3,1),(1,1));vals.append(assess_block(rs,b['id']))
 p=assemble_panel(vals);pair=p['structure_panels']['P1']['pairs'][0];assert pair['primary_C11_recurrence'] is True and pair['Learning_contribution_under_H'] is True and pair['identity_heredity_contribution_under_L'] is True;assert pair['joint_interaction_supported'] is False;assert p['repeatable_across_fresh_structure_panels'] is False
def test_temporal_support_is_claim_gate_not_block_censor():
 vals=[]
 for b in BLOCKS:
  rs=identified_block(b['id']);rs[('A','L1H1')]['first_nonzero_learned_state_tick_by_treatment_structure_index']={};rs[('B','L1H1')]['first_nonzero_learned_state_tick_by_treatment_structure_index']={};vals.append(assess_block(rs,b['id']))
 p=assemble_panel(vals);pair=p['structure_panels']['P1']['pairs'][0];assert pair['primary_C11_recurrence'] is True;assert pair['temporal_mediation_supported'] is False;assert p['repeatable_across_fresh_structure_panels'] is False
def test_aligned_nonzero_requires_directional_contribution():
 assert aligned_nonzero(.2,.5);assert aligned_nonzero(-.2,-.5);assert not aligned_nonzero(-.2,.5);assert not aligned_nonzero(0,.5)
def test_workers_only_zero_or_sixteen():
 assert 1<=resolve_max_workers(0,64)<=16;assert resolve_max_workers(16,64)==16
 with pytest.raises(ValueError):resolve_max_workers(8,64)
def test_target_roundtrip_when_frozen():
 root=Path(__file__).resolve().parents[2];target=Path(__file__).with_name('target.json')
 if target.exists():assert verify_target(project=root,target=target)['arm_count']==64
 else:assert build_target(root)['panel']['arm_count']==64
