from pathlib import Path
import importlib.util

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('v0451_contract',HERE/'contract.py')
C=importlib.util.module_from_spec(spec); spec.loader.exec_module(C)


def test_tracked_audit_is_canonical_and_zero_fresh_supply():
    a=C.verify_tracked()
    assert a['simulation_runs']==a['simulation_step_calls']==a['fresh_supply_runs']==0
    assert a['all_formal_digests_exact'] is True


def test_frozen_attribution_recovers_161_2_0_and_sparse_downstream():
    a=C.verify_tracked()
    assert a['formal_final_counts']=={'query_positive':161,'downstream_positive':2,'joint_positive':0}
    assert a['final_query_axis_marginals']=={'reader':7,'locus':1,'fact':18,'future':1,'downstream':0,'joint':0}
    assert a['final_query_axis_count_distribution']=={'0':137,'1':22,'2':1,'3':1}
    assert abs(a['fixed_marginal_downstream_colocation']['p_zero_overlap_fixed_marginals']-0.9229225093482906)<1e-15
    assert a['query_downstream_repulsion_supported'] is False


def test_downstream_positives_are_query_negative_and_edge_damage_is_not_explanation():
    a=C.verify_tracked()
    assert [(x['source'],x['ordinal']) for x in a['final_downstream_descriptors']]==[(178117,444),(178125,306)]
    assert all(x['final_query'] is False for x in a['final_downstream_descriptors'])
    assert all([h['axis_key'] for h in x['history']][-2:]==['RLFF','RLFF'] for x in a['final_downstream_descriptors'])
    assert a['edge_sidecar']=={'edge_lt8_total':17,'edge_lt8_query':1,'edge_lt8_downstream':0,'edge_lt8_query_score_ge2':0}


def test_actual_f1v16_selection_entry_uses_256_donors_then_exact_mate_copy():
    a=C.verify_tracked(); m=a['f1_v16_entry_mechanics']
    assert (m['physical_founders_per_source'],m['standing_donors_per_source'],m['matched_mates_per_source'])==(512,256,256)
    assert m['standing_generated_on_donors_only'] is m['mate_structure_exact_copy_from_donor'] is True
    assert a['actual_f1_v16_independent_final_structures_across_8_sources']==2048
    assert a['actual_f1_v16_physical_matched_lineages_across_8_sources']==4096
    assert a['actual_f1_v16_standing_mutation_births_across_8_sources_three_generations']==6144


def test_v0449_v0450_claim_is_downgraded_not_rewritten_and_selection_stays_hold():
    a=C.verify_tracked()
    assert a['v0449_v0450_independent_standing_supply_audit_valid'] is True
    assert a['v0449_v0450_exact_selection_entry_distribution'] is a['v0450_selection_entry_prevalence_interpretation_authorized'] is False
    assert a['recombination_or_correlated_mutation_admitted'] is a['selection_qualification'] is a['V7_authorized'] is False
    assert a['next_p0']=='PREREGISTER_FRESH_EXACT_F1V16_MATCHED_MODERN_SUBJECT_VM_STANDING_ENTRY_SUPPLY_AUDIT'
