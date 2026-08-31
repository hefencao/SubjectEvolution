from __future__ import annotations
import ast, hashlib, importlib, inspect, json, sys
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import pytest

STUDY=Path(__file__).resolve().parent
PROJECT=STUDY.parents[1]
sys.path.insert(0,str(STUDY)); sys.path.insert(0,str(PROJECT/'src'))
import contract as C
import run_probe as R
import run_panel as P
import independent_assessment as A


def _policy_snapshot(*,svm,combined,mask,prob,cdf,u=0.15,action=0):
    return {
      'entity_id':7,'subject_id':9,'world_row':0,
      'subject_vm_logits':list(svm),'combined_logits':list(combined),'action_mask':list(mask),
      'probabilities':list(prob),'cumulative_probabilities':list(cdf),
      'random_key_uint64':123,'uniform_draw':float(u),'draw_index':0,
      'sampled_action':int(action),'recomputed_action':int(action),
      'canonical_intent':{'entity_id':7,'subject_id':9,'final_action':int(action),'target_entity_id':0,'argument_values':[0.0]},
    }


def _uniform(mask):
    n=sum(mask); p=[(1.0/n if x else 0.0) for x in mask]; c=np.cumsum(p).tolist(); return p,c


def test_fresh_family_geometry_and_static_supply():
    assert C.STRUCTURE_CANDIDATE_SEEDS==tuple(range(360101,360125))
    assert C.WORLD_SEEDS==tuple(range(360201,360217))
    assert C.ASSIGNMENT_SEEDS==tuple(range(360301,360317))
    audit=json.loads((STUDY/'fresh_seed_audit.json').read_text())
    assert audit['selected_family']=='360xxx' and audit['all_candidate_seeds_unused'] is True and audit['collisions']==[]
    assert [x['family'] for x in audit['rejected_candidate_families']]==['356xxx','357xxx','358xxx','359xxx']
    assert audit['candidate_seeds']==[*C.STRUCTURE_CANDIDATE_SEEDS,*C.WORLD_SEEDS,*C.ASSIGNMENT_SEEDS]


def test_v2_supply_first24_is_unique_and_fixed():
    d,counts,v1,v2=C.selected_structure_descriptors()
    assert v1==65 and v2==45 and len(d)==24
    assert len({x['structural_sha256'] for x in d})==24
    assert C.canonical_sha256(d)=='6ea60ed236e1077da5750fd7992784f91f49779cb090a7e87cef5926f3549154'
    assert all(x['affordance_schema']==C.STATIC_AFFORDANCE_SCHEMA for x in d)
    assert sum(x['v2'] for x in counts.values())==45


def test_assignment_and_world_geometry_are_deterministic():
    for seed in C.ASSIGNMENT_SEEDS[:3]:
        a=C.assignment_indices(seed); assert sorted(a)==list(range(24)) and a==C.assignment_indices(seed)
    assert C.world_spec(360201)=={'ordinal':0,'world_seed':360201,'assignment_seed':360301}
    with pytest.raises(ValueError): C.world_spec(355201)


def test_subject_config_keeps_science_parameters_frozen():
    cfg=R._subject_config()
    assert cfg.eligibility.policy_decision_schema==C.POLICY_DECISION_ELIGIBILITY_SCHEMA
    assert cfg.feedback_plasticity.eligibility_source_schema==C.FEEDBACK_PLASTICITY_ELIGIBILITY_SOURCE_SCHEMA
    assert cfg.eligibility.temporal_basis_schema=='single-exponential-scalar-v1'
    assert cfg.eligibility.decay==pytest.approx(0.9) and cfg.eligibility.max_age_ticks==24
    assert cfg.feedback_plasticity.step_scale==pytest.approx(0.1)
    assert cfg.eligibility.canonical_decision_ancestry_carrier_schema=='disabled'


def test_latest_component_decay_and_expiry_are_exact():
    latest={'node_latest_nonzero_mark':np.array([2.0,-3.0]),'edge_latest_nonzero_mark':np.array([4.0]),'node_latest_nonzero_tick':np.array([10,10]),'edge_latest_nonzero_tick':np.array([10]),'node_latest_nonzero_action':np.array([1,2]),'edge_latest_nonzero_action':np.array([3])}
    raw,decayed,tick,elapsed,action=R._latest_component(latest,'node',1,13,0.9,24)
    assert raw==-3.0 and decayed==pytest.approx(-3.0*(0.9**3)) and tick==10 and elapsed==3 and action==2
    raw,decayed,tick,elapsed,action=R._latest_component(latest,'edge',0,35,0.9,24)
    assert raw==4.0 and decayed==0.0 and elapsed==25 and action==3
    assert R._latest_component(None,'node',0,12,0.9,24)==(None,None,None,None,None)
    with pytest.raises(RuntimeError): R._latest_component(latest,'node',0,9,0.9,24)


def test_next_policy_summary_zero_masked_and_valid_classes():
    mask=[True,True,True,True,False,True,False,True]; p,c=_uniform(mask)
    neutral=_policy_snapshot(svm=[0]*8,combined=[0]*8,mask=mask,prob=p,cdf=c)
    zero=_policy_snapshot(svm=[0]*8,combined=[0]*8,mask=mask,prob=p,cdf=c)
    z=R._next_policy_summary(zero,neutral,0.5)
    assert z['exposure_class']=='ZERO_LOGIT' and z['valid_action_logit_gain_per_write_l1']==0.0
    masked=_policy_snapshot(svm=[0,0,0,0,0.7,0,0,0],combined=[0,0,0,0,0.7,0,0,0],mask=mask,prob=p,cdf=c)
    m=R._next_policy_summary(masked,neutral,0.5)
    assert m['exposure_class']=='MASKED_ONLY' and m['masked_shift_ports']==[4] and m['valid_shift_ports']==[]
    # valid port1 shifts while fixed draw remains in action0; probabilities/CDF are explicitly self-consistent.
    vp=[0.21,0.156,0.158,0.159,0.0,0.16,0.0,0.157]; vc=np.cumsum(vp).tolist()
    valid=_policy_snapshot(svm=[0,0.2,0,0,0,0,0,0],combined=[0,0.2,0,0,0,0,0,0],mask=mask,prob=vp,cdf=vc)
    v=R._next_policy_summary(valid,neutral,0.5)
    assert v['exposure_class']=='VALID_ACTION_SHIFT' and v['valid_shift_ports']==[1]
    assert v['max_abs_valid_action_combined_logit_shift']==pytest.approx(0.2)
    assert v['valid_action_logit_gain_per_write_l1']==pytest.approx(0.4)


def test_latest_nonzero_mark_retention_ignores_later_zero_commit_on_same_locus():
    state={}
    R._update_latest_nonzero_marks(state,'7:9',tick=5,sampled_action=1,node_delta=np.array([0.5,0.0]),edge_delta=np.array([0.0]),mark_abs_sum=0.5,score_abs_sum=1.0)
    R._update_latest_nonzero_marks(state,'7:9',tick=6,sampled_action=2,node_delta=np.array([0.0,0.25]),edge_delta=np.array([0.0]),mark_abs_sum=0.25,score_abs_sum=1.0)
    a=state['7:9']
    assert a['node_latest_nonzero_tick'].tolist()==[5,6] and a['node_latest_nonzero_action'].tolist()==[1,2]
    raw,decayed,tick,elapsed,action=R._latest_component(a,'node',0,7,0.9,24)
    assert raw==pytest.approx(0.5) and decayed==pytest.approx(0.5*0.9**2) and tick==5 and elapsed==2 and action==1


def test_enrich_writer_reconstructs_exact_loci_and_history_residual():
    # One row, 2 node loci, 1 edge locus. Node0 and edge0 mutate persistently.
    storage=SimpleNamespace(
      occupied=np.array([True]),owner_entity_id=np.array([7],dtype=np.uint64),owner_subject_id=np.array([9],dtype=np.uint64),
      node_learned_bias_delta=np.array([[0.25,0.0]],dtype=np.float32),edge_learned_forward_gate_delta=np.array([[-0.5]],dtype=np.float32),
      node_policy_eligibility_value=np.array([[0.8,0.0]],dtype=np.float32),edge_policy_eligibility_value=np.array([[-0.4]],dtype=np.float32),
      node_policy_eligibility_age=np.array([[2,99]],dtype=np.uint16),edge_policy_eligibility_age=np.array([[3]],dtype=np.uint16),
      node_id=np.array([[101,102]],dtype=np.uint64),node_activation_period=np.array([[2,1]],dtype=np.uint8),node_activation_phase=np.array([[1,0]],dtype=np.uint8),
      node_output_port=np.array([[3,-1]],dtype=np.int16),node_output_gate=np.array([[0.7,0.0]],dtype=np.float32),node_eligibility_gate=np.array([[0.5,0.0]],dtype=np.float32),node_operator_id=np.array([[0,0]],dtype=np.uint8),
      edge_id=np.array([[201]],dtype=np.uint64),edge_source=np.array([[0]],dtype=np.int16),edge_target=np.array([[1]],dtype=np.int16),edge_delay=np.array([[1]],dtype=np.uint8),edge_phase_mask=np.array([[3]],dtype=np.uint8),edge_forward_gate=np.array([[1.2]],dtype=np.float32),edge_eligibility_gate=np.array([[0.4]],dtype=np.float32),
      cfg=SimpleNamespace(eligibility=SimpleNamespace(decay=0.9,max_age_ticks=24),feedback_plasticity=SimpleNamespace(step_scale=0.1)),
    )
    writer={'entity_id':7,'subject_id':9,'owner_key':'7:9','node':np.array([0.0,0.0],dtype=np.float32),'edge':np.array([0.0],dtype=np.float32),'updated_nodes':1,'updated_edges':1}
    batch=SimpleNamespace(rows=np.array([0],dtype=np.int32),modulation=np.array([0.5],dtype=np.float32),tick=12)
    latest={}
    R._update_latest_nonzero_marks(latest,'7:9',tick=10,sampled_action=2,node_delta=np.array([1.0,0.0]),edge_delta=np.array([-0.25]),mark_abs_sum=1.25,score_abs_sum=1.5)
    out=R._enrich_writer(storage,writer,batch,0,latest,12)
    assert out['changed_locus_count']==2 and out['feedback_modulation']==pytest.approx(0.5)
    by={(x['kind'],x['index']):x for x in out['changed_loci']}
    n=by[('node',0)]; e=by[('edge',0)]
    assert n['persistent_delta']==pytest.approx(0.25) and e['persistent_delta']==pytest.approx(-0.5)
    assert n['latest_nonzero_policy_mark_decayed_to_write']==pytest.approx(0.81)
    assert e['latest_nonzero_policy_mark_decayed_to_write']==pytest.approx(-0.25*0.81)
    assert n['history_residual_after_latest_nonzero']==pytest.approx(0.8-0.81,abs=1e-7)
    assert e['history_residual_after_latest_nonzero']==pytest.approx(-0.4-(-0.25*0.81),abs=1e-7)
    assert n['raw_unclipped_update_proposal']==pytest.approx(0.8*0.5*0.1,abs=1e-7)
    assert e['raw_unclipped_update_proposal']==pytest.approx(-0.4*0.5*0.1,abs=1e-7)
    assert out['changed_locus_aggregate_policy_l1']==pytest.approx(1.2,abs=1e-7)


def test_next_policy_schedule_metadata_uses_real_periods():
    storage=SimpleNamespace(node_activation_period=np.array([[3,2]],dtype=np.uint8),node_activation_phase=np.array([[1,0]],dtype=np.uint8))
    loci=[{'kind':'node','index':0,'activation_period':3},{'kind':'edge','index':0,'target_index':1}]
    out=R._add_next_policy_schedule(storage,0,loci,6)
    assert out[0]['next_policy_due'] is True
    assert out[1]['target_activation_period']==2 and out[1]['target_due_next_policy'] is True
    out=R._add_next_policy_schedule(storage,0,loci,5)
    assert out[0]['next_policy_due'] is False and out[1]['target_due_next_policy'] is False


def test_assessor_recomputes_gain_and_rejects_runner_mismatch():
    mask=[True,True,True,True,False,True,False,True]; p,c=_uniform(mask)
    neutral=_policy_snapshot(svm=[0]*8,combined=[0]*8,mask=mask,prob=p,cdf=c)
    lp=[0.21,0.156,0.158,0.159,0.0,0.16,0.0,0.157]; lc=np.cumsum(lp).tolist()
    learned=_policy_snapshot(svm=[0,0.2,0,0,0,0,0,0],combined=[0,0.2,0,0,0,0,0,0],mask=mask,prob=lp,cdf=lc)
    locus={'kind':'node','index':0,'persistent_delta':0.5,'write_time_aggregate_policy_eligibility':0.8,'latest_nonzero_policy_mark_decayed_to_write':0.7,'history_residual_after_latest_nonzero':0.1}
    obs={'changed_loci':[locus],'changed_locus_count':1,'feedback_modulation':0.5,'changed_locus_aggregate_policy_l1':0.8,'changed_locus_latest_nonzero_decayed_policy_l1':0.7,'changed_locus_history_residual_after_latest_nonzero_l1':0.1}
    next_summary=R._next_policy_summary(learned,neutral,0.5); next_summary.update({'learned':learned,'neutral':neutral})
    payload={'world_seed':360201,'raw_status':'NEXT_POLICY_GAIN_CAPTURE_COMPLETE_ASSESSMENT_NOT_RUN','boundary':{**{k:True for k in ('neutral_clone_exact_before_intervention','neutral_intervention_scope_exact','neutral_masked_post_intervention_matches_source','preintent_world_body_equal','future_learning_enabled_both_branches','structure_identity_exact')},'treated_owner_key':'7:9'},'anchor':{'world_tick':12,'write':{'treatment_structure_index':3,'applied_l1_delta':0.5,'write_locus_observer':obs}},'next_policy':next_summary}
    row=A._assess_world(payload)
    assert row['status']=='COMPLETE_GAIN_DECOMPOSITION' and row['exposure_class']=='VALID_ACTION_SHIFT' and row['valid_action_logit_gain_per_write_l1']==pytest.approx(0.4)
    bad=json.loads(json.dumps(payload)); bad['next_policy']['valid_action_logit_gain_per_write_l1']=99.0
    assert A._assess_world(bad)['status']=='INVALID_FAIL_CLOSED'


def test_target_sources_unique_present_and_dry_build_deterministic():
    paths=C.target_source_paths(); assert len(paths)==len(set(paths)) and all((PROJECT/x).is_file() for x in paths)
    a=C.build_target(project=PROJECT); b=C.build_target(project=PROJECT)
    assert C.canonical_sha256(a)==C.canonical_sha256(b)
    assert a==b and a['structure_panel']['candidate_v2_positive_count']==45 and a['structure_panel']['selected_count']==24
    assert a['execution_contract']['world_count']==16 and a['branch_contract']['future_policy_activations']==1
    assert a['observer_contract']['forward_path_write'] is False and a['diagnostic_contract']['no_prevalence_pass_threshold'] is True
    assert a['mechanical_preflight']['preregistration_simulation_runs']==0 and a['claim_boundary'].startswith('Observer-only')


def test_runner_lineage_reuses_validated_branch_boundary_and_one_future_step():
    src=inspect.getsource(R.run_world)
    for token in ('_full_semantic_sha','neutralize_treated_learned_state','intervention_scope_exact','_masked_full_sha','_preintent_world_body_sha'):
        assert token in src
    assert 'for offset in range' not in src and 'source.step(); neutral.step()' in src
    assert C.FUTURE_POLICY_ACTIVATIONS==1
    step_src=inspect.getsource(R.step_with_write_locus_capture)
    assert 'finally:' in step_src and 'execute_activation=original_exec' in step_src and 'commit_policy_decision_eligibility=original_commit' in step_src


def test_observer_does_not_enable_forbidden_mechanisms():
    text=(STUDY/'run_probe.py').read_text()
    assert 'step_scale=0.1' not in text  # hard assertion reads frozen config; no replacement/tuning
    assert 'canonical_decision_ancestry_carrier_schema!="disabled"' in text
    target=C.build_target(project=PROJECT)
    assert target['diagnostic_contract']['selection_qualification'] is False
    assert target['diagnostic_contract']['learning_rate_temperature_temporal_tuning'] is False
    assert target['diagnostic_contract']['event_consumer_admission'] is False


def test_panel_is_process_isolated_and_never_assesses_science():
    assert P.resolve_max_workers(16,16)==16 and P.resolve_max_workers(0,16)<=16
    with pytest.raises(ValueError): P.resolve_max_workers(8,16)
    src=inspect.getsource(P.run_panel)
    assert 'independent_assessment' not in src and 'scientific' not in src.lower()
    assert 'partials' in src and 'mechanical completeness gate failed' in src


def test_build_target_is_pure_and_does_not_write_or_mutate_target_file():
    target=STUDY/'target.json'; before=None if not target.exists() else target.read_bytes()
    built=C.build_target(project=PROJECT)
    after=None if not target.exists() else target.read_bytes()
    assert before==after and built['canonical_sha256']
