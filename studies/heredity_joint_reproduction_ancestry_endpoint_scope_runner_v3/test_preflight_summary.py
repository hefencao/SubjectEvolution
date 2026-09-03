from __future__ import annotations
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/heredity_joint_reproduction_ancestry_endpoint_scope_preflight_v1')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def canon(v): return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def test_summary_binds_external_result_and_sources():
 s=json.loads((HERE/'preflight_summary.json').read_text()); stored=s.pop('summary_canonical_sha256'); assert canon(s)==stored
 raw=json.loads((ROOT/'preflight_result.json').read_text()); assert raw['result_canonical_sha256']==s['external_preflight_result_canonical_sha256']; assert sha(ROOT/'preflight_result.json')==s['external_preflight_result_file_sha256']
 for n,d in s['repair_source_sha256'].items(): assert sha(HERE/n)==d
def test_two_endpoint_paths_and_replay_are_mechanically_qualified():
 s=json.loads((HERE/'preflight_summary.json').read_text()); f=s['mechanical_facts']; a=s['admission']
 assert s['historical_seed']==409101 and not s['fresh_seed_selection_performed'] and not s['scientific_effect_assessment_performed']
 assert f['first_effective_joint_tick']==131 and f['disabled_scout_replay_semantic_exact'] and f['disabled_scout_replay_semantic_leaf_count']==6804
 assert f['ordinary_single_parent_analysis_event_size']==1 and f['ordinary_single_parent_runtime_endpoint_published'] is False and f['ordinary_single_parent_parent_counts']==[1]
 assert f['joint_explicit_parentage_analysis_event_size']==1 and f['joint_runtime_endpoint_published'] is True and f['joint_parent_counts']==[2]
 assert f['post_observer_independent_checkpoint_ok'] and f['post_observer_joint_checkpoint_ok']
 assert a['endpoint_scope_runner_mechanics_qualified'] and a['fresh_preregistration_admitted_next']
 assert a['fresh_execution_authorized_now'] is a['shared_runtime_change'] is a['scientific_estimand_change'] is a['selection_qualification'] is a['V7_authorized'] is False
def test_no_fresh_identity_or_target_in_v3_repair_unit():
 assert not (HERE/'fresh_seed_audit.json').exists(); assert not (HERE/'target.json').exists()
def test_retired_411_sources_remain_byte_exact():
 s=json.loads((HERE/'preflight_summary.json').read_text())['retired_identity']; p=HERE.parents[1]/'studies/heredity_joint_reproduction_descendant_ancestry_fitness_v2_formal'
 assert sha(p/'target.json')==s['v2_411_target_file_sha256']; assert sha(p/'run_panel.py')==s['v2_411_runner_file_sha256']; assert s['411_resume_rerun_reassessment_authorized'] is False
