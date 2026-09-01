import importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('c',HERE/'contract.py'); C=importlib.util.module_from_spec(s); s.loader.exec_module(C)
def test_source_review_contract(): assert C.verify()
def test_current_birth_is_single_parent_clonal_before_mutation():
 a=json.loads((HERE/'source_audit.json').read_text()); c=a['current_inheritance']; assert c['birth_request_parent_count']==1 and c['entity_genotype_source']=='single parent row plus mutation' and c['subject_vm_structure_source']=='single parent row then birth mutation'
def test_linkage_changes_covariance_not_field_marginals():
 a=json.loads((HERE/'source_audit.json').read_text()); m=a['admitted_mechanism_contract']; assert m['owner_gate_probabilities_unchanged'] and m['field_gate_probabilities_unchanged'] and m['individual_host_marginal_uniform_unchanged'] and m['only_cross_field_host_covariance_changes']
def test_large_architecture_steps_remain_deferred():
 a=json.loads((HERE/'source_audit.json').read_text()); c=a['candidate_review']; assert c['cross_parent_recombination_now']['verdict']=='DEFER' and c['latent_ownership_now']['verdict']=='DEFER' and c['restore_shared_rng_streams']['verdict']=='REJECT'
def test_first_engineering_scope_is_default_off_and_fixed_expression():
 a=json.loads((HERE/'source_audit.json').read_text()); m=a['admitted_mechanism_contract']; assert m['default_enabled'] is False and m['node_expression_probability_must_be_zero_when_enabled'] is True and m['new_linkage_namespace']=='NGLK'
