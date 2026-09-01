from pathlib import Path
import json
import contract as C

def test_budget_is_prior_sg47_aggregate_and_current_allocation_is_outcome_blind():
    a=json.loads((C.STUDY/'historical_opportunity_authority.json').read_text())
    assert a['aggregate_identity_world_births']==C.TOTAL_OPPORTUNITIES==37698
    assert a['current_source_budgets']==list(C.SOURCE_BUDGETS)==[4713,4713,4712,4712,4712,4712,4712,4712]
    assert a['historical_lineage_birth_allocation_reused'] is a['current_result_used_to_choose_budget'] is a['v0460_joint_count_used_to_choose_budget'] is False
    assert [r['total_births'] for r in a['records']]==[4380,7032,7493,5040,5880,2497,1266,4110]

def test_round_robin_schedule_covers_complete_physical_distribution_without_result_selection():
    for s in C.OPPORTUNITY_SOURCES:
        q=C.source_schedule(s)
        assert q['minimum_lineage_depth']==9 and q['maximum_lineage_depth']==10
        assert q['full_rounds']==9 and q['partial_round_size'] in (104,105)
    assert sum(C.SOURCE_BUDGETS)==37698 and C.PHYSICAL_LINEAGES_PER_SOURCE==512

def test_fresh_identity_contract_is_disjoint_and_does_not_read_supply():
    a=json.loads((C.STUDY/'fresh_identity_audit.json').read_text())
    assert a['opportunity_sources']==list(C.OPPORTUNITY_SOURCES) and a['paired_consumed_standing_sources']==list(C.STANDING_SOURCES)
    assert a['source_git_exact_alnum_token_hits']==a['source_external_exact_alnum_token_hits']==0
    assert a['descendant_12digit_prefix_git_exact_alnum_hits']==a['descendant_12digit_prefix_external_exact_alnum_hits']==0
    assert a['total_fresh_child_entity_identities']==a['total_fresh_child_subject_identities']==37698 and a['child_identity_windows_overlap'] is False
    assert a['fresh_child_structure_read_during_audit'] is a['fresh_ecological_mutation_supply_read_during_audit'] is False
    for s,b in zip(C.OPPORTUNITY_SOURCES,C.SOURCE_BUDGETS,strict=True):
        e,sub=C.child_identity_arrays(s,1,b); assert len(set(e.tolist()))==b and len(set(sub.tolist()))==b and set(e.tolist()).isdisjoint(set(sub.tolist()))

def test_production_ecological_profile_is_direct_and_role_neutral():
    cfg=C.ecological_config();top=cfg.topology_evolution;ing=cfg.feedback_ingress.evolution;pla=cfg.feedback_plasticity.evolution
    assert top.mutation_probability==ing.mutation_probability==pla.mutation_probability==0.01
    assert top.node_trace_probability==top.node_input_probability==top.node_modulation_probability==0.65
    assert pla.node_eligibility_probability==pla.edge_eligibility_probability==0.5
    assert cfg.node_local_mutation_linkage.enabled is True and cfg.trace.token_width==24 and cfg.thought_event.recall.request_emission.query_token_ports==(20,)

def test_target_rebuild_if_present_is_exact_and_result_root_absent_before_execution():
    p=C.STUDY/'target.json'
    if not p.exists(): return
    data=json.loads(p.read_text()); assert data==C.build_target(); assert C.verify_target(target=p)['target_sha256']==data['canonical_sha256']; assert not C.RESULT_ROOT.exists()
