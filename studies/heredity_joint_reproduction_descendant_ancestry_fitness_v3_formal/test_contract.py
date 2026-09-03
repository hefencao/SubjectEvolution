from __future__ import annotations
import copy,importlib.util,json,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
CORE=HERE.parent/'heredity_joint_reproduction_descendant_ancestry_fitness_v2'
ENDPOINT=HERE.parent/'heredity_joint_reproduction_ancestry_endpoint_scope_runner_v3'
sys.path.insert(0,str(HERE)); sys.path.insert(0,str(CORE)); sys.path.insert(0,str(ENDPOINT))

def load(name):
    spec=importlib.util.spec_from_file_location('joint_v2_formal_'+name,HERE/f'{name}.py'); module=importlib.util.module_from_spec(spec); assert spec and spec.loader; spec.loader.exec_module(module); return module
C=load('contract'); R=load('run_panel')
import runner_core as RC
from se.runtime.birth_ancestry import BirthAncestryEventBatch

def test_fresh_panel_identity_and_zero_outcome_selection():
    audit=json.loads((HERE/'fresh_seed_audit.json').read_text())
    assert C.SEEDS==tuple(range(412101,412133)); assert audit['candidate_seeds']==list(C.SEEDS); assert audit['status']=='PASS'
    assert audit['git_independent_selected_family_hits']==audit['external_bounded_selected_family_hits']==0
    assert audit['candidate_outcome_data_read_for_selection'] is False; assert audit['simulation_runs_during_audit']==audit['simulation_step_calls_during_audit']==0
    assert audit['prior_410xxx_reuse'] is False and audit['prior_411xxx_reuse'] is False

def test_budget_direction_and_claim_boundary_unchanged_from_blueprint():
    assert C.EXPOSURE_WINDOW_STEPS==C.POST_LANDMARK_FOLLOWUP_STEPS==1024 and C.MAXIMUM_TOTAL_WORLD_STEPS==98368
    assert {n:C.required_positive_sources(n) for n in (8,12,16,24,30,32)}=={8:6,12:9,16:12,24:18,30:23,32:24}
    assert C.classify_primary_deltas([1]*7)['direction_evaluated'] is False
    positive=C.classify_primary_deltas([1]*6+[-1]*2); assert positive['development_grade_positive_effect'] is True and positive['effect_size_floor'] is None and positive['selection_qualification'] is False and positive['V7_authorized'] is False

def test_parent_historical_preflight_is_mechanical_only_and_frozen():
    summary=C._load_preflight_summary(); facts=summary['mechanical_facts']; admission=summary['admission']
    assert summary['summary_canonical_sha256']==C.PREFLIGHT_SUMMARY_CANONICAL_SHA256
    assert summary['historical_seed']==409101 and summary['scientific_effect_assessment_performed'] is False
    assert facts['rolling_checkpoint_write_count_before_landmark']==132 and facts['first_effective_joint_tick']==131
    assert facts['disabled_scout_replay_semantic_exact'] and facts['disabled_scout_replay_semantic_leaf_count']==6804
    assert facts['ordinary_single_parent_analysis_event_size']==1 and facts['ordinary_single_parent_runtime_endpoint_published'] is False and facts['ordinary_single_parent_parent_counts']==[1]
    assert facts['joint_explicit_parentage_analysis_event_size']==1 and facts['joint_runtime_endpoint_published'] is True and facts['joint_parent_counts']==[2]
    assert facts['prospective_joint_plan_exact_to_enabled_landmark'] and facts['post_observer_independent_checkpoint_ok'] and facts['post_observer_joint_checkpoint_ok']
    assert admission['fresh_execution_authorized_now'] is False and admission['scientific_estimand_change'] is False

def test_formal_runner_uses_frozen_checkpoint_compatible_owner_without_custom_resolver():
    text=(HERE/'run_panel.py').read_text()
    assert 'RecordingConflictResolver' not in text and 'conflict_resolver=' not in text
    assert 'RC.recording_resolver_step(source)' in text and 'RC.assert_builtin_resolver(source); source.save_full_checkpoint(rolling)' in text
    assert 'RC.restore_branch' in text and 'RC.semantic_leaf_exact_report' in text
    assert "'built_in_resolver_checkpoint_compatible':True" in text
    core=(CORE/'runner_core.py').read_text(); endpoint=(ENDPOINT/'endpoint_observer.py').read_text(); assert 'resolver.resolve = wrapped' in core and 'del resolver.__dict__["resolve"]' in core; assert 'runtime_endpoint_should_publish' in endpoint and 'ordinary disabled-exchange birth unexpectedly published' in endpoint; assert 'EO.birth_event_observer' in text

def test_semantic_replay_comparator_remains_exact_shared_surface():
    base={'x':np.asarray([1.,np.nan],dtype=np.float32),'i':np.asarray([1],dtype=np.int32)}; candidate=copy.deepcopy(base)
    assert RC.semantic_leaf_exact_report(base,candidate)['passed']; candidate['x'][0]=np.float32(1.000002); assert not RC.semantic_leaf_exact_report(base,candidate)['passed']

def test_ancestry_credit_and_descendant_exclusion_helper():
    credits={1:1.,2:1.,9:0.}; event=BirthAncestryEventBatch(tick=1,child_entity_ids=np.asarray([3],dtype=np.uint64),child_subject_ids=np.asarray([30],dtype=np.uint64),genetic_parent_count=np.asarray([2],dtype=np.uint8),genetic_parent_entity_ids=np.asarray([[1,2]],dtype=np.uint64),genetic_parent_subject_ids=np.asarray([[10,20]],dtype=np.uint64))
    mass,pairs=R._apply_ancestry_events(credits,event); assert mass==1 and pairs==1 and credits[3]==1

def test_runner_single_use_and_assessor_independent():
    runner=(HERE/'run_panel.py').read_text(); assessor=(HERE/'independent_assessment.py').read_text()
    assert 'formal result root exists; no rerun' in runner and 'seed output exists; no rerun' in runner and 'panel halted; no automatic rerun' in runner
    assert "'scientific_assessment_performed':False" in runner
    assert 'independent assessment is single-use' in assessor and "'repair_preflight_effect_inference_used':False" in assessor
    assert "'selection_qualification':False" in assessor and "'V7_authorized':False" in assessor

def test_prefreeze_source_identity_surface_exists_unique_and_result_root_absent():
    paths=C._source_paths(); assert len(paths)==len(set(paths)); missing=[path for path in paths if not (C.PROJECT/path).is_file()]; assert missing==[]
    assert not C.RESULT_ROOT.exists()

def test_target_when_frozen_verifies_zero_fresh_world_and_single_use():
    path=HERE/'target.json'
    if not path.exists(): return
    info=C.verify_target(path); target=json.loads(path.read_text()); assert info['source_count']==32
    pre=target['mechanical_preflight']; assert pre['preregistration_fresh_simulation_runs']==pre['preregistration_fresh_simulation_step_calls']==0; assert pre['historical_nonfresh_preflight_passed'] is True; assert pre['simulation_conflict_resolver_remains_builtin'] is True; assert pre['full_checkpoints_outside_observer_context'] is True; assert pre['formal_result_root_absent'] is True
    assert target['execution_contract']['single_use_result_root'] is True; assert target['selection_qualification'] is target['V7_authorized'] is False
