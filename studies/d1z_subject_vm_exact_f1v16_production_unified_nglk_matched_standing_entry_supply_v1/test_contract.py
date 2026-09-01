from pathlib import Path
import importlib.util,json,hashlib
HERE=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('c',HERE/'contract.py');C=importlib.util.module_from_spec(s);s.loader.exec_module(C)

def test_identity_contract_is_exact_f1v16_matched_shape():
    e,b,d,m=C.physical_founder_identities(); assert (len(e),len(d),len(m))==(512,256,256)
    assert e[d].tolist()[:3]==[1,3,5] and e[m].tolist()[:3]==[2,4,6]
    assert len(set(b.tolist()))==512 and set(d.tolist()).isdisjoint(set(m.tolist()))

def test_production_profile_historical_seed_mechanics_mutate_256_donors_then_exact_copy_256_mates():
    r=C.run_source(5201)
    assert r['fixed_mutation_births']==768 and r['independent_final_structure_count']==256 and r['physical_lineage_count']==512
    assert r['mate_structure_exact_copy_count']==256 and all(g['carrier_exact_count']==256 for g in r['generation_records'])

def test_fresh_audit_has_zero_reads_and_nonoverlap():
    a=json.loads((HERE/'fresh_identity_audit.json').read_text());assert a['selected_sources']==list(C.SOURCES)
    assert a['source_git_exact_token_hits']==a['source_external_exact_token_hits']==0 and a['generation_windows_overlap'] is False
    assert a['descendant_entity_identity_count']==a['descendant_subject_identity_count']==6144
    assert a['descendant_entity_git_exact_token_hits']==a['descendant_entity_external_exact_token_hits']==a['descendant_subject_git_exact_token_hits']==a['descendant_subject_external_exact_token_hits']==0
    assert a['fresh_structure_supply_read_during_audit'] is a['fresh_mutation_supply_read_during_audit'] is False

def test_target_rebuild_if_present_is_exact_and_result_root_absent_before_execution():
    p=HERE/'target.json'
    if not p.exists(): return
    data=json.loads(p.read_text());rebuilt=C.build_target();assert data==rebuilt
    assert data['canonical_sha256']==rebuilt['canonical_sha256'] and not C.RESULT_ROOT.exists()

def test_fixed_budget_is_2048_independent_not_4096_pseudorepeats():
    assert C.FIXED_MUTATION_BIRTHS==6144 and C.INDEPENDENT_FINAL_STRUCTURES==2048 and C.PHYSICAL_MATCHED_LINEAGES==4096


def test_standing_config_is_direct_production_owner_with_nglk():
    cfg=C.standing_config()
    assert cfg.node_local_mutation_linkage.enabled is True
    assert cfg.topology_evolution.mutation_probability==0.75
    assert cfg.feedback_ingress.evolution.mutation_probability==0.75
    assert cfg.feedback_plasticity.evolution.mutation_probability==0.75
    assert cfg.topology_evolution.node_input_probability==0.65
    assert cfg.topology_evolution.node_modulation_probability==0.65
    assert cfg.topology_evolution.node_trace_probability==0.65
