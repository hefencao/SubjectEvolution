from studies.knowledge_post_86d_dedicated_epistemic_query_readback_implementation_admission_v1.review import build_review


def test_all_source_facts_pass():
    r=build_review(); assert r['source_fact_passed']==r['source_fact_total']==21


def test_all_admission_contracts_pass():
    r=build_review(); assert r['contract_passed']==r['contract_total']==23


def test_schema_version_and_validation_boundary():
    c=build_review()['implementation_contract']
    assert c['version_to']=='0.288.0'
    assert c['storage_schema_to']=='se-subject-vm-storage-v15'
    assert c['runtime_schema_to']=='se-subject-vm-runtime-v30'
    assert c['bounded_full_required'] is True


def test_owner_split_has_no_new_persistent_memory_or_scheduler():
    r=build_review(); o=r['ownership_contract']; c=r['implementation_contract']
    assert c['new_persistent_knowledge_state'] is False
    assert o['persistent_cursor'] is False
    assert o['second_scheduler'] is False
    assert o['second_cognition_network'] is False
    assert o['lifetime_dynamic_query_owner_refresh'] is False


def test_cost_reservation_and_world_settlement_are_separate():
    e=build_review()['energy_contract']
    assert e['projection_reserve_before_selector_exposure']
    assert e['search_reserve_before_payload_ranking']
    assert e['read_ingress_reserve_before_decode_and_neural_exposure']
    assert e['aggregate_across_world_to_internal1_and_internal1_to_internal2']
    assert e['settle_once_at_world_maintenance']
    assert e['do_not_reuse_world_only_thought_event_recall_batch']


def test_admission_next_is_evolve_subject_implementation():
    r=build_review()
    assert r['implementation_contract']['commit_type']=='EVOLVE-SUBJECT'
    assert r['next_p0']=='IMPLEMENT_POST_86D_DEDICATED_EPISTEMIC_QUERY_READBACK'
    assert 'SHARED_IMPLEMENTATION_ADMITTED' in r['classification']
    assert r['simulation_runs']==0 and r['fresh_scientific_runs']==0 and r['shared_runtime_change'] is False
