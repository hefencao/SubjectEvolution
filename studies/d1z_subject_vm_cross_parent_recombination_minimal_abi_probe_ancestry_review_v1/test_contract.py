from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE)); import run_review as R

def test_exact_rebuild_zero_execution():
    got=R.build(); disk=json.loads((HERE/'review.json').read_text())
    assert got==disk
    assert got['simulation_runs']==got['simulation_step_calls']==got['fresh_supply_runs']==got['runtime_changes']==0

def test_fixed_locus_homology_is_bounded_bridge_not_semantic_claim():
    x=R.build(); s=x['source_facts']; h=x['homology_verdict']
    assert s['second_parent_abi_present'] is False
    assert s['node_locus_template_global_per_config'] and s['edge_locus_template_global_per_config']
    assert s['node_id_in_structural_array_names'] is s['edge_id_in_structural_array_names'] is False
    assert h['fixed_locus_v1_admissible'] is True and h['bridge_not_final_genome'] is True
    assert 'variable-length genome homology' in h['not_claimed']

def test_recombination_preserves_whole_alleles_and_never_dynamic_state():
    x=R.build(); a=x['admitted_design']
    assert a['entity_genotype'].endswith('no averaging')
    assert 'whole node structural allele' in a['subject_vm_node']
    assert 'whole edge structural allele' in a['subject_vm_edge']
    assert a['dynamic_state_inherited'] is a['learned_delta_inherited'] is a['eligibility_state_inherited'] is False
    assert a['node_edge_origin_masks_independent'] is True and a['parent_origin_probability']==0.5

def test_compiler_is_mechanical_and_counts_recombination_load():
    x=R.build(); c=x['developmental_compatibility_compiler']
    assert c['required'] and c['silent_retry_until_valid'] is c['semantic_repair'] is False
    assert 'fitness' in c['forbidden_reads'] and 'query/source-recall/Goal labels' in c['forbidden_reads']
    assert set(c['must_account_as_recombination_load'])=={'neutralized_nodes','neutralized_edges','neutralized_family_paths','invalid_child_failures'}

def test_parentage_blocks_selection_until_ancestry_is_real():
    x=R.build(); p=x['parentage_and_ancestry']; m=x['mutation_contract']
    assert p['legacy_lineage_id_not_sufficient_for_genetic_ancestry'] is True
    assert p['lineage_based_selection_under_recombination_blocked_until_ancestry_aware'] is True
    assert p['natural_mate_choice_deferred'] and p['dual_parent_energy_fertility_cost_deferred']
    assert m['two_parent_subject_vm_mutation_seed_must_use_canonical_parent_pair'] and m['default_off_single_parent_mutation_stream_byte_exact_required']

def test_only_component_engineering_is_admitted():
    x=R.build(); q=x['engineering_sequence']; probes=x['probe_contract']
    assert q['E1_next']=='ENGINEER_GENERIC_FIXED_LOCUS_TWO_PARENT_RECOMBINATION_KERNEL_AND_COMPILER'
    assert x['design_admitted_for_engineering'] is True
    assert x['runtime_mechanism_admitted'] is x['natural_two_parent_reproduction_admitted'] is x['selection_qualification'] is x['V7_authorized'] is False
    assert 'query' in probes['forbidden'] and 'fitness outcome' in probes['forbidden']

def test_machine_state_marks_design_admitted_but_runtime_absent():
    root=HERE.parents[1]
    manifest=json.loads((root/'state/governance_manifest.json').read_text())
    exps=json.loads((root/'state/experiment_registry.json').read_text())
    caps=json.loads((root/'state/capability_registry.json').read_text())
    rid='REVIEW_CROSS_PARENT_RECOMBINATION_MINIMAL_ABI_PROBE_AND_ANCESTRY_ADMISSION'
    nxt='ENGINEER_GENERIC_FIXED_LOCUS_TWO_PARENT_RECOMBINATION_KERNEL_AND_COMPILER'
    assert manifest['active_experiment_id']==exps['active_experiment_id']==rid
    assert manifest['next_experiment_ids']==exps['next_experiment_ids']==[nxt]
    by={e['id']:e for e in exps['experiments']}
    assert by[rid]['status']==manifest['active_task']['status']
    assert by[nxt]['new_mechanism'] is True and by[nxt]['protocol']['birth_abi_integration'] is False
    c={e['id']:e for e in caps['capabilities']}['CAP-SUBJECT-HEREDITY-TWO-PARENT-FIXED-LOCUS-RECOMBINATION']
    assert c['maturity_level']=='L0_ADMITTED_DESIGN'
    assert c['status']=='DESIGN_ADMITTED_ENGINEERING_NOT_IMPLEMENTED'

def test_engineering_admission_has_generic_unexplained_observation_and_inadequacy_basis():
    root=HERE.parents[1]
    exps=json.loads((root/'state/experiment_registry.json').read_text())
    e=next(e for e in exps['experiments'] if e['id']=='ENGINEER_GENERIC_FIXED_LOCUS_TWO_PARENT_RECOMBINATION_KERNEL_AND_COMPILER')
    ma=e['mechanism_admission']
    assert ma['semantic_labels_used'] is False
    assert len(ma['unexplained_observation_evidence_ids'])>=2
    assert 'single-parent' in ma['existing_mechanisms_inadequate_reason'].lower()
    assert 'directly combine' in ma['existing_mechanisms_inadequate_reason']
