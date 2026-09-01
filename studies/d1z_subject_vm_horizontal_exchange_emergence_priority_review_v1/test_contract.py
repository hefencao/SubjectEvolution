from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE)); import run_review as R

def test_review_rebuild_and_zero_execution():
    got=R.build(); disk=json.loads((HERE/'review.json').read_text())
    assert got==disk
    assert got['simulation_runs']==got['simulation_step_calls']==got['fresh_supply_runs']==got['runtime_changes']==0

def test_single_parent_is_explicit_current_boundary_and_recombination_not_smuggled():
    x=R.build(); l=x['implemented_capability_levels']
    assert l['L3_production_core']['single_parent_clonal_heredity'] is True
    assert l['L3_production_core']['cross_parent_recombination_abi_present'] is False
    assert x['cross_parent_recombination_admitted'] is False
    r=x['recombination_admission_risks']
    assert r['raw_node_index_crossover_rejected_as_unjustified_homology'] is True
    assert r['parent_order_symmetry_required_for_role_neutral_mode'] is True

def test_knowledge_is_partial_existing_capability_not_absent_or_teacher():
    x=R.build(); l=x['implemented_capability_levels']; k=x['knowledge_integration_risks']
    assert l['L2_development_supported']['legacy_exact_context_knowledge_transfer_action_effect'] is True
    assert l['L1_component_or_diagnostic']['subject_vm_knowledge_response_ingress_present'] is True
    assert l['L0_not_qualified_or_not_implemented']['unified_evolved_inter_entity_structured_knowledge_flow'] is False
    assert k['knowledge_must_not_become_teacher_value_or_correctness_label'] is True
    assert x['knowledge_integration_admitted'] is False

def test_priority_reopens_design_only():
    x=R.build(); p=x['priority']
    assert p['P0']=='REVIEW_CROSS_PARENT_RECOMBINATION_MINIMAL_ABI_PROBE_AND_ANCESTRY_ADMISSION'
    assert x['runtime_mechanism_admitted'] is False and x['selection_qualification'] is False and x['V7_authorized'] is False

def test_machine_state_and_capability_levels_are_coherent():
    root=HERE.parents[1]
    manifest=json.loads((root/'state/governance_manifest.json').read_text())
    exps=json.loads((root/'state/experiment_registry.json').read_text())
    caps=json.loads((root/'state/capability_registry.json').read_text())
    active='REVIEW_SUBJECT_HORIZONTAL_EXCHANGE_EMERGENCE_PRIORITY_SOURCE_FIRST'
    nxt='REVIEW_CROSS_PARENT_RECOMBINATION_MINIMAL_ABI_PROBE_AND_ANCESTRY_ADMISSION'
    assert manifest['active_experiment_id']==exps['active_experiment_id']==active
    assert manifest['next_experiment_ids']==exps['next_experiment_ids']==[nxt]
    by={e['id']:e for e in exps['experiments']}
    assert by[active]['status']==manifest['active_task']['status']
    assert by[nxt]['status']=='PENDING_ZERO_SIM_CROSS_PARENT_HEREDITY_ABI_PROBE_ANCESTRY_REVIEW'
    c={e['id']:e for e in caps['capabilities']}
    assert c['CAP-SUBJECT-HEREDITY-SINGLE-PARENT-CLONAL']['maturity_level']=='L3_PRODUCTION_CORE'
    assert c['CAP-KNOWLEDGE-PROPAGATION-CONTROL']['maturity_level']=='L2_DEVELOPMENT_SUPPORTED'
    assert c['CAP-SUBJECT-NN-OBJECTIVE-ITEM-SOURCE-RECALL-MATCH-INPUT']['maturity_level']=='L1_COMPONENT_DIAGNOSTIC'
    assert c['CAP-SUBJECT-UNIFIED-STRUCTURED-KNOWLEDGE-FLOW']['maturity_level']=='L0_INTEGRATION_OPEN'
