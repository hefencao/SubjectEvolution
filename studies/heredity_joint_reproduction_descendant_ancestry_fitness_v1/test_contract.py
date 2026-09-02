from __future__ import annotations
import copy,importlib.util,json
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
def load(name):
 s=importlib.util.spec_from_file_location('joint_'+name,HERE/f'{name}.py');m=importlib.util.module_from_spec(s);assert s and s.loader;s.loader.exec_module(m);return m
C=load('contract');R=load('run_panel')
from se.runtime.birth_ancestry import BirthAncestryEventBatch

def test_fresh_panel_identity_and_zero_outcome_selection():
 a=json.loads((HERE/'fresh_seed_audit.json').read_text());assert C.SEEDS==tuple(range(410101,410133));assert a['candidate_seeds']==list(C.SEEDS);assert a['status']=='PASS';assert a['candidate_outcome_data_read_for_selection'] is False;assert a['simulation_runs_during_audit']==0

def test_budget_direction_and_claim_boundary():
 assert C.EXPOSURE_WINDOW_STEPS==C.POST_LANDMARK_FOLLOWUP_STEPS==1024 and C.MAXIMUM_TOTAL_WORLD_STEPS==98368
 assert {n:C.required_positive_sources(n) for n in (8,12,16,24,30,32)}=={8:6,12:9,16:12,24:18,30:23,32:24}
 assert C.classify_primary_deltas([1]*7)['direction_evaluated'] is False
 p=C.classify_primary_deltas([1]*6+[-1]*2);assert p['development_grade_positive_effect'] is True and p['effect_size_floor'] is None and p['selection_qualification'] is False

def test_semantic_replay_comparator_is_exact_shared_surface():
 a={'x':np.asarray([1.,np.nan],dtype=np.float32),'i':np.asarray([1],dtype=np.int32)};b=copy.deepcopy(a);assert R._semantic_leaf_exact_report(a,b)['passed'];b['x'][0]=np.float32(1.000002);assert not R._semantic_leaf_exact_report(a,b)['passed'];text=(HERE/'run_panel.py').read_text();assert 'from se.analysis.parity import _semantic_leaves' in text and 'pickle.dumps' not in text

def test_ancestry_credit_and_descendant_exclusion():
 c={1:1.,2:1.,9:0.};ev=BirthAncestryEventBatch(tick=1,child_entity_ids=np.asarray([3],dtype=np.uint64),child_subject_ids=np.asarray([30],dtype=np.uint64),genetic_parent_count=np.asarray([2],dtype=np.uint8),genetic_parent_entity_ids=np.asarray([[1,2]],dtype=np.uint64),genetic_parent_subject_ids=np.asarray([[10,20]],dtype=np.uint64));mass,pairs=R._apply_ancestry_events(c,ev);assert mass==1 and pairs==1 and c[3]==1

def test_runner_uses_pre_capacity_scratch_joint_planner_and_parent_cohort():
 t=(HERE/'run_panel.py').read_text();
 for token in ('order_reproduction_candidates','plan_joint_reproduction_birth_requests','scratch.success[ordered]=True','effective_joint_event','landmark_acting_parent_entity_ids','physical_birth_allocation_exact_between_arms_required\':False'):
  assert token in t
 assert '.lineage_id' not in t and 'lineage_id[' not in t

def test_runner_single_use_and_assessor_independent():
 r=(HERE/'run_panel.py').read_text();a=(HERE/'independent_assessment.py').read_text();assert 'formal result root exists; no rerun' in r;assert 'scientific_assessment_performed\':False' in r;assert 'independent assessment is single-use' in a;assert "'selection_qualification':False" in a and "'V7_authorized':False" in a


def test_prefreeze_source_identity_surface_exists_and_is_unique():
 paths=C._source_paths();assert len(paths)==len(set(paths));missing=[p for p in paths if not (C.PROJECT/p).is_file()];assert missing==[]
 assert not C.RESULT_ROOT.exists()

def test_target_when_frozen_verifies_zero_world_and_single_use():
 p=HERE/'target.json'
 if not p.exists():return
 info=C.verify_target(p);d=json.loads(p.read_text());assert info['source_count']==32;assert d['mechanical_preflight']['preregistration_simulation_runs']==d['mechanical_preflight']['preregistration_simulation_step_calls']==0;assert d['mechanical_preflight']['formal_result_root_absent'] is True;assert d['execution_contract']['single_use_result_root'] is True;assert d['selection_qualification'] is d['V7_authorized'] is False
