from __future__ import annotations
from pathlib import Path
import pytest
from contract import ASSIGNMENTS,BLOCKS,IDENTIFIED_LABEL,MECHANISMS,STRUCTURE_PANELS,assess_block,assemble_panel,build_target,dependent,structure_pairs,verify_target
from run_panel import jobs,resolve_max_workers
from run_probe import assignment_indices,reciprocal_ok

def report(block,assignment,mechanism):
 b=next(x for x in BLOCKS if x['id']==block); cut=mechanism=='feedback_plasticity_write_cut'; icut=mechanism=='structural_inheritance_cut';perm=assignment_indices(b['assignment_seed'],assignment)
 return {'block_id':block,'panel':b['panel'],'cohort':b['cohort'],'world_seed':b['world_seed'],'assignment_seed':b['assignment_seed'],'structure_seed':STRUCTURE_PANELS[b['panel']],'assignment':assignment,'mechanism':mechanism,'ticks_recorded':256,'world_identity_sha256':'w','structure_panel_sha256':'p','structure_index_by_lineage':{str(i+1):perm[i] for i in range(24)},'reciprocal_assignment_integrity':True,'parent_child_identity_all':True,'newborn_acquired_delta_zero_all':True,'observer_lineage_or_structure_feedback':False,'designer_fitness_or_reward':False,'inherit_structure_on_birth':not icut,'structural_parent_copy_all':not icut,'birth_count':4,'structural_cut_changed_count':2 if icut else 0,'cumulative_updated_targets':0 if cut else 5,'cumulative_applied_l1_delta':0.0 if cut else 1.0,'descendant_parent_births_by_structure_index':{},'first_nonzero_learned_state_tick_by_structure_index':{},'first_descendant_parent_birth_tick_by_structure_index':{}}
def block_reports(block):return {(a,m):report(block,a,m) for a in ASSIGNMENTS for m in MECHANISMS}
def set_pair(rs,mechanism,da_counts,db_counts,temporal=True):
 rs[('A',mechanism)]['descendant_parent_births_by_structure_index']={'0':da_counts[0],'1':da_counts[1]};rs[('B',mechanism)]['descendant_parent_births_by_structure_index']={'0':db_counts[0],'1':db_counts[1]}
 if mechanism=='intact' and temporal:
  for a in ASSIGNMENTS:rs[(a,'intact')]['first_nonzero_learned_state_tick_by_structure_index']={'0':2};rs[(a,'intact')]['first_descendant_parent_birth_tick_by_structure_index']={'0':10}
def identified_block(block,sign=1):
 rs=block_reports(block)
 if sign>0:set_pair(rs,'intact',(3,1),(1,3)); # D_A=.5,D_B=-.5 => C0; not useful
 # Use reciprocal placement interaction without requiring same sign but nonzero C.
 if sign>0:set_pair(rs,'intact',(4,1),(2,3)) # .6,-.2 => C .2
 else:set_pair(rs,'intact',(1,4),(3,2)) # -.6,.2 => -.2
 set_pair(rs,'feedback_plasticity_write_cut',(1,1),(1,1),False);set_pair(rs,'structural_inheritance_cut',(1,1),(1,1),False)
 return rs
def test_budget_and_seed_owners():
 assert STRUCTURE_PANELS=={'P1':97101,'P2':97102};assert len(BLOCKS)==8;assert len(jobs())==48;assert {b['world_seed'] for b in BLOCKS}==set(range(97201,97209));assert {b['assignment_seed'] for b in BLOCKS}==set(range(97301,97309))
def test_reciprocal_assignments_exact():
 for b in BLOCKS:
  a=assignment_indices(b['assignment_seed'],'A');q=assignment_indices(b['assignment_seed'],'B');assert reciprocal_ok(a,q);assert sorted(a)==sorted(q)==list(range(24))
def test_zero_denominator_is_zero_not_missing():
 r=assess_block(block_reports('P1A1'),'P1A1');p=r['pair_results'][0];assert p['C_intact']==0 and p['D_intact']==[0.0,0.0]
def test_block_allows_placement_sign_flip_and_keeps_interaction():
 r=assess_block(identified_block('P1A1'),'P1A1');p=r['pair_results'][0];assert p['D_intact'][0]>0 and p['D_intact'][1]<0 and p['C_intact']>0 and p['I_intact']!=0
def test_learning_cut_must_be_zero_write():
 rs=identified_block('P1A1');rs[('A','feedback_plasticity_write_cut')]['cumulative_updated_targets']=1;assert assess_block(rs,'P1A1')['integrity_ok'] is False
def test_panel_identifies_recurrent_pair_in_both_structure_panels():
 vals=[]
 for b in BLOCKS:vals.append(assess_block(identified_block(b['id'],1),'%s'%b['id']))
 p=assemble_panel(vals);assert p['repeatable_across_fresh_structure_panels'] is True;assert p['identified_pair_count']==2;assert p['structure_panels']['P1']['pairs'][0]['status']==IDENTIFIED_LABEL
def test_panel_requires_both_fresh_structure_panels():
 vals=[]
 for b in BLOCKS:
  rs=identified_block(b['id'],1)
  if b['panel']=='P2':set_pair(rs,'intact',(1,1),(1,1))
  vals.append(assess_block(rs,b['id']))
 assert assemble_panel(vals)['repeatable_across_fresh_structure_panels'] is False
def test_temporal_support_is_mediation_gate_not_primary_block_censor():
 vals=[]
 for b in BLOCKS:
  rs=identified_block(b['id'],1);rs[('A','intact')]['first_nonzero_learned_state_tick_by_structure_index']={};rs[('B','intact')]['first_nonzero_learned_state_tick_by_structure_index']={};vals.append(assess_block(rs,b['id']))
 p=assemble_panel(vals);assert p['structure_panels']['P1']['pairs'][0]['primary_acf_recurrence'] is True;assert p['repeatable_across_fresh_structure_panels'] is False
def test_dependence_requires_sign_change_or_strict_abs_reduction():
 assert dependent(.2,0.0);assert dependent(.2,-.2);assert not dependent(.2,.2);assert not dependent(.2,.3)
def test_workers_only_zero_or_sixteen():
 assert 1<=resolve_max_workers(0,48)<=16;assert resolve_max_workers(16,48)==16
 with pytest.raises(ValueError):resolve_max_workers(8,48)
def test_target_roundtrip_when_frozen():
 root=Path(__file__).resolve().parents[2];target=Path(__file__).with_name('target.json')
 if target.exists():assert verify_target(project=root,target=target)['arm_count']==48
 else:assert build_target(root)['panel']['arm_count']==48
