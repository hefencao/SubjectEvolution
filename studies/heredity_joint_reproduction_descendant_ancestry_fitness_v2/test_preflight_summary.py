from __future__ import annotations
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
PROJECT=HERE.parents[1]
ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/heredity_joint_reproduction_checkpoint_observer_preflight_v1')

def sha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def canonical(v)->str:return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def test_preflight_summary_binds_external_result_and_sources() -> None:
 s=json.loads((HERE/'preflight_summary.json').read_text()); stored=s.pop('summary_canonical_sha256'); assert canonical(s)==stored
 raw=json.loads((ROOT/'preflight_result.json').read_text()); raw_stored=raw.pop('result_canonical_sha256'); assert canonical(raw)==raw_stored==s['external_preflight_result_canonical_sha256']
 assert sha(ROOT/'preflight_result.json')==s['external_preflight_result_file_sha256']
 for name,digest in s['repair_source_sha256'].items(): assert sha(HERE/name)==digest

def test_mechanical_gates_all_pass_without_fresh_or_science() -> None:
 s=json.loads((HERE/'preflight_summary.json').read_text()); f=s['mechanical_facts']; a=s['admission']
 assert s['historical_seed']==409101
 assert s['fresh_seed_selection_performed'] is s['fresh_target_frozen'] is s['scientific_effect_assessment_performed'] is False
 assert f['initial_tick0_checkpoint_ok'] and f['resolver_object_remained_builtin'] and not f['resolver_instance_override_leak_after_scout']
 assert f['rolling_checkpoint_write_count_before_landmark']==132 and f['first_effective_joint_tick']==f['rolling_checkpoint_tick']==131
 assert f['disabled_scout_replay_semantic_exact'] and f['disabled_scout_replay_semantic_leaf_count']==6804
 assert f['independent_landmark_plan_exact_to_discarded_scout'] and f['prospective_joint_plan_exact_to_enabled_landmark'] and f['prospective_joint_resolutions_exact_to_enabled_landmark']
 assert f['post_observer_independent_checkpoint_ok'] and f['post_observer_joint_checkpoint_ok']
 assert a['checkpoint_compatible_runner_mechanics_qualified'] and a['fresh_preregistration_admitted_next']
 assert a['fresh_execution_authorized_now'] is a['shared_runtime_change'] is a['scientific_estimand_change'] is a['selection_qualification'] is a['V7_authorized'] is False

def test_no_fresh_identity_or_target_exists_in_v2() -> None:
 assert not (HERE/'fresh_seed_audit.json').exists()
 assert not (HERE/'target.json').exists()

def test_retired_v1_remains_byte_exact() -> None:
 s=json.loads((HERE/'preflight_summary.json').read_text())['retired_v1_identity']; old=PROJECT/'studies/heredity_joint_reproduction_descendant_ancestry_fitness_v1'
 assert sha(old/'target.json')==s['target_file_sha256']
 assert sha(old/'run_panel.py')==s['run_panel_file_sha256']
 assert sha(old/'contract.py')==s['contract_file_sha256']
 assert s['410xxx_resume_rerun_reassessment_authorized'] is False
