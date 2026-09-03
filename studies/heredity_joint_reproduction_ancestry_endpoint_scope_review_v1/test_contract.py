from __future__ import annotations
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=Path('/home/unkloser/projects/SubjectEvolution-results/heredity_joint_reproduction_descendant_ancestry_fitness_v2')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def canonical(v):return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def load():
 d=json.loads((HERE/'review.json').read_text()); stored=d.pop('review_canonical_sha256'); assert canonical(d)==stored; d['review_canonical_sha256']=stored; return d

def test_halt_is_mechanical_unassessed_and_retired():
 d=load(); h=d['halt']; assert h['started_source_count']==h['partial_source_count']==16; assert h['final_source_count']==h['seed_result_count']==0; assert h['assessment_exists'] is False and h['411xxx_retired'] is True; assert d['partial_scientific_outcome_read'] is False
 assert sha(ROOT/'halt_manifest.json')=='ab56455a8aed1a2a98b854e807e2fe7a32b2e503d32b37234a1703cda79a076b'

def test_source_contract_separates_materializer_from_runtime_endpoint():
 d=load(); c=d['source_contract']; assert c['materializer_can_construct_single_parent_analysis_event_for_ordinary_birth']; assert c['runtime_publishes_ancestry_endpoint_only_when_exchange_enabled_or_explicit_genetic_parentage_present']; assert c['analysis_materializability_does_not_imply_runtime_endpoint_publication']; assert c['shared_runtime_bug'] is False

def test_failure_is_study_observer_false_parity_not_science():
 d=load(); f=d['failure']; assert f['retired_runner_compared_runtime_endpoint_for_every_nonempty_birth_batch']; assert f['independent_disabled_exchange_ordinary_birth_can_have_materialized_single_parent_event_while_runtime_endpoint_remains_empty']; assert f['failure_is_study_observer_false_parity_gate']; assert f['scientific_negative'] is False

def test_only_study_local_guard_repair_and_historical_preflight_admitted():
 d=load(); a=d['admitted_repair']; assert a['scope']=='study-local-only'; assert a['always_materialize_birth_events_for_descendant_credit_analysis']; assert a['when_runtime_endpoint_expected_compare_all_event_identity_and_parentage_arrays']; assert a['when_runtime_endpoint_not_expected_require_empty_endpoint']; assert a['shared_runtime_change'] is a['scientific_estimand_change'] is a['ecology_change'] is False; assert a['historical_nonfresh_mechanical_preflight_required_before_new_freshness']; assert a['preflight_must_cover_ordinary_single_parent_endpoint_absence'] and a['preflight_must_cover_explicit_joint_parentage_endpoint_parity']

def test_no_rerun_or_selection_promotion():
 d=load(); x=d['disposition']; assert x['411xxx_resume_rerun_reassessment_authorized'] is False; assert x['new_fresh_identity_before_preflight_authorized'] is False; assert x['new_target_before_preflight_authorized'] is False; assert x['selection_qualification'] is x['V7_authorized'] is False
